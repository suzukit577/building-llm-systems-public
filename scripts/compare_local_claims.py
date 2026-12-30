"""Run four expense cases with identical settings and summarize decisions, evidence, latency and tokens by method"""

import argparse
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from pydantic import TypeAdapter

from building_llm_systems.domain.expense import CLAIMS, STAGES
from building_llm_systems.infrastructure.database import initialize_database
from building_llm_systems.models.expense import ExpenseRequest, ExpenseRun
from building_llm_systems.models.requests import LOCAL_MODELS, ChatModel
from building_llm_systems.services.expense_workflow import advance, start


def summarize(runs: list[ExpenseRun]) -> dict[str, object]:
    """Score the last proposal and count every call needed to produce it"""
    metrics = {}
    for method, span in (("no_context", slice(0, 1)), ("single", slice(1, 2)), ("four_roles", slice(2, 6))):
        groups = [run.observations[span] for run in runs]
        metrics[method] = {
            "decisions": {
                run.request.case_id: {
                    "action": group[-1].proposal.action,
                    "correct": group[-1].correct,
                    "supported": group[-1].supported,
                }
                for run, group in zip(runs, groups, strict=True)
            },
            "correct_actions": sum(group[-1].correct for group in groups),
            "evidence_passes": sum(group[-1].supported for group in groups),
            "median_ms": median(sum(o.latency_ms for o in group) for group in groups),
            "tokens": sum(o.input_tokens + o.output_tokens for group in groups for o in group),
        }
    return {
        "model": runs[0].request.model,
        "cases": [run.request.case_id for run in runs],
        "retrieval_ms": [run.retrieval_ms for run in runs],
        "methods": metrics,
    }


def compare(model: ChatModel) -> dict[str, object]:
    """Record each step in a temporary database without approving expenses or calling external APIs"""
    with TemporaryDirectory() as directory:
        path = Path(directory) / "claims.db"
        initialize_database(path)
        runs = []
        for case_id in CLAIMS:
            run = start(path, ExpenseRequest(case_id=case_id, model=model, current_only=True, top_k=2))
            for index in range(len(STAGES)):
                run = advance(path, run.id, index)
            runs.append(run)
        return summarize(runs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Run four searches and 24 local chat calls on fictional travel claims."
    )
    parser.add_argument("--model", required=True, choices=LOCAL_MODELS)
    print(json.dumps(compare(TypeAdapter(ChatModel).validate_python(parser.parse_args().model)), indent=2))
