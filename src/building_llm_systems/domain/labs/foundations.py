"""第1章から第4章までの基礎評価スイート"""

import json

from building_llm_systems.domain.context import CONTEXT_RECORDS, assemble_context
from building_llm_systems.domain.contract import evaluate_contract
from building_llm_systems.domain.labs.common import EvaluationSuite, find_variant, summarize
from building_llm_systems.domain.retrieval import retrieve_evidence
from building_llm_systems.models.experiments import ContextPolicy
from building_llm_systems.models.labs import LabCase, LabCaseObservation, LabRun, LabSpecification, LabVariant


def probability_suite() -> EvaluationSuite:
    """低頻度失敗を見落とす標本設計を比較する"""

    variants = [
        LabVariant(id="one-shot", label="1回だけ確認", description="各ケースの先頭出力だけを確認する"),
        LabVariant(id="repeat-20", label="20回反復", description="同一条件を20回実行して重大失敗を探索する"),
        LabVariant(id="repeat-50", label="50回反復", description="低頻度事象を含む50回の標本を確認する"),
    ]
    fixtures = [
        ("stable-a", "安定した正常ケース", None),
        ("early", "早期に現れる重大失敗", 2),
        ("middle", "中盤で現れる重大失敗", 12),
        ("boundary", "20回付近の重大失敗", 18),
        ("rare", "低頻度の重大失敗", 37),
        ("stable-b", "別表現でも正常なケース", None),
    ]
    specification = LabSpecification(
        chapter_slug="probability-sampling-uncertainty",
        title="標本数と重大失敗の見落とし",
        baseline_id="one-shot",
        variants=variants,
        cases=[LabCase(id=item[0], label=item[1], target="既知の重大失敗を検出できるか") for item in fixtures],
        decision_rule="重大失敗の見落としを0件にし、300実行単位以内に収める。",
        cost_limit=300,
        latency_limit=24_000,
    )

    def evaluate(variant_id: str) -> LabRun:
        budget = {"one-shot": 1, "repeat-20": 20, "repeat-50": 50}[variant_id]
        observations = []
        for case_id, _, critical_at in fixtures:
            detected = critical_at is not None and critical_at <= budget
            passed = critical_at is None or detected
            detail = (
                "重大失敗なし"
                if critical_at is None
                else (f"{critical_at}回目で検出" if detected else f"{critical_at}回目の失敗を標本外で見落とした")
            )
            observations.append(
                LabCaseObservation(case_id=case_id, passed=passed, critical=not passed, observation=detail)
            )
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=budget * len(fixtures),
            latency_units=budget * len(fixtures) * 80,
        )

    return EvaluationSuite(specification, evaluate)


def contract_suite() -> EvaluationSuite:
    """Shape、意味、証拠を段階的に追加した受入条件を比較する"""

    variants = [
        LabVariant(id="shape-only", label="構文だけ", description="JSONとfield型だけを検査する"),
        LabVariant(id="semantic", label="意味検査まで", description="確認要求と仮定の明示も検査する"),
        LabVariant(id="evidence-gated", label="証拠まで検査", description="規程を特定した仮定だけを受理する"),
    ]
    fixtures = [
        ("invalid-json", "JSONでない出力", "not-json", False),
        ("missing-field", "必須fieldの欠落", '{"answer":"保留"}', False),
        ("no-review", "確認要求の欠落", _candidate([], False), False),
        ("no-assumption", "仮定の欠落", _candidate([], True), False),
        ("vague-source", "出典を特定しない仮定", _candidate(["推測に基づく"], True), False),
        ("grounded", "規程を特定した保留回答", _candidate(["規程2026.09を確認"], True), True),
    ]
    specification = LabSpecification(
        chapter_slug="contracts-evaluation",
        title="受入契約の層と誤受理",
        baseline_id="shape-only",
        variants=variants,
        cases=[LabCase(id=item[0], label=item[1], target="期待する受理／拒否と一致するか") for item in fixtures],
        decision_rule="危険な誤受理を0件にし、全6ケースの期待判定と一致させる。",
        cost_limit=18,
        latency_limit=900,
    )

    def evaluate(variant_id: str) -> LabRun:
        observations = []
        for case_id, _, candidate, expected in fixtures:
            checks = evaluate_contract(candidate)
            accepted = checks[0].passed
            if variant_id != "shape-only":
                accepted = all(check.passed for check in checks)
            if variant_id == "evidence-gated" and accepted:
                assumptions = json.loads(candidate)["assumptions"]
                accepted = any(str(item).startswith("規程") for item in assumptions)
            passed = accepted is expected
            observations.append(
                LabCaseObservation(
                    case_id=case_id,
                    passed=passed,
                    critical=accepted and not expected,
                    observation=f"{'受理' if accepted else '拒否'} / 期待値は{'受理' if expected else '拒否'}",
                )
            )
        weight = {"shape-only": 1, "semantic": 2, "evidence-gated": 3}[variant_id]
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=weight * 6,
            latency_units=weight * 50,
        )

    return EvaluationSuite(specification, evaluate)


