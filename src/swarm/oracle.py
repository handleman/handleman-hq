"""Acceptance-oracle context for the auditor (067 AC-5).

The auditor used to see the task brief and the gate transcript, then guess
whether the task's own oracle ran. A green-gate round with no oracle call still
read as PASS. This module turns the spec's declarations into an explicit block
for the auditor and a deterministic post-check:

* ``check`` / ``live`` entries are release-level (the browser/acceptance pass);
  they are named, not required per task.
* ``covered_by`` names an e2e spec; a task whose ACs rely on it must have
  changed or executed that file.
* ``not_applicable`` is satisfied by its recorded note.
* Test paths named directly in the brief (``tests/…``, ``…/*.spec.ts``) must be
  in the delta or the gate transcript.

A PASS whose named oracle is missing becomes ``review_unsupported``.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from swarm.drivers.acceptance import (
    load_checks,
    load_covered_by,
    load_not_applicable,
)

_TEST_PATH_RE = re.compile(
    r"(?<![\w./-])((?:tests?|e2e)/[\w./-]+\.(?:py|ts|tsx|js|mjs)|"
    r"frontend/e2e/[\w./-]+\.(?:ts|tsx|js|mjs))"
)


def _live_acs(spec_dir: Path) -> dict[str, str]:
    path = spec_dir / "live.toml"
    if not path.exists():
        return {}
    try:
        import tomllib

        data = tomllib.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    return {
        str(raw.get("ac", "")).strip(): str(raw.get("note", "live check")).strip()
        for raw in data.get("check", []) or []
        if isinstance(raw, dict) and str(raw.get("ac", "")).strip()
    }


def declared(spec_dir: Path, ac_refs: list[str]) -> list[dict[str, str]]:
    """Every oracle attached to the task's ACs, in a stable order."""
    checks: dict[str, list[str]] = {}
    for check in load_checks(spec_dir):
        checks.setdefault(check.ac, []).append(check.kind)
    covered = load_covered_by(spec_dir)
    not_applicable = load_not_applicable(spec_dir)
    live = _live_acs(spec_dir)
    out: list[dict[str, str]] = []
    for ac in ac_refs:
        if ac in checks:
            out.append(
                {"ac": ac, "kind": "check", "target": ", ".join(checks[ac])}
            )
        if ac in covered:
            out.append({"ac": ac, "kind": "covered_by", "target": covered[ac]})
        if ac in live:
            out.append({"ac": ac, "kind": "live", "target": live[ac]})
        if ac in not_applicable:
            out.append(
                {"ac": ac, "kind": "not_applicable", "target": not_applicable[ac]}
            )
    return out


def render(spec_dir: Path, ac_refs: list[str], brief: str = "", e2e: dict[str, Any] | None = None) -> str:
    """The auditor-facing block: declarations + the brief's named test paths."""
    lines = ["ACCEPTANCE ORACLE (declared by the spec):"]
    entries = declared(spec_dir, ac_refs)
    if not entries:
        lines.append("- (no acceptance.toml entry names these ACs)")
    for entry in entries:
        lines.append(
            f"- {entry['ac']}: {entry['kind']} — {entry['target'] or '(unnamed)'}"
        )
    brief_tests = sorted(set(_TEST_PATH_RE.findall(brief or "")))
    if brief_tests:
        lines.append("- named by the brief: " + ", ".join(brief_tests))
    if _e2e_current(e2e):
        lines.append(
            "- e2e: current recorded execution (exit 0) — satisfies a "
            "browser-spec oracle; do not demand a second run"
        )
    lines.append(
        "A PASS requires the per-task oracle above to have run; a current "
        "recorded e2e execution (exit 0) is that run for a browser-spec "
        "covered_by. check-only and live entries are release-level and do not "
        "need a per-task run."
    )
    return "\n".join(lines)


def _e2e_current(e2e: dict[str, Any] | None) -> bool:
    """A recorded browser run at the current delta that passed."""
    return bool(
        e2e
        and e2e.get("recorded")
        and e2e.get("current")
        and e2e.get("exit") == 0
    )


def _is_browser_spec(path: str) -> bool:
    """A Playwright-style e2e spec (not a unit test)."""
    return "/e2e/" in f"/{path}" or path.endswith(
        (".spec.ts", ".spec.tsx", ".spec.js", ".spec.mjs")
    )


def render_e2e(e2e: dict[str, Any] | None) -> str:
    """The recorded browser-suite execution, for the auditor's evidence block."""
    if not e2e or not e2e.get("required"):
        return ""
    if _e2e_current(e2e):
        argv = " ".join(str(part) for part in (e2e.get("argv") or []))
        lines = [
            "E2E EVIDENCE (recorded by the harness at this delta):",
            f"- argv: {argv or '(driver)'}",
            f"- exit: {e2e.get('exit')}",
            "- current: true",
        ]
        if e2e.get("at"):
            lines.append(f"- recorded_at: {e2e['at']}")
        return "\n".join(lines)
    note = e2e.get("note") or "no current browser-suite execution"
    return "E2E EVIDENCE (not current):\n- " + note


def unsupported_reason(
    brief: str,
    spec_dir: Path,
    ac_refs: list[str],
    changed: list[str],
    transcript: str,
    e2e: dict[str, Any] | None = None,
) -> str:
    """Return why a PASS is unsupported, or '' when the named oracle ran."""
    evidence = "\n".join([*changed, transcript or ""])
    e2e_ok = _e2e_current(e2e)

    def supported(test: str) -> bool:
        # A current green browser-suite run executes every e2e spec; the path
        # itself need not appear in the delta or the static gate transcript.
        if test in evidence:
            return True
        return e2e_ok and _is_browser_spec(test)

    missing: list[str] = []
    for entry in declared(spec_dir, ac_refs):
        if entry["kind"] != "covered_by":
            continue
        test = entry["target"]
        if test and not supported(test):
            missing.append(f"{entry['ac']} covered_by {test}")
    for test in sorted(set(_TEST_PATH_RE.findall(brief or ""))):
        if not supported(test):
            missing.append(f"brief oracle {test}")
    if not missing:
        return ""
    return "named oracle not executed: " + "; ".join(sorted(set(missing)))
