"""保存済みstateからmodelへ送るcontextを選択する"""

from building_llm_systems.models.experiments import ContextPolicy, ContextRecord, ContextResult

CONTEXT_RECORDS = [
    ContextRecord(id="r1", turn=1, text="社員Aは大阪から東京へ出張する。"),
    ContextRecord(
        id="r2",
        turn=2,
        text="宿泊上限は不明なので、人事規程の確認が必要。",
        invariant="宿泊上限は未確認",
    ),
    ContextRecord(
        id="r3",
        turn=3,
        text="社員Aは私用予定もあると述べた。",
        invariant="私用部分を会社負担と断定しない",
    ),
    ContextRecord(id="r4", turn=4, text="訂正: 出張日は木曜ではなく金曜。", invariant="出張日は金曜"),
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
            text="社員Aは金曜に東京へ出張する。" + " 制約: " + " / ".join(invariants),
            invariant=" / ".join(invariants),
        )
        return ContextResult(records=[record], lost=[])

    # Compaction lossを説明だけでなく観測できるよう、簡易summaryでは制約を一つ意図的に欠落させる
    records = [
        ContextRecord(
            id="summary",
            turn=5,
            text="社員Aは金曜に東京出張し、私用予定も含む。",
            invariant="出張日は金曜",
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
