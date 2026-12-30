"""Stored records independent of provider and database implementations"""

from datetime import datetime
from typing import Literal

from pydantic import ConfigDict, Field, model_validator

from building_llm_systems.models.base import ApiModel

RunStatus = Literal["completed", "incomplete"]
ResponseFormat = Literal["text", "json_schema"]


class ExperimentRun(ApiModel):
    """An immutable observation from a single model request"""

    model_config = ConfigDict(frozen=True)

    id: str
    batch_id: str
    chapter_slug: str
    model: str
    response_format: ResponseFormat
    instruction_sha256: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    input: str
    output: str
    status: RunStatus
    incomplete_reason: str | None
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    reasoning_tokens: int | None = Field(default=None, ge=0)
    latency_ms: int = Field(ge=0)
    request_id: str | None
    created_at: datetime

    @model_validator(mode="after")
    def validate_observation_invariants(self) -> "ExperimentRun":
        """Reject inconsistent statuses and token counts at the API boundary"""

        if self.status == "completed" and self.incomplete_reason is not None:
            raise ValueError("A completed response cannot have an incomplete reason.")
        if self.reasoning_tokens is not None and self.reasoning_tokens > self.output_tokens:
            raise ValueError("Reasoning tokens exceed total output tokens.")
        return self
