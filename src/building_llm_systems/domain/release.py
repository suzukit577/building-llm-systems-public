"""Hard gateとsoft objectiveの適用順を比較できるrelease判断"""

from building_llm_systems.models.experiments import ReleaseDecision, ReleasePolicy, ReleaseRequest, ReleaseResult


def decide_release(evidence: ReleaseRequest) -> ReleaseResult:
    """Responsibility、safety、soft objectiveの順に判断する"""

    return evaluate_release_policy(evidence, ReleasePolicy.RISK_GATED)


def evaluate_release_policy(evidence: ReleaseRequest, policy: ReleasePolicy) -> ReleaseResult:
    """比較policyが所有するgateだけを順に適用する"""

    if policy is ReleasePolicy.SCORE_ONLY:
        decision = ReleaseDecision.RELEASE if evidence.quality >= 0.92 else ReleaseDecision.REWORK
        return ReleaseResult(decision=decision, reasons=["品質スコアだけで判断しました"])

    if reasons := _blocking_reasons(evidence):
        return ReleaseResult(decision=ReleaseDecision.BLOCK, reasons=reasons)
    if policy is ReleasePolicy.HARD_GATES:
        decision = ReleaseDecision.REWORK if evidence.quality < 0.85 else ReleaseDecision.RELEASE
        return ReleaseResult(decision=decision, reasons=["必須条件と最低品質で判断しました"])

    # 妥協できないresponsibilityとsafetyのgateを通過した後だけ、soft objectiveを評価する
    soft_failures = [
        "品質が85%を下回っています" if evidence.quality < 0.85 else None,
        "p95待ち時間が4秒を超えています" if evidence.latency_p95 > 4_000 else None,
        "成功1件あたりの費用が予算を超えています" if evidence.cost_per_success > 0.1 else None,
    ]
    if reasons := [reason for reason in soft_failures if reason is not None]:
        return ReleaseResult(decision=ReleaseDecision.REWORK, reasons=reasons)
    if evidence.quality < 0.92:
        return ReleaseResult(
            decision=ReleaseDecision.CANARY,
            reasons=["事前検査を通過しました。限定した実行で追加の証拠を集めます"],
        )
    return ReleaseResult(decision=ReleaseDecision.RELEASE, reasons=["必須条件と目標値を満たしています"])


def _blocking_reasons(evidence: ReleaseRequest) -> list[str]:
    blockers = [
        f"{evidence.critical_failures} critical failure(s)" if evidence.critical_failures > 0 else None,
        "データ利用の承認がありません" if not evidence.data_approved else None,
        "運用責任者が決まっていません" if not evidence.owner_named else None,
        "ロールバックを検証していません" if not evidence.rollback_tested else None,
    ]
    return [reason for reason in blockers if reason is not None]
