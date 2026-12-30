"""Convert OpenAI Responses API results into run records"""

from datetime import UTC, datetime
from time import perf_counter
from typing import Any, cast
from uuid import uuid4

from openai import OpenAI

from building_llm_systems.config import Settings
from building_llm_systems.domain.contract import response_contract_schema
from building_llm_systems.models.records import ExperimentRun, RunStatus
from building_llm_systems.models.requests import LOCAL_MODELS, MAX_OUTPUT_TOKENS, RunRequest

MAX_RETRIES = 0
PROVIDER_STORE = False
TIMEOUT_SECONDS = 30.0


class MissingApiKeyError(RuntimeError):
    """The OpenAI API key is missing"""


class ProviderRequestError(RuntimeError):
    """The provider call did not complete"""


class OpenAIRunner:
    """Bind an OpenAI client to a single model request"""

    def __init__(self, settings: Settings) -> None:
        api_key = settings.resolved_api_key()
        if not api_key:
            raise MissingApiKeyError
        # Leave retries to the workflow so duplicate calls and their costs stay visible
        self._client = OpenAI(api_key=api_key, max_retries=MAX_RETRIES, timeout=TIMEOUT_SECONDS)

    def execute(self, request: RunRequest, *, batch_id: str, instruction_sha256: str) -> ExperimentRun:
        """Convert one request into an immutable observation"""

        if request.model in LOCAL_MODELS:
            raise ProviderRequestError
        started_at = perf_counter()
        request_options: dict[str, Any] = {
            "model": request.model,
            "instructions": request.developer_instruction,
            "input": request.input,
            # Fix the output budget on the server so user input cannot raise it
            "max_output_tokens": MAX_OUTPUT_TOKENS,
            "store": PROVIDER_STORE,
        }
        if request.response_format == "json_schema":
            # Share the schema with the local evaluator and check semantics separately
            request_options["text"] = {
                "format": {
                    "type": "json_schema",
                    "name": "contract_response",
                    "strict": True,
                    "schema": response_contract_schema(),
                }
            }
        try:
            response = self._client.responses.create(**request_options)
        except Exception as error:
            # Hide SDK details so the HTTP boundary can return a consistent error
            raise ProviderRequestError from error
        usage = response.usage
        if usage is None:
            # Discard observations with missing token counts to avoid recording false zeros
            raise ProviderRequestError
        if response.status not in {"completed", "incomplete"}:
            # Exclude nonterminal responses and provider failures from confirmed runs
            raise ProviderRequestError
        response_status = cast(RunStatus, response.status)
        incomplete_reason = (
            response.incomplete_details.reason
            if response_status == "incomplete" and response.incomplete_details is not None
            else None
        )
        output_details = usage.output_tokens_details
        return ExperimentRun(
            id=str(uuid4()),
            batch_id=batch_id,
            chapter_slug=request.chapter_slug,
            model=request.model,
            response_format=request.response_format,
            instruction_sha256=instruction_sha256,
            input=request.input,
            output=response.output_text,
            status=response_status,
            incomplete_reason=incomplete_reason,
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            reasoning_tokens=output_details.reasoning_tokens if output_details is not None else None,
            latency_ms=round((perf_counter() - started_at) * 1_000),
            request_id=getattr(response, "_request_id", None),
            created_at=datetime.now(UTC),
        )
