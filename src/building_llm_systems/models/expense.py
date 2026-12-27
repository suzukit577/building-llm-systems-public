"""旅費実験の入力、モデル提案、再開に必要な記録の形式を定める"""

from typing import Literal
from uuid import UUID

from pydantic import ConfigDict, Field

from building_llm_systems.models.base import ApiModel
from building_llm_systems.models.requests import ChatModel

type CaseId = Literal["hotel", "rail", "taxi", "meals"]
type Stage = Literal["no_context", "single", "analyst", "drafter", "reviewer", "final"]


class ExpenseRequest(ApiModel):
    """任意の接続先や自由入力を受け付けず、架空の事例と検索条件に限定する"""

    model_config = ConfigDict(extra="forbid", strict=True)
    case_id: CaseId
    top_k: int = Field(ge=1, le=4)
    current_only: bool
    model: ChatModel


class Evidence(ApiModel):
    """検索結果の順位と、根拠に使える版かどうかを記録する"""

    source: str
    text: str
    current: bool
    similarity: float = Field(allow_inf_nan=False)


class Proposal(ApiModel):
    """モデルが提案できるのは保留か模擬申請だけで、実行権限は含めない"""

    model_config = ConfigDict(extra="forbid", strict=True)
    action: Literal["submit", "hold"]
    limit: int | None = Field(ge=0, le=1000000)
    source: str = Field(max_length=50)
    reason: str = Field(min_length=1, max_length=400)


class Observation(ApiModel):
    """各役割の出力と実測値を後続の処理から独立して保持する"""

    stage: Stage
    proposal: Proposal
    latency_ms: int = Field(ge=0)
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    correct: bool
    supported: bool


class ExpenseRun(ApiModel):
    """モデル呼び出しの間に保存する実験単位の状態"""

    id: UUID
    request: ExpenseRequest
    question: str
    amount: int
    evidence: list[Evidence]
    retrieval_ms: int
    observations: list[Observation]
    status: Literal["running", "awaiting_approval", "held", "submitted", "declined"]
