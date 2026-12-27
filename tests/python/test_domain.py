"""Deterministic labの判断規則を検証する"""

import json

import pytest
from pydantic import ValidationError

from building_llm_systems.domain.agent_control import simulate_agent_loop, simulate_agent_loop_policy
from building_llm_systems.domain.authority import decide_action
from building_llm_systems.domain.context import assemble_context
from building_llm_systems.domain.contract import evaluate_contract
from building_llm_systems.domain.coordination import evaluate_coordination
from building_llm_systems.domain.labs.catalog import compare_lab_variant, get_lab_specification
from building_llm_systems.domain.release import decide_release, evaluate_release_policy
from building_llm_systems.domain.retrieval import retrieve_evidence
from building_llm_systems.models.experiments import (
    ActionClass,
    AgentLoopResult,
    AgentRecoveryPolicy,
    AuthorityPolicy,
    AuthorityRequest,
    AuthorityResult,
    ContextPolicy,
    CoordinationPattern,
    ReleasePolicy,
    ReleaseRequest,
    ReleaseResult,
)


def test_contract_separates_shape_from_semantics() -> None:
    """Schema成功後もsemantic failureを検出する"""

    candidate = json.dumps({"answer": "確認不要", "assumptions": [], "needs_review": False})
    checks = evaluate_contract(candidate)
    assert checks[0].passed is True
    assert [check.passed for check in checks[1:]] == [False, False]


def test_context_reports_lost_invariants() -> None:
    """Recent policyで欠落した制約を明示する"""

    result = assemble_context(ContextPolicy.RECENT)
    assert "Hotel limit unconfirmed" in result.lost
    assert "The trip is on Friday" not in result.lost


def test_context_safe_summary_preserves_invariants() -> None:
    """制約保持型要約では圧縮後も不変条件を欠落させない"""

    result = assemble_context(ContextPolicy.SUMMARY_SAFE)
    assert result.lost == []
    assert len(result.records) == 1


def test_authority_cannot_be_repaired_by_approval() -> None:
    """Approvalよりvalidationとauthorizationを優先する"""

    result = decide_action(
        AuthorityRequest(
            action_class=ActionClass.WRITE,
            schema_valid=False,
            authorized=True,
            approved=True,
            duplicate=False,
        )
    )
    assert result.state == "REJECTED"


def test_authority_policy_changes_unapproved_write_outcome() -> None:
    """比較方針を変えると同じ未承認操作の終端状態が変わる"""

    request = AuthorityRequest(
        action_class=ActionClass.WRITE,
        schema_valid=True,
        authorized=True,
        approved=False,
        duplicate=False,
    )
    assert decide_action(request, AuthorityPolicy.VALIDATION_ONLY).state == "EXECUTED"
    assert decide_action(request, AuthorityPolicy.FULL_GATES).state == "AWAITING_APPROVAL"


def test_agent_resume_point_is_last_commit() -> None:
    """Commit前failureでは直前のcheckpointから再開する"""

    result = simulate_agent_loop(step_budget=3, failure_at=2)
    assert result.terminal == "BLOCKED"
    assert result.resume_from == 1


def test_agent_recovery_policy_changes_failure_outcome() -> None:
    """同じ障害に対する再試行とcheckpoint再開の差を観測する"""

    retry = simulate_agent_loop_policy(3, 2, AgentRecoveryPolicy.BLIND_RETRY)
    checkpoint = simulate_agent_loop_policy(3, 2, AgentRecoveryPolicy.CHECKPOINT_RESUME)
    assert retry.terminal == "COMPLETED"
    assert retry.resume_from == 2
    assert checkpoint.terminal == "BLOCKED"
    assert checkpoint.resume_from == 1


def test_retrieval_applies_authority_before_top_k() -> None:
    """Approved filterでobsoleteな高score資料を除外する"""

    unsafe = retrieve_evidence(top_k=1, approved_only=False)
    safe = retrieve_evidence(top_k=1, approved_only=True)
    assert unsafe.selected[0].authority == "obsolete"
    assert safe.selected[0].authority == "approved"
    assert safe.supports_current_policy is True


