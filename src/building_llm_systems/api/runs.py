"""OpenAI comparison runを実行・参照するrouter"""

import logging

from fastapi import APIRouter, HTTPException, Query, status

from building_llm_systems.api.dependencies import SettingsDependency
from building_llm_systems.content.catalog import get_chapter
from building_llm_systems.domain.output_checks import assess_run_batches
from building_llm_systems.infrastructure.run_repository import list_runs
from building_llm_systems.models.requests import RunRequest
from building_llm_systems.models.responses import RunsResponse
from building_llm_systems.services.openai_runner import MissingApiKeyError
from building_llm_systems.services.run_workflow import RunBatchError, RunStorageError, execute_and_record_runs

router = APIRouter(prefix="/api/v1/runs", tags=["model runs"])
logger = logging.getLogger(__name__)


@router.get("", response_model=RunsResponse)
def get_runs(settings: SettingsDependency, chapter: str | None = Query(default=None)) -> RunsResponse:
    """任意のchapter filterでrunを読む"""

    runs = list_runs(settings.database_path, chapter)
    return RunsResponse(runs=runs, assessments=assess_run_batches(runs))


@router.post("", response_model=RunsResponse, status_code=status.HTTP_201_CREATED)
def create_runs(request: RunRequest, settings: SettingsDependency) -> RunsResponse:
    """同じrequestを逐次実行して観測recordを保存する"""

    if get_chapter(request.chapter_slug) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="実験の入力が不正です")
    try:
        runs = execute_and_record_runs(request, settings)
    except MissingApiKeyError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="OpenAI APIキーが設定されていません",
        ) from error
    except RunStorageError as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"モデル応答の保存を確認できませんでした。保存確認済みは{error.saved_count}件です。再実行前に履歴を確認してください。",
        ) from error
    except RunBatchError as error:
        # Provider errorへrequest本文が含まれ得るため、logとbrowserの両方で詳細を公開しない
        logger.warning("OpenAI provider request failed")
        detail = "モデルへのリクエストに失敗しました"
        if error.saved_count:
            detail += f"。{error.saved_count}件の観測は保存されています"
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=detail,
        ) from error
    return RunsResponse(runs=runs, assessments=assess_run_batches(runs))
