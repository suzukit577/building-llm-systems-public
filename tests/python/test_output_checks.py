"""Check reevaluation of stored model outputs"""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from building_llm_systems.domain.output_checks import assess_run_batches
from building_llm_systems.models.records import ExperimentRun


def test_assessment_excludes_incomplete_runs_from_completed_metrics() -> None:
    """Exclude truncated responses from completed output and latency samples"""

    runs = [
        _run("run-1", '{"answer":"保留","assumptions":["未確認"],"needs_review":true}'),
        _run("run-2", '{ "answer": "保留", "assumptions": ["未確認"], "needs_review": true }'),
        _run("run-3", "", status="incomplete"),
    ]

    assessment = assess_run_batches(runs)[0]

    assert assessment.completed_runs == 2
    assert assessment.incomplete_runs == 1
    assert assessment.unique_outputs == 1
    assert assessment.latency_ms is not None
    assert assessment.latency_ms.minimum == 10
    assert len(assessment.contract_assessments) == 2
    assert all(item.checks[0].passed for item in assessment.contract_assessments)


def test_run_rejects_reasoning_tokens_larger_than_total_output() -> None:
    """Reject inconsistent provider usage before persistence"""

    with pytest.raises(ValidationError):
        _run("run-1", "{}", reasoning_tokens=9)


def _run(
    run_id: str,
    output: str,
    *,
    status: str = "completed",
    reasoning_tokens: int = 0,
) -> ExperimentRun:
    return ExperimentRun.model_validate(
        {
            "id": run_id,
            "batchId": "batch-1",
            "chapterSlug": "contracts-evaluation",
            "model": "gpt-6-luna",
            "responseFormat": "json_schema",
            "instructionSha256": "0" * 64,
            "input": "架空入力",
            "output": output,
            "status": status,
            "incompleteReason": "max_output_tokens" if status == "incomplete" else None,
            "inputTokens": 4,
            "outputTokens": 8,
            "reasoningTokens": reasoning_tokens,
            "latencyMs": 10 if run_id == "run-1" else 20,
            "requestId": None,
            "createdAt": datetime.now(UTC),
        }
    )
