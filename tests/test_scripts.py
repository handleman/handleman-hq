"""066 AC-6: repo-scoped process control; 066 T7: the CI gate exists."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_stop_is_anchored_to_this_repo() -> None:
    text = (ROOT / "stop.sh").read_text()
    assert 'PATTERN="$REPO/.venv/bin/python -m swarm.flow"' in text
    assert 'pkill -f "$PATTERN"' in text
    assert 'pkill -f "swarm\\.flow"' not in text
    assert 'pgrep -f "swarm\\.flow"' not in text


def test_run_uses_an_absolute_interpreter() -> None:
    assert 'PY="$PWD/.venv/bin/python"' in (ROOT / "run.sh").read_text()


def test_ci_runs_the_gate_on_both_pythons() -> None:
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    assert '"3.12"' in workflow and '"3.13"' in workflow
    assert "pytest -q" in workflow
