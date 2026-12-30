"""Shared API response envelopes"""

from typing import Literal

from building_llm_systems.models.base import ApiModel
from building_llm_systems.models.experiments import ContractCheck
from building_llm_systems.models.records import ExperimentRun


class NumericRange(ApiModel):
    """Three points describing the distribution within a batch"""

    minimum: int
    median: float
    maximum: int


class RunContractAssessment(ApiModel):
    """Contract checks on one observed model output"""

    run_id: str
    checks: list[ContractCheck]


class RunBatchAssessment(ApiModel):
    """A batch assessment that can be recomputed deterministically from stored runs"""

    batch_id: str
    chapter_slug: str
    completed_runs: int
    incomplete_runs: int
    unique_outputs: int
    latency_ms: NumericRange | None
    total_tokens: NumericRange | None
    contract_assessments: list[RunContractAssessment]


class RunsResponse(ApiModel):
    """Response containing the list of runs"""

    runs: list[ExperimentRun]
    assessments: list[RunBatchAssessment]


class RunPolicyResponse(ApiModel):
    """Server limits and local persistence rules for model runs"""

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
    """Runtime capabilities safe to report to the browser"""

    api_available: bool
    allowed_models: list[str]
    run_policy: RunPolicyResponse


class HealthResponse(ApiModel):
    """Process health check response"""

    status: Literal["ok"]
