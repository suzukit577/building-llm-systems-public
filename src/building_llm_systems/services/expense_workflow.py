"""旅費の提案を1段階ずつ記録し、最終判断を利用者の承認と分離する"""

from pathlib import Path
from uuid import UUID, uuid4

from building_llm_systems.domain.expense import CLAIMS, STAGES, may_submit
from building_llm_systems.infrastructure import expense_repository as store
from building_llm_systems.models.expense import ExpenseRequest, ExpenseRun
from building_llm_systems.services.ollama import observe, retrieve


def start(path: Path, request: ExpenseRequest) -> ExpenseRun:
    """対象規程の検索結果を全方式で共用する"""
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
    """リクエストで指定した段階だけを進め、同じ要求の再送時には保存済み結果を返す"""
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
    """利用者が承認した最終案だけを模擬申請として登録する"""
    run = store.load(path, run_id)
    if (approve and run.status == "submitted") or (not approve and run.status == "declined"):
        return run
    if run.status != "awaiting_approval" or (approve and not may_submit(run)):
        raise store.Conflict
    updated = run.model_copy(deep=True)
    updated.status = "submitted" if approve else "declined"
    store.save(path, run, updated)
    return updated
