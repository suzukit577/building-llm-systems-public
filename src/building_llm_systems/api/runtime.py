"""Runtime capabilityとhealthを公開するrouter"""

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
    """ProcessがHTTP requestを処理できることを返す"""

    # Provider接続をhealthcheckへ含めず、process lifecycleと外部障害を分離する
    return HealthResponse(status="ok")


@router.get("/runtime-config", response_model=RuntimeConfigResponse)
def runtime_config(settings: SettingsDependency) -> RuntimeConfigResponse:
    """秘密情報を含まないbrowser capabilityを返す"""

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
            # 入力と出力は再比較のためlocalへ残るが、指示とsecretは永続化しない
            local_persisted_fields=list(ExperimentRun.model_json_schema(by_alias=True)["properties"]),
            local_excluded_fields=["developerInstruction", "repetitions", "apiKey"],
        ),
    )
