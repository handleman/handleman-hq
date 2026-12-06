"""Deterministic failure localization (spec 076 AC-1).

Turns pytest/stack/tsc output into a bounded list of repo-relative files,
lines and symbols. No model, no network.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

_PYTEST_FAILED = re.compile(r"^FAILED\s+([^\s:]+)(?:::([^\s]+))?", re.MULTILINE)
_PYTEST_LOC = re.compile(r"^([^\s:]+\.py):(\d+):", re.MULTILINE)
_STACK = re.compile(r'File "([^"]+)", line (\d+), in (\S+)')
_TSC = re.compile(r"^(.+?\.(?:ts|tsx))\((\d+),(\d+)\):\s*error\s+(TS\d+)", re.MULTILINE)


@dataclass(frozen=True)
class Finding:
    path: str
    line: int = 0
    symbol: str = ""
    evidence: str = ""


def _rel(path: str, root: Path) -> str:
    try:
        return str(Path(path).resolve().relative_to(root.resolve()))
    except (OSError, ValueError):
        return path


def localize(text: str, *, root: Path | str = ".") -> list[Finding]:
    root = Path(root)
    found: dict[tuple[str, int, str], Finding] = {}
    for match in _PYTEST_FAILED.finditer(text or ""):
        path = _rel(match.group(1), root)
        symbol = match.group(2) or ""
        found[(path, 0, symbol)] = Finding(path, 0, symbol, "pytest FAILED")
    for match in _PYTEST_LOC.finditer(text or ""):
        path = _rel(match.group(1), root)
        line = int(match.group(2))
        found[(path, line, "")] = Finding(path, line, "", "pytest location")
    for match in _STACK.finditer(text or ""):
        path = _rel(match.group(1), root)
        line = int(match.group(2))
        found[(path, line, match.group(3))] = Finding(
            path, line, match.group(3), "stack frame"
        )
    for match in _TSC.finditer(text or ""):
        path = _rel(match.group(1), root)
        line = int(match.group(2))
        found[(path, line, match.group(4))] = Finding(
            path, line, match.group(4), "tsc diagnostic"
        )
    return sorted(found.values(), key=lambda f: (f.path, f.line, f.symbol))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hq localize", description="failure localization")
    parser.add_argument("--file", default="", help="read evidence from a file")
    parser.add_argument("--text", default="", help="inline evidence")
    parser.add_argument("--root", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    text = args.text
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8", errors="replace")
    findings = localize(text, root=args.root)
    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=2))
    else:
        for f in findings:
            print(f"{f.path}:{f.line} {f.symbol} ({f.evidence})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
