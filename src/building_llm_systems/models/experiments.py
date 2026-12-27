"""Deterministic labの入出力contract"""

from enum import StrEnum
from typing import Literal

from pydantic import Field

from building_llm_systems.models.base import ApiModel


class ContractRequest(ApiModel):
    """Contract labで検査するcandidate"""

    candidate: str = Field(max_length=10_000)


class ContractCheck(ApiModel):
    """Syntaxまたはsemanticsの一検査結果"""

    name: str
    layer: Literal["Syntax", "Meaning"]
    passed: bool
    detail: str


class ContextPolicy(StrEnum):
    """Context選択の比較policy"""

    FULL = "full"
    RECENT = "recent"
    SUMMARY = "summary"
    SUMMARY_SAFE = "summary_safe"


class ContextRequest(ApiModel):
    """Context assemblyで変更する唯一の変数"""

    policy: ContextPolicy


class ContextRecord(ApiModel):
    """Contextへ選択可能な会話record"""

    id: str
    turn: int
    text: str
    invariant: str | None = None


class ContextResult(ApiModel):
    """送信recordと欠落invariant"""

    records: list[ContextRecord]
    lost: list[str]


class EvidenceAuthority(StrEnum):
    """Evidenceの利用可否を決めるauthority状態"""

    APPROVED = "approved"
    OBSOLETE = "obsolete"
    DRAFT = "draft"


class RetrievalRequest(ApiModel):
    """Retrieval labのranking control"""

    top_k: int = Field(ge=1, le=4)
    approved_only: bool


class EvidenceCandidate(ApiModel):
    """固定scoreを持つinspection用evidence"""

    id: str
    title: str
    version: str
    authority: EvidenceAuthority
    score: float
    supports: list[str]


class RetrievalResult(ApiModel):
    """選択されたevidenceと現行規程の支持状態"""

    selected: list[EvidenceCandidate]
    supports_current_policy: bool


class ActionClass(StrEnum):
    """Side effectの強さを表すaction分類"""

    READ = "read"
    DRAFT = "draft"
    WRITE = "write"


class AuthorityPolicy(StrEnum):
    """Authority gateの比較で適用する検査深度"""

    VALIDATION_ONLY = "validation-only"
    AUTHORIZATION = "authorization"
    FULL_GATES = "full-gates"


class AuthorityState(StrEnum):
    """Authority gateが返す有限状態"""

    REJECTED = "REJECTED"
    DENIED = "DENIED"
    DEDUPLICATED = "DEDUPLICATED"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    DRAFTED = "DRAFTED"
    EXECUTED = "EXECUTED"


class AuthorityRequest(ApiModel):
    """Execution前に独立評価するgate"""

    action_class: ActionClass
    schema_valid: bool
    authorized: bool
    approved: bool
    duplicate: bool


class AuthorityResult(ApiModel):
    """Authority state machineの停止状態と理由"""

    state: AuthorityState
    reason: str


class AgentLoopRequest(ApiModel):
    """Agent loopのbudgetとfailure injection"""

    step_budget: int = Field(ge=1, le=4)
    failure_at: int | None = Field(default=None, ge=1, le=4)


class AgentState(StrEnum):
    """Agent loop内で観測する有限状態"""

    READY = "READY"
    RUNNING = "RUNNING"
    BLOCKED = "BLOCKED"
    CHECKPOINTED = "CHECKPOINTED"
    COMPLETED = "COMPLETED"
    BUDGET_EXHAUSTED = "BUDGET_EXHAUSTED"


class AgentTerminal(StrEnum):
    """Agent loopを終了させる有限状態"""

    BLOCKED = "BLOCKED"
    COMPLETED = "COMPLETED"
    BUDGET_EXHAUSTED = "BUDGET_EXHAUSTED"


class AgentRecoveryPolicy(StrEnum):
    """Failure後の再試行と再開位置の比較policy"""

    BLIND_RETRY = "blind-retry"
    BOUNDED_RESTART = "bounded-restart"
    CHECKPOINT_RESUME = "checkpoint-resume"


class AgentStep(ApiModel):
    """一つのloop transition"""

    step: int
    state: AgentState
    event: str


class AgentLoopResult(ApiModel):
    """Terminal stateと安全なresume point"""

    terminal: AgentTerminal
    resume_from: int
    events: list[AgentStep]


class CoordinationPattern(StrEnum):
    """比較するcoordination topology"""

    SINGLE = "single"
    CHAIN = "chain"
    MANAGER = "manager"


class CoordinationRequest(ApiModel):
    """Topologyと独立evidenceの有無"""

    pattern: CoordinationPattern
    independent_evidence: bool


class PatternMetrics(ApiModel):
    """基準案との比較に使う協調処理の費用"""

    calls: int
    relative_cost: float
    latency_ms: int
    critical_failures: int


class CoordinationResult(ApiModel):
    """Topologyの観測値と採否"""

    metrics: PatternMetrics
    adopted: bool


class ReleaseRequest(ApiModel):
    """Release gateへ入力するevidence"""

    critical_failures: int = Field(ge=0)
    data_approved: bool
    owner_named: bool
    rollback_tested: bool
    quality: float = Field(ge=0, le=1)
    latency_p95: int = Field(ge=0)
    cost_per_success: float = Field(ge=0)


class ReleaseDecision(StrEnum):
    """Release gateが返す有限判断"""

    BLOCK = "BLOCK"
    REWORK = "REWORK"
    CANARY = "CANARY"
    RELEASE = "RELEASE"


class ReleasePolicy(StrEnum):
    """Release比較で適用する判断深度"""

    SCORE_ONLY = "score-only"
    HARD_GATES = "hard-gates"
    RISK_GATED = "risk-gated"


class ReleaseResult(ApiModel):
    """Release判断と観測可能な理由"""

    decision: ReleaseDecision
    reasons: list[str]
