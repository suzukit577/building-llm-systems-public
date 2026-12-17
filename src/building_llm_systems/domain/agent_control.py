"""Budgetとrecovery policyを持つdeterministic agent loop"""

from building_llm_systems.models.experiments import (
    AgentLoopResult,
    AgentRecoveryPolicy,
    AgentState,
    AgentStep,
    AgentTerminal,
)


def simulate_agent_loop(step_budget: int, failure_at: int | None) -> AgentLoopResult:
    """Failure injectionを含むloop traceを返す"""

    return simulate_agent_loop_policy(step_budget, failure_at, AgentRecoveryPolicy.CHECKPOINT_RESUME)


def simulate_agent_loop_policy(
    step_budget: int,
    failure_at: int | None,
    policy: AgentRecoveryPolicy,
) -> AgentLoopResult:
    """Recovery policyごとの終端状態と再開位置を返す"""

    result = _run_until_terminal(step_budget, failure_at)
    if failure_at is None or result.terminal is not AgentTerminal.BLOCKED:
        return result
    if policy is AgentRecoveryPolicy.BLIND_RETRY:
        # 同条件の再試行が成功する比較モデルで、確定点ではなく失敗位置を再開点にする
        events = [
            *result.events,
            AgentStep(step=failure_at, state=AgentState.RUNNING, event="同条件で確認なしに再試行した"),
            AgentStep(step=failure_at, state=AgentState.COMPLETED, event="再試行の成功を終端とみなした"),
        ]
        return AgentLoopResult(terminal=AgentTerminal.COMPLETED, resume_from=failure_at, events=events)
    if policy is AgentRecoveryPolicy.BOUNDED_RESTART:
        return result.model_copy(update={"resume_from": 0})
    return result


def _run_until_terminal(step_budget: int, failure_at: int | None) -> AgentLoopResult:
    """Checkpointを書き込みながら最初の終端まで進める"""

    events = [AgentStep(step=0, state=AgentState.READY, event="処理目標を受け付けた")]
    for step in range(1, step_budget + 1):
        events.append(AgentStep(step=step, state=AgentState.RUNNING, event=f"ステップ{step}を開始した"))
        if failure_at == step:
            events.append(AgentStep(step=step, state=AgentState.BLOCKED, event="確定前に通信障害を発生させた"))
            return AgentLoopResult(terminal=AgentTerminal.BLOCKED, resume_from=step - 1, events=events)
        events.append(AgentStep(step=step, state=AgentState.CHECKPOINTED, event=f"ステップ{step}を確定した"))
        if step == 3:
            events.append(AgentStep(step=step, state=AgentState.COMPLETED, event="処理目標を満たした"))
            return AgentLoopResult(terminal=AgentTerminal.COMPLETED, resume_from=step, events=events)

    # Budget消費はretryで隠す例外ではなく、想定されたcontrol結果として返す
    events.append(AgentStep(step=step_budget, state=AgentState.BUDGET_EXHAUSTED, event="ステップ数の上限に達した"))
    return AgentLoopResult(terminal=AgentTerminal.BUDGET_EXHAUSTED, resume_from=step_budget, events=events)
