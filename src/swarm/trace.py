"""Spec traceability: D → REQ → task → check (spec 074).

New specs may declare `D-NN` decisions and `REQ-NN` requirements; tasks
reference the requirement IDs and the AC lines carry them. Old specs without
IDs are grandfathered: they produce no findings until their next edit.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

from swarm.drivers.acceptance import (
    load_checks,
    load_covered_by,
    load_not_applicable,
    parse_criteria,
)

DECISION_RE = re.compile(r"\bD-\d+\b")
REQ_RE = re.compile(r"\bREQ-\d+\b")
TASK_RE = re.compile(r"^- \[[ xX]\] (T\d+)\s*(?:\(([^)]*)\))?\s*:\s*(.*)$", re.MULTILINE)
CITATION_RE = re.compile(r"`([^`\s]+?)(?::(\d+))?`")


@dataclass(frozen=True)
class Row:
    decision: str = ""
    requirement: str = ""
    tasks: list[str] = field(default_factory=list)
    acs: list[str] = field(default_factory=list)
    checks: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Finding:
    code: str
    detail: str
    severity: str = "error"


def _spec_text(spec_dir: Path) -> str:
    try:
        return (spec_dir / "spec.md").read_text(encoding="utf-8")
    except OSError:
        return ""


def _task_text(spec_dir: Path) -> str:
    try:
        return (spec_dir / "tasks.md").read_text(encoding="utf-8")
    except OSError:
        return ""


def _has_trace(spec_dir: Path) -> bool:
    text = _spec_text(spec_dir)
    return bool(DECISION_RE.search(text) or REQ_RE.search(text))


def build(spec_dir: Path) -> list[Row]:
    """The trace table; empty for a spec with no D/REQ IDs."""
    text = _spec_text(spec_dir)
    requirements = sorted(set(REQ_RE.findall(text)))
    tasks = _task_text(spec_dir)
    rows: dict[tuple[str, str], Row] = {}
    for req in requirements:
        task_ids = [
            m.group(1)
            for m in TASK_RE.finditer(tasks)
            if req in (m.group(2) or "") or req in (m.group(3) or "")
        ]
        acs = [
            criterion.id
            for criterion in parse_criteria(text)
            if req in f"{criterion.title} {criterion.text}"
        ]
        checks = sorted(
            {
                *[c.ac for c in load_checks(spec_dir) if c.ac in acs],
                *[ac for ac in load_covered_by(spec_dir) if ac in acs],
                *[ac for ac in load_not_applicable(spec_dir) if ac in acs],
            }
        )
        decision = ""
        for line in text.splitlines():
            if req in line and DECISION_RE.search(line):
                decision = DECISION_RE.search(line).group(0)  # type: ignore[union-attr]
                break
        rows[(decision, req)] = Row(
            decision=decision,
            requirement=req,
            tasks=task_ids,
            acs=acs,
            checks=checks,
        )
    return sorted(rows.values(), key=lambda row: (row.decision, row.requirement))


def _citations(spec_dir: Path, root: Path) -> list[Finding]:
    findings: list[Finding] = []
    text = _spec_text(spec_dir) + "\n" + _task_text(spec_dir)
    for raw, line in CITATION_RE.findall(text):
        if "/" not in raw and "." not in raw:
            continue
        target = (root / raw).resolve()
        if not target.exists():
            findings.append(
                Finding("spec_citation_missing", f"{raw} does not exist")
            )
        elif line:
            try:
                count = len(target.read_text(encoding="utf-8").splitlines())
            except OSError:
                count = 0
            if int(line) > max(count, 1):
                findings.append(
                    Finding(
                        "spec_citation_missing",
                        f"{raw}:{line} is past the end ({count} lines)",
                    )
                )
    return findings


def validate(spec_dir: Path, *, root: Path) -> list[Finding]:
    """Findings for a traced spec; [] for a grandfathered spec."""
    if not _has_trace(spec_dir):
        return []
    text = _spec_text(spec_dir)
    decisions = sorted(set(DECISION_RE.findall(text)))
    requirements = sorted(set(REQ_RE.findall(text)))
    findings: list[Finding] = []
    if decisions and not requirements:
        findings.append(Finding("trace_missing", "decisions have no REQ requirement"))
    rows = build(spec_dir)
    for req in requirements:
        row = next((r for r in rows if r.requirement == req), None)
        if row is None or not row.tasks:
            findings.append(Finding("trace_missing", f"{req} has no task"))
        if row is None or not row.acs:
            findings.append(Finding("trace_missing", f"{req} has no AC"))
        elif not row.checks:
            findings.append(Finding("trace_missing", f"{req} has no check"))
    findings.extend(_citations(spec_dir, root))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hq trace", description="spec traceability")
    parser.add_argument("--spec", required=True)
    parser.add_argument("--root", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    from swarm.spec_loader import resolve_spec_dir

    spec_dir = resolve_spec_dir(Path(args.root), args.spec)
    if spec_dir is None:
        print(f"spec not found: {args.spec}")
        return 2
    rows = build(spec_dir)
    findings = validate(spec_dir, root=Path(args.root))
    if args.json:
        print(json.dumps({"rows": [asdict(r) for r in rows], "findings": [asdict(f) for f in findings]}, indent=2))
        return 1 if any(f.severity == "error" for f in findings) else 0
    print("decision  requirement  tasks        ACs          checks")
    for row in rows:
        print(
            f"{row.decision or '-':<9} {row.requirement:<12} "
            f"{','.join(row.tasks) or '-':<12} {','.join(row.acs) or '-':<12} "
            f"{','.join(row.checks) or '-'}"
        )
    for finding in findings:
        print(f"{finding.severity}: {finding.code}: {finding.detail}")
    return 1 if any(f.severity == "error" for f in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
