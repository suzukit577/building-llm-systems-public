"""Run and inspect chapter comparisons"""

import logging

from fastapi import APIRouter, HTTPException, Query, status

from building_llm_systems.api.dependencies import SettingsDependency
from building_llm_systems.content.catalog import get_chapter
from building_llm_systems.domain.output_checks import assess_run_batches
from building_llm_systems.infrastructure.run_repository import list_runs
from building_llm_systems.models.requests import LOCAL_MODELS, RunRequest
from building_llm_systems.models.responses import RunsResponse
from building_llm_systems.services.openai_runner import MissingApiKeyError
from building_llm_systems.services.run_workflow import RunBatchError, RunStorageError, execute_and_record_runs

router = APIRouter(prefix="/api/v1/runs", tags=["model runs"])
logger = logging.getLogger(__name__)


@router.get("", response_model=RunsResponse)
def get_runs(settings: SettingsDependency, chapter: str | None = Query(default=None)) -> RunsResponse:
    """Read runs with an optional chapter filter"""

    runs = list_runs(settings.database_path, chapter)
    return RunsResponse(runs=runs, assessments=assess_run_batches(runs))


@router.post("", response_model=RunsResponse, status_code=status.HTTP_201_CREATED)
def create_runs(request: RunRequest, settings: SettingsDependency) -> RunsResponse:
    """Repeat the request sequentially and store each observation"""

    if get_chapter(request.chapter_slug) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid experiment input.")
    try:
        runs = execute_and_record_runs(request, settings)
    except MissingApiKeyError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No OpenAI API key is configured.",
        ) from error
    except RunStorageError as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not verify storage. Confirmed saves: {error.saved_count}. Check history before retrying.",
        ) from error
    except RunBatchError as error:
        # Provider errors may include request bodies, so omit details from logs and browser responses
        logger.warning("Model request failed")
        detail = "The model request failed."
        if request.model in LOCAL_MODELS:
            detail = "Ollama could not complete the request. Check the local server and the selected model."
        if error.saved_count:
            detail += f" {error.saved_count} observations saved."
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=detail,
        ) from error
    return RunsResponse(runs=runs, assessments=assess_run_batches(runs))
