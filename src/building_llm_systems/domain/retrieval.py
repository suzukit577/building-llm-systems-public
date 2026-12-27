"""Rankingとauthority filterを分離するretrieval fixture"""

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
    """固定scoreの候補へauthority filterとtop-kを適用する"""

    # Rankingとauthority policyだけを分離して観察するためscoreを固定し、production retrieverとは扱わない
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
