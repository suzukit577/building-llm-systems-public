"""Test FastAPI contracts, persistence and safe error messages"""

from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from building_llm_systems.config import Settings
from building_llm_systems.content.catalog import chapters
from building_llm_systems.main import create_app
from building_llm_systems.services.run_workflow import RunBatchError, RunStorageError


def test_health_has_security_headers(client: TestClient) -> None:
    """Return process health and browser security headers"""

    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"


def test_untrusted_host_is_rejected(client: TestClient) -> None:
    """Reject a DNS rebinding Host before it reaches the application"""

    response = client.get("/api/v1/health", headers={"host": "evil.example"})
    assert response.status_code == 400
    assert response.headers["x-content-type-options"] == "nosniff"


def test_api_docs_allows_only_required_external_assets(client: TestClient) -> None:
    """Allow Swagger UI assets only in the documentation CSP"""

    response = client.get("/api/docs")
    assert response.status_code == 200
    assert "https://cdn.jsdelivr.net" in response.text
    assert "https://cdn.jsdelivr.net" in response.headers["content-security-policy"]
    health_csp = client.get("/api/v1/health").headers["content-security-policy"]
    assert "https://cdn.jsdelivr.net" not in health_csp


def test_runtime_config_exposes_controls_without_secret(client: TestClient) -> None:
    """Expose execution limits to the browser without revealing secrets or their values"""

    response = client.get("/api/v1/runtime-config")
    assert response.status_code == 200
    assert response.json() == {
        "apiAvailable": False,
        "allowedModels": ["gpt-6-luna", "gpt-6.1-sol", "qwen2.5:3b", "qwen2.5:7b", "gemma3:4b", "llama3.1:8b"],
        "runPolicy": {
            "maxDeveloperInstructionChars": 4000,
            "maxInputChars": 8000,
            "maxRepetitions": 5,
            "maxOutputTokens": 800,
            "timeoutSeconds": 30.0,
            "maxRetries": 0,
            "providerStore": False,
            "localModels": ["qwen2.5:3b", "qwen2.5:7b", "gemma3:4b", "llama3.1:8b"],
            "localTimeoutSeconds": 120,
            "localPersistedFields": [
                "id",
                "batchId",
                "chapterSlug",
                "model",
                "responseFormat",
                "instructionSha256",
                "input",
                "output",
                "status",
                "incompleteReason",
                "inputTokens",
                "outputTokens",
                "reasoningTokens",
                "latencyMs",
                "requestId",
                "createdAt",
            ],
            "localExcludedFields": ["developerInstruction", "repetitions", "apiKey"],
        },
    }


def test_cross_site_origin_is_rejected_before_model_execution(client: TestClient) -> None:
    """Reject changes to the local API from external sites"""

    response = client.post(
        "/api/v1/runs",
        headers={"origin": "https://evil.example"},
        json={
            "chapterSlug": "contracts-evaluation",
            "model": "gpt-6-luna",
            "developerInstruction": "架空caseだけを扱う。",
            "input": "確認事項を整理して。",
            "repetitions": 1,
        },
    )
    assert response.status_code == 403
    assert response.headers["x-content-type-options"] == "nosniff"


def test_body_without_content_type_is_not_parsed_as_json(client: TestClient) -> None:
    """Reject RunRequest bodies sent in formats that can bypass CORS preflight"""

    response = client.post(
        "/api/v1/runs",
        content='{"chapterSlug":"contracts-evaluation"}',
    )
    assert response.status_code == 422


def test_unused_redoc_route_is_disabled(client: TestClient) -> None:
    """Keep generated interfaces outside the CSP coverage disabled"""

    assert client.get("/redoc").status_code == 404


def test_recording_resources_are_not_exposed(client: TestClient) -> None:
    """Keep notes and completion state out of the REST API"""

    paths = client.get("/api/v1/openapi.json").json()["paths"]
    assert not any(path.startswith("/api/v1/notebook-entries") for path in paths)
    assert not any(path.startswith("/api/v1/progress") for path in paths)


