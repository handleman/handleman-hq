"""Cost routing for micro-steps (015 D2).

Decision D2: the paid coder does anything non-trivial; the local (free) coder is
reserved for mechanical steps. Ambiguity resolves to paid, and a trivial step
that turns red is retried paid.

The classifier is deliberately deterministic: no model call, no hidden cost, and
every decision is auditable in `run.json` (`model`, `routing_reason`).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import statistics
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from swarm import budget
from swarm.spec_loader import load_spec_tasks

# Tokens that mark a step as "logic", not mechanics. Matched case-insensitively.
LOGIC_WORDS = (
    "implement",
    "refactor",
    "handle",
    "validate",
    "parse",
    "async",
    "await",
    "fetch",
    "api",
    "endpoint",
    "query",
    "schema",
    "migration",
    "migrate",
    "assert",
    "test",
    "error",
    "exception",
    "retry",
    "cache",
    "algorithm",
    "optimis",
    "optimiz",
    "type",
    "interface",
    "score",
    "route",
    "calc",
)
FRONTEND_SUFFIXES = (".svelte", ".ts", ".tsx", ".js", ".jsx", ".css", ".html")
from swarm import contract

FRONTEND_DIRS = contract.DEFAULT_FRONTEND_DIRS
EDIT_WORDS = ("edit", "update", "change", "modify", "fix", "adjust", "extend", "replace")
PATH_RE = re.compile(r"`([^`]+)`")


@dataclass(frozen=True)
class Route:
    kind: str  # "paid" | "local"
    reason: str


def _paths(step: str) -> list[str]:
    raw = PATH_RE.findall(step or "")
    out: list[str] = []
    for candidate in raw:
        value = candidate.strip()
        if not value or " " in value:
            continue
        if "/" in value or "." in value:
            out.append(value)
    return out


def classify_step(
    step: str,
    *,
    repo_root: Path | None = None,
    attempt: int = 1,
    task_brief: str = "",
    enabled: bool = True,
) -> Route:
    """Decide paid vs local for one micro-step.

    Non-trivial (paid) when any of: retry attempt, >1 file, an existing file is
    edited, a frontend (type-checked) type-checked path is touched, or the wording implies
    logic/tests/API/DB work. Trivial (local) only for a single *new* small file
    with mechanical wording.
    """
    if not enabled:
        return Route("paid", "routing disabled")
    if attempt > 1:
        return Route("paid", f"retry attempt {attempt}")
    text = f"{task_brief} {step}".lower()
    paths = _paths(step)
    if not paths:
        return Route("paid", "no file path in step")
    if len(paths) > 1:
        return Route("paid", f"{len(paths)} files")
    target = paths[0]
    if any(target.endswith(suffix) for suffix in FRONTEND_SUFFIXES):
        return Route("paid", "frontend (type-checked) type-checked file")
    if any(part in target for part in FRONTEND_DIRS):
        return Route("paid", "frontend path")
    if any(word in text for word in LOGIC_WORDS):
        return Route("paid", "logic/tests/API wording")
    if any(word in text for word in EDIT_WORDS):
        return Route("paid", "edits existing content")
    if repo_root is not None and (repo_root / target).exists():
        return Route("paid", "existing file")
    if not any(word in text for word in ("create", "add", "new file")):
        return Route("paid", "unclear intent")
    return Route("local", "new file, mechanical step")


def routing_enabled() -> bool:
    """Kill switch: `SWARM_LOCAL_FIRST=0` (or `SWARM_PAID_ALWAYS=1`) forces paid."""
    import os

    if os.getenv("SWARM_PAID_ALWAYS", "0") == "1":
        return False
    return os.getenv("SWARM_LOCAL_FIRST", "1") == "1"


@dataclass(frozen=True)
class Row:
    profile: str
    model: str
    samples: int
    green: int
    cost_per_green: float | None
    p50_seconds: float | None

    @property
    def green_rate(self) -> float:
        return self.green / self.samples if self.samples else 0.0


def _run_dirs(runs_dir: Path) -> list[Path]:
    try:
        return sorted(p for p in runs_dir.iterdir() if p.is_dir() and p.name[:1].isdigit())
    except OSError:
        return []


def _profile(repo_root: Path, run: dict[str, Any]) -> str:
    spec = str(run.get("spec") or "")
    task_id = str(run.get("task") or "")
    brief = ""
    try:
        _, tasks = load_spec_tasks(repo_root, spec, task_id)
        if tasks:
            brief = str(tasks[0].brief)
    except (OSError, SystemExit):
        pass
    return budget.task_profile(brief, spec)


def table(repo_root: Path | None = None, runs_dir: Path | None = None) -> list[Row]:
    """Deterministic profile × model table from run.json history."""
    root = Path(repo_root or contract.REPO_ROOT)
    runs = Path(runs_dir or contract.current(root).runs_path())
    buckets: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for run_dir in _run_dirs(runs):
        path = run_dir / "run.json"
        try:
            run = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        usage = run.get("usage") or {}
        implementer = (usage.get("by_role") or {}).get("implementer") or {}
        model = str(implementer.get("model") or "")
        if not model:
            models = usage.get("models") or []
            model = str(models[0]) if models else ""
        if not model:
            continue
        key = (_profile(root, run), model)
        buckets.setdefault(key, []).append(run)

    rows: list[Row] = []
    for (profile, model), runs in sorted(buckets.items()):
        greens = [r for r in runs if r.get("status") == "green"]
        raw_costs = [(r.get("usage") or {}).get("cost_usd") for r in greens]
        durations = [
            float((r.get("usage") or {}).get("duration_seconds") or 0.0) for r in runs
        ]
        priced = all(isinstance(c, (int, float)) for c in raw_costs)
        cost_per_green = (
            round(sum(float(c) for c in raw_costs) / len(greens), 6)
            if greens and priced
            else None
        )
        rows.append(
            Row(
                profile=profile,
                model=model,
                samples=len(runs),
                green=len(greens),
                cost_per_green=cost_per_green,
                p50_seconds=round(statistics.median(durations), 1) if durations else None,
            )
        )
    return rows


def _configured_implementer() -> str:
    return (
        os.getenv("SWARM_IMPLEMENTER_MODEL", "").strip()
        or os.getenv("SWARM_CODER_MODEL", "").strip()
    )


def decide(
    brief: str,
    spec_name: str = "",
    *,
    repo_root: Path | None = None,
    runs_dir: Path | None = None,
    configured: str | None = None,
    mode: str | None = None,
    min_samples: int = 3,
    green_threshold: float = 0.6,
) -> dict[str, Any]:
    """Choose (or observe) the implementer model for one task profile."""
    mode = (mode or os.getenv("SWARM_ROUTING", "observe")).strip().lower()
    if mode not in {"off", "observe", "auto"}:
        mode = "observe"
    configured = configured or _configured_implementer()
    profile = budget.task_profile(brief, spec_name)
    rows = [r for r in table(repo_root, runs_dir) if r.profile == profile]
    eligible = [
        r
        for r in rows
        if r.samples >= min_samples
        and r.green_rate >= green_threshold
        and r.cost_per_green is not None
    ]
    pick = min(eligible, key=lambda r: (r.cost_per_green, r.model)) if eligible else None
    would = pick.model if pick else configured
    chosen = configured if mode != "auto" else would
    if mode == "off":
        reason = "routing off"
    elif pick is None:
        reason = "cold_start"
    elif mode == "auto":
        reason = "measured"
    else:
        reason = "observe"
    return {
        "mode": mode,
        "profile": profile,
        "configured": configured,
        "chosen": chosen,
        "would_choose": would,
        "reason": reason,
        "min_samples": min_samples,
        "green_threshold": green_threshold,
        "rows": [asdict(r) | {"green_rate": round(r.green_rate, 3)} for r in rows],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hq route", description="measured model routing")
    parser.add_argument("--explain", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--profile", default="")
    parser.add_argument("--brief", default="")
    args = parser.parse_args(argv)
    rows = table()
    if args.profile:
        rows = [r for r in rows if r.profile == args.profile]
    decision = decide(
        args.brief,
        "",
        configured=_configured_implementer(),
        mode=os.getenv("SWARM_ROUTING", "observe"),
    )
    if args.json:
        print(json.dumps({"rows": [asdict(r) for r in rows], "next": decision}, indent=2))
        return 0
    print("profile              model                          samples green  $/green  p50 s")
    for r in rows:
        print(
            f"{r.profile:<20} {r.model:<30} {r.samples:>7} {r.green:>5} "
            f"{('-' if r.cost_per_green is None else f'{r.cost_per_green:.4f}'):>8} "
            f"{('-' if r.p50_seconds is None else f'{r.p50_seconds:.0f}'):>6}"
        )
    if args.explain:
        print(
            f"\nnext: profile={decision['profile']} mode={decision['mode']} "
            f"chosen={decision['chosen']} would={decision['would_choose']} "
            f"reason={decision['reason']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
