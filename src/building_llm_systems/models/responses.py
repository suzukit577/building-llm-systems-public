"""API response envelopeを固定する"""

from typing import Literal

from building_llm_systems.models.base import ApiModel
from building_llm_systems.models.experiments import ContractCheck
from building_llm_systems.models.records import ExperimentRun


class NumericRange(ApiModel):
    """Batch内の分布を過度に要約しない三点要約"""

    minimum: int
    median: float
    maximum: int


class RunContractAssessment(ApiModel):
    """一つの実モデル出力へ適用した契約検査"""

    run_id: str
    checks: list[ContractCheck]


class RunBatchAssessment(ApiModel):
    """保存済みrunから決定的に再計算できるbatch評価"""

    batch_id: str
    chapter_slug: str
    completed_runs: int
    incomplete_runs: int
    unique_outputs: int
    latency_ms: NumericRange | None
    total_tokens: NumericRange | None
    contract_assessments: list[RunContractAssessment]


class RunsResponse(ApiModel):
    """Run一覧response"""

    runs: list[ExperimentRun]
    assessments: list[RunBatchAssessment]


class RunPolicyResponse(ApiModel):
    """Model runへserverが強制する制約とlocal保存境界"""

    max_developer_instruction_chars: int
    max_input_chars: int
    max_repetitions: int
    max_output_tokens: int
    timeout_seconds: float
    max_retries: int
    provider_store: bool
    local_models: list[str]
    local_timeout_seconds: int
    local_persisted_fields: list[str]
    local_excluded_fields: list[str]


class RuntimeConfigResponse(ApiModel):
    """Browserへ公開してよいruntime capability"""

    api_available: bool
    allowed_models: list[str]
    run_policy: RunPolicyResponse


class HealthResponse(ApiModel):
    """Process healthcheck用response"""

    status: Literal["ok"]
