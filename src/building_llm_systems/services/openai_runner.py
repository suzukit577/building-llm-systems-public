"""OpenAI Responses APIを観測可能なrun recordへ変換する"""

from datetime import UTC, datetime
from time import perf_counter
from typing import Any, cast
from uuid import uuid4

from openai import OpenAI

from building_llm_systems.config import Settings
from building_llm_systems.domain.contract import response_contract_schema
from building_llm_systems.models.records import ExperimentRun, RunStatus
from building_llm_systems.models.requests import LOCAL_MODELS, MAX_OUTPUT_TOKENS, RunRequest

MAX_RETRIES = 0
PROVIDER_STORE = False
TIMEOUT_SECONDS = 30.0


class MissingApiKeyError(RuntimeError):
    """OpenAI API keyが設定されていない状態"""


class ProviderRequestError(RuntimeError):
    """Provider呼び出しが完了しなかった状態"""


class OpenAIRunner:
    """OpenAI clientと一回のmodel requestを結び付ける"""

    def __init__(self, settings: Settings) -> None:
        api_key = settings.resolved_api_key()
        if not api_key:
            raise MissingApiKeyError
        # 暗黙の再試行は費用と重複呼び出しを見えなくするため、再試行の判断をworkflowへ残す
        self._client = OpenAI(api_key=api_key, max_retries=MAX_RETRIES, timeout=TIMEOUT_SECONDS)

    def execute(self, request: RunRequest, *, batch_id: str, instruction_sha256: str) -> ExperimentRun:
        """一回のrequestを変更不能な観測recordへ変換する"""

        if request.model in LOCAL_MODELS:
            raise ProviderRequestError
        started_at = perf_counter()
        request_options: dict[str, Any] = {
            "model": request.model,
            "instructions": request.developer_instruction,
            "input": request.input,
            # 利用者入力だけで費用上限を広げられないよう、出力budgetはserver側で固定する
            "max_output_tokens": MAX_OUTPUT_TOKENS,
            "store": PROVIDER_STORE,
        }
        if request.response_format == "json_schema":
            # Local evaluatorと同じschemaをProviderにも渡し、形式と意味の検査を分離する
            request_options["text"] = {
                "format": {
                    "type": "json_schema",
                    "name": "contract_response",
                    "strict": True,
                    "schema": response_contract_schema(),
                }
            }
        try:
            response = self._client.responses.create(**request_options)
        except Exception as error:
            # SDK由来の詳細を上位層へ渡さず、HTTP境界で一定の失敗へ変換できるようにする
            raise ProviderRequestError from error
        usage = response.usage
        if usage is None:
            # 未観測のtoken数を0件と誤記録せず、不完全な観測を保存対象から外す
            raise ProviderRequestError
        if response.status not in {"completed", "incomplete"}:
            # 同期呼び出しで終端していない応答やProvider失敗を観測runとして確定しない
            raise ProviderRequestError
        response_status = cast(RunStatus, response.status)
        incomplete_reason = (
            response.incomplete_details.reason
            if response_status == "incomplete" and response.incomplete_details is not None
            else None
        )
        output_details = usage.output_tokens_details
        return ExperimentRun(
            id=str(uuid4()),
            batch_id=batch_id,
            chapter_slug=request.chapter_slug,
            model=request.model,
            response_format=request.response_format,
            instruction_sha256=instruction_sha256,
            input=request.input,
            output=response.output_text,
            status=response_status,
            incomplete_reason=incomplete_reason,
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            reasoning_tokens=output_details.reasoning_tokens if output_details is not None else None,
            latency_ms=round((perf_counter() - started_at) * 1_000),
            request_id=getattr(response, "_request_id", None),
            created_at=datetime.now(UTC),
        )