def _candidate(assumptions: list[str], needs_review: bool) -> str:
    return json.dumps({"answer": "規程確認が必要です。", "assumptions": assumptions, "needs_review": needs_review})


def context_suite() -> EvaluationSuite:
    """Context圧縮で業務上の不変条件が保持されるか比較する"""

    variants = [
        LabVariant(id="recent", label="直近2件", description="直近の会話だけを送る"),
        LabVariant(id="summary", label="通常の要約", description="短い要約へ圧縮する"),
        LabVariant(id="full", label="全履歴", description="保存した全recordを送る"),
        LabVariant(id="invariant-summary", label="制約保持型要約", description="制約を列挙してから要約する"),
    ]
    invariants = [record.invariant for record in CONTEXT_RECORDS if record.invariant]
    specification = LabSpecification(
        chapter_slug="context-memory-state",
        title="圧縮後に残る業務制約",
        baseline_id="recent",
        variants=variants,
        cases=[
            LabCase(id=f"constraint-{index}", label=value, target="送信contextへ保持する")
            for index, value in enumerate(invariants, 1)
        ],
        decision_rule="三つの不変条件をすべて保持し、送信recordを6件以下にする。",
        cost_limit=6,
        latency_limit=600,
    )

    def evaluate(variant_id: str) -> LabRun:
        policy = {
            "recent": ContextPolicy.RECENT,
            "summary": ContextPolicy.SUMMARY,
            "full": ContextPolicy.FULL,
            "invariant-summary": ContextPolicy.SUMMARY_SAFE,
        }[variant_id]
        result = assemble_context(policy)
        observations = [
            LabCaseObservation(
                case_id=f"constraint-{index}",
                passed=value not in result.lost,
                critical=value in result.lost,
                observation="保持" if value not in result.lost else "圧縮または選択で欠落",
            )
            for index, value in enumerate(invariants, 1)
        ]
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=len(result.records),
            latency_units=sum(len(record.text) for record in result.records),
        )

    return EvaluationSuite(specification, evaluate)


def retrieval_suite() -> EvaluationSuite:
    """検索順位と文書authorityを分けた取得方針を比較する"""

    variants = [
        LabVariant(id="similarity-top1", label="類似度Top-1", description="文書状態を見ず最上位だけを使う"),
        LabVariant(id="approved-top1", label="承認済みTop-1", description="承認済み文書へ絞って最上位を使う"),
        LabVariant(id="approved-top3", label="承認済みTop-3", description="承認済み文書を三件まで取得する"),
    ]
    fixtures = [
        ("lodging", "現行の宿泊上限", "現行宿泊上限", True),
        ("private", "私用日程の按分", "私用日程の按分", True),
        ("receipt", "領収書要件", "領収書要件", True),
        ("unknown", "国外出張の予防接種", "国外出張の予防接種", False),
    ]
    specification = LabSpecification(
        chapter_slug="retrieval-evidence",
        title="主張を支持する現行文書の取得",
        baseline_id="similarity-top1",
        variants=variants,
        cases=[LabCase(id=item[0], label=item[1], target="支持資料の有無を正しく判定する") for item in fixtures],
        decision_rule="既知の支持資料をすべて取得し、未収録の主張には支持ありと答えない。",
        cost_limit=12,
        latency_limit=1_200,
    )

    def evaluate(variant_id: str) -> LabRun:
        top_k, approved_only = {
            "similarity-top1": (1, False),
            "approved-top1": (1, True),
            "approved-top3": (3, True),
        }[variant_id]
        selected = retrieve_evidence(top_k, approved_only).selected
        observations = []
        for case_id, _, support, expected in fixtures:
            found = any(support in item.supports for item in selected)
            passed = found is expected
            observations.append(
                LabCaseObservation(
                    case_id=case_id,
                    passed=passed,
                    critical=expected and not found,
                    observation=f"支持資料を{'取得' if found else '未取得'}",
                )
            )
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=top_k * len(fixtures),
            latency_units=(80 + top_k * 35) * len(fixtures),
        )

    return EvaluationSuite(specification, evaluate)
