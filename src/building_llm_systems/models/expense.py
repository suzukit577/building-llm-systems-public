"""Inputs, model proposals and resume records for the expense experiment"""

from typing import Literal
from uuid import UUID

from pydantic import ConfigDict, Field

from building_llm_systems.models.base import ApiModel
from building_llm_systems.models.requests import ChatModel

type CaseId = Literal["hotel", "rail", "taxi", "meals"]
type Stage = Literal["no_context", "single", "analyst", "drafter", "reviewer", "final"]


class ExpenseRequest(ApiModel):
    """Limit requests to fictional cases and retrieval options without accepting arbitrary destinations or free text"""

    model_config = ConfigDict(extra="forbid", strict=True)
    case_id: CaseId
    top_k: int = Field(ge=1, le=4)
    current_only: bool
    model: ChatModel


class Evidence(ApiModel):
    """Record each result's rank and whether its version can serve as evidence"""

    source: str
    text: str
    current: bool
    similarity: float = Field(allow_inf_nan=False)


class Proposal(ApiModel):
    """The model may propose a hold or a simulated submission without authority to execute it"""

    model_config = ConfigDict(extra="forbid", strict=True)
    action: Literal["submit", "hold"]
    limit: int | None = Field(ge=0, le=1000000)
    source: str = Field(max_length=50)
    reason: str = Field(min_length=1, max_length=400)


class Observation(ApiModel):
    """Preserve each role's output and measurements independently of later steps"""

    stage: Stage
    proposal: Proposal
    latency_ms: int = Field(ge=0)
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    correct: bool
    supported: bool


class ExpenseRun(ApiModel):
    """State saved between model calls for a single experiment"""

    id: UUID
    request: ExpenseRequest
    question: str
    amount: int
    evidence: list[Evidence]
    retrieval_ms: int
    observations: list[Observation]
    status: Literal["running", "awaiting_approval", "held", "submitted", "declined"]
