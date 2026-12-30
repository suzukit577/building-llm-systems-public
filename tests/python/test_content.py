"""Check the structure and relationships of the shared curriculum"""

from pathlib import Path

from building_llm_systems.content.catalog import chapters, experiment_prompts


def test_catalog_has_eight_ordered_chapters() -> None:
    """Keep all eight chapters in order without duplicates"""

    catalog = chapters()
    # Require consecutive chapter numbers to preserve the guide and catalog order
    assert [chapter.number for chapter in catalog] == list(range(1, 9))
    assert len({chapter.slug for chapter in catalog}) == 8


def test_every_referenced_implementation_file_exists() -> None:
    """Resolve every reference implementation declared by a chapter within the repository"""

    for chapter in chapters():
        assert all(Path(source.path).is_file() for source in chapter.reference_implementation.files)
        assert all(Path(source.path).is_file() for source in chapter.implementation_exercise.files)


def test_every_chapter_has_a_comparison_prompt() -> None:
    """Provide a comparison prompt for every chapter"""

    assert set(experiment_prompts()) == {chapter.slug for chapter in chapters()}
