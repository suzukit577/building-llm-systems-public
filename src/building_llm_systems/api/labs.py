"""Expose evaluation suites with multiple cases"""

from fastapi import APIRouter, HTTPException

from building_llm_systems.domain.labs.catalog import compare_lab_variant, get_lab_specification
from building_llm_systems.models.labs import LabComparison, LabComparisonRequest, LabSpecification

router = APIRouter(prefix="/api/v1/labs", tags=["evaluation labs"])


@router.get("/{chapter_slug}", response_model=LabSpecification)
def read_lab_specification(chapter_slug: str) -> LabSpecification:
    """Return the designs, cases and predefined decision rule for a chapter"""

    try:
        return get_lab_specification(chapter_slug)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.post("/{chapter_slug}/comparisons", response_model=LabComparison)
def create_lab_comparison(chapter_slug: str, request: LabComparisonRequest) -> LabComparison:
    """Compare the baseline and candidate on fixed cases"""

    try:
        return compare_lab_variant(chapter_slug, request.candidate_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
