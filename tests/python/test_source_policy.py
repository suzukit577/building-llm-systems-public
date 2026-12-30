"""Check English comments and docstrings in Python source files"""

import ast
import io
import re
import tokenize
from pathlib import Path

SOURCE_ROOTS = (Path("src"), Path("tests/python"))
JAPANESE_TEXT = re.compile(r"[ぁ-んァ-ヶ一-龠々ー]")


def _source_files() -> list[Path]:
    return [path for root in SOURCE_ROOTS for path in root.rglob("*.py")]


def _comments(source: str) -> list[str]:
    return [
        token.string
        for token in tokenize.generate_tokens(io.StringIO(source).readline)
        if token.type == tokenize.COMMENT
    ]


def _docstrings(source: str) -> list[str]:
    tree = ast.parse(source)
    nodes = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
    return [value for node in ast.walk(tree) if isinstance(node, nodes) and (value := ast.get_docstring(node))]


def test_python_comments_and_docstrings_use_english() -> None:
    """Require English text in all comments and docstrings"""

    for path in _source_files():
        source = path.read_text(encoding="utf-8")
        explanations = [*_comments(source), *_docstrings(source)]
        # Require at least one explanation of the module for future maintainers
        assert explanations, f"{path} has no comment or docstring"
        for explanation in explanations:
            assert re.search("[a-zA-Z]", explanation), f"{path} lacks English text: {explanation}"
            assert not JAPANESE_TEXT.search(explanation), f"{path} contains Japanese prose: {explanation}"
            assert not explanation.rstrip().endswith("。"), f"{path} contains terminal punctuation: {explanation}"
