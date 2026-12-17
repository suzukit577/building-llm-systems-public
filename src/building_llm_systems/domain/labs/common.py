"""評価スイートに共通する集計と採否判定"""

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
    """公開仕様と実行関数を結び付ける内部レジストリの要素"""

    specification: LabSpecification
    evaluate: Evaluator


def summarize(
    variant: LabVariant,
    observations: list[LabCaseObservation],
    *,
    cost_units: float,
    latency_units: int,
) -> LabRun:
    """ケース結果から比較可能な記述統計を作る"""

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
    """事前に固定した上限と重大条件を使って候補案を判定する"""

    specification = suite.specification
    variant_ids = {variant.id for variant in specification.variants}
    if candidate_id not in variant_ids:
        raise ValueError(f"未定義の設計案です: {candidate_id}")
    if candidate_id == specification.baseline_id:
        raise ValueError("候補案にはbaseline以外を指定してください")

    baseline = suite.evaluate(specification.baseline_id)
    candidate = suite.evaluate(candidate_id)
    reasons: list[str] = []
    if candidate.metrics.critical_failures:
        reasons.append(f"重大失敗が{candidate.metrics.critical_failures}件残っています")
    if candidate.metrics.passed < candidate.metrics.total:
        reasons.append(f"未通過ケースが{candidate.metrics.total - candidate.metrics.passed}件残っています")
    if candidate.metrics.passed <= baseline.metrics.passed:
        reasons.append("baselineより通過ケースが増えていません")
    if candidate.metrics.cost_units > specification.cost_limit:
        reasons.append(f"費用上限{specification.cost_limit:g}単位を超えています")
    if candidate.metrics.latency_units > specification.latency_limit:
        reasons.append(f"待ち時間上限{specification.latency_limit}単位を超えています")

    return LabComparison(
        specification=specification,
        baseline=baseline,
        candidate=candidate,
        decision="REVISE" if reasons else "ADOPT",
        reasons=reasons or ["重大条件、改善幅、費用、待ち時間の事前条件を満たしました"],
    )


def find_variant(specification: LabSpecification, variant_id: str) -> LabVariant:
    """仕様内の設計案を返し、実装と表示名の対応を一意に保つ"""

    return next(variant for variant in specification.variants if variant.id == variant_id)
