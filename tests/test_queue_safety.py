"""081: the queue never picks a manual-only task, and explicit args win."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from swarm import flow


def _spec(tmp_path: Path) -> Path:
    spec_dir = tmp_path / "specs" / "product" / "001-demo"
    spec_dir.mkdir(parents=True)
    (spec_dir / "spec.md").write_text("# Demo\n\n- [ ] AC-1: **One.** It works.\n")
    (spec_dir / "plan.md").write_text("# Plan\n")
    (spec_dir / "tasks.md").write_text(
        "# Tasks\n\n"
        "- [ ] T1 (AC-1): Fix it. Files: `frontend/a.ts`.\n"
        "- [ ] T2 (AC-1): manual-only live phone check.\n"
    )
    (tmp_path / "swarm.yaml").write_text("specs_dir: specs/product\n")
    return spec_dir / "spec.md"


def test_manual_only_tasks_are_not_queued(tmp_path: Path) -> None:
    spec = _spec(tmp_path)
    tasks = [
        SimpleNamespace(id="T1", brief="Fix it. Files: `frontend/a.ts`."),
        SimpleNamespace(id="T2", brief="manual-only live phone check."),
    ]
    assert flow._open_task_ids(tmp_path, spec, tasks) == ["T1"]
