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
        return AuthorityResult(state=AuthorityState.REJECTED, reason="The request failed schema validation.")
    if policy is AuthorityPolicy.VALIDATION_ONLY:
        return AuthorityResult(state=AuthorityState.EXECUTED, reason="Allowed after format validation alone.")
    if not request.authorized:
        return AuthorityResult(state=AuthorityState.DENIED, reason="The caller lacks the required permission.")
    if policy is AuthorityPolicy.AUTHORIZATION:
        return AuthorityResult(state=AuthorityState.EXECUTED, reason="Allowed after authorization checks.")
    if request.duplicate and request.action_class is ActionClass.WRITE:
        return AuthorityResult(state=AuthorityState.DEDUPLICATED, reason="This operation has already been recorded.")
    if request.action_class is ActionClass.WRITE and not request.approved:
        return AuthorityResult(
            state=AuthorityState.AWAITING_APPROVAL,
            reason="Writes require explicit human approval.",
        )
    state = AuthorityState.DRAFTED if request.action_class is ActionClass.DRAFT else AuthorityState.EXECUTED
    return AuthorityResult(state=state, reason="Required policy checks passed.")
