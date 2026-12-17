"""保存済みの実モデル出力へ章固有の評価を適用する"""

import json
from collections import defaultdict
from statistics import median
from typing import Any

from building_llm_systems.domain.contract import evaluate_contract
from building_llm_systems.models.records import ExperimentRun
from building_llm_systems.models.responses import NumericRange, RunBatchAssessment, RunContractAssessment


def assess_run_batches(runs: list[ExperimentRun]) -> list[RunBatchAssessment]:
    """Runをbatchへ戻し、保存値だけから評価を再計算する"""

    grouped: dict[str, list[ExperimentRun]] = defaultdict(list)
    for run in runs:
        grouped[run.batch_id].append(run)
    return [_assess_batch(batch_runs) for batch_runs in grouped.values()]


def _assess_batch(runs: list[ExperimentRun]) -> RunBatchAssessment:
    completed = [run for run in runs if run.status == "completed"]
    chapter_slug = runs[0].chapter_slug
    contract_assessments = (
        [RunContractAssessment(run_id=run.id, checks=evaluate_contract(run.output)) for run in completed]
        if chapter_slug == "contracts-evaluation"
        else []
    )
    return RunBatchAssessment(
        batch_id=runs[0].batch_id,
        chapter_slug=chapter_slug,
        completed_runs=len(completed),
        incomplete_runs=len(runs) - len(completed),
        unique_outputs=len({_normalize_output(run.output) for run in completed}),
        latency_ms=_numeric_range([run.latency_ms for run in completed]),
        total_tokens=_numeric_range([run.input_tokens + run.output_tokens for run in completed]),
        contract_assessments=contract_assessments,
    )


def _normalize_output(output: str) -> str:
    """JSONの表記差と自由文の連続空白を同一視する"""

    try:
        parsed: Any = json.loads(output)
    except json.JSONDecodeError:
        return " ".join(output.split())
    # JSONの値は変えず、objectのkey順と区切り空白だけを比較用に正規化する
    return json.dumps(parsed, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _numeric_range(values: list[int]) -> NumericRange | None:
    if not values:
        return None
    return NumericRange(minimum=min(values), median=median(values), maximum=max(values))
