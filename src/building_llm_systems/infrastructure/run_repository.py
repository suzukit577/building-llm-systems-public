"""Store experiment runs in SQLite"""

import sqlite3
from datetime import datetime
from pathlib import Path

from building_llm_systems.infrastructure.database import connect
from building_llm_systems.models.records import ExperimentRun

query_list_runs_by_chapter = """
SELECT
  id, batch_id, chapter_slug, model, response_format, instruction_sha256,
  input, output, status, incomplete_reason, input_tokens, output_tokens,
  reasoning_tokens, latency_ms, request_id, created_at
FROM experiment_runs
WHERE chapter_slug = ? AND batch_id IN (
  SELECT batch_id FROM experiment_runs
  WHERE chapter_slug = ?
  ORDER BY created_at DESC, id DESC
  LIMIT ?
)
ORDER BY created_at DESC, id DESC
"""
query_list_runs = """
SELECT
  id, batch_id, chapter_slug, model, response_format, instruction_sha256,
  input, output, status, incomplete_reason, input_tokens, output_tokens,
  reasoning_tokens, latency_ms, request_id, created_at
FROM experiment_runs
WHERE batch_id IN (
  SELECT batch_id FROM experiment_runs
  ORDER BY created_at DESC, id DESC
  LIMIT ?
)
ORDER BY created_at DESC, id DESC
"""


def save_run(path: Path, run: ExperimentRun) -> None:
    """Save one billable provider observation with its status"""

    # Insert each response once and mark incomplete observations separately from completed runs
    with connect(path) as connection:
        connection.execute(
            """
            INSERT INTO experiment_runs (
              id, batch_id, chapter_slug, model, response_format, instruction_sha256,
              input, output, status, incomplete_reason, input_tokens, output_tokens,
              reasoning_tokens, latency_ms, request_id, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run.id,
                run.batch_id,
                run.chapter_slug,
                run.model,
                run.response_format,
                run.instruction_sha256,
                run.input,
                run.output,
                run.status,
                run.incomplete_reason,
                run.input_tokens,
                run.output_tokens,
                run.reasoning_tokens,
                run.latency_ms,
                run.request_id,
                run.created_at.isoformat(),
            ),
        )


def list_runs(path: Path, chapter_slug: str | None = None, limit: int = 20) -> list[ExperimentRun]:
    """Return complete batches touched by the latest limit rows, newest first"""

    with connect(path) as connection:
        rows = (
            connection.execute(
                query_list_runs_by_chapter,
                (chapter_slug, chapter_slug, limit),
            ).fetchall()
            if chapter_slug
            else connection.execute(
                query_list_runs,
                (limit,),
            ).fetchall()
        )
    return [_from_row(row) for row in rows]


def _from_row(row: sqlite3.Row) -> ExperimentRun:
    return ExperimentRun(
        id=str(row["id"]),
        batch_id=str(row["batch_id"]),
        chapter_slug=str(row["chapter_slug"]),
        model=str(row["model"]),
        response_format=str(row["response_format"]),
        instruction_sha256=str(row["instruction_sha256"]) if row["instruction_sha256"] is not None else None,
        input=str(row["input"]),
        output=str(row["output"]),
        status=str(row["status"]),
        incomplete_reason=str(row["incomplete_reason"]) if row["incomplete_reason"] is not None else None,
        input_tokens=int(row["input_tokens"]),
        output_tokens=int(row["output_tokens"]),
        reasoning_tokens=int(row["reasoning_tokens"]) if row["reasoning_tokens"] is not None else None,
        latency_ms=int(row["latency_ms"]),
        request_id=str(row["request_id"]) if row["request_id"] is not None else None,
        created_at=datetime.fromisoformat(str(row["created_at"])),
    )
