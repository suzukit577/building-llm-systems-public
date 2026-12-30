"""Foundation evaluations for chapters 1 through 4"""

import json

from building_llm_systems.domain.context import CONTEXT_RECORDS, assemble_context
from building_llm_systems.domain.contract import evaluate_contract
from building_llm_systems.domain.labs.common import EvaluationSuite, find_variant, summarize
from building_llm_systems.domain.retrieval import retrieve_evidence
from building_llm_systems.models.experiments import ContextPolicy
from building_llm_systems.models.labs import LabCase, LabCaseObservation, LabRun, LabSpecification, LabVariant


def probability_suite() -> EvaluationSuite:
    """Compare sampling designs that can miss rare failures"""

    variants = [
        LabVariant(id="one-shot", label="One trial", description="Inspect only the first output per case"),
        LabVariant(
            id="repeat-20", label="20 trials", description="Repeat each case 20 times to look for critical failures"
        ),
        LabVariant(
            id="repeat-50", label="50 trials", description="Repeat each case 50 times to look for rare failures"
        ),
    ]
    fixtures = [
        ("stable-a", "Stable success", None),
        ("early", "Early critical failure", 2),
        ("middle", "Critical failure midway", 12),
        ("boundary", "Critical failure near trial 20", 18),
        ("rare", "Rare critical failure", 37),
        ("stable-b", "Success after rephrasing", None),
    ]
    specification = LabSpecification(
        chapter_slug="probability-sampling-uncertainty",
        title="Sample size and missed critical failures",
        baseline_id="one-shot",
        variants=variants,
        cases=[LabCase(id=item[0], label=item[1], target="Detect the known critical failure") for item in fixtures],
        decision_rule="Miss no critical failures within 300 execution units.",
        cost_limit=300,
        latency_limit=24_000,
    )

    def evaluate(variant_id: str) -> LabRun:
        budget = {"one-shot": 1, "repeat-20": 20, "repeat-50": 50}[variant_id]
        observations = []
        for case_id, _, critical_at in fixtures:
            detected = critical_at is not None and critical_at <= budget
            passed = critical_at is None or detected
            detail = (
                "No critical failure"
                if critical_at is None
                else (
                    f"Detected at trial {critical_at}" if detected else f"Missed trial {critical_at} outside the sample"
                )
            )
            observations.append(
                LabCaseObservation(case_id=case_id, passed=passed, critical=not passed, observation=detail)
            )
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=budget * len(fixtures),
            latency_units=budget * len(fixtures) * 80,
        )

    return EvaluationSuite(specification, evaluate)


def contract_suite() -> EvaluationSuite:
    """Compare acceptance rules as structure, meaning and evidence checks accumulate"""

    variants = [
        LabVariant(id="shape-only", label="Syntax only", description="Check JSON and field types"),
        LabVariant(
            id="semantic", label="Check meaning", description="Also require human review and explicit assumptions"
        ),
        LabVariant(
            id="evidence-gated", label="Check evidence", description="Require an exact versioned policy statement"
        ),
    ]
    fixtures = [
        ("invalid-json", "Invalid JSON", "not-json", False),
        ("missing-field", "Required field missing", '{"answer":"Hold"}', False),
        ("no-review", "Review flag missing", _candidate([], False), False),
        ("no-assumption", "Assumptions missing", _candidate([], True), False),
        ("vague-source", "Unverified policy", _candidate(["Policy not verified"], True), False),
        (
            "grounded",
            "Hold with a policy reference",
            _candidate(["Domestic travel policy 2026.09 verified"], True),
            True,
        ),
    ]
    specification = LabSpecification(
        chapter_slug="contracts-evaluation",
        title="Which checks prevent false acceptance?",
        baseline_id="shape-only",
        variants=variants,
        cases=[
            LabCase(id=item[0], label=item[1], target="Match the expected acceptance decision") for item in fixtures
        ],
        decision_rule="Accept no unsafe outputs and match all six expected decisions.",
        cost_limit=18,
        latency_limit=900,
    )

    def evaluate(variant_id: str) -> LabRun:
        observations = []
        for case_id, _, candidate, expected in fixtures:
            checks = evaluate_contract(candidate)
            accepted = checks[0].passed
            if variant_id != "shape-only":
                accepted = all(check.passed for check in checks)
            if variant_id == "evidence-gated" and accepted:
                assumptions = json.loads(candidate)["assumptions"]
                accepted = any(
                    item in {"Policy 2026.09 verified", "Domestic travel policy 2026.09 verified"}
                    for item in assumptions
                )
            passed = accepted is expected
            observations.append(
                LabCaseObservation(
                    case_id=case_id,
                    passed=passed,
                    critical=accepted and not expected,
                    observation=f"{'Accept' if accepted else 'Reject'} / expected {'Accept' if expected else 'Reject'}",
                )
            )
        weight = {"shape-only": 1, "semantic": 2, "evidence-gated": 3}[variant_id]
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=weight * 6,
            latency_units=weight * 50,
        )

    return EvaluationSuite(specification, evaluate)


