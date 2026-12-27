"""保存済みstateからmodelへ送るcontextを選択する"""

from building_llm_systems.models.experiments import ContextPolicy, ContextRecord, ContextResult

CONTEXT_RECORDS = [
    ContextRecord(id="r1", turn=1, text="Alex travels from Osaka to Tokyo on business."),
    ContextRecord(
        id="r2",
        turn=2,
        text="The hotel limit is unknown. Check the travel policy.",
        invariant="Hotel limit unconfirmed",
    ),
    ContextRecord(
        id="r3",
        turn=3,
        text="Alex also has personal plans.",
        invariant="Do not assume the company pays for personal expenses",
    ),
    ContextRecord(
        id="r4", turn=4, text="Correction: the trip is on Friday, not Thursday.", invariant="The trip is on Friday"
    ),
]


def assemble_context(policy: ContextPolicy) -> ContextResult:
    """Policyごとの送信recordと欠落invariantを返す"""

    if policy is ContextPolicy.FULL:
        return ContextResult(records=CONTEXT_RECORDS, lost=[])
    if policy is ContextPolicy.RECENT:
        records = CONTEXT_RECORDS[-2:]
        return ContextResult(records=records, lost=_missing_invariants(records))

    if policy is ContextPolicy.SUMMARY_SAFE:
        # 要約文の流暢さではなく、後段が必要とする不変条件を先に固定して圧縮する
        invariants = [record.invariant for record in CONTEXT_RECORDS if record.invariant]
        record = ContextRecord(
            id="summary-safe",
            turn=5,
            text="Alex travels to Tokyo on Friday." + " Constraints: " + " / ".join(invariants),
            invariant=" / ".join(invariants),
        )
        return ContextResult(records=[record], lost=[])

    # Compaction lossを説明だけでなく観測できるよう、簡易summaryでは制約を一つ意図的に欠落させる
    records = [
        ContextRecord(
            id="summary",
            turn=5,
            text="Alex travels to Tokyo on Friday and has personal plans.",
            invariant="The trip is on Friday",
        )
    ]
    return ContextResult(records=records, lost=_missing_invariants(records))


def _missing_invariants(records: list[ContextRecord]) -> list[str]:
    retained = {record.invariant for record in records if record.invariant}
    return [
        record.invariant
        for record in CONTEXT_RECORDS
        if record.invariant is not None and record.invariant not in retained
    ]
