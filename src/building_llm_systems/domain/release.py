"""Compare the order of mandatory checks and soft objectives in release decisions"""

from building_llm_systems.models.experiments import ReleaseDecision, ReleasePolicy, ReleaseRequest, ReleaseResult


def decide_release(evidence: ReleaseRequest) -> ReleaseResult:
    """Evaluate responsibility, safety and soft objectives in that order"""

    return evaluate_release_policy(evidence, ReleasePolicy.RISK_GATED)


def evaluate_release_policy(evidence: ReleaseRequest, policy: ReleasePolicy) -> ReleaseResult:
    """Run only the gates defined by the comparison policy, in sequence"""

    if policy is ReleasePolicy.SCORE_ONLY:
        decision = ReleaseDecision.RELEASE if evidence.quality >= 0.92 else ReleaseDecision.REWORK
        return ReleaseResult(decision=decision, reasons=["Used the quality score alone."])

    if reasons := _blocking_reasons(evidence):
        return ReleaseResult(decision=ReleaseDecision.BLOCK, reasons=reasons)
    if policy is ReleasePolicy.HARD_GATES:
        decision = ReleaseDecision.REWORK if evidence.quality < 0.85 else ReleaseDecision.RELEASE
        return ReleaseResult(decision=decision, reasons=["Checked prerequisites and minimum quality."])

    # Score soft objectives only after mandatory responsibility and safety checks pass
    soft_failures = [
        "Quality is below 85%." if evidence.quality < 0.85 else None,
        "The 95th percentile latency exceeds four seconds." if evidence.latency_p95 > 4_000 else None,
        "Cost per success exceeds the budget." if evidence.cost_per_success > 0.1 else None,
    ]
    if reasons := [reason for reason in soft_failures if reason is not None]:
        return ReleaseResult(decision=ReleaseDecision.REWORK, reasons=reasons)
    if evidence.quality < 0.92:
        return ReleaseResult(
            decision=ReleaseDecision.CANARY,
            reasons=["Prechecks passed. Gather more evidence in a limited rollout."],
        )
    return ReleaseResult(decision=ReleaseDecision.RELEASE, reasons=["All requirements and targets are met."])


def _blocking_reasons(evidence: ReleaseRequest) -> list[str]:
    blockers = [
        f"{evidence.critical_failures} critical failure(s)" if evidence.critical_failures > 0 else None,
        "Data use has not been approved." if not evidence.data_approved else None,
        "No operator has been assigned." if not evidence.owner_named else None,
        "Rollback has not been tested." if not evidence.rollback_tested else None,
    ]
    return [reason for reason in blockers if reason is not None]
