"""Aggregate case outcomes and decide whether to accept a candidate"""

from collections.abc import Callable
from dataclasses import dataclass

from building_llm_systems.models.labs import (
    LabCaseObservation,
    LabComparison,
    LabMetrics,
    LabRun,
    LabSpecification,
    LabVariant,
)

Evaluator = Callable[[str], LabRun]


@dataclass(frozen=True)
class EvaluationSuite:
    """Bind the public specification to its internal runner"""

    specification: LabSpecification
    evaluate: Evaluator


def summarize(
    variant: LabVariant,
    observations: list[LabCaseObservation],
    *,
    cost_units: float,
    latency_units: int,
) -> LabRun:
    """Compute comparable descriptive statistics from case results"""

    passed = sum(observation.passed for observation in observations)
    critical = sum(observation.critical for observation in observations)
    return LabRun(
        variant=variant,
        observations=observations,
        metrics=LabMetrics(
            total=len(observations),
            passed=passed,
            observed_pass_rate=passed / len(observations),
            critical_failures=critical,
            cost_units=cost_units,
            latency_units=latency_units,
        ),
    )


def compare(suite: EvaluationSuite, candidate_id: str) -> LabComparison:
    """Evaluate the candidate against predefined limits and critical conditions"""

    specification = suite.specification
    variant_ids = {variant.id for variant in specification.variants}
    if candidate_id not in variant_ids:
        raise ValueError(f"Unknown candidate: {candidate_id}")
    if candidate_id == specification.baseline_id:
        raise ValueError("Choose a candidate other than the baseline.")

    baseline = suite.evaluate(specification.baseline_id)
    candidate = suite.evaluate(candidate_id)
    reasons: list[str] = []
    if candidate.metrics.critical_failures:
        reasons.append(f"Critical failures: {candidate.metrics.critical_failures} remaining")
    if candidate.metrics.passed < candidate.metrics.total:
        reasons.append(f"Failed cases: {candidate.metrics.total - candidate.metrics.passed} remaining")
    if candidate.metrics.passed <= baseline.metrics.passed:
        reasons.append("No increase in passing cases over the baseline.")
    if candidate.metrics.cost_units > specification.cost_limit:
        reasons.append(f"Exceeded the cost limit of {specification.cost_limit:g} units")
    if candidate.metrics.latency_units > specification.latency_limit:
        reasons.append(f"Exceeded the latency limit of {specification.latency_limit} units")

    return LabComparison(
        specification=specification,
        baseline=baseline,
        candidate=candidate,
        decision="REVISE" if reasons else "ADOPT",
        reasons=reasons or ["Critical failures, improvement, cost and latency meet the stated criteria."],
    )


def find_variant(specification: LabSpecification, variant_id: str) -> LabVariant:
    """Resolve a design in the specification so each implementation has one display name"""

    return next(variant for variant in specification.variants if variant.id == variant_id)
