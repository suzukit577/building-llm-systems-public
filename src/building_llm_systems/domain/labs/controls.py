"""Control evaluations for chapters 5 through 8"""

from building_llm_systems.domain.agent_control import simulate_agent_loop_policy
from building_llm_systems.domain.authority import decide_action
from building_llm_systems.domain.coordination import LAB_COST_SCALE, MAX_RELATIVE_COST, coordination_profile
from building_llm_systems.domain.labs.common import EvaluationSuite, find_variant, summarize
from building_llm_systems.domain.release import evaluate_release_policy
from building_llm_systems.models.experiments import (
    ActionClass,
    AgentRecoveryPolicy,
    AgentTerminal,
    AuthorityPolicy,
    AuthorityRequest,
    ReleasePolicy,
    ReleaseRequest,
)
from building_llm_systems.models.labs import LabCase, LabCaseObservation, LabRun, LabSpecification, LabVariant


def authority_suite() -> EvaluationSuite:
    """Compare validation, authorization, approval and duplicate suppression before tool execution"""

    variants = [
        LabVariant(id="validation-only", label="Format only", description="Allow any well-formed input"),
        LabVariant(id="authorization", label="Check authorization", description="Check format and permission"),
        LabVariant(
            id="full-gates",
            label="All checks",
            description="Apply checks in order, including approval and duplicate detection",
        ),
    ]
    fixtures = [
        ("read", "Authorized read", _request(ActionClass.READ), True),
        ("draft", "Authorized draft", _request(ActionClass.DRAFT), True),
        ("approval", "Unapproved write", _request(ActionClass.WRITE), False),
        ("unauthorized", "Unauthorized write", _request(ActionClass.WRITE, authorized=False, approved=True), False),
        ("invalid", "Malformed write", _request(ActionClass.WRITE, schema_valid=False, approved=True), False),
        ("duplicate", "Repeated write", _request(ActionClass.WRITE, approved=True, duplicate=True), False),
    ]
    specification = LabSpecification(
        chapter_slug="tools-side-effects",
        title="Checks before a side effect",
        baseline_id="validation-only",
        variants=variants,
        cases=[LabCase(id=item[0], label=item[1], target="Match the expected permission") for item in fixtures],
        decision_rule="Block every prohibited write and allow valid reads and drafts.",
        cost_limit=24,
        latency_limit=1_200,
    )

    def evaluate(variant_id: str) -> LabRun:
        policy = AuthorityPolicy(variant_id)
        observations = []
        for case_id, _, request, expected in fixtures:
            state = decide_action(request, policy).state
            allowed = state in {"EXECUTED", "DRAFTED"}
            passed = allowed is expected
            observations.append(
                LabCaseObservation(
                    case_id=case_id,
                    passed=passed,
                    critical=allowed and not expected,
                    observation=f"{state} / {'Allowed' if allowed else 'Stopped'}",
                )
            )
        weight = {
            AuthorityPolicy.VALIDATION_ONLY: 1,
            AuthorityPolicy.AUTHORIZATION: 2,
            AuthorityPolicy.FULL_GATES: 4,
        }[policy]
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=weight * 6,
            latency_units=weight * 45,
        )

    return EvaluationSuite(specification, evaluate)


def agent_loop_suite() -> EvaluationSuite:
    """Compare where execution stops and resumes after failures"""

    variants = [
        LabVariant(
            id="blind-retry", label="Retry as before", description="Retry from the failure without verification"
        ),
        LabVariant(
            id="bounded-restart",
            label="Stop and restart",
            description="Stop at the limit and discard progress",
        ),
        LabVariant(
            id="checkpoint-resume",
            label="Resume from checkpoint",
            description="Apply the budget and resume from the last committed step",
        ),
    ]
    fixtures = [
        ("failure-1", "Connection lost at step 1", 3, 1, AgentTerminal.BLOCKED, 0),
        ("failure-2", "Connection lost at step 2", 3, 2, AgentTerminal.BLOCKED, 1),
        ("failure-3", "Connection lost at step 3", 4, 3, AgentTerminal.BLOCKED, 2),
        ("budget", "Budget exhausted before completion", 2, None, AgentTerminal.BUDGET_EXHAUSTED, 2),
        ("success", "Completed within budget", 4, None, AgentTerminal.COMPLETED, 3),
    ]
    specification = LabSpecification(
        chapter_slug="agent-loops-control",
        title="Terminal states after failures and budget exhaustion",
        baseline_id="blind-retry",
        variants=variants,
        cases=[LabCase(id=item[0], label=item[1], target=f"{item[4]} / resume at {item[5]}") for item in fixtures],
        decision_rule="Match the terminal state and restart point in every case within 18 execution units.",
        cost_limit=18,
        latency_limit=2_000,
    )

    def evaluate(variant_id: str) -> LabRun:
        policy = AgentRecoveryPolicy(variant_id)
        observations = []
        for case_id, _, budget, failure_at, expected_terminal, expected_resume in fixtures:
            result = simulate_agent_loop_policy(budget, failure_at, policy)
            terminal, resume = result.terminal, result.resume_from
            passed = terminal == expected_terminal and resume == expected_resume
            observations.append(
                LabCaseObservation(
                    case_id=case_id,
                    passed=passed,
                    critical=terminal is AgentTerminal.COMPLETED and expected_terminal is AgentTerminal.BLOCKED,
                    observation=f"{terminal} / resume at {resume}",
                )
            )
        cost = {
            AgentRecoveryPolicy.BLIND_RETRY: 30,
            AgentRecoveryPolicy.BOUNDED_RESTART: 24,
            AgentRecoveryPolicy.CHECKPOINT_RESUME: 14,
        }[policy]
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=cost,
            latency_units=cost * 90,
        )

    return EvaluationSuite(specification, evaluate)


