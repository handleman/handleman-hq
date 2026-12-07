"""Spec readiness: does every AC have an oracle, and does every task name one?

067 AC-1. The queue can only be as honest as the spec it reads. Before the first
model call, `hq spec-check` (and preflight) walks the target's `specs_dir` and
asks two questions per spec:

* does every AC in ``spec.md`` have a check, ``covered_by``, ``not_applicable``
  or live entry? A missing oracle is an error: nothing downstream can prove it.
* does every open task brief name the oracle (a test path, a command, an
  acceptance/live entry) it is expected to exercise? Historical specs with
  vague briefs are warnings; ``--strict`` turns them into errors.

It also refuses a ``specs_dir`` that *is* an archive or contains one, which is
the 063 failure mode (an archive path that the queue treats as work).
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from swarm import contract as _contract
from swarm.drivers.acceptance import (
    load_checks,
    load_covered_by,
    load_not_applicable,
    parse_criteria,
)
from swarm.spec_loader import AC_RE, spec_kind

ARCHIVE_NAMES = {"archive", "archived", "archive-old", "_archive"}

# Open-task blocks, continuation lines included: the brief wraps in real specs.
_OPEN_TASK_RE = re.compile(
    r"^- \[ \] (T\d+)\s*(\([^)]*\))?\s*:\s*(.*?)(?=^- \[[ xX]\] T\d+\b|\Z)",
    re.MULTILINE | re.DOTALL,
)


def _open_tasks(text: str) -> list[tuple[str, tuple[str, ...], str]]:
    out: list[tuple[str, tuple[str, ...], str]] = []
    for match in _OPEN_TASK_RE.finditer(text or ""):
        paren = match.group(2) or ""
        out.append((match.group(1), tuple(AC_RE.findall(paren)), match.group(3).strip()))
    return out

# A brief names its oracle if it mentions a test/acceptance path, a gate command
# or an acceptance entry. The check is deliberately generous: it is a lint for
# "the task never said how it would be proven", not an execution proof.
_ORACLE_RE = re.compile(
    r"`[^`]+`"
    r"|\b(?:tests?|frontend|src|app|e2e|specs?|\.github)/[\w./-]+"
    r"|acceptance\.toml|live\.toml|covered_by|not_applicable|acceptance pass",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Issue:
    """One readiness finding. `error` blocks, `warning` is grandfathered."""

    spec: str
    code: str
    detail: str
    severity: str = "error"

    def line(self) -> str:
        return f"{self.severity}: {self.spec}: {self.code}: {self.detail}"


def _is_archive(part: str) -> bool:
    return part.strip().lower() in ARCHIVE_NAMES


def _specs_dir(root: Path) -> Path:
    configured = Path(_contract.current(root).specs_dir)
    return configured if configured.is_absolute() else root / configured


def _live_acs(spec_dir: Path) -> set[str]:
    path = spec_dir / "live.toml"
    if not path.exists():
        return set()
    try:
        import tomllib

        data = tomllib.loads(path.read_text())
    except (OSError, ValueError):
        return set()
    return {
        str(raw.get("ac", "")).strip()
        for raw in data.get("check", []) or []
        if isinstance(raw, dict) and str(raw.get("ac", "")).strip()
    }


def _task_oracle(brief: str) -> bool:
    return bool(_ORACLE_RE.search(brief or ""))


def check_spec(
    spec_dir: Path,
    *,
    root: Path,
    kind: str = "product",
    strict_tasks: bool = False,
) -> list[Issue]:
    """Readiness issues for one spec directory."""
    name = spec_dir.name
    issues: list[Issue] = []
    spec_md = spec_dir / "spec.md"
    try:
        criteria = parse_criteria(spec_md.read_text())
    except OSError:
        return [Issue(name, "spec_missing", f"{spec_md} is missing")]
    try:
        open_tasks = _open_tasks((spec_dir / "tasks.md").read_text())
    except OSError:
        open_tasks = []
    if not criteria:
        issues.append(
            Issue(
                name,
                "no_acs",
                "spec.md declares no AC-n criteria",
                severity="error" if open_tasks else "warning",
            )
        )
        return issues

    ac_ids = {criterion.id for criterion in criteria}
    # Harness specs are proven by their tests, not a browser acceptance file;
    # AC-1's per-AC oracle rule is a product-spec rule.
    checked = {check.ac for check in load_checks(spec_dir)}
    covered = load_covered_by(spec_dir)
    not_applicable = load_not_applicable(spec_dir)
    live = _live_acs(spec_dir)
    declared = checked | set(covered) | set(not_applicable) | live

    if kind == "product":
        for ac in sorted(ac_ids - declared, key=lambda value: int(value.split("-")[1])):
            issues.append(
                Issue(
                    name,
                    "missing_oracle",
                    f"{ac} has no check, covered_by, not_applicable or live entry",
                )
            )

    for ac in sorted(set(covered) - ac_ids):
        issues.append(Issue(name, "unknown_ac", f"covered_by names {ac}, not in spec.md"))
    for ac in sorted((set(not_applicable) | live | checked) - ac_ids):
        issues.append(Issue(name, "unknown_ac", f"acceptance names {ac}, not in spec.md"))

    for ac, test in sorted(covered.items()):
        test_path = (root / test).resolve()
        if not test_path.is_file():
            issues.append(Issue(name, "covered_by_missing", f"{ac}: {test} not found"))

    from swarm import trace as _trace

    for finding in _trace.validate(spec_dir, root=root):
        issues.append(
            Issue(name, finding.code, finding.detail, severity=finding.severity)
        )

    for task_id, ac_refs, brief in open_tasks:
        for ac in ac_refs:
            if ac not in ac_ids:
                issues.append(
                    Issue(name, "task_unknown_ac", f"{task_id} references {ac}, not in spec.md")
                )
        if not ac_refs:
            issues.append(
                Issue(
                    name,
                    "task_no_ac",
                    f"{task_id} names no AC reference",
                    severity="error" if strict_tasks else "warning",
                )
            )
        if not _task_oracle(brief):
            issues.append(
                Issue(
                    name,
                    "task_no_oracle",
                    f"{task_id} names no test path, command or acceptance entry",
                    severity="error" if strict_tasks else "warning",
                )
            )
        from swarm.prompts import brief_paths

        files = {
            path for path in brief_paths(brief) if not path.startswith("specs/")
        }
        try:
            from swarm.contract import load as _load_contract

            runs_dir = _load_contract(root).runs_dir.strip("/")
        except (ImportError, OSError, AttributeError, TypeError, ValueError, KeyError, RuntimeError):
            runs_dir = ""
        if runs_dir:
            for path in sorted(files):
                if path == runs_dir or path.startswith(runs_dir + "/"):
                    issues.append(
                        Issue(
                            name,
                            "task_names_run_artifact",
                            f"{task_id} names {path} under the run directory; "
                            "describe the artifact instead of naming its path "
                            "(the delta guard would demand it be created)",
                            severity="error",
                        )
                    )
        if len(files) > 3 or len(ac_refs) > 2:
            issues.append(
                Issue(
                    name,
                    "task_oversized",
                    f"{task_id} names {len(files)} files and {len(ac_refs)} ACs; "
                    "split it before queuing",
                    severity="warning",
                )
            )
    return issues


def readiness_problems(root: Path, *, strict_tasks: bool = False) -> list[Issue]:
    """Every error/warning under the configured `specs_dir`."""
    root = root.resolve()
    specs_dir = _specs_dir(root)
    if not specs_dir.is_dir():
        return [
            Issue(
                specs_dir.name,
                "specs_dir_missing",
                f"{specs_dir} is not a directory (no queue specs yet)",
                severity="warning",
            )
        ]
    if any(_is_archive(part) for part in specs_dir.parts):
        return [
            Issue(
                specs_dir.name,
                "specs_dir_archive",
                f"{specs_dir} is an archive path; the queue must point at live specs",
            )
        ]
    issues: list[Issue] = []
    children = sorted(path for path in specs_dir.iterdir() if path.is_dir())
    if any(_is_archive(path.name) for path in children):
        issues.append(
            Issue(
                specs_dir.name,
                "nested_archive",
                f"{specs_dir} contains an archive directory; move it outside the queue",
            )
        )
    for spec_dir in children:
        kind = spec_kind(root, spec_dir.name)
        issues.extend(
            check_spec(spec_dir, root=root, kind=kind, strict_tasks=strict_tasks)
        )
    return issues


def main(argv: list[str] | None = None) -> int:
    from swarm.paths import REPO_ROOT

    parser = argparse.ArgumentParser(description="Check spec/task oracle readiness (067 AC-1).")
    parser.add_argument("--strict", action="store_true", help="treat task-oracle warnings as errors")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--spec", default="", help="substring filter for one spec")
    args = parser.parse_args(argv)

    issues = readiness_problems(REPO_ROOT, strict_tasks=args.strict)
    if args.spec:
        issues = [issue for issue in issues if args.spec in issue.spec]
    if args.json:
        print(json.dumps([asdict(issue) for issue in issues], indent=1))
    else:
        for issue in issues:
            print(issue.line())
    errors = [issue for issue in issues if issue.severity == "error"]
    warnings = len(issues) - len(errors)
    if args.json:
        return 1 if errors else 0
    print(
        f"spec-check: {len(errors)} error(s), {warnings} warning(s)"
        + (" — not ready" if errors else " — ready")
    )
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
