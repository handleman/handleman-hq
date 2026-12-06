"""Read-only retrospective (spec 074 AC-4).

Reads run traces and lessons, counts stop reasons, and prints deduped,
ranked recommendations. It never edits code or specs.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

from swarm import contract

_IMPROVE_RE = re.compile(r"(?:\*Improve:\*|Improve:|recommend(?:ation)?:)\s*(.+)")


@dataclass(frozen=True)
class Recommendation:
    count: int
    text: str


def _runs(runs_dir: Path) -> list[dict[str, object]]:
    out: list[dict[str, object]] = []
    try:
        dirs = [p for p in runs_dir.iterdir() if p.is_dir() and p.name[:1].isdigit()]
    except OSError:
        return []
    for run_dir in dirs:
        try:
            out.append(json.loads((run_dir / "run.json").read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    return out


def recommendations(root: Path | None = None, *, spec: str = "") -> list[Recommendation]:
    base = Path(root or contract.REPO_ROOT)
    runs = _runs(contract.current(base).runs_path(base))
    if spec:
        runs = [run for run in runs if spec in str(run.get("spec") or "")]
    reasons = Counter(
        str(run.get("reason_code") or run.get("status") or "unknown") for run in runs
    )
    out: list[Recommendation] = [
        Recommendation(count, f"stop reason {reason}: {count} run(s)")
        for reason, count in reasons.most_common()
    ]
    seen = {rec.text for rec in out}
    lessons = base / "docs" / "lessons.md"
    try:
        text = lessons.read_text(encoding="utf-8")
    except OSError:
        text = ""
    for match in _IMPROVE_RE.finditer(text):
        line = " ".join(match.group(1).split())
        if line and line not in seen:
            seen.add(line)
            out.append(Recommendation(1, line))
    return sorted(out, key=lambda rec: (-rec.count, rec.text))[:20]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hq retrospect", description="read-only retrospective")
    parser.add_argument("--spec", default="")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    recs = recommendations(spec=args.spec)
    if args.json:
        print(json.dumps([asdict(rec) for rec in recs], indent=2))
        return 0
    for rec in recs:
        print(f"{rec.count:>3}  {rec.text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
