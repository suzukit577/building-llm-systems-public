"""Look up evaluation suites by chapter slug"""

from building_llm_systems.domain.labs.common import EvaluationSuite, compare
from building_llm_systems.domain.labs.controls import (
    agent_loop_suite,
    authority_suite,
    coordination_suite,
    release_suite,
)
from building_llm_systems.domain.labs.foundations import (
    context_suite,
    contract_suite,
    probability_suite,
    retrieval_suite,
)
from building_llm_systems.models.labs import LabComparison, LabSpecification


def _suites() -> dict[str, EvaluationSuite]:
    suites = [
        probability_suite(),
        contract_suite(),
        context_suite(),
        retrieval_suite(),
        authority_suite(),
        agent_loop_suite(),
        coordination_suite(),
        release_suite(),
    ]
    return {suite.specification.chapter_slug: suite for suite in suites}


def get_lab_specification(chapter_slug: str) -> LabSpecification:
    """Return the evaluation conditions for a chapter"""

    try:
        return _suites()[chapter_slug].specification
    except KeyError as error:
        raise LookupError(f"No evaluation suite for {chapter_slug}") from error


def compare_lab_variant(chapter_slug: str, candidate_id: str) -> LabComparison:
    """Compare the specified candidate and the fixed chapter baseline on identical cases"""

    try:
        suite = _suites()[chapter_slug]
    except KeyError as error:
        raise LookupError(f"No evaluation suite for {chapter_slug}") from error
    return compare(suite, candidate_id)
