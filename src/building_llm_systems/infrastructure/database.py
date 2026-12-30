"""SQLite connections, schema and forward migrations"""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

CURRENT_SCHEMA_VERSION = 3
SET_SCHEMA_VERSION = f"PRAGMA user_version = {CURRENT_SCHEMA_VERSION}"

LATEST_SCHEMA = """
CREATE TABLE IF NOT EXISTS expense_runs (
  id TEXT PRIMARY KEY,
  checkpoint TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS mock_claims (
  run_id TEXT PRIMARY KEY REFERENCES expense_runs(id),
  amount_yen INTEGER NOT NULL CHECK (amount_yen > 0)
);
CREATE TABLE IF NOT EXISTS experiment_runs (
  id TEXT PRIMARY KEY,
  batch_id TEXT NOT NULL CHECK (length(batch_id) > 0),
  chapter_slug TEXT NOT NULL,
  model TEXT NOT NULL,
  response_format TEXT NOT NULL CHECK (response_format IN ('text', 'json_schema')),
  instruction_sha256 TEXT CHECK (instruction_sha256 IS NULL OR length(instruction_sha256) = 64),
  input TEXT NOT NULL,
  output TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('completed', 'incomplete')),
  incomplete_reason TEXT CHECK (status = 'incomplete' OR incomplete_reason IS NULL),
  input_tokens INTEGER NOT NULL CHECK (input_tokens >= 0),
  output_tokens INTEGER NOT NULL CHECK (output_tokens >= 0),
  reasoning_tokens INTEGER CHECK (
    reasoning_tokens IS NULL OR (reasoning_tokens >= 0 AND reasoning_tokens <= output_tokens)
  ),
  latency_ms INTEGER NOT NULL CHECK (latency_ms >= 0),
  request_id TEXT,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS index_experiment_runs_chapter_created
ON experiment_runs (chapter_slug, created_at DESC);
"""


@contextmanager
def connect(path: Path) -> Iterator[sqlite3.Connection]:
    """Manage the transaction and close a short-lived connection in one scope"""

    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        # Close connections explicitly because the sqlite3 context manager only handles the transaction
        connection.close()


def initialize_database(path: Path) -> None:
    """Enable WAL and migrate existing data to the current schema"""

    with connect(path) as connection:
        # Use WAL to allow local reads during model run writes
        connection.execute("PRAGMA journal_mode = WAL")
        _migrate(connection)


def _migrate(connection: sqlite3.Connection) -> None:
    version = int(connection.execute("PRAGMA user_version").fetchone()[0])
    if version > CURRENT_SCHEMA_VERSION:
        raise RuntimeError(f"Unsupported database schema version: {version}")

    columns = {str(row[1]) for row in connection.execute("PRAGMA table_info(experiment_runs)")}
    if not columns:
        connection.executescript(LATEST_SCHEMA)
    elif "status" not in columns:
        _migrate_legacy_runs(connection)
    else:
        required = {
            "id",
            "batch_id",
            "response_format",
            "instruction_sha256",
            "status",
            "incomplete_reason",
            "reasoning_tokens",
        }
        if not required <= columns:
            raise RuntimeError("Unrecognized experiment_runs schema.")
        connection.executescript(LATEST_SCHEMA)

    # Remove retired evaluation tables from existing databases when applying the current schema
    connection.executescript(
        """
        DROP TABLE IF EXISTS evaluation_observations;
        DROP TABLE IF EXISTS evaluation_reference_results;
        DROP TABLE IF EXISTS evaluation_jobs;
        """
    )
    # Set user_version to CURRENT_SCHEMA_VERSION after migration
    connection.execute(SET_SCHEMA_VERSION)


def _migrate_legacy_runs(connection: sqlite3.Connection) -> None:
    """Convert each run from the unversioned schema into its own completed batch"""

    connection.execute("ALTER TABLE experiment_runs RENAME TO legacy_experiment_runs")
    connection.executescript(LATEST_SCHEMA)
    connection.execute(
        """
        INSERT INTO experiment_runs (
          id, batch_id, chapter_slug, model, response_format, instruction_sha256,
          input, output, status, incomplete_reason, input_tokens, output_tokens,
          reasoning_tokens, latency_ms, request_id, created_at
        )
        SELECT
          id, id, chapter_slug, model, 'text', NULL,
          input, output, 'completed', NULL, input_tokens, output_tokens,
          NULL, latency_ms, request_id, created_at
        FROM legacy_experiment_runs
        """
    )
    connection.execute("DROP TABLE legacy_experiment_runs")
