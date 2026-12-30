"""Load and validate chapters and prompts from shared JSON"""

from functools import lru_cache
from importlib.resources import files

from pydantic import TypeAdapter

from building_llm_systems.models.content import Chapter, ExperimentPrompt


@lru_cache(maxsize=1)
def chapters() -> tuple[Chapter, ...]:
    """Return the chapter catalog in curriculum order"""

    raw = files("building_llm_systems.content").joinpath("chapters.json").read_text(encoding="utf-8")
    # Validate all chapters at startup to avoid serving a partially broken curriculum
    return tuple(TypeAdapter(list[Chapter]).validate_json(raw))


@lru_cache(maxsize=1)
def experiment_prompts() -> dict[str, ExperimentPrompt]:
    """Return fixed prompts keyed by chapter slug"""

    raw = files("building_llm_systems.content").joinpath("experiment_prompts.json").read_text(encoding="utf-8")
    return TypeAdapter(dict[str, ExperimentPrompt]).validate_json(raw)


def get_chapter(slug: str) -> Chapter | None:
    """Look up the chapter with the given slug"""

    return next((chapter for chapter in chapters() if chapter.slug == slug), None)
