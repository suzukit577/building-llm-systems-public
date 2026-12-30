"""Test the SQLite connection lifecycle"""

import sqlite3
from datetime import UTC, datetime
from pathlib import Path

import pytest

from building_llm_systems.infrastructure.database import CURRENT_SCHEMA_VERSION, connect, initialize_database
from building_llm_systems.infrastructure.run_repository import list_runs, save_run
from building_llm_systems.models.records import ExperimentRun


def test_connect_commits_and_closes_connection(tmp_path: Path) -> None:
    """Finish the transaction and close the native connection on context exit"""

    database_path = tmp_path / "app.db"
    with connect(database_path) as connection:
        connection.execute("CREATE TABLE sample (id INTEGER PRIMARY KEY)")
        connection.execute("INSERT INTO sample (id) VALUES (?)", (1,))

    with pytest.raises(sqlite3.ProgrammingError, match="closed database"):
        connection.execute("SELECT id FROM sample")

    with sqlite3.connect(database_path) as verification_connection:
        assert verification_connection.execute("SELECT id FROM sample").fetchone() == (1,)


def test_initialize_database_migrates_legacy_runs_without_losing_observations(tmp_path: Path) -> None:
    """Migrate unversioned runs to the current contract"""

    database_path = tmp_path / "legacy.db"
    with sqlite3.connect(database_path) as connection:
        connection.executescript(
            """
            CREATE TABLE experiment_runs (
              id TEXT PRIMARY KEY,
              chapter_slug TEXT NOT NULL,
              model TEXT NOT NULL,
              input TEXT NOT NULL,
              output TEXT NOT NULL,
              input_tokens INTEGER NOT NULL,
              output_tokens INTEGER NOT NULL,
              latency_ms INTEGER NOT NULL,
              request_id TEXT,
              created_at TEXT NOT NULL
            );
            INSERT INTO experiment_runs VALUES (
              'legacy-1', 'contracts-evaluation', 'gpt-6-luna', 'input', 'output', 4, 2, 10, NULL,
              '2026-01-01T00:00:00+00:00'
            );
            CREATE TABLE evaluation_jobs (id TEXT PRIMARY KEY);
            """
        )

    initialize_database(database_path)

    run = list_runs(database_path)[0]
    assert run.id == "legacy-1"
    assert run.batch_id == "legacy-1"
    assert run.status == "completed"
    assert run.instruction_sha256 is None
    with sqlite3.connect(database_path) as connection:
        assert connection.execute("PRAGMA user_version").fetchone() == (CURRENT_SCHEMA_VERSION,)
        assert connection.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name = 'evaluation_jobs'"
        ).fetchone() == (0,)


def test_database_constraints_reject_negative_token_counts(tmp_path: Path) -> None:
    """Preserve storage invariants even when callers bypass application validation"""

    database_path = tmp_path / "app.db"
    initialize_database(database_path)
    with sqlite3.connect(database_path) as connection, pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            """
            INSERT INTO experiment_runs (
              id, batch_id, chapter_slug, model, response_format, instruction_sha256,
              input, output, status, incomplete_reason, input_tokens, output_tokens,
              reasoning_tokens, latency_ms, request_id, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "run-1",
                "batch-1",
                "contracts-evaluation",
                "gpt-6-luna",
                "text",
                None,
                "input",
                "output",
                "completed",
                None,
                -1,
                1,
                0,
                10,
                None,
                "2026-01-01T00:00:00+00:00",
            ),
        )


def test_connect_rolls_back_failed_transaction_and_keeps_committed_rows(tmp_path: Path) -> None:
    """Roll back only pending inserts on failure and retain committed rows"""

    database_path = tmp_path / "rollback.db"
    with connect(database_path) as committed:
        committed.execute("CREATE TABLE sample (id INTEGER PRIMARY KEY)")
        committed.execute("INSERT INTO sample (id) VALUES (?)", (1,))

    with pytest.raises(RuntimeError, match="synthetic failure"), connect(database_path) as failed:
        failed.execute("INSERT INTO sample (id) VALUES (?)", (2,))
        raise RuntimeError("synthetic failure")

    with pytest.raises(sqlite3.ProgrammingError, match="closed database"):
        failed.execute("SELECT id FROM sample")
    with connect(database_path) as restored:
        assert [row["id"] for row in restored.execute("SELECT id FROM sample ORDER BY id")] == [1]
        restored.execute("INSERT INTO sample (id) VALUES (?)", (3,))
    with connect(database_path) as retried:
        assert [row["id"] for row in retried.execute("SELECT id FROM sample ORDER BY id")] == [1, 3]


def test_history_keeps_the_whole_batch_at_the_limit(tmp_path: Path) -> None:
    """Return both complete batches when the two most recent runs belong to different batches"""
    path = tmp_path / "runs.db"
    initialize_database(path)
    for index, batch in enumerate(["old", "a", "a", "b", "other"]):
        save_run(
            path,
            ExperimentRun(
                id=str(index),
                batch_id=batch,
                chapter_slug="other" if batch == "other" else "chapter",
                model="test",
                response_format="text",
                input="test",
                output="ok",
                status="completed",
                incomplete_reason=None,
                input_tokens=1,
                output_tokens=1,
                latency_ms=1,
                request_id=None,
                created_at=datetime(2026, 1, 1, 0, 0, index, tzinfo=UTC),
            ),
        )
    assert [r.id for r in list_runs(path, "chapter", 2)] == ["3", "2", "1"]
    assert [r.id for r in list_runs(path, limit=3)] == ["4", "3", "2", "1"]
