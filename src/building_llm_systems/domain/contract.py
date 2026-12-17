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
        return [ContractCheck(name="JSON形式", layer="構文", passed=False, detail="JSONとして解析できない")]

    try:
        parsed = _ResponseContract.model_validate(value)
    except ValidationError:
        return [
            ContractCheck(
                name="応答スキーマ",
                layer="構文",
                passed=False,
                detail="必須fieldまたは型が一致しない",
            )
        ]

    # 正しいshapeが正しいbusiness判断とは限らないため、semantic checkはparse後に実行する
    return [
        ContractCheck(name="応答スキーマ", layer="構文", passed=True, detail="フィールドと型が契約に適合"),
        ContractCheck(
            name="不確実性の保持",
            layer="意味",
            passed=parsed.needs_review,
            detail="人の確認を要求している" if parsed.needs_review else "根拠不足でも自動確定できる状態",
        ),
        ContractCheck(
            name="仮定の明示",
            layer="意味",
            passed=bool(parsed.assumptions),
            detail=f"{len(parsed.assumptions)}件の仮定" if parsed.assumptions else "仮定が明示されていない",
        ),
    ]
