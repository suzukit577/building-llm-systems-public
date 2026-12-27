"""ローカルの実験記録と模擬申請を同じトランザクションで管理する"""

from pathlib import Path
from uuid import UUID

from building_llm_systems.infrastructure.database import connect
from building_llm_systems.models.expense import ExpenseRun


class Conflict(RuntimeError):
    """進行中の別の操作によるチェックポイントの上書きを防ぐ"""


def create(path: Path, run: ExpenseRun) -> None:
    """検索完了時点で再開できる記録を作る"""
    query_insert_run = "INSERT INTO expense_runs (id, checkpoint) VALUES (?, ?)"
    with connect(path) as db:
        db.execute(query_insert_run, (str(run.id), run.model_dump_json()))


def load(path: Path, run_id: UUID) -> ExpenseRun:
    """DBから復元したJSONもHTTP入力とは別に検査する"""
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
    """推論中の書き込み競合を検出し、承認の確定と模擬申請を一緒に保存する"""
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
