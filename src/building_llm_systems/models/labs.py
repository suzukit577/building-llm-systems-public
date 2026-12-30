"""REST contract for comparing designs across multiple cases"""

from typing import Literal

from pydantic import Field

from building_llm_systems.models.base import ApiModel


class LabVariant(ApiModel):
    """One design to apply to the shared cases"""

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    label: str
    description: str
    evidence_kind: Literal["simulated", "declared"] = "simulated"


class LabCase(ApiModel):
    """A fictional evaluation case"""

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    label: str
    target: str


class LabSpecification(ApiModel):
    """Fixed suite conditions shown in the interface"""

    chapter_slug: str
    title: str
    baseline_id: str
    variants: list[LabVariant]
    cases: list[LabCase]
    decision_rule: str
    cost_limit: float = Field(gt=0)
    latency_limit: int = Field(gt=0)


class LabComparisonRequest(ApiModel):
    """A candidate to compare against the fixed baseline"""

    candidate_id: str = Field(min_length=1, max_length=80)


class LabCaseObservation(ApiModel):
    """Verdict and rationale for one design on a single case"""

    case_id: str
    passed: bool
    critical: bool
    observation: str


class LabMetrics(ApiModel):
    """Descriptive statistics across the cases"""

    total: int = Field(gt=0)
    passed: int = Field(ge=0)
    observed_pass_rate: float = Field(ge=0, le=1)
    critical_failures: int = Field(ge=0)
    cost_units: float = Field(ge=0)
    latency_units: int = Field(ge=0)


class LabRun(ApiModel):
    """Results for one design on all cases"""

    variant: LabVariant
    observations: list[LabCaseObservation]
    metrics: LabMetrics


class LabComparison(ApiModel):
    """Baseline and candidate results with a verdict under the predefined rule"""

    specification: LabSpecification
    baseline: LabRun
    candidate: LabRun
    decision: Literal["ADOPT", "REVISE"]
    reasons: list[str]
