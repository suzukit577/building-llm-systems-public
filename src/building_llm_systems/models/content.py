"""Pydantic models for the chapter catalog"""

from typing import Literal, Self

from pydantic import AnyHttpUrl, Field, field_validator, model_validator

from building_llm_systems.models.base import ApiModel


class Concept(ApiModel):
    """A concept and its implications for design"""

    term: str
    definition: str
    implication: str


class TheorySection(ApiModel):
    """A section covering one topic in several paragraphs"""

    title: str
    paragraphs: list[str] = Field(min_length=1)


class ChapterNarrative(ApiModel):
    """The current state, pressures and decision for one design problem"""

    inherited_state: str = Field(min_length=31)
    new_pressure: str = Field(min_length=31)
    decision: str = Field(min_length=31)


class PhilosophicalPerspective(ApiModel):
    """Assumptions about existence, knowledge and norms underlying a decision"""

    lens: Literal["Ontology", "Epistemology", "Normative ethics"]
    question: str
    position: str
    design_consequence: str


class Formalization(ApiModel):
    """A TeX expression and its interpretation in the implementation"""

    label: str
    tex: str
    interpretation: str
    design_use: str

    @field_validator("tex")
    @classmethod
    def require_ascii_tex(cls, value: str) -> str:
        """Reject non-ASCII characters in the tex field passed to KaTeX"""

        if not value.isascii():
            raise ValueError("Use ASCII characters in TeX.")
        return value


class AnalyticalFrame(ApiModel):
    """Assumptions, formal model and limits of a chapter's argument"""

    assumptions: list[str] = Field(min_length=2)
    invariants: list[str] = Field(min_length=2)
    formalization: list[Formalization] = Field(min_length=3)
    limits: list[str] = Field(min_length=2)


class Counterexample(ApiModel):
    """An intuitive design that fails"""

    title: str
    situation: str
    failure: str = Field(min_length=21)
    lesson: str


class WorkedExample(ApiModel):
    """An example tracing one concept through a decision"""

    title: str
    situation: str
    trace: list[str] = Field(min_length=4)
    conclusion: str


class ExperimentSpec(ApiModel):
    """An experiment with fixed variables and rejection criteria"""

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
    """Source files and responsibilities in the reference implementation"""

    path: str = Field(pattern=r"^(src|components|frontend|tests)/[a-zA-Z0-9_./-]+$")
    responsibility: str


class ReferenceImplementation(ApiModel):
    """An implementation boundary where readers can check a design choice"""

    artifact: str
    purpose: str
    boundaries: list[str] = Field(min_length=3)
    files: list[ImplementationFile] = Field(min_length=3)

    @field_validator("files")
    @classmethod
    def require_unique_files(cls, files: list[ImplementationFile]) -> list[ImplementationFile]:
        """Count distinct references so duplicates cannot satisfy a minimum"""

        paths = [item.path for item in files]
        if len(paths) != len(set(paths)):
            raise ValueError("Reference paths must be unique.")
        return files


class ImplementationExercise(ApiModel):
    """A small change to the working reference implementation"""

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
        """Check exercise references and the Python verification path together"""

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
    """External sources supporting the chapter's claims"""

    citation_key: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    label: str
    href: AnyHttpUrl
    supports: str = Field(min_length=21)


class Chapter(ApiModel):
    """Chapter data shared by the technical guide, chapter view and API"""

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
        """Keep all three questions in a fixed order for comparison across chapters"""

        if [item.lens for item in perspectives] != ["Ontology", "Epistemology", "Normative ethics"]:
            raise ValueError("Expected ontology, epistemology and normative ethics, in that order.")
        return perspectives


class ExperimentPrompt(ApiModel):
    """A fixed chapter prompt for comparing providers"""

    developer_instruction: str
    input: str
