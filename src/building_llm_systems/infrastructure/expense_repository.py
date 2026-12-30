"""Keep the local experiment and simulated submission in the same transaction"""

from pathlib import Path
from uuid import UUID

from building_llm_systems.infrastructure.database import connect
from building_llm_systems.models.expense import ExpenseRun


class Conflict(RuntimeError):
    """Prevent concurrent operations from overwriting the checkpoint"""


def create(path: Path, run: ExpenseRun) -> None:
    """Save a resumable record after retrieval"""
    query_insert_run = "INSERT INTO expense_runs (id, checkpoint) VALUES (?, ?)"
    with connect(path) as db:
        db.execute(query_insert_run, (str(run.id), run.model_dump_json()))


def load(path: Path, run_id: UUID) -> ExpenseRun:
    """Validate JSON restored from storage independently of HTTP validation"""
    query_select_run = "SELECT checkpoint FROM expense_runs WHERE id = ?"
    with connect(path) as db:
        row = db.execute(query_select_run, (str(run_id),)).fetchone()
    if row is None:
        raise LookupError
    run = ExpenseRun.model_validate_json(row["checkpoint"])
    if run.id != run_id:
        raise ValueError("Mismatched run ID.")
    return run


def save(path: Path, previous: ExpenseRun, updated: ExpenseRun) -> None:
    """Detect writes during inference and commit approval and simulated submission together"""
    query_update_run = """
        UPDATE expense_runs
        SET checkpoint = ?
        WHERE id = ? AND checkpoint = ?
    """
    query_insert_claim = "INSERT INTO mock_claims (run_id, amount_yen) VALUES (?, ?)"
    with connect(path) as db:
        row = db.execute(query_update_run, (updated.model_dump_json(), str(previous.id), previous.model_dump_json()))
        if row.rowcount != 1:
            raise Conflict
        if updated.status == "submitted":
            db.execute(query_insert_claim, (str(updated.id), updated.amount))
