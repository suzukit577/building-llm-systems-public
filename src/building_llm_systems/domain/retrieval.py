"""A retrieval fixture with independent ranking and authority filters"""

from building_llm_systems.models.experiments import EvidenceAuthority, EvidenceCandidate, RetrievalResult

EVIDENCE_CANDIDATES = [
    EvidenceCandidate(
        id="travel-2024",
        title="Domestic travel policy",
        version="2024.04",
        authority=EvidenceAuthority.OBSOLETE,
        score=0.92,
        supports=["Previous hotel limit"],
    ),
    EvidenceCandidate(
        id="travel-2026",
        title="Domestic travel policy",
        version="2026.09",
        authority=EvidenceAuthority.APPROVED,
        score=0.86,
        supports=["Current hotel limit", "Apportioning personal expenses"],
    ),
    EvidenceCandidate(
        id="expense-faq",
        title="Expense FAQ",
        version="2026.07",
        authority=EvidenceAuthority.APPROVED,
        score=0.78,
        supports=["Receipt requirements"],
    ),
    EvidenceCandidate(
        id="team-draft",
        title="Operations note",
        version="draft",
        authority=EvidenceAuthority.DRAFT,
        score=0.74,
        supports=["Proposed exception"],
    ),
]


def retrieve_evidence(top_k: int, approved_only: bool) -> RetrievalResult:
    """Apply the authority filter and top-k cutoff to candidates with fixed scores"""

    # Use fixed fixture scores to isolate ranking and authority from production retrieval
    candidates = (
        [item for item in EVIDENCE_CANDIDATES if item.authority is EvidenceAuthority.APPROVED]
        if approved_only
        else EVIDENCE_CANDIDATES
    )
    selected = candidates[:top_k]
    return RetrievalResult(
        selected=selected,
        supports_current_policy=any(item.id == "travel-2026" for item in selected),
    )
