"""A deterministic agent loop with a budget and recovery policy"""

from building_llm_systems.models.experiments import (
    AgentLoopResult,
    AgentRecoveryPolicy,
    AgentState,
    AgentStep,
    AgentTerminal,
)


def simulate_agent_loop(step_budget: int, failure_at: int | None) -> AgentLoopResult:
    """Return the loop trace including injected failures"""

    return simulate_agent_loop_policy(step_budget, failure_at, AgentRecoveryPolicy.CHECKPOINT_RESUME)


def simulate_agent_loop_policy(
    step_budget: int,
    failure_at: int | None,
    policy: AgentRecoveryPolicy,
) -> AgentLoopResult:
    """Return the final state and resume point for a recovery policy"""

    result = _run_until_terminal(step_budget, failure_at)
    if failure_at is None or result.terminal is not AgentTerminal.BLOCKED:
        return result
    if policy is AgentRecoveryPolicy.BLIND_RETRY:
        # For the comparison where a retry succeeds, resume at the failed step instead of the last commit
        events = [
            *result.events,
            AgentStep(
                step=failure_at, state=AgentState.RUNNING, event="Retried without checking the last committed step"
            ),
            AgentStep(step=failure_at, state=AgentState.COMPLETED, event="Ended the run after a successful retry"),
        ]
        return AgentLoopResult(terminal=AgentTerminal.COMPLETED, resume_from=failure_at, events=events)
    if policy is AgentRecoveryPolicy.BOUNDED_RESTART:
        return result.model_copy(update={"resume_from": 0})
    return result


def _run_until_terminal(step_budget: int, failure_at: int | None) -> AgentLoopResult:
    """Write checkpoints until the first terminal state"""

    events = [AgentStep(step=0, state=AgentState.READY, event="Goal received")]
    for step in range(1, step_budget + 1):
        events.append(AgentStep(step=step, state=AgentState.RUNNING, event=f"Step {step} started"))
        if failure_at == step:
            events.append(
                AgentStep(step=step, state=AgentState.BLOCKED, event="Injected a connection failure before commit")
            )
            return AgentLoopResult(terminal=AgentTerminal.BLOCKED, resume_from=step - 1, events=events)
        events.append(AgentStep(step=step, state=AgentState.CHECKPOINTED, event=f"Step {step} committed"))
        if step == 3:
            events.append(AgentStep(step=step, state=AgentState.COMPLETED, event="Goal achieved"))
            return AgentLoopResult(terminal=AgentTerminal.COMPLETED, resume_from=step, events=events)

    # Return budget exhaustion as a control outcome so a retry cannot hide it
    events.append(AgentStep(step=step_budget, state=AgentState.BUDGET_EXHAUSTED, event="Step limit reached"))
    return AgentLoopResult(terminal=AgentTerminal.BUDGET_EXHAUSTED, resume_from=step_budget, events=events)
