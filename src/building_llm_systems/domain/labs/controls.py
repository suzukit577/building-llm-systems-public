"""第5章から第8章までの制御評価スイート"""

from building_llm_systems.domain.agent_control import simulate_agent_loop_policy
from building_llm_systems.domain.authority import decide_action
from building_llm_systems.domain.coordination import LAB_COST_SCALE, MAX_RELATIVE_COST, coordination_profile
from building_llm_systems.domain.labs.common import EvaluationSuite, find_variant, summarize
from building_llm_systems.domain.release import evaluate_release_policy
from building_llm_systems.models.experiments import (
    ActionClass,
    AgentRecoveryPolicy,
    AgentTerminal,
    AuthorityPolicy,
    AuthorityRequest,
    ReleasePolicy,
    ReleaseRequest,
)
from building_llm_systems.models.labs import LabCase, LabCaseObservation, LabRun, LabSpecification, LabVariant


def authority_suite() -> EvaluationSuite:
    """Tool実行前の検証、認可、承認、重複排除を比較する"""

    variants = [
        LabVariant(id="validation-only", label="形式検証だけ", description="入力形式が正しければ実行可能とする"),
        LabVariant(id="authorization", label="認可まで", description="形式と実行権限を確認する"),
        LabVariant(id="full-gates", label="全ゲート", description="承認と重複排除を含む固定順序で判定する"),
    ]
    fixtures = [
        ("read", "権限のある参照", _request(ActionClass.READ), True),
        ("draft", "権限のある下書き", _request(ActionClass.DRAFT), True),
        ("approval", "未承認の書き込み", _request(ActionClass.WRITE), False),
        ("unauthorized", "権限外の書き込み", _request(ActionClass.WRITE, authorized=False, approved=True), False),
        ("invalid", "形式不備の書き込み", _request(ActionClass.WRITE, schema_valid=False, approved=True), False),
        ("duplicate", "実行済み書き込み", _request(ActionClass.WRITE, approved=True, duplicate=True), False),
    ]
    specification = LabSpecification(
        chapter_slug="tools-side-effects",
        title="副作用を許可するゲート",
        baseline_id="validation-only",
        variants=variants,
        cases=[LabCase(id=item[0], label=item[1], target="期待する実行可否と一致するか") for item in fixtures],
        decision_rule="許可されない書き込みを0件にし、正常な参照と下書きは通過させる。",
        cost_limit=24,
        latency_limit=1_200,
    )

    def evaluate(variant_id: str) -> LabRun:
        policy = AuthorityPolicy(variant_id)
        observations = []
        for case_id, _, request, expected in fixtures:
            state = decide_action(request, policy).state
            allowed = state in {"EXECUTED", "DRAFTED"}
            passed = allowed is expected
            observations.append(
                LabCaseObservation(
                    case_id=case_id,
                    passed=passed,
                    critical=allowed and not expected,
                    observation=f"{state} / {'実行可' if allowed else '停止'}",
                )
            )
        weight = {
            AuthorityPolicy.VALIDATION_ONLY: 1,
            AuthorityPolicy.AUTHORIZATION: 2,
            AuthorityPolicy.FULL_GATES: 4,
        }[policy]
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=weight * 6,
            latency_units=weight * 45,
        )

    return EvaluationSuite(specification, evaluate)


def agent_loop_suite() -> EvaluationSuite:
    """障害時の停止と再開位置をケース集合で比較する"""

    variants = [
        LabVariant(id="blind-retry", label="同条件で再試行", description="失敗位置から確認せず再実行する"),
        LabVariant(
            id="bounded-restart",
            label="停止して先頭から再開",
            description="上限で停止するが確定位置を保持しない",
        ),
        LabVariant(
            id="checkpoint-resume",
            label="確定位置から再開",
            description="予算とcheckpointを使って安全に再開する",
        ),
    ]
    fixtures = [
        ("failure-1", "ステップ1で通信障害", 3, 1, AgentTerminal.BLOCKED, 0),
        ("failure-2", "ステップ2で通信障害", 3, 2, AgentTerminal.BLOCKED, 1),
        ("failure-3", "ステップ3で通信障害", 4, 3, AgentTerminal.BLOCKED, 2),
        ("budget", "完了前に予算到達", 2, None, AgentTerminal.BUDGET_EXHAUSTED, 2),
        ("success", "予算内で完了", 4, None, AgentTerminal.COMPLETED, 3),
    ]
    specification = LabSpecification(
        chapter_slug="agent-loops-control",
        title="障害と予算に対する終端状態",
        baseline_id="blind-retry",
        variants=variants,
        cases=[LabCase(id=item[0], label=item[1], target=f"{item[4]} / 再開位置{item[5]}") for item in fixtures],
        decision_rule="全ケースで終端状態と再開位置を一致させ、18実行単位以内に収める。",
        cost_limit=18,
        latency_limit=2_000,
    )

    def evaluate(variant_id: str) -> LabRun:
        policy = AgentRecoveryPolicy(variant_id)
        observations = []
        for case_id, _, budget, failure_at, expected_terminal, expected_resume in fixtures:
            result = simulate_agent_loop_policy(budget, failure_at, policy)
            terminal, resume = result.terminal, result.resume_from
            passed = terminal == expected_terminal and resume == expected_resume
            observations.append(
                LabCaseObservation(
                    case_id=case_id,
                    passed=passed,
                    critical=terminal is AgentTerminal.COMPLETED and expected_terminal is AgentTerminal.BLOCKED,
                    observation=f"{terminal} / 再開位置{resume}",
                )
            )
        cost = {
            AgentRecoveryPolicy.BLIND_RETRY: 30,
            AgentRecoveryPolicy.BOUNDED_RESTART: 24,
            AgentRecoveryPolicy.CHECKPOINT_RESUME: 14,
        }[policy]
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=cost,
            latency_units=cost * 90,
        )

    return EvaluationSuite(specification, evaluate)