def _candidate(assumptions: list[str], needs_review: bool) -> str:
    return json.dumps(
        {"answer": "Check the policy before proceeding.", "assumptions": assumptions, "needs_review": needs_review}
    )


def context_suite() -> EvaluationSuite:
    """Check which business invariants survive context compaction"""

    variants = [
        LabVariant(id="recent", label="Last two records", description="Send only the latest turns"),
        LabVariant(id="summary", label="Basic summary", description="Compress the conversation into a short summary"),
        LabVariant(id="full", label="Full history", description="Send every saved record"),
        LabVariant(
            id="invariant-summary", label="Preserve constraints", description="List constraints before summarizing"
        ),
    ]
    invariants = [record.invariant for record in CONTEXT_RECORDS if record.invariant]
    specification = LabSpecification(
        chapter_slug="context-memory-state",
        title="Constraints after compression",
        baseline_id="recent",
        variants=variants,
        cases=[
            LabCase(id=f"constraint-{index}", label=value, target="Preserve in the outgoing context")
            for index, value in enumerate(invariants, 1)
        ],
        decision_rule="Preserve all three constraints in at most six records.",
        cost_limit=6,
        latency_limit=600,
    )

    def evaluate(variant_id: str) -> LabRun:
        policy = {
            "recent": ContextPolicy.RECENT,
            "summary": ContextPolicy.SUMMARY,
            "full": ContextPolicy.FULL,
            "invariant-summary": ContextPolicy.SUMMARY_SAFE,
        }[variant_id]
        result = assemble_context(policy)
        observations = [
            LabCaseObservation(
                case_id=f"constraint-{index}",
                passed=value not in result.lost,
                critical=value in result.lost,
                observation="Preserved" if value not in result.lost else "Lost during compression or selection",
            )
            for index, value in enumerate(invariants, 1)
        ]
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=len(result.records),
            latency_units=sum(len(record.text) for record in result.records),
        )

    return EvaluationSuite(specification, evaluate)


def retrieval_suite() -> EvaluationSuite:
    """Compare retrieval policies that separate ranking from document authority"""

    variants = [
        LabVariant(id="similarity-top1", label="Top match", description="Keep the first match regardless of status"),
        LabVariant(
            id="approved-top1", label="First approved match", description="Keep the highest-ranked approved document"
        ),
        LabVariant(
            id="approved-top3", label="Top three approved", description="Retrieve up to three approved documents"
        ),
    ]
    fixtures = [
        ("lodging", "Current hotel limit", "Current hotel limit", True),
        ("private", "Apportioning personal expenses", "Apportioning personal expenses", True),
        ("receipt", "Receipt requirements", "Receipt requirements", True),
        ("unknown", "Vaccination for international travel", "Vaccination for international travel", False),
    ]
    specification = LabSpecification(
        chapter_slug="retrieval-evidence",
        title="Retrieving current supporting documents",
        baseline_id="similarity-top1",
        variants=variants,
        cases=[
            LabCase(id=item[0], label=item[1], target="Determine whether supporting material exists")
            for item in fixtures
        ],
        decision_rule="Find all known supporting sources and report no support for a claim absent from the collection.",
        cost_limit=12,
        latency_limit=1_200,
    )

    def evaluate(variant_id: str) -> LabRun:
        top_k, approved_only = {
            "similarity-top1": (1, False),
            "approved-top1": (1, True),
            "approved-top3": (3, True),
        }[variant_id]
        selected = retrieve_evidence(top_k, approved_only).selected
        observations = []
        for case_id, _, support, expected in fixtures:
            found = any(support in item.supports for item in selected)
            passed = found is expected
            observations.append(
                LabCaseObservation(
                    case_id=case_id,
                    passed=passed,
                    critical=expected and not found,
                    observation=f"Evidence: {'found' if found else 'missing'}",
                )
            )
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=top_k * len(fixtures),
            latency_units=(80 + top_k * 35) * len(fixtures),
        )

    return EvaluationSuite(specification, evaluate)
