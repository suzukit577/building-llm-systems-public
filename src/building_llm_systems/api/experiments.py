"""Expose interactive experiments for backend controls"""

from fastapi import APIRouter

from building_llm_systems.domain.agent_control import simulate_agent_loop
from building_llm_systems.domain.authority import decide_action
from building_llm_systems.domain.context import assemble_context
from building_llm_systems.domain.contract import evaluate_contract
from building_llm_systems.domain.coordination import evaluate_coordination
from building_llm_systems.domain.release import decide_release
from building_llm_systems.domain.retrieval import retrieve_evidence
from building_llm_systems.models.experiments import (
    AgentLoopRequest,
    AgentLoopResult,
    AuthorityRequest,
    AuthorityResult,
    ContextRequest,
    ContextResult,
    ContractCheck,
    ContractRequest,
    CoordinationRequest,
    CoordinationResult,
    ReleaseRequest,
    ReleaseResult,
    RetrievalRequest,
    RetrievalResult,
)

router = APIRouter(prefix="/api/v1/experiments", tags=["backend control simulators"])


# Map each input contract to its pure function and keep lesson rules out of HTTP handlers
@router.post("/contract-evaluations", response_model=list[ContractCheck])
def evaluate_contract_experiment(request: ContractRequest) -> list[ContractCheck]:
    return evaluate_contract(request.candidate)


@router.post("/context-assemblies", response_model=ContextResult)
def assemble_context_experiment(request: ContextRequest) -> ContextResult:
    return assemble_context(request.policy)


@router.post("/retrievals", response_model=RetrievalResult)
def retrieve_evidence_experiment(request: RetrievalRequest) -> RetrievalResult:
    return retrieve_evidence(request.top_k, request.approved_only)


@router.post("/authority-decisions", response_model=AuthorityResult)
def decide_authority_experiment(request: AuthorityRequest) -> AuthorityResult:
    return decide_action(request)


@router.post("/agent-loop-simulations", response_model=AgentLoopResult)
def simulate_agent_loop_experiment(request: AgentLoopRequest) -> AgentLoopResult:
    return simulate_agent_loop(request.step_budget, request.failure_at)


@router.post("/coordination-evaluations", response_model=CoordinationResult)
def evaluate_coordination_experiment(request: CoordinationRequest) -> CoordinationResult:
    return evaluate_coordination(request.pattern, request.independent_evidence)


@router.post("/release-decisions", response_model=ReleaseResult)
def decide_release_experiment(request: ReleaseRequest) -> ReleaseResult:
    return decide_release(request)
