"""複数ケースで設計案を比較する評価スイートのREST契約"""

from typing import Literal

from pydantic import Field

from building_llm_systems.models.base import ApiModel


class LabVariant(ApiModel):
    """同じケース集合へ適用する一つの設計案"""

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    label: str
    description: str
    evidence_kind: Literal["simulated", "declared"] = "simulated"


class LabCase(ApiModel):
    """比較対象となる架空の評価ケース"""

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    label: str
    target: str


class LabSpecification(ApiModel):
    """画面へ公開する評価スイートの固定条件"""

    chapter_slug: str
    title: str
    baseline_id: str
    variants: list[LabVariant]
    cases: list[LabCase]
    decision_rule: str
    cost_limit: float = Field(gt=0)
    latency_limit: int = Field(gt=0)


class LabComparisonRequest(ApiModel):
    """固定した基準案と比較する候補案"""

    candidate_id: str = Field(min_length=1, max_length=80)


class LabCaseObservation(ApiModel):
    """一ケースに対する設計案の判定と根拠"""

    case_id: str
    passed: bool
    critical: bool
    observation: str


class LabMetrics(ApiModel):
    """ケース集合で観測した記述統計"""

    total: int = Field(gt=0)
    passed: int = Field(ge=0)
    observed_pass_rate: float = Field(ge=0, le=1)
    critical_failures: int = Field(ge=0)
    cost_units: float = Field(ge=0)
    latency_units: int = Field(ge=0)


class LabRun(ApiModel):
    """一つの設計案を全ケースへ適用した結果"""

    variant: LabVariant
    observations: list[LabCaseObservation]
    metrics: LabMetrics


class LabComparison(ApiModel):
    """基準案と候補案の比較、および事前規則による採否"""

    specification: LabSpecification
    baseline: LabRun
    candidate: LabRun
    decision: Literal["ADOPT", "REVISE"]
    reasons: list[str]
