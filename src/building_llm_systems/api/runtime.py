"""Expose runtime capabilities and health"""

from fastapi import APIRouter

from building_llm_systems.api.dependencies import SettingsDependency
from building_llm_systems.models.records import ExperimentRun
from building_llm_systems.models.requests import (
    ALLOWED_MODELS,
    LOCAL_MODELS,
    MAX_DEVELOPER_INSTRUCTION_CHARS,
    MAX_INPUT_CHARS,
    MAX_OUTPUT_TOKENS,
    MAX_REPETITIONS,
)
from building_llm_systems.models.responses import HealthResponse, RunPolicyResponse, RuntimeConfigResponse
from building_llm_systems.services.ollama import LOCAL_TIMEOUT_SECONDS
from building_llm_systems.services.openai_runner import MAX_RETRIES, PROVIDER_STORE, TIMEOUT_SECONDS

router = APIRouter(prefix="/api/v1", tags=["runtime"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Report whether the process can handle HTTP requests"""

    # Keep provider availability independent of process health
    return HealthResponse(status="ok")


@router.get("/runtime-config", response_model=RuntimeConfigResponse)
def runtime_config(settings: SettingsDependency) -> RuntimeConfigResponse:
    """Return browser capabilities without exposing secrets"""

    return RuntimeConfigResponse(
        api_available=settings.resolved_api_key() is not None,
        allowed_models=list(ALLOWED_MODELS),
        run_policy=RunPolicyResponse(
            max_developer_instruction_chars=MAX_DEVELOPER_INSTRUCTION_CHARS,
            max_input_chars=MAX_INPUT_CHARS,
            max_repetitions=MAX_REPETITIONS,
            max_output_tokens=MAX_OUTPUT_TOKENS,
            timeout_seconds=TIMEOUT_SECONDS,
            max_retries=MAX_RETRIES,
            provider_store=PROVIDER_STORE,
            local_models=list(LOCAL_MODELS),
            local_timeout_seconds=LOCAL_TIMEOUT_SECONDS,
            # Keep inputs and outputs locally for comparison and exclude instructions and secrets
            local_persisted_fields=list(ExperimentRun.model_json_schema(by_alias=True)["properties"]),
            local_excluded_fields=["developerInstruction", "repetitions", "apiKey"],
        ),
    )
