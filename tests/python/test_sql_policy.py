"""SQLite 文へ実行時の値を直接補間しない規約を検証する"""

from __future__ import annotations

import ast
from pathlib import Path

SOURCE_ROOT = Path(__file__).parents[2] / "src" / "building_llm_systems"
SQL_METHODS = {"execute", "executemany", "executescript"}


def test_sql_statements_are_not_built_from_runtime_values() -> None:
    """SQL の構造へ未検証の実行時値を混ぜる文字列構築を拒否する"""

    problems: list[str] = []
    for path in sorted(SOURCE_ROOT.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if node.func.attr not in SQL_METHODS or not node.args:
                continue
            statement = node.args[0]
            if isinstance(statement, (ast.JoinedStr, ast.BinOp, ast.Call)):
                problems.append(f"{path}:{node.lineno}: SQL を動的に文字列構築している")
            if (
                isinstance(statement, ast.Constant)
                and isinstance(statement.value, str)
                and "?" in statement.value
                and len(node.args) < 2
            ):
                problems.append(f"{path}:{node.lineno}: placeholder の parameter がない")
    assert not problems, "\n".join(problems)
