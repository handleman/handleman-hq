"""074 AC-3: every task is in exactly one lane."""

from __future__ import annotations

import json
from pathlib import Path

from swarm import lanes


def _spec(root: Path, name: str, tasks: str) -> Path:
    (root / "swarm.yaml").write_text("runs_dir: runs\n")
    spec = root / "specs" / "product" / name
    spec.mkdir(parents=True)
    (spec / "spec.md").write_text("# Spec\n\n- [ ] AC-1: x.\n")
    (spec / "tasks.md").write_text(tasks)
    return spec


def test_lanes_cover_planned_running_approved_done(tmp_path: Path) -> None:
    _spec(
        tmp_path,
        "001-demo",
        "# Tasks\n\n- [ ] T1 (AC-1): open.\n- [x] T2 (AC-1): done.\n- [ ] T3 (AC-1): green.\n",
    )
    runs = tmp_path / "runs" / "20260101-1"
    runs.mkdir(parents=True)
    (runs / "run.json").write_text(json.dumps({"spec": "001-demo", "task": "T3", "status": "green"}))
    rows = lanes.lanes(tmp_path)
    by_task = {row.task: row.lane for row in rows}
    assert by_task == {"T1": "planned", "T2": "done", "T3": "approved"}


def test_a_red_run_is_in_progress(tmp_path: Path) -> None:
    _spec(tmp_path, "001-demo", "# Tasks\n\n- [ ] T1 (AC-1): open.\n")
    run = tmp_path / "runs" / "20260101-1"
    run.mkdir(parents=True)
    (run / "run.json").write_text(json.dumps({"spec": "001-demo", "task": "T1", "status": "needs_human"}))
    assert lanes.lanes(tmp_path)[0].lane == "in_progress"
