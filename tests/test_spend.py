"""075 AC-1: a persistent rolling-24h daily budget."""

from __future__ import annotations

from pathlib import Path

from swarm import spend


def test_record_and_prune_rolling_window(tmp_path: Path) -> None:
    now = 1_800_000_000.0
    spend.record(1.5, runs_dir=tmp_path, now=now - 25 * 3600)
    spend.record(2.0, runs_dir=tmp_path, now=now - 3600)
    assert spend.spent(runs_dir=tmp_path, now=now) == 2.0


def test_note_uses_the_daily_ceiling(tmp_path: Path) -> None:
    now = 1_800_000_000.0
    spend.record(3.0, runs_dir=tmp_path, now=now - 60)
    assert spend.note(runs_dir=tmp_path, now=now, env={"SWARM_DAILY_BUDGET_USD": "5"}) == ""
    assert "daily budget exceeded" in spend.note(
        runs_dir=tmp_path, now=now, env={"SWARM_DAILY_BUDGET_USD": "2"}
    )


def test_zero_budget_disables_the_check(tmp_path: Path) -> None:
    now = 1_800_000_000.0
    spend.record(99.0, runs_dir=tmp_path, now=now - 60)
    assert spend.note(runs_dir=tmp_path, now=now, env={"SWARM_DAILY_BUDGET_USD": "0"}) == ""


def test_default_is_conservative_and_persistent(tmp_path: Path) -> None:
    now = 1_800_000_000.0
    spend.record(10.0, runs_dir=tmp_path, now=now - 60)
    snap = spend.snapshot(runs_dir=tmp_path, now=now, env={})
    assert snap["daily_budget_usd"] == 25.0
    assert snap["spent_24h_usd"] == 10.0
    # A second "run" reads the same ledger.
    assert spend.spent(runs_dir=tmp_path, now=now) == 10.0


def test_unknown_or_zero_cost_is_not_recorded(tmp_path: Path) -> None:
    spend.record(None, runs_dir=tmp_path)
    spend.record(0.0, runs_dir=tmp_path)
    assert spend.spent(runs_dir=tmp_path) == 0.0
