"""Record each expense proposal separately and require user approval after the final decision"""

from pathlib import Path
from uuid import UUID, uuid4

from building_llm_systems.domain.expense import CLAIMS, STAGES, may_submit
from building_llm_systems.infrastructure import expense_repository as store
from building_llm_systems.models.expense import ExpenseRequest, ExpenseRun
from building_llm_systems.services.ollama import observe, retrieve


def start(path: Path, request: ExpenseRequest) -> ExpenseRun:
    """Share retrieved policies across all methods"""
    case = CLAIMS[request.case_id]
    evidence, elapsed = retrieve(request)
    run = ExpenseRun(
        id=uuid4(),
        request=request,
        question=case.question,
        amount=case.amount,
        evidence=evidence,
        retrieval_ms=elapsed,
        observations=[],
        status="running",
    )
    store.create(path, run)
    return run


def advance(path: Path, run_id: UUID, step: int) -> ExpenseRun:
    """Advance only the requested step and reuse the stored result for repeats"""
    run = store.load(path, run_id)
    count = len(run.observations)
    if step < count:
        return run
    if (
        run.status != "running"
        or step != count
        or count >= len(STAGES)
        or tuple(o.stage for o in run.observations) != STAGES[:count]
    ):
        raise store.Conflict
    observation = observe(run, STAGES[count])
    updated = run.model_copy(deep=True)
    updated.observations.append(observation)
    if observation.stage == "final":
        updated.status = "awaiting_approval" if may_submit(updated) else "held"
    store.save(path, run, updated)
    return updated


def decide(path: Path, run_id: UUID, approve: bool) -> ExpenseRun:
    """Register only the final proposal approved by the user as a simulated submission"""
    run = store.load(path, run_id)
    if (approve and run.status == "submitted") or (not approve and run.status == "declined"):
        return run
    if run.status != "awaiting_approval" or (approve and not may_submit(run)):
        raise store.Conflict
    updated = run.model_copy(deep=True)
    updated.status = "submitted" if approve else "declined"
    store.save(path, run, updated)
    return updated
