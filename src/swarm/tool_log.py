"""File-tool telemetry for one run (067 AC-2).

The harness used to judge a round by its final answer. Two runs (042-T2, 045-T2)
read for 20–60 calls, claimed the files were landed, and left an empty delta. A
run record that says only "no change" cannot explain why, so the file tools now
append one line per call to `<run>/tool_log.jsonl`:

    {"agent": "implementer", "tool": "Repo Edit", "path": "app/x.py",
     "ok": false, "write": true, "chars": 0, "ts": "..."}

Only path/outcome/size are recorded — never file contents or secrets. The flow
also snapshots `read_calls` / `write_calls` / `landed` per implementer round in
`run.json.rounds`.
"""

from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Any

_PATH: Path | None = None
_AGENT = ""
_LOCK = threading.Lock()
_ROUND: dict[str, int] = {
    "read_calls": 0,
    "write_calls": 0,
    "landed": 0,
    "blocked": 0,
    "read_chars": 0,
}
READ_BUDGET_ENV = "SWARM_ROUND_READ_CHARS"
DEFAULT_READ_BUDGET = 300_000
WRITER_ROLES = ("implementer", "coder", "senior", "test", "conflict", "stash")


def configure(run_dir: Path | str | None) -> None:
    """Point the log at one run directory (``None`` disables it)."""
    global _PATH, _AGENT
    with _LOCK:
        _PATH = Path(run_dir) / "tool_log.jsonl" if run_dir is not None else None
        _AGENT = ""
        _ROUND.update(read_calls=0, write_calls=0, landed=0, blocked=0, read_chars=0)


def path() -> Path | None:
    return _PATH


def set_agent(role: str) -> None:
    global _AGENT
    _AGENT = role or ""


def start_round() -> None:
    """Reset the per-round counters before a new implementer round."""
    with _LOCK:
        _ROUND.update(read_calls=0, write_calls=0, landed=0, blocked=0, read_chars=0)


def counts() -> dict[str, int]:
    with _LOCK:
        return {key: value for key, value in _ROUND.items() if key != "read_chars"}


def read_chars() -> int:
    with _LOCK:
        return _ROUND["read_chars"]


def read_budget(env: Any = None) -> int:
    """Per-round read-char budget; 0 disables it."""
    source = env if env is not None else os.environ
    try:
        return max(0, int(str(source.get(READ_BUDGET_ENV, DEFAULT_READ_BUDGET))))
    except (TypeError, ValueError):
        return DEFAULT_READ_BUDGET


def read_blocked() -> bool:
    """True when a writer role has spent this round's read budget."""
    if not _AGENT.startswith(WRITER_ROLES):
        return False
    limit = read_budget()
    if limit <= 0:
        return False
    with _LOCK:
        return _ROUND["read_chars"] >= limit


def record(
    tool: str,
    target: str,
    ok: bool,
    chars: int = 0,
    *,
    write: bool = False,
) -> None:
    """Append one call. Never raises: telemetry must not fail a run."""
    with _LOCK:
        if write:
            _ROUND["write_calls"] += 1
            if ok:
                _ROUND["landed"] += 1
        else:
            _ROUND["read_calls"] += 1
            _ROUND["read_chars"] += max(0, int(chars))
        if not ok:
            _ROUND["blocked"] += 1
        log_path = _PATH
        agent = _AGENT
    if log_path is None:
        return
    entry: dict[str, Any] = {
        "agent": agent,
        "tool": tool,
        "path": str(target)[:500],
        "ok": bool(ok),
        "write": bool(write),
        "chars": int(chars),
        "ts": round(time.time(), 3),
    }
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(entry, sort_keys=True) + "\n")
    except OSError:
        pass