def test_openai_run_requires_server_key(client: TestClient) -> None:
    """Return a stable error when a provider call lacks an API key"""

    response = client.post(
        "/api/v1/runs",
        json={
            "chapterSlug": "contracts-evaluation",
            "model": "gpt-6-luna",
            "developerInstruction": "架空caseだけを扱う。",
            "input": "確認事項を整理して。",
            "repetitions": 1,
        },
    )
    assert response.status_code == 503
    assert response.json() == {"detail": "No OpenAI API key is configured."}


@pytest.mark.parametrize("storage_failure", [False, True])
def test_model_run_reports_completed_records_on_partial_failure(
    storage_failure: bool,
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Return the saved observation count after a partial failure"""

    def fail_after_completed_runs(*_: Any) -> list[Any]:
        if storage_failure:
            raise RunStorageError(saved_count=2)
        raise RunBatchError(saved_count=2)

    monkeypatch.setattr("building_llm_systems.api.runs.execute_and_record_runs", fail_after_completed_runs)
    response = client.post(
        "/api/v1/runs",
        json={
            "chapterSlug": "contracts-evaluation",
            "model": "gpt-6-luna",
            "developerInstruction": "架空caseだけを扱う。",
            "input": "確認事項を整理して。",
            "repetitions": 3,
        },
    )

    if storage_failure:
        assert response.status_code == 500
        assert "Confirmed saves: 2" in response.json()["detail"]
    else:
        assert response.status_code == 502
        assert response.json() == {"detail": "The model request failed. 2 observations saved."}


def test_empty_run_history_includes_recomputed_assessments(client: TestClient) -> None:
    """Check response envelopes for runs and evaluations"""

    response = client.get("/api/v1/runs?chapter=contracts-evaluation")

    assert response.status_code == 200
    assert response.json() == {"runs": [], "assessments": []}


def test_experiment_endpoint_runs_python_domain(client: TestClient) -> None:
    """Return Python domain results through the browser contract"""

    response = client.post("/api/v1/experiments/context-assemblies", json={"policy": "summary"})
    assert response.status_code == 200
    assert "Hotel limit unconfirmed" in response.json()["lost"]


@pytest.mark.parametrize("chapter_slug", [chapter.slug for chapter in chapters()])
def test_all_lab_variants_work_without_provider_key(client: TestClient, chapter_slug: str) -> None:
    """Compare every candidate in all eight chapters without an external API"""

    specification = client.get(f"/api/v1/labs/{chapter_slug}")
    assert specification.status_code == 200
    payload = specification.json()
    assert len(payload["cases"]) >= 3
    candidate_ids = [item["id"] for item in payload["variants"] if item["id"] != payload["baselineId"]]
    for candidate_id in candidate_ids:
        comparison = client.post(
            f"/api/v1/labs/{chapter_slug}/comparisons",
            json={"candidateId": candidate_id},
        )
        assert comparison.status_code == 200
        assert comparison.json()["decision"] in {"ADOPT", "REVISE"}


# Test every resource without a key to detect unintended provider dependencies
@pytest.mark.parametrize(
    ("resource", "payload"),
    [
        ("contract-evaluations", {"candidate": "{}"}),
        ("context-assemblies", {"policy": "full"}),
        ("retrievals", {"topK": 1, "approvedOnly": True}),
        (
            "authority-decisions",
            {
                "actionClass": "read",
                "schemaValid": True,
                "authorized": True,
                "approved": False,
                "duplicate": False,
            },
        ),
        ("agent-loop-simulations", {"stepBudget": 2, "failureAt": None}),
        ("coordination-evaluations", {"pattern": "single", "independentEvidence": False}),
        (
            "release-decisions",
            {
                "criticalFailures": 0,
                "dataApproved": True,
                "ownerNamed": True,
                "rollbackTested": True,
                "quality": 0.9,
                "latencyP95": 500,
                "costPerSuccess": 0.01,
            },
        ),
    ],
)
def test_all_deterministic_experiments_work_without_provider_key(
    client: TestClient,
    resource: str,
    payload: dict[str, Any],
) -> None:
    """Exercise all seven backend controls without a provider key"""

    assert client.get("/api/v1/runtime-config").json()["apiAvailable"] is False
    assert client.post(f"/api/v1/experiments/{resource}", json=payload).status_code == 200


def test_spa_fallback_keeps_missing_assets_as_404(tmp_path: Path) -> None:
    """Return the SPA for browser routes while rejecting misspelled assets"""

    static_directory = tmp_path / "dist"
    static_directory.mkdir()
    (static_directory / "index.html").write_text("<main>SPA entry</main>", encoding="utf-8")
    settings = Settings(
        database_path=tmp_path / "app.db",
        static_directory=static_directory,
        openai_api_key=None,
    )

    with TestClient(create_app(settings), base_url="http://127.0.0.1") as spa_client:
        assert spa_client.get("/chapters/contracts-evaluation").text == "<main>SPA entry</main>"
        assert spa_client.get("/assets/missing.js").status_code == 404


def test_local_chapter_run_needs_no_key_and_preserves_partial_output(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Distinguish completed and capped trials and pass a schema only for the contract chapter"""
    import json

    from building_llm_systems.domain.contract import response_contract_schema
    from building_llm_systems.services import ollama

    calls: list[dict[str, object]] = []

    def post(path: str, body: dict[str, object]) -> bytes:
        assert path == "/api/chat"
        calls.append(body)
        return json.dumps(
            {
                "model": "qwen2.5:3b",
                "done": True,
                "done_reason": "length" if len(calls) == 2 else "stop",
                "message": {"content": "test result"},
                "prompt_eval_count": 5,
                "eval_count": 3,
            }
        ).encode()

    monkeypatch.setattr(ollama, "_post", post)
    data = {
        "model": "qwen2.5:3b",
        "chapterSlug": "contracts-evaluation",
        "input": "Ticket",
        "developerInstruction": "Check",
        "responseFormat": "json_schema",
        "repetitions": 2,
    }
    response = client.post("/api/v1/runs", json=data)
    assert response.status_code == 201
    rows = response.json()["runs"]
    assert [r["status"] for r in rows] == ["completed", "incomplete"]
    assert rows[1]["incompleteReason"] == "length"
    assert calls[0]["format"] == response_contract_schema()
    assert len(client.get("/api/v1/runs").json()["runs"]) == 2
    data.update(chapterSlug="retrieval-evidence", repetitions=1)
    assert client.post("/api/v1/runs", json=data).status_code == 422
    data.update(responseFormat="text")
    assert client.post("/api/v1/runs", json=data).status_code == 201
    assert "format" not in calls[-1]


def test_local_failure_never_switches_to_paid_provider(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep connection failures local and hide the response body"""
    from building_llm_systems.services import ollama, run_workflow

    def block(settings: Settings) -> None:
        pytest.fail("Unexpected OpenAI request")

    monkeypatch.setattr(run_workflow, "OpenAIRunner", block)
    monkeypatch.setattr(ollama, "_post", lambda path, body: b"untrusted marker")
    data = {
        "model": "qwen2.5:7b",
        "chapterSlug": "contracts-evaluation",
        "input": "Ticket",
        "developerInstruction": "Check",
        "repetitions": 1,
    }
    response = client.post("/api/v1/runs", json=data)
    assert response.status_code == 502 and "untrusted marker" not in response.text
    assert client.get("/api/v1/runs").json()["runs"] == []
    assert client.post("/api/v1/runs", json={**data, "model": "qwen2.5:7b-cloud"}).status_code == 422
