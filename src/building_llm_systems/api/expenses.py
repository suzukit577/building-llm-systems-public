"""旅費実験の検索、再開、承認をモデル実行のAPIから分離する"""

from collections.abc import Callable
from sqlite3 import Error as DatabaseError
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException, Path
from pydantic import ConfigDict

from building_llm_systems.api.dependencies import SettingsDependency
from building_llm_systems.domain.expense import STAGES
from building_llm_systems.infrastructure import expense_repository as store
from building_llm_systems.models.base import ApiModel
from building_llm_systems.models.expense import ExpenseRequest, ExpenseRun
from building_llm_systems.services import expense_workflow
from building_llm_systems.services.ollama import LocalModelError

router = APIRouter(prefix="/api/v1/expenses", tags=["local expense experiment"])


class Decision(ApiModel):
    """真偽値以外を承認として解釈しない"""

    model_config = ConfigDict(extra="forbid", strict=True)
    approve: bool


def _result(operation: Callable[[], ExpenseRun]) -> ExpenseRun:
    """内部の応答本文や保存先の情報をエラーに含めない"""
    try:
        return operation()
    except LocalModelError as exc:
        raise HTTPException(
            502, "Ollama could not complete this step. Check the local server and models, then retry."
        ) from exc
    except store.Conflict as exc:
        raise HTTPException(409, "The run has changed. Reload the saved step.") from exc
    except LookupError as exc:
        raise HTTPException(404, "This run is unavailable.") from exc
    except (ValueError, DatabaseError) as exc:
        raise HTTPException(500, "Cannot verify the saved run. Check local storage before retrying.") from exc


@router.post("")
def start(request: ExpenseRequest, settings: SettingsDependency) -> ExpenseRun:
    return _result(lambda: expense_workflow.start(settings.database_path, request))


@router.get("/{run_id}")
def read(run_id: UUID, settings: SettingsDependency) -> ExpenseRun:
    return _result(lambda: store.load(settings.database_path, run_id))


@router.post("/{run_id}/steps/{step}")
def advance(run_id: UUID, step: Annotated[int, Path(ge=0, lt=len(STAGES))], settings: SettingsDependency) -> ExpenseRun:
    return _result(lambda: expense_workflow.advance(settings.database_path, run_id, step))


@router.post("/{run_id}/decision")
def decide(run_id: UUID, decision: Decision, settings: SettingsDependency) -> ExpenseRun:
    return _result(lambda: expense_workflow.decide(settings.database_path, run_id, decision.approve))
