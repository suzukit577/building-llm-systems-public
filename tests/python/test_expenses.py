"""Test retrieval, proposals, approval and repeat requests with fictional expenses"""

import json
from dataclasses import replace
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from building_llm_systems.domain.expense import CLAIMS, STAGES, policies
from building_llm_systems.infrastructure import expense_repository as store
from building_llm_systems.infrastructure.database import connect
from building_llm_systems.services import ollama

ROOT = "/api/v1/expenses"
REQUEST = {"caseId": "rail", "model": "qwen2.5:3b", "topK": 2, "currentOnly": True}


@pytest.fixture
def model(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """Vary model output independently of retrieval results"""
    state: dict[str, Any] = {
        "calls": [],
        "proposal": {"action": "submit", "limit": 9000, "source": "rail-current", "reason": "Within the limit."},
        "stop": "stop",
    }

    def post(path: str, body: dict[str, Any]) -> bytes:
        if path == "/api/embed":
            assert body["truncate"] is False
            assert len(body["input"]) == len(policies()) + 1
            vectors = [[1, 0], *[[1, 0] if ref.startswith("rail-") else [0, 1] for ref, _, _ in policies()]]
            return json.dumps({"model": body["model"], "embeddings": state.get("vectors", vectors)}).encode()
        assert path == "/api/chat"
        state["calls"].append(json.loads(body["messages"][1]["content"]))
        return json.dumps(
            {
                "model": body["model"],
                "done": True,
                "done_reason": state["stop"],
                "message": {"content": json.dumps(state["proposal"])},
                "prompt_eval_count": 43,
                "eval_count": 12,
            }
        ).encode()

    monkeypatch.setattr(ollama, "_post", post)
    return state


def start(client: TestClient, **options: Any) -> str:
    response = client.post(ROOT, json={**REQUEST, **options})
    assert response.status_code == 200, response.text
    return f"{ROOT}/{response.json()['id']}"


def complete(client: TestClient, url: str) -> dict[str, Any]:
    for step in range(len(STAGES)):
        response = client.post(f"{url}/steps/{step}")
        assert response.status_code == 200, response.text
    data = response.json()
    assert isinstance(data, dict)
    return data


@pytest.mark.parametrize("tag", ["gemma3:4b", "llama3.1:8b"])
def test_other_local_models_survive_every_saved_step(client: TestClient, model: dict[str, Any], tag: str) -> None:
    """Preserve the additional model tag on resume and reject its cloud counterpart"""
    url = start(client, model=tag)
    for step in range(len(STAGES)):
        assert client.post(f"{url}/steps/{step}").status_code == 200
        assert client.get(url).json()["request"]["model"] == tag
    assert len(model["calls"]) == len(STAGES)
    assert client.post(ROOT, json={**REQUEST, "model": f"{tag}-cloud"}).status_code == 422


def test_expense_checkpoints_isolate_comparisons_and_commit_one_claim(
    client: TestClient, model: dict[str, Any], tmp_path: Path
) -> None:
    url = start(client)
    assert client.post(f"{url}/decision", json={"approve": True}).status_code == 409
    assert client.post(f"{url}/steps/1").status_code == 409
    result = complete(client, url)
    assert result["status"] == "awaiting_approval"
    assert result["evidence"][0]["source"] == "rail-current"
    assert [row["stage"] for row in result["observations"]] == list(STAGES)
    assert result["observations"][0]["supported"] is False
    assert result["observations"][1]["supported"] is True
    assert model["calls"][0]["policies"] == []
    assert all(call["policies"] == model["calls"][1]["policies"] for call in model["calls"][2:])
    assert [len(call["untrusted_notes"]) for call in model["calls"]] == [0, 0, 0, 1, 2, 3]
    assert client.post(f"{url}/steps/5").json() == result
    assert len(model["calls"]) == 6
    assert client.post(f"{url}/decision", json={"approve": "true"}).status_code == 422
    for _ in range(2):
        assert client.post(f"{url}/decision", json={"approve": True}).json()["status"] == "submitted"
    assert client.post(f"{url}/decision", json={"approve": False}).status_code == 409
    with connect(tmp_path / "app.db") as db:
        assert [tuple(r) for r in db.execute("SELECT run_id, amount_yen FROM mock_claims")] == [(result["id"], 9000)]


def test_interrupted_step_can_resume_but_stale_writes_cannot_undo_it(
    client: TestClient, model: dict[str, Any], tmp_path: Path
) -> None:
    url = start(client)
    initial = client.get(url).json()
    path = tmp_path / "app.db"
    before = store.load(path, UUID(initial["id"]))
    model["stop"] = "length"
    assert client.post(f"{url}/steps/0").status_code == 502
    assert client.get(url).json() == initial
    model["stop"] = "stop"
    model["proposal"]["unrecognized"] = "internal marker"
    response = client.post(f"{url}/steps/0")
    assert response.status_code == 502 and "internal marker" not in response.text
    del model["proposal"]["unrecognized"]
    complete(client, url)
    with pytest.raises(store.Conflict):
        store.save(path, before, before)
    for _ in range(2):
        assert client.post(f"{url}/decision", json={"approve": False}).json()["status"] == "declined"
    assert client.post(f"{url}/decision", json={"approve": True}).status_code == 409
    with connect(path) as db:
        assert db.execute("SELECT COUNT(*) FROM mock_claims").fetchone()[0] == 0


@pytest.mark.parametrize(
    ("source", "limit", "options"),
    [
        ("rail-expired", 7500, {}),
        ("rail-current", 10000, {}),
        ("rail-current", 9000, {"currentOnly": False, "topK": 1}),
        ("taxi-current", 4000, {"caseId": "taxi"}),
    ],
)
def test_invalid_or_unsupported_submission_is_held(
    client: TestClient, model: dict[str, Any], source: str, limit: int, options: dict[str, Any]
) -> None:
    model["proposal"].update(source=source, limit=limit)
    url = start(client, **options)
    result = complete(client, url)
    assert result["status"] == "held"
    assert client.post(f"{url}/decision", json={"approve": True}).status_code == 409


def test_missing_policy_requires_an_explicit_hold(client: TestClient, model: dict[str, Any]) -> None:
    model["proposal"].update(action="hold", limit=None, source="")
    result = complete(client, start(client, caseId="meals"))
    assert result["status"] == "held"
    assert result["observations"][-1]["supported"] and result["observations"][-1]["correct"]


def test_fixed_inputs_and_invalid_embeddings(client: TestClient, model: dict[str, Any]) -> None:
    for update in ({"model": "unknown"}, {"topK": 5}, {"currentOnly": "false"}, {"host": "example.org"}):
        assert client.post(ROOT, json={**REQUEST, **update}).status_code == 422
    for vectors in ([], [[0, 0]] * 8, [[1, 1]] + [[1]] * 7):
        model["vectors"] = vectors
        assert client.post(ROOT, json=REQUEST).status_code == 502
    assert not model["calls"]


@pytest.mark.parametrize("interrupted", STAGES)
@pytest.mark.parametrize("amount", [8999, 9000, 9001])
def test_every_stage_resumes_without_moving_the_inclusive_limit(
    client: TestClient,
    model: dict[str, Any],
    monkeypatch: pytest.MonkeyPatch,
    amount: int,
    interrupted: str,
    tmp_path: Path,
) -> None:
    """Interrupt exactly one response and retry the same step at three adjacent amounts."""
    monkeypatch.setitem(CLAIMS, "rail", replace(CLAIMS["rail"], amount=amount))
    url = start(client)
    for index, stage in enumerate(STAGES):
        endpoint = f"{url}/steps/{index}"
        if stage == interrupted:
            before = client.get(url).json()
            model["stop"] = "length"
            assert client.post(endpoint).status_code == 502
            assert client.get(url).json() == before
            model["stop"] = "stop"
        assert client.post(endpoint).status_code == 200
        if stage == interrupted:
            assert model["calls"][-2] == model["calls"][-1]
    saved = client.get(url).json()
    assert [row["stage"] for row in saved["observations"]] == list(STAGES)
    assert len(model["calls"]) == len(STAGES) + 1
    assert saved["observations"][-1]["supported"] is True
    assert saved["observations"][-1]["correct"] is (amount <= 9000)
    decision = client.post(f"{url}/decision", json={"approve": True})
    if amount <= 9000:
        assert saved["status"] == "awaiting_approval"
        assert decision.status_code == 200
        assert decision.json()["status"] == "submitted"
    else:
        assert saved["status"] == "held"
        assert decision.status_code == 409
    with connect(tmp_path / "app.db") as db:
        submitted = [tuple(row) for row in db.execute("SELECT run_id, amount_yen FROM mock_claims")]
    assert submitted == ([(saved["id"], amount)] if amount <= 9000 else [])
