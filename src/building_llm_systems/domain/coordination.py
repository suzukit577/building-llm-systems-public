"""Coordination patternの限界改善とcostを比較する"""

from dataclasses import dataclass

from building_llm_systems.models.experiments import (
    CoordinationPattern,
    CoordinationResult,
    PatternMetrics,
)


@dataclass(frozen=True)
class CoordinationProfile:
    """単一入力と固定ケース比較で共有する費用・待ち時間profile"""

    calls: int
    relative_cost: float
    latency_ms: int
    critical_failures: int


COORDINATION_PROFILES = {
    "single": CoordinationProfile(calls=1, relative_cost=1, latency_ms=900, critical_failures=2),
    "chain": CoordinationProfile(calls=3, relative_cost=2.4, latency_ms=2_400, critical_failures=1),
    "manager": CoordinationProfile(calls=4, relative_cost=3.2, latency_ms=3_100, critical_failures=2),
    "bounded-specialist": CoordinationProfile(calls=3, relative_cost=2.4, latency_ms=2_500, critical_failures=0),
}
MAX_RELATIVE_COST = 2.5
LAB_COST_SCALE = 5


def evaluate_coordination(pattern: CoordinationPattern, independent_evidence: bool) -> CoordinationResult:
    """Single-call baselineに対するpatternの採否を返す"""

    profile = coordination_profile(pattern.value)
    metrics = PatternMetrics(
        calls=profile.calls,
        relative_cost=profile.relative_cost,
        latency_ms=profile.latency_ms,
        critical_failures=profile.critical_failures,
    )
    if pattern is CoordinationPattern.MANAGER and independent_evidence:
        metrics.critical_failures = 0

    # Coordination costを無制限に増やさず、特定したfailureを減らせる場合だけrole追加を受け入れる
    baseline = coordination_profile(CoordinationPattern.SINGLE.value)
    adopted = pattern is CoordinationPattern.SINGLE or (
        metrics.critical_failures < baseline.critical_failures and metrics.relative_cost <= MAX_RELATIVE_COST
    )
    return CoordinationResult(metrics=metrics, adopted=adopted)


def coordination_profile(variant_id: str) -> CoordinationProfile:
    """設計案IDに対応する共有profileを返す"""

    return COORDINATION_PROFILES[variant_id]