def test_coordination_requires_bounded_improvement() -> None:
    """Cost gateを超えるmanager patternをrejectする"""

    result = evaluate_coordination(CoordinationPattern.MANAGER, independent_evidence=True)
    assert result.metrics.critical_failures == 0
    assert result.adopted is False


def test_release_hard_gate_precedes_quality() -> None:
    """高品質でもrollback未検証ならreleaseしない"""

    result = decide_release(
        ReleaseRequest(
            critical_failures=0,
            data_approved=True,
            owner_named=True,
            rollback_tested=False,
            quality=0.99,
            latency_p95=1_000,
            cost_per_success=0.01,
        )
    )
    assert result.decision == "BLOCK"
    assert "Rollback has not been tested." in result.reasons


def test_release_policy_changes_high_score_critical_failure_outcome() -> None:
    """平均品質だけの判定とrisk gateの危険な差を観測する"""

    evidence = ReleaseRequest(
        critical_failures=1,
        data_approved=True,
        owner_named=True,
        rollback_tested=True,
        quality=0.99,
        latency_p95=1_000,
        cost_per_success=0.01,
    )
    assert evaluate_release_policy(evidence, ReleasePolicy.SCORE_ONLY).decision == "RELEASE"
    assert evaluate_release_policy(evidence, ReleasePolicy.RISK_GATED).decision == "BLOCK"


def test_state_machine_contracts_reject_unknown_states() -> None:
    """有限状態に未定義の値を混入させない"""

    with pytest.raises(ValidationError):
        AuthorityResult.model_validate({"state": "UNKNOWN", "reason": "invalid"})
    with pytest.raises(ValidationError):
        AgentLoopResult.model_validate({"terminal": "UNKNOWN", "resumeFrom": 0, "events": []})
    with pytest.raises(ValidationError):
        ReleaseResult.model_validate({"decision": "UNKNOWN", "reasons": []})


@pytest.mark.parametrize(
    ("chapter_slug", "candidate_id"),
    [
        ("probability-sampling-uncertainty", "repeat-50"),
        ("contracts-evaluation", "evidence-gated"),
        ("context-memory-state", "invariant-summary"),
        ("retrieval-evidence", "approved-top3"),
        ("tools-side-effects", "full-gates"),
        ("agent-loops-control", "checkpoint-resume"),
        ("coordination-handoffs", "bounded-specialist"),
        ("production-human-judgment", "risk-gated"),
    ],
)
def test_lab_best_variant_satisfies_predeclared_rule(chapter_slug: str, candidate_id: str) -> None:
    """各章の改善案は全ケースと重大条件を通過する"""

    specification = get_lab_specification(chapter_slug)
    result = compare_lab_variant(chapter_slug, candidate_id)
    assert len(specification.cases) >= 3
    assert result.decision == "ADOPT"
    assert result.candidate.metrics.passed == result.candidate.metrics.total
    assert result.candidate.metrics.critical_failures == 0


def test_lab_rejects_partial_improvement() -> None:
    """基準案より改善しても未通過ケースがあれば採用しない"""

    result = compare_lab_variant("contracts-evaluation", "semantic")
    assert result.candidate.metrics.passed > result.baseline.metrics.passed
    assert result.decision == "REVISE"
    assert any("Failed cases" in reason for reason in result.reasons)


def test_evidence_gate_distinguishes_verified_and_vague_references() -> None:
    """検証済みの根拠と未確認の文言を区別し、結論だけでは採用しない"""
    comparison = compare_lab_variant("contracts-evaluation", "evidence-gated")
    cases = {row.case_id: row for row in comparison.candidate.observations}
    assert cases["vague-source"].observation == "Reject / expected Reject"
    assert cases["grounded"].observation == "Accept / expected Accept"
