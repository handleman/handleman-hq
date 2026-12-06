"""Work-package lanes (spec 074 AC-3).

Every task is in exactly one lane: planned, in_progress, for_review, approved
or done. The lane is derived from the checked task line and the newest run.json
for that spec/task; it is read-only and has no database.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from swarm import contract
from swarm.spec_loader import iter_spec_dirs, parse_tasks_md

LANES = ("planned", "in_progress", "for_review", "approved", "done")
_CHECKED_RE = re.compile(r"^- \[[xX]\] (T\d+)\b", re.MULTILINE)


@dataclass(frozen=True)
class LaneRow:
    spec: str
    task: str
    lane: str
    run_status: str = ""


def _done_ids(spec_dir: Path) -> set[str]:
    try:
        text = (spec_dir / "tasks.md").read_text(encoding="utf-8")
    except OSError:
        return set()
    return set(_CHECKED_RE.findall(text))


def _latest_runs(runs_dir: Path) -> dict[tuple[str, str], str]:
    latest: dict[tuple[str, str], tuple[float, str]] = {}
    try:
        dirs = [p for p in runs_dir.iterdir() if p.is_dir() and p.name[:1].isdigit()]
    except OSError:
        return {}
    for run_dir in dirs:
        path = run_dir / "run.json"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            mtime = path.stat().st_mtime
        except (OSError, ValueError):
            continue
        key = (str(data.get("spec") or ""), str(data.get("task") or ""))
        if key not in latest or mtime > latest[key][0]:
            latest[key] = (mtime, str(data.get("status") or ""))
    return {key: status for key, (_, status) in latest.items()}


def _lane(done: bool, status: str) -> str:
    if done:
        return "done"
    if status == "green":
        return "approved"
    if status == "awaiting_approval":
        return "for_review"
    if status in {"needs_human", "budget_exhausted", "quota_exhausted", "crew_error", "wall_budget"}:
        return "in_progress"
    return "planned"


def lanes(root: Path | None = None) -> list[LaneRow]:
    base = Path(root or contract.REPO_ROOT)
    runs = contract.current(base).runs_path(base)
    latest = _latest_runs(runs)
    rows: list[LaneRow] = []
    for spec_dir in iter_spec_dirs(base):
        try:
            tasks = parse_tasks_md((spec_dir / "tasks.md").read_text(), include_done=True)
        except OSError:
            continue
        done = _done_ids(spec_dir)
        for task in tasks:
            status = latest.get((spec_dir.name, task.id), "")
            rows.append(
                LaneRow(
                    spec=spec_dir.name,
                    task=task.id,
                    lane=_lane(task.id in done, status),
                    run_status=status,
                )
            )
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hq status", description="work-package lanes")
    parser.add_argument("--lanes", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    rows = lanes()
    if args.json:
        print(json.dumps([asdict(row) for row in rows], indent=2))
        return 0
    for lane in LANES:
        selected = [row for row in rows if row.lane == lane]
        print(f"{lane}: {len(selected)}")
        for row in selected:
            print(f"  {row.spec}/{row.task}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
