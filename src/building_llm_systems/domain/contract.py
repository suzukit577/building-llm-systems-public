"""Response shapeとbusiness semanticsを別layerで評価する"""

import json

from pydantic import BaseModel, ConfigDict, ValidationError

from building_llm_systems.models.experiments import ContractCheck


class _ResponseContract(BaseModel):
    model_config = ConfigDict(extra="forbid")

    answer: str
    assumptions: list[str]
    needs_review: bool


def response_contract_schema() -> dict[str, object]:
    """Responses APIとlocal検査が共有するJSON Schemaを返す"""

    return _ResponseContract.model_json_schema()


def evaluate_contract(candidate: str) -> list[ContractCheck]:
    """JSON candidateへsyntaxとsemantic checkを順に適用する"""

    try:
        value = json.loads(candidate)
    except json.JSONDecodeError:
        return [ContractCheck(name="JSON format", layer="Syntax", passed=False, detail="Cannot parse JSON")]

    try:
        parsed = _ResponseContract.model_validate(value)
    except ValidationError:
        return [
            ContractCheck(
                name="Response schema",
                layer="Syntax",
                passed=False,
                detail="Required field missing or wrong type",
            )
        ]

    # 正しいshapeが正しいbusiness判断とは限らないため、semantic checkはparse後に実行する
    return [
        ContractCheck(
            name="Response schema", layer="Syntax", passed=True, detail="Fields and types match the contract"
        ),
        ContractCheck(
            name="Human review",
            layer="Meaning",
            passed=parsed.needs_review,
            detail="Human review requested"
            if parsed.needs_review
            else "The system could finalize without sufficient evidence",
        ),
        ContractCheck(
            name="Explicit assumptions",
            layer="Meaning",
            passed=bool(parsed.assumptions),
            detail=f"{len(parsed.assumptions)} assumptions" if parsed.assumptions else "No assumptions given",
        ),
    ]