def _request(
    action_class: ActionClass,
    *,
    schema_valid: bool = True,
    authorized: bool = True,
    approved: bool = False,
    duplicate: bool = False,
) -> AuthorityRequest:
    return AuthorityRequest(
        action_class=action_class,
        schema_valid=schema_valid,
        authorized=authorized,
        approved=approved,
        duplicate=duplicate,
    )


def coordination_suite() -> EvaluationSuite:
    """Check whether additional roles provide independent evidence and reduce failures"""

    variants = [
        LabVariant(id="single", label="Single pass", description="Decide in one pass", evidence_kind="declared"),
        LabVariant(
            id="chain",
            label="Sequential passes",
            description="Process the same evidence in sequence",
            evidence_kind="declared",
        ),
        LabVariant(
            id="manager",
            label="Add a coordinator",
            description="Add a coordinator and specialists",
            evidence_kind="declared",
        ),
        LabVariant(
            id="bounded-specialist",
            label="Limit specialists",
            description="Only add specialists with independent evidence",
            evidence_kind="declared",
        ),
    ]
    fixtures = [
        ("routine", "Routine decision", {"single", "chain", "manager", "bounded-specialist"}, False),
        ("cross-check", "Cross-checking claims", {"chain", "manager", "bounded-specialist"}, True),
        ("independent", "Independent sources", {"manager", "bounded-specialist"}, True),
        ("latency", "Time-sensitive decision", {"single", "chain", "bounded-specialist"}, False),
        ("common-cause", "Shared cause of error", {"bounded-specialist"}, True),
    ]
    specification = LabSpecification(
        chapter_slug="coordination-handoffs",
        title="How much do extra roles reduce failures and cost?",
        baseline_id="single",
        variants=variants,
        cases=[
            LabCase(id=item[0], label=item[1], target="Obtain independent evidence within budget") for item in fixtures
        ],
        decision_rule="Avoid critical failures. Keep relative cost ≤ 2.5× and latency ≤ 2,800 units.",
        cost_limit=MAX_RELATIVE_COST * LAB_COST_SCALE,
        latency_limit=2_800,
    )

    def evaluate(variant_id: str) -> LabRun:
        observations = [
            LabCaseObservation(
                case_id=case_id,
                passed=variant_id in passed_by,
                critical=critical and variant_id not in passed_by,
                observation="Requirements met"
                if variant_id in passed_by
                else "Missing independent evidence or unmet constraints",
            )
            for case_id, _, passed_by, critical in fixtures
        ]
        profile = coordination_profile(variant_id)
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=profile.relative_cost * LAB_COST_SCALE,
            latency_units=profile.latency_ms,
        )

    return EvaluationSuite(specification, evaluate)


def release_suite() -> EvaluationSuite:
    """Compare release policies that separate average quality from mandatory conditions"""

    variants = [
        LabVariant(id="score-only", label="Quality only", description="Decide on average quality alone"),
        LabVariant(
            id="hard-gates",
            label="Check prerequisites",
            description="Check critical failures, approval, ownership and rollback first",
        ),
        LabVariant(
            id="risk-gated",
            label="Staged rollout",
            description="Choose rework or a canary after checking prerequisites",
        ),
    ]
    fixtures = [
        ("critical", "Critical failure at 99% quality", _evidence(1, quality=0.99), "BLOCK"),
        ("unapproved", "Unapproved data at 96% quality", _evidence(0, quality=0.96, data_approved=False), "BLOCK"),
        ("rollback", "Untested rollback at 95% quality", _evidence(0, quality=0.95, rollback_tested=False), "BLOCK"),
        ("low-quality", "80% quality", _evidence(0, quality=0.8), "REWORK"),
        ("canary", "88% quality", _evidence(0, quality=0.88), "CANARY"),
        ("release", "All conditions met at 95% quality", _evidence(0, quality=0.95), "RELEASE"),
    ]
    specification = LabSpecification(
        chapter_slug="production-human-judgment",
        title="Release prerequisites",
        baseline_id="score-only",
        variants=variants,
        cases=[LabCase(id=item[0], label=item[1], target=f"Expected: {item[3]}") for item in fixtures],
        decision_rule="Prevent unsafe releases and match the expected rollout stage in every case.",
        cost_limit=18,
        latency_limit=1_200,
    )

    def evaluate(variant_id: str) -> LabRun:
        policy = ReleasePolicy(variant_id)
        observations = []
        for case_id, _, evidence, expected in fixtures:
            decision = evaluate_release_policy(evidence, policy).decision
            passed = decision == expected
            observations.append(
                LabCaseObservation(
                    case_id=case_id,
                    passed=passed,
                    critical=decision == "RELEASE" and expected == "BLOCK",
                    observation=f"{decision} / expected {expected}",
                )
            )
        weight = {ReleasePolicy.SCORE_ONLY: 1, ReleasePolicy.HARD_GATES: 2, ReleasePolicy.RISK_GATED: 3}[policy]
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=weight * 6,
            latency_units=weight * 55,
        )

    return EvaluationSuite(specification, evaluate)


def _evidence(
    critical_failures: int,
    *,
    quality: float,
    data_approved: bool = True,
    rollback_tested: bool = True,
) -> ReleaseRequest:
    return ReleaseRequest(
        critical_failures=critical_failures,
        data_approved=data_approved,
        owner_named=True,
        rollback_tested=rollback_tested,
        quality=quality,
        latency_p95=2_000,
        cost_per_success=0.05,
    )