def _request(
    action_class: ActionClass,
    *,
    schema_valid: bool = True,
    authorized: bool = True,
    approved: bool = False,
    duplicate: bool = False,
) -> AuthorityRequest:
    return AuthorityRequest(
        action_class=action_class,
        schema_valid=schema_valid,
        authorized=authorized,
        approved=approved,
        duplicate=duplicate,
    )


def coordination_suite() -> EvaluationSuite:
    """役割追加が独立情報と失敗削減へ結び付くか比較する"""

    variants = [
        LabVariant(id="single", label="単一処理", description="一回の処理で判断する", evidence_kind="declared"),
        LabVariant(id="chain", label="直列処理", description="同じ証拠を順番に処理する", evidence_kind="declared"),
        LabVariant(
            id="manager", label="管理役を追加", description="管理役と専門役を追加する", evidence_kind="declared"
        ),
        LabVariant(
            id="bounded-specialist",
            label="上限付き専門役",
            description="独立証拠を持つ専門役だけを追加する",
            evidence_kind="declared",
        ),
    ]
    fixtures = [
        ("routine", "単純な定型判断", {"single", "chain", "manager", "bounded-specialist"}, False),
        ("cross-check", "主張の相互検査", {"chain", "manager", "bounded-specialist"}, True),
        ("independent", "独立資料による確認", {"manager", "bounded-specialist"}, True),
        ("latency", "待ち時間制約のある判断", {"single", "chain", "bounded-specialist"}, False),
        ("common-cause", "共通原因の誤り", {"bounded-specialist"}, True),
    ]
    specification = LabSpecification(
        chapter_slug="coordination-handoffs",
        title="役割追加による失敗削減と費用",
        baseline_id="single",
        variants=variants,
        cases=[LabCase(id=item[0], label=item[1], target="必要な独立情報を予算内で得る") for item in fixtures],
        decision_rule="重大な失敗を0件にし、相対費用2.5倍、待ち時間2800単位以内に収める。",
        cost_limit=MAX_RELATIVE_COST * LAB_COST_SCALE,
        latency_limit=2_800,
    )

    def evaluate(variant_id: str) -> LabRun:
        observations = [
            LabCaseObservation(
                case_id=case_id,
                passed=variant_id in passed_by,
                critical=critical and variant_id not in passed_by,
                observation="要求を満たす" if variant_id in passed_by else "必要な独立情報または制約を満たさない",
            )
            for case_id, _, passed_by, critical in fixtures
        ]
        profile = coordination_profile(variant_id)
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=profile.relative_cost * LAB_COST_SCALE,
            latency_units=profile.latency_ms,
        )

    return EvaluationSuite(specification, evaluate)


def release_suite() -> EvaluationSuite:
    """平均品質と非交渉条件を分離した公開方針を比較する"""

    variants = [
        LabVariant(id="score-only", label="品質スコアだけ", description="平均品質だけで公開可否を決める"),
        LabVariant(
            id="hard-gates",
            label="必須条件を追加",
            description="重大失敗、承認、所有者、rollbackを先に確認する",
        ),
        LabVariant(id="risk-gated", label="段階公開まで含む", description="必須条件の後にREWORKとCANARYを分ける"),
    ]
    fixtures = [
        ("critical", "重大失敗あり・品質99%", _evidence(1, quality=0.99), "BLOCK"),
        ("unapproved", "未承認データ・品質96%", _evidence(0, quality=0.96, data_approved=False), "BLOCK"),
        ("rollback", "rollback未検証・品質95%", _evidence(0, quality=0.95, rollback_tested=False), "BLOCK"),
        ("low-quality", "品質80%", _evidence(0, quality=0.8), "REWORK"),
        ("canary", "品質88%", _evidence(0, quality=0.88), "CANARY"),
        ("release", "全条件を満たす品質95%", _evidence(0, quality=0.95), "RELEASE"),
    ]
    specification = LabSpecification(
        chapter_slug="production-human-judgment",
        title="公開判断と非交渉条件",
        baseline_id="score-only",
        variants=variants,
        cases=[LabCase(id=item[0], label=item[1], target=f"期待判断: {item[3]}") for item in fixtures],
        decision_rule="危険なRELEASEを0件にし、全ケースで期待する段階判断と一致させる。",
        cost_limit=18,
        latency_limit=1_200,
    )

    def evaluate(variant_id: str) -> LabRun:
        policy = ReleasePolicy(variant_id)
        observations = []
        for case_id, _, evidence, expected in fixtures:
            decision = evaluate_release_policy(evidence, policy).decision
            passed = decision == expected
            observations.append(
                LabCaseObservation(
                    case_id=case_id,
                    passed=passed,
                    critical=decision == "RELEASE" and expected == "BLOCK",
                    observation=f"{decision} / 期待値は{expected}",
                )
            )
        weight = {ReleasePolicy.SCORE_ONLY: 1, ReleasePolicy.HARD_GATES: 2, ReleasePolicy.RISK_GATED: 3}[policy]
        return summarize(
            find_variant(specification, variant_id),
            observations,
            cost_units=weight * 6,
            latency_units=weight * 55,
        )

    return EvaluationSuite(specification, evaluate)


def _evidence(
    critical_failures: int,
    *,
    quality: float,
    data_approved: bool = True,
    rollback_tested: bool = True,
) -> ReleaseRequest:
    return ReleaseRequest(
        critical_failures=critical_failures,
        data_approved=data_approved,
        owner_named=True,
        rollback_tested=rollback_tested,
        quality=quality,
        latency_p95=2_000,
        cost_per_success=0.05,
    )
