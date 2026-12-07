"""080: retry economics — a single round cannot eat the task budget.

The 050 T1 run burned $6.57 in one round against a $6 task cap, leaving no
budget for the resume that would have fixed the four failing tests. A per-round
ceiling aborts the round while keeping the delta for a resume.
"""

from __future__ import annotations

import time
from types import SimpleNamespace

import pytest

from swarm import flow


def _fake(*, cost: float, round_start: float, task_start: float = 0.0) -> SimpleNamespace:
    fake = SimpleNamespace(
        state=SimpleNamespace(total_tokens=0),
        _task_started=time.monotonic(),
        _task_tokens_start=0,
        _task_cost_start=task_start,
        _round_cost_start=round_start,
        _run_cost=lambda: cost,
        _free_local_run=lambda: False,
        _max_cost_task=8.0,
        _max_seconds_task=0,
    )
    return fake


def test_round_cap_fires_even_under_the_task_cap(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SWARM_MAX_COST_PER_ROUND", "2")
    monkeypatch.setenv("SWARM_MAX_COST_PER_TASK", "8")
    note = flow.SwarmFlow._task_budget_note(_fake(cost=5.0, round_start=1.0))
    assert "round cost exceeded" in note
    assert "resume" in note


def test_a_round_under_its_cap_is_not_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SWARM_MAX_COST_PER_ROUND", "3")
    monkeypatch.setenv("SWARM_MAX_COST_PER_TASK", "8")
    note = flow.SwarmFlow._task_budget_note(_fake(cost=2.5, round_start=1.0))
    assert "round cost" not in note


def test_round_cap_defaults_off(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SWARM_MAX_COST_PER_ROUND", raising=False)
    monkeypatch.setenv("SWARM_MAX_COST_PER_TASK", "8")
    note = flow.SwarmFlow._task_budget_note(_fake(cost=5.0, round_start=0.0))
    assert "round cost" not in note
