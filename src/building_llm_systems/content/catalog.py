"""共有JSONからchapterとpromptを検証して読み込む"""

from functools import lru_cache
from importlib.resources import files

from pydantic import TypeAdapter

from building_llm_systems.models.content import Chapter, ExperimentPrompt


@lru_cache(maxsize=1)
def chapters() -> tuple[Chapter, ...]:
    """Curriculum順を保持したchapter catalogを返す"""

    raw = files("building_llm_systems.content").joinpath("chapters.json").read_text(encoding="utf-8")
    # 起動時に全章を検証し、壊れた教材を一部だけ表示する状態を避ける
    return tuple(TypeAdapter(list[Chapter]).validate_json(raw))


@lru_cache(maxsize=1)
def experiment_prompts() -> dict[str, ExperimentPrompt]:
    """章slugをkeyとする固定promptを返す"""

    raw = files("building_llm_systems.content").joinpath("experiment_prompts.json").read_text(encoding="utf-8")
    return TypeAdapter(dict[str, ExperimentPrompt]).validate_json(raw)


def get_chapter(slug: str) -> Chapter | None:
    """Slugに一致する章を返す"""

    return next((chapter for chapter in chapters() if chapter.slug == slug), None)
