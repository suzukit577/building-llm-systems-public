"""Chapter catalogのPydantic contract"""

from typing import Literal, Self

from pydantic import AnyHttpUrl, Field, field_validator, model_validator

from building_llm_systems.models.base import ApiModel


class Concept(ApiModel):
    """章内で導入する概念と設計上の含意"""

    term: str
    definition: str
    implication: str


class TheorySection(ApiModel):
    """一つの論点を複数段落で説明するsection"""

    title: str
    paragraphs: list[str] = Field(min_length=1)


class ChapterNarrative(ApiModel):
    """一つの設計問題における現在の状態、圧力、判断"""

    inherited_state: str = Field(min_length=31)
    new_pressure: str = Field(min_length=31)
    decision: str = Field(min_length=31)


class PhilosophicalPerspective(ApiModel):
    """設計判断の前提となる存在、知識、規範への立場"""

    lens: Literal["Ontology", "Epistemology", "Normative ethics"]
    question: str
    position: str
    design_consequence: str


class Formalization(ApiModel):
    """TeXで記述した式と、実装へ接続する解釈"""

    label: str
    tex: str
    interpretation: str
    design_use: str

    @field_validator("tex")
    @classmethod
    def require_ascii_tex(cls, value: str) -> str:
        """KaTeX に渡す tex フィールドに ASCII 以外の文字があれば拒否する"""

        if not value.isascii():
            raise ValueError("Use ASCII characters in TeX.")
        return value


class AnalyticalFrame(ApiModel):
    """章の議論を成立させる前提、形式化、適用限界"""

    assumptions: list[str] = Field(min_length=2)
    invariants: list[str] = Field(min_length=2)
    formalization: list[Formalization] = Field(min_length=3)
    limits: list[str] = Field(min_length=2)


class Counterexample(ApiModel):
    """直感的だが失敗する設計例"""

    title: str
    situation: str
    failure: str = Field(min_length=21)
    lesson: str


class WorkedExample(ApiModel):
    """抽象概念を一つの判断過程へ写した具体例"""

    title: str
    situation: str
    trace: list[str] = Field(min_length=4)
    conclusion: str


class ExperimentSpec(ApiModel):
    """変数と棄却条件を固定した実験仕様"""

    title: str
    independent_variable: str
    controls: list[str] = Field(min_length=1)
    rejection_condition: str = Field(min_length=21)
    unit_of_analysis: str
    sample_plan: str
    in_app_scope: str = Field(min_length=21)
    decision_rule: str
    steps: list[str] = Field(min_length=1)
    measurements: list[str] = Field(min_length=1)
    validity_threats: list[str] = Field(min_length=2)
    does_not_establish: list[str] = Field(min_length=2)


class ImplementationFile(ApiModel):
    """参照実装を構成するソースファイルと責務"""

    path: str = Field(pattern=r"^(src|components|frontend|tests)/[a-zA-Z0-9_./-]+$")
    responsibility: str


class ReferenceImplementation(ApiModel):
    """章の設計判断を確認できる実装上の境界"""

    artifact: str
    purpose: str
    boundaries: list[str] = Field(min_length=3)
    files: list[ImplementationFile] = Field(min_length=3)

    @field_validator("files")
    @classmethod
    def require_unique_files(cls, files: list[ImplementationFile]) -> list[ImplementationFile]:
        """同じ参照先の重複で必要件数を満たしたように見せない"""

        paths = [item.path for item in files]
        if len(paths) != len(set(paths)):
            raise ValueError("Reference paths must be unique.")
        return files


class ImplementationExercise(ApiModel):
    """動作する参照実装へ小さな変更を加える演習"""

    title: str
    estimated_minutes: int = Field(ge=30)
    goal: str
    tasks: list[str] = Field(min_length=3)
    constraints: list[str] = Field(min_length=3)
    files: list[ImplementationFile] = Field(min_length=3)
    verification_commands: list[str] = Field(min_length=2)
    done_when: list[str] = Field(min_length=3)
    stretch_goal: str = Field(min_length=31)

    @model_validator(mode="after")
    def validate_exercise_contract(self) -> Self:
        """演習の参照先とPython検証経路を一つのcontractとして検査する"""

        paths = [item.path for item in self.files]
        if len(paths) != len(set(paths)):
            raise ValueError("Exercise paths must be unique.")
        for command in self.verification_commands:
            if any(tool in command.split() for tool in ("pytest", "mypy", "ruff")) and not command.startswith(
                "uv run "
            ):
                raise ValueError("Python checks must start with uv run.")
        return self


class Reference(ApiModel):
    """章の主張を補強する外部資料"""

    citation_key: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    label: str
    href: AnyHttpUrl
    supports: str = Field(min_length=21)


class Chapter(ApiModel):
    """技術ガイド、章ページ、APIが共有する章contract"""

    number: int = Field(ge=1, le=99)
    slug: str = Field(min_length=1, max_length=80)
    title: str
    subtitle: str
    question: str = Field(min_length=21)
    thesis: str
    narrative: ChapterNarrative
    estimated_minutes: int = Field(gt=0)
    outcomes: list[str] = Field(min_length=1)
    mental_model: list[str] = Field(min_length=1)
    philosophical_frame: list[PhilosophicalPerspective] = Field(min_length=3, max_length=3)
    analytical_frame: AnalyticalFrame
    concepts: list[Concept] = Field(min_length=5)
    theory: list[TheorySection] = Field(min_length=3)
    worked_example: WorkedExample
    counterexample: Counterexample
    experiment: ExperimentSpec
    reference_implementation: ReferenceImplementation
    implementation_exercise: ImplementationExercise
    evaluation_questions: list[str] = Field(min_length=3)
    checkpoint: list[str] = Field(min_length=3)
    references: list[Reference] = Field(min_length=1)

    @field_validator("philosophical_frame")
    @classmethod
    def require_complete_philosophical_frame(
        cls,
        perspectives: list[PhilosophicalPerspective],
    ) -> list[PhilosophicalPerspective]:
        """三つの問いを固定順で並べ、章ごとの比較可能性を保つ"""

        if [item.lens for item in perspectives] != ["Ontology", "Epistemology", "Normative ethics"]:
            raise ValueError("Expected ontology, epistemology and normative ethics, in that order.")
        return perspectives


class ExperimentPrompt(ApiModel):
    """Provider比較で章ごとに固定するprompt"""

    developer_instruction: str
    input: str
