"""076 AC-1: deterministic failure localization."""

from __future__ import annotations

from swarm import localize


def test_pytest_stack_and_tsc_are_localized() -> None:
    text = '''
FAILED tests/test_x.py::test_y - AssertionError
tests/test_x.py:42: AssertionError
  File "/repo/app/main.py", line 10, in handler
src/App.tsx(12,3): error TS2322: bad type
'''
    findings = localize.localize(text, root="/repo")
    assert any(f.path == "tests/test_x.py" and f.line == 42 for f in findings)
    assert any(f.path == "app/main.py" and f.symbol == "handler" for f in findings)
    assert any(f.path == "src/App.tsx" and f.symbol == "TS2322" for f in findings)


def test_empty_evidence_is_empty() -> None:
    assert localize.localize("", root=".") == []
