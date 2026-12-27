"""章slugから評価スイートを解決するレジストリ"""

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
    """章の評価条件を返す"""

    try:
        return _suites()[chapter_slug].specification
    except KeyError as error:
        raise LookupError(f"No evaluation suite for {chapter_slug}") from error


def compare_lab_variant(chapter_slug: str, candidate_id: str) -> LabComparison:
    """章の固定した基準案と指定候補を同じケース集合で比較する"""

    try:
        suite = _suites()[chapter_slug]
    except KeyError as error:
        raise LookupError(f"No evaluation suite for {chapter_slug}") from error
    return compare(suite, candidate_id)
