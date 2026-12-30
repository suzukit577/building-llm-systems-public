"""Inputs and outputs for deterministic labs"""

from enum import StrEnum
from typing import Literal

from pydantic import Field

from building_llm_systems.models.base import ApiModel


class ContractRequest(ApiModel):
    """A candidate to check in the contract lab"""

    candidate: str = Field(max_length=10_000)


class ContractCheck(ApiModel):
    """One syntax or semantics check"""

    name: str
    layer: Literal["Syntax", "Meaning"]
    passed: bool
    detail: str


class ContextPolicy(StrEnum):
    """Context selection policies to compare"""

    FULL = "full"
    RECENT = "recent"
    SUMMARY = "summary"
    SUMMARY_SAFE = "summary_safe"


class ContextRequest(ApiModel):
    """The only variable changed during context assembly"""

    policy: ContextPolicy


class ContextRecord(ApiModel):
    """A conversation record eligible for inclusion in context"""

    id: str
    turn: int
    text: str
    invariant: str | None = None


class ContextResult(ApiModel):
    """Records sent and invariants lost"""

    records: list[ContextRecord]
    lost: list[str]


class EvidenceAuthority(StrEnum):
    """Authority status governing whether evidence may be used"""

    APPROVED = "approved"
    OBSOLETE = "obsolete"
    DRAFT = "draft"


class RetrievalRequest(ApiModel):
    """Ranking controls in the retrieval lab"""

    top_k: int = Field(ge=1, le=4)
    approved_only: bool


class EvidenceCandidate(ApiModel):
    """Evidence with a fixed score for inspection"""

    id: str
    title: str
    version: str
    authority: EvidenceAuthority
    score: float
    supports: list[str]


class RetrievalResult(ApiModel):
    """Selected evidence and support from the current policy"""

    selected: list[EvidenceCandidate]
    supports_current_policy: bool


class ActionClass(StrEnum):
    """Action categories by impact of external effects"""

    READ = "read"
    DRAFT = "draft"
    WRITE = "write"


class AuthorityPolicy(StrEnum):
    """Checks enabled for an authority comparison"""

    VALIDATION_ONLY = "validation-only"
    AUTHORIZATION = "authorization"
    FULL_GATES = "full-gates"


class AuthorityState(StrEnum):
    """Possible outcomes of the authority gate"""

    REJECTED = "REJECTED"
    DENIED = "DENIED"
    DEDUPLICATED = "DEDUPLICATED"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    DRAFTED = "DRAFTED"
    EXECUTED = "EXECUTED"


class AuthorityRequest(ApiModel):
    """A gate evaluated independently before execution"""

    action_class: ActionClass
    schema_valid: bool
    authorized: bool
    approved: bool
    duplicate: bool


class AuthorityResult(ApiModel):
    """Where the authority check stopped and why"""

    state: AuthorityState
    reason: str


class AgentLoopRequest(ApiModel):
    """Agent loop budget and failure injection"""

    step_budget: int = Field(ge=1, le=4)
    failure_at: int | None = Field(default=None, ge=1, le=4)


class AgentState(StrEnum):
    """Observable states of the agent loop"""

    READY = "READY"
    RUNNING = "RUNNING"
    BLOCKED = "BLOCKED"
    CHECKPOINTED = "CHECKPOINTED"
    COMPLETED = "COMPLETED"
    BUDGET_EXHAUSTED = "BUDGET_EXHAUSTED"


class AgentTerminal(StrEnum):
    """States that end the loop"""

    BLOCKED = "BLOCKED"
    COMPLETED = "COMPLETED"
    BUDGET_EXHAUSTED = "BUDGET_EXHAUSTED"


class AgentRecoveryPolicy(StrEnum):
    """Policies for retrying and resuming after failure"""

    BLIND_RETRY = "blind-retry"
    BOUNDED_RESTART = "bounded-restart"
    CHECKPOINT_RESUME = "checkpoint-resume"


class AgentStep(ApiModel):
    """One transition in the loop"""

    step: int
    state: AgentState
    event: str


class AgentLoopResult(ApiModel):
    """Terminal state and safe resume point"""

    terminal: AgentTerminal
    resume_from: int
    events: list[AgentStep]


class CoordinationPattern(StrEnum):
    """Coordination patterns to compare"""

    SINGLE = "single"
    CHAIN = "chain"
    MANAGER = "manager"


class CoordinationRequest(ApiModel):
    """Coordination pattern and availability of independent evidence"""

    pattern: CoordinationPattern
    independent_evidence: bool


class PatternMetrics(ApiModel):
    """Coordination costs for comparison with the baseline"""

    calls: int
    relative_cost: float
    latency_ms: int
    critical_failures: int


class CoordinationResult(ApiModel):
    """Observations and adoption decision for a coordination pattern"""

    metrics: PatternMetrics
    adopted: bool


class ReleaseRequest(ApiModel):
    """Evidence supplied to the release gate"""

    critical_failures: int = Field(ge=0)
    data_approved: bool
    owner_named: bool
    rollback_tested: bool
    quality: float = Field(ge=0, le=1)
    latency_p95: int = Field(ge=0)
    cost_per_success: float = Field(ge=0)


class ReleaseDecision(StrEnum):
    """Possible release decisions"""

    BLOCK = "BLOCK"
    REWORK = "REWORK"
    CANARY = "CANARY"
    RELEASE = "RELEASE"


class ReleasePolicy(StrEnum):
    """Checks enabled for a release comparison"""

    SCORE_ONLY = "score-only"
    HARD_GATES = "hard-gates"
    RISK_GATED = "risk-gated"


class ReleaseResult(ApiModel):
    """Release decision and observable reasons"""

    decision: ReleaseDecision
    reasons: list[str]
