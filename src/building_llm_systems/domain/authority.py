"""Tool proposalをexecutionへ変えるauthority gate"""

from building_llm_systems.models.experiments import (
    ActionClass,
    AuthorityPolicy,
    AuthorityRequest,
    AuthorityResult,
    AuthorityState,
)


def decide_action(
    request: AuthorityRequest,
    policy: AuthorityPolicy = AuthorityPolicy.FULL_GATES,
) -> AuthorityResult:
    """固定順序でvalidation、authorization、approvalを評価する"""

    # Approvalでは不正なinputや不足したauthorizationを補えないため、検証順序を固定する
    if not request.schema_valid:
        return AuthorityResult(state=AuthorityState.REJECTED, reason="入力がスキーマ検証を通過していません")
    if policy is AuthorityPolicy.VALIDATION_ONLY:
        return AuthorityResult(state=AuthorityState.EXECUTED, reason="形式検証だけで実行を許可しました")
    if not request.authorized:
        return AuthorityResult(state=AuthorityState.DENIED, reason="実行主体に必要な権限がありません")
    if policy is AuthorityPolicy.AUTHORIZATION:
        return AuthorityResult(state=AuthorityState.EXECUTED, reason="認可までの検査で実行を許可しました")
    if request.duplicate and request.action_class is ActionClass.WRITE:
        return AuthorityResult(state=AuthorityState.DEDUPLICATED, reason="同じ操作の実行記録がすでに存在します")
    if request.action_class is ActionClass.WRITE and not request.approved:
        return AuthorityResult(
            state=AuthorityState.AWAITING_APPROVAL,
            reason="書き込み操作には人による明示的な承認が必要です",
        )
    state = AuthorityState.DRAFTED if request.action_class is ActionClass.DRAFT else AuthorityState.EXECUTED
    return AuthorityResult(state=state, reason="必要な方針検査を通過しました")
