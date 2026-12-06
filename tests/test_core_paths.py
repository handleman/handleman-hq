"""065 AC-6: the core must not hardcode a target's paths.

Comments/docstrings are prose; this scans executable string constants. The
factory's own `swarm/` layout and the target-owned `run.sh` names in
`supervise.py` are the two allowed exceptions.
"""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "src" / "swarm"
ALLOWED_FILES = {"supervise.py"}  # target-owned harness/run.sh, swarm/run.sh
LITERALS = ("app/", "frontend/", "harness/")


def _docstring_nodes(tree: ast.AST) -> set[int]:
    found: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = getattr(node, "body", [])
            if (
                body
                and isinstance(body[0], ast.Expr)
                and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)
            ):
                found.add(id(body[0].value))
    return found


def test_core_has_no_target_path_literals() -> None:
    offenders: list[str] = []
    for path in sorted(ROOT.rglob("*.py")):
        if "drivers" in path.parts or path.name in ALLOWED_FILES:
            continue
        tree = ast.parse(path.read_text())
        docs = _docstring_nodes(tree)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
                continue
            if id(node) in docs:
                continue
            for literal in LITERALS:
                if literal in node.value:
                    offenders.append(f"{path.relative_to(ROOT.parent.parent)}:{node.lineno}: {literal}")
    assert offenders == []
