"""共有curriculum dataの構造と対応関係を検証する"""

from pathlib import Path

from building_llm_systems.content.catalog import chapters, experiment_prompts


def test_catalog_has_eight_ordered_chapters() -> None:
    """全8章が重複なく順序付けられている"""

    catalog = chapters()
    # 技術ガイドと章一覧の順序が暗黙に変わらないよう、番号の連続性も検査する
    assert [chapter.number for chapter in catalog] == list(range(1, 9))
    assert len({chapter.slug for chapter in catalog}) == 8


def test_every_referenced_implementation_file_exists() -> None:
    """章contractで宣言した参照実装をrepository内で解決できる"""

    for chapter in chapters():
        assert all(Path(source.path).is_file() for source in chapter.reference_implementation.files)
        assert all(Path(source.path).is_file() for source in chapter.implementation_exercise.files)


def test_every_chapter_has_a_comparison_prompt() -> None:
    """Provider比較用promptが全章へ対応している"""

    assert set(experiment_prompts()) == {chapter.slug for chapter in chapters()}
