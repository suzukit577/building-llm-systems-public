"""Rankingとauthority filterを分離するretrieval fixture"""

from building_llm_systems.models.experiments import EvidenceAuthority, EvidenceCandidate, RetrievalResult

EVIDENCE_CANDIDATES = [
    EvidenceCandidate(
        id="travel-2024",
        title="国内出張規程",
        version="2024.04",
        authority=EvidenceAuthority.OBSOLETE,
        score=0.92,
        supports=["旧宿泊上限"],
    ),
    EvidenceCandidate(
        id="travel-2026",
        title="国内出張規程",
        version="2026.09",
        authority=EvidenceAuthority.APPROVED,
        score=0.86,
        supports=["現行宿泊上限", "私用日程の按分"],
    ),
    EvidenceCandidate(
        id="expense-faq",
        title="経費FAQ",
        version="2026.07",
        authority=EvidenceAuthority.APPROVED,
        score=0.78,
        supports=["領収書要件"],
    ),
    EvidenceCandidate(
        id="team-draft",
        title="運用メモ",
        version="draft",
        authority=EvidenceAuthority.DRAFT,
        score=0.74,
        supports=["例外案"],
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
