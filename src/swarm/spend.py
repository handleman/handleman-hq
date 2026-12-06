"""Rolling daily spend ledger (spec 075 AC-1).

The ledger is a small JSON file in the target's runs directory, so it survives
runs and process restarts. It is checked **before** a model call; a breach stops
the queue with `daily_budget` instead of spending first.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

LEDGER_NAME = "spend.json"
WINDOW_SECONDS = 24 * 60 * 60
DEFAULT_DAILY_BUDGET_USD = 25.0
ENV = "SWARM_DAILY_BUDGET_USD"


def budget(env: dict[str, str] | None = None) -> float:
    """Daily ceiling; 0 disables the check."""
    source = os.environ if env is None else env
    try:
        return max(0.0, float(source.get(ENV, str(DEFAULT_DAILY_BUDGET_USD))))
    except (TypeError, ValueError):
        return DEFAULT_DAILY_BUDGET_USD


def _path(runs_dir: Path | str) -> Path:
    return Path(runs_dir) / LEDGER_NAME


def _read(path: Path) -> list[dict[str, Any]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    rows = data.get("entries") if isinstance(data, dict) else data
    return [row for row in rows or [] if isinstance(row, dict)]


def _prune(rows: list[dict[str, Any]], now: float) -> list[dict[str, Any]]:
    cutoff = now - WINDOW_SECONDS
    return [row for row in rows if float(row.get("at") or 0) >= cutoff]


def spent(*, runs_dir: Path | str, now: float | None = None) -> float:
    now = time.time() if now is None else now
    rows = _prune(_read(_path(runs_dir)), now)
    return round(sum(float(row.get("cost") or 0) for row in rows), 6)


def record(
    cost: float | None,
    *,
    runs_dir: Path | str,
    now: float | None = None,
    task: str = "",
) -> None:
    """Append one known cost; unknown/zero costs are ignored."""
    if cost is None or cost <= 0:
        return
    now = time.time() if now is None else now
    path = _path(runs_dir)
    rows = _prune(_read(path), now)
    rows.append({"at": now, "cost": round(float(cost), 6), "task": task})
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"entries": rows}, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, path)


def note(
    *,
    runs_dir: Path | str,
    now: float | None = None,
    env: dict[str, str] | None = None,
) -> str:
    """Reason string when the rolling daily budget is already spent."""
    limit = budget(env)
    if limit <= 0:
        return ""
    used = spent(runs_dir=runs_dir, now=now)
    if used >= limit:
        return f"daily budget exceeded: ${used:.2f} >= ${limit:.2f} in 24h"
    return ""


def snapshot(
    *,
    runs_dir: Path | str,
    now: float | None = None,
    env: dict[str, str] | None = None,
) -> dict[str, Any]:
    return {
        "daily_budget_usd": budget(env),
        "spent_24h_usd": spent(runs_dir=runs_dir, now=now),
        "window_seconds": WINDOW_SECONDS,
    }
