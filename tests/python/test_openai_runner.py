"""Test cost, storage and retry controls at the OpenAI boundary"""

import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from pydantic import ValidationError

from building_llm_systems.config import Settings
from building_llm_systems.infrastructure.database import initialize_database
from building_llm_systems.infrastructure.run_repository import list_runs
from building_llm_systems.models.records import ExperimentRun
from building_llm_systems.models.requests import MAX_OUTPUT_TOKENS, RunRequest
from building_llm_systems.services import openai_runner, run_workflow


def test_runner_applies_server_side_provider_controls(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Prevent browser input from overriding output budgets or storage settings"""

    client_options: dict[str, Any] = {}
    request_options: dict[str, Any] = {}

    class FakeResponses:
        """Capture only the arguments passed to the SDK"""

        def create(self, **kwargs: Any) -> SimpleNamespace:
            request_options.update(kwargs)
            return SimpleNamespace(
                output_text="OK",
                status="completed",
                incomplete_details=None,
                usage=SimpleNamespace(
                    input_tokens=4,
                    output_tokens=1,
                    output_tokens_details=SimpleNamespace(reasoning_tokens=0),
                ),
                _request_id="req_test",
            )

    class FakeOpenAI:
        """Inspect client configuration without a network connection"""

        def __init__(self, **kwargs: Any) -> None:
            client_options.update(kwargs)
            self.responses = FakeResponses()

    monkeypatch.setattr(openai_runner, "OpenAI", FakeOpenAI)
    settings = Settings(
        database_path=tmp_path / "app.db",
        static_directory=tmp_path / "dist",
        openai_api_key="test-key",
    )
    request = RunRequest(
        chapter_slug="probability-sampling-uncertainty",
        model="gpt-6-luna",
        developer_instruction="Return exactly OK.",
        input="Return exactly OK.",
        repetitions=1,
    )

    run = openai_runner.OpenAIRunner(settings).execute(
        request,
        batch_id="batch-1",
        instruction_sha256="0" * 64,
    )

    assert client_options == {
        "api_key": "test-key",
        "max_retries": openai_runner.MAX_RETRIES,
        "timeout": openai_runner.TIMEOUT_SECONDS,
    }
    assert request_options["max_output_tokens"] == MAX_OUTPUT_TOKENS
    assert request_options["store"] is openai_runner.PROVIDER_STORE
    assert run.request_id == "req_test"
    assert run.status == "completed"
    assert run.reasoning_tokens == 0


def test_runner_rejects_response_without_usage(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Reject missing token counts instead of treating them as observed zeros"""

    class FakeResponses:
        """Return a provider response without usage data"""

        def create(self, **_: Any) -> SimpleNamespace:
            return SimpleNamespace(output_text="OK", usage=None, _request_id="req_test")

    class FakeOpenAI:
        """Return an incomplete response without connecting to the network"""

        def __init__(self, **_: Any) -> None:
            self.responses = FakeResponses()

    monkeypatch.setattr(openai_runner, "OpenAI", FakeOpenAI)
    settings = Settings(
        database_path=tmp_path / "app.db",
        static_directory=tmp_path / "dist",
        openai_api_key="test-key",
    )
    request = RunRequest(
        chapter_slug="probability-sampling-uncertainty",
        model="gpt-6-luna",
        developer_instruction="Return exactly OK.",
        input="Return exactly OK.",
        repetitions=1,
    )

    with pytest.raises(openai_runner.ProviderRequestError):
        openai_runner.OpenAIRunner(settings).execute(
            request,
            batch_id="batch-1",
            instruction_sha256="0" * 64,
        )


def test_runner_records_incomplete_response_without_treating_it_as_completed(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Record incomplete billable responses and the reason for truncation"""

    class FakeResponses:
        def create(self, **_: Any) -> SimpleNamespace:
            return SimpleNamespace(
                output_text="",
                status="incomplete",
                incomplete_details=SimpleNamespace(reason="max_output_tokens"),
                usage=SimpleNamespace(
                    input_tokens=10,
                    output_tokens=800,
                    output_tokens_details=SimpleNamespace(reasoning_tokens=790),
                ),
                _request_id="req_incomplete",
            )

    class FakeOpenAI:
        def __init__(self, **_: Any) -> None:
            self.responses = FakeResponses()

    monkeypatch.setattr(openai_runner, "OpenAI", FakeOpenAI)
    settings = Settings(
        database_path=tmp_path / "app.db",
        static_directory=tmp_path / "dist",
        openai_api_key="test-key",
    )
    request = RunRequest(
        chapter_slug="probability-sampling-uncertainty",
        model="gpt-6-luna",
        developer_instruction="Return exactly OK.",
        input="Return exactly OK.",
        repetitions=1,
    )

    run = openai_runner.OpenAIRunner(settings).execute(
        request,
        batch_id="batch-1",
        instruction_sha256="0" * 64,
    )

    assert run.status == "incomplete"
    assert run.incomplete_reason == "max_output_tokens"
    assert run.reasoning_tokens == 790


def test_runner_uses_contract_schema_for_structured_output(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Use the same schema for structured output and local evaluation in chapter two"""

    request_options: dict[str, Any] = {}

    class FakeResponses:
        def create(self, **kwargs: Any) -> SimpleNamespace:
            request_options.update(kwargs)
            return SimpleNamespace(
                output_text='{"answer":"保留","assumptions":[],"needs_review":true}',
                status="completed",
                incomplete_details=None,
                usage=SimpleNamespace(
                    input_tokens=10,
                    output_tokens=12,
                    output_tokens_details=SimpleNamespace(reasoning_tokens=0),
                ),
                _request_id="req_structured",
            )

    class FakeOpenAI:
        def __init__(self, **_: Any) -> None:
            self.responses = FakeResponses()

    monkeypatch.setattr(openai_runner, "OpenAI", FakeOpenAI)
    settings = Settings(
        database_path=tmp_path / "app.db",
        static_directory=tmp_path / "dist",
        openai_api_key="test-key",
    )
    request = RunRequest(
        chapter_slug="contracts-evaluation",
        model="gpt-6-luna",
        developer_instruction="JSONで返す。",
        input="判断して。",
        repetitions=1,
        response_format="json_schema",
    )

    openai_runner.OpenAIRunner(settings).execute(
        request,
        batch_id="batch-1",
        instruction_sha256="0" * 64,
    )

    response_format = request_options["text"]["format"]
    assert response_format["type"] == "json_schema"
    assert response_format["strict"] is True
    assert response_format["schema"]["additionalProperties"] is False


def test_structured_output_is_limited_to_contract_chapter() -> None:
    """Keep the format experiment confined to its designated chapter"""

    with pytest.raises(ValidationError):
        RunRequest(
            chapter_slug="probability-sampling-uncertainty",
            model="gpt-6-luna",
            developer_instruction="JSONで返す。",
            input="判断して。",
            repetitions=1,
            response_format="json_schema",
        )


@pytest.mark.parametrize("storage_failure", [False, True])
def test_workflow_keeps_saved_runs_on_provider_or_storage_failure(
    storage_failure: bool,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Preserve the first observation when the second call fails or duplicates a primary key"""

    settings = Settings(
        database_path=tmp_path / "app.db",
        static_directory=tmp_path / "dist",
        openai_api_key="test-key",
    )
    initialize_database(settings.database_path)
    request = RunRequest(
        chapter_slug="probability-sampling-uncertainty",
        model="gpt-6-luna",
        developer_instruction="Return exactly OK.",
        input="Return exactly OK.",
        repetitions=3,
    )

    class FakeRunner:
        """Fail the second call or return a duplicate ID to trigger a write failure"""

        def __init__(self, _: Settings) -> None:
            self.calls = 0

        def execute(self, run_request: RunRequest, *, batch_id: str, instruction_sha256: str) -> ExperimentRun:
            self.calls += 1
            if self.calls == 2 and not storage_failure:
                raise openai_runner.ProviderRequestError
            return ExperimentRun(
                id="run-1",
                batch_id=batch_id,
                chapter_slug=run_request.chapter_slug,
                model=run_request.model,
                response_format=run_request.response_format,
                instruction_sha256=instruction_sha256,
                input=run_request.input,
                output="OK",
                status="completed",
                incomplete_reason=None,
                input_tokens=4,
                output_tokens=1,
                reasoning_tokens=0,
                latency_ms=10,
                request_id="req_test",
                created_at=datetime.now(UTC),
            )

    monkeypatch.setattr(run_workflow, "OpenAIRunner", FakeRunner)

    expected_error = run_workflow.RunStorageError if storage_failure else run_workflow.RunBatchError
    with pytest.raises(expected_error) as error:
        run_workflow.execute_and_record_runs(request, settings)

    if storage_failure:
        assert isinstance(error.value.__cause__, sqlite3.IntegrityError)
    assert isinstance(error.value, (run_workflow.RunBatchError, run_workflow.RunStorageError))
    assert error.value.saved_count == 1
    assert [run.id for run in list_runs(settings.database_path)] == ["run-1"]
