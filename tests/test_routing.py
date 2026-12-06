"""072: measured routing from this target's run history (observe first)."""

from __future__ import annotations

import json
from pathlib import Path

from swarm import routing


def _run(root: Path, name: str, model: str, *, green: bool, cost: float | None, secs: float = 10) -> None:
    run = root / name
    run.mkdir(parents=True)
    usage: dict[str, object] = {
        "by_role": {"implementer": {"model": model}},
        "duration_seconds": secs,
    }
    if cost is not None:
        usage["cost_usd"] = cost
    (run / "run.json").write_text(
        json.dumps(
            {
                "spec": "001-demo",
                "task": "T1",
                "status": "green" if green else "needs_human",
                "usage": usage,
            }
        )
    )


def _history(tmp_path: Path, *, cheap_green: int = 3, cheap_cost: float | None = 0.1) -> Path:
    runs = tmp_path / "runs"
    for i in range(cheap_green):
        _run(runs, f"2026010{i}-cheap", "cheap", green=True, cost=cheap_cost)
    for i in range(3):
        _run(runs, f"2026011{i}-expensive", "expensive", green=True, cost=1.0)
    return runs


def test_table_aggregates_by_profile_and_model(tmp_path: Path) -> None:
    rows = routing.table(tmp_path, _history(tmp_path))
    cheap = next(r for r in rows if r.model == "cheap")
    assert cheap.samples == 3 and cheap.green == 3
    assert cheap.cost_per_green == 0.1


def test_observe_keeps_configured_and_records_the_alternative(tmp_path: Path) -> None:
    decision = routing.decide(
        "Add a parser.", "001-demo", repo_root=tmp_path, runs_dir=_history(tmp_path),
        configured="expensive", mode="observe",
    )
    assert decision["chosen"] == "expensive"
    assert decision["would_choose"] == "cheap"
    assert decision["reason"] == "observe"


def test_auto_selects_the_cheapest_green_model(tmp_path: Path) -> None:
    decision = routing.decide(
        "Add a parser.", "001-demo", repo_root=tmp_path, runs_dir=_history(tmp_path),
        configured="expensive", mode="auto",
    )
    assert decision["chosen"] == "cheap"
    assert decision["reason"] == "measured"


def test_cold_start_uses_the_configured_model(tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    for i in range(2):
        _run(runs, f"2026010{i}-cheap", "cheap", green=True, cost=0.1)
    decision = routing.decide(
        "Add a parser.", "001-demo", repo_root=tmp_path, runs_dir=runs,
        configured="expensive", mode="auto",
    )
    assert decision["chosen"] == "expensive"
    assert decision["reason"] == "cold_start"


def test_zero_green_model_is_never_selected(tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    for i in range(3):
        _run(runs, f"2026010{i}-bad", "bad", green=False, cost=0.01)
    for i in range(3):
        _run(runs, f"2026011{i}-good", "good", green=True, cost=1.0)
    decision = routing.decide(
        "Add a parser.", "001-demo", repo_root=tmp_path, runs_dir=runs,
        configured="good", mode="auto",
    )
    assert decision["chosen"] == "good"


def test_unpriced_model_is_not_selected(tmp_path: Path) -> None:
    runs = _history(tmp_path, cheap_cost=None)
    decision = routing.decide(
        "Add a parser.", "001-demo", repo_root=tmp_path, runs_dir=runs,
        configured="expensive", mode="auto",
    )
    assert decision["chosen"] == "expensive"


def test_route_explain_json(capsys) -> None:
    assert routing.main(["--json", "--brief", "Add a parser."]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert "rows" in payload and "next" in payload
