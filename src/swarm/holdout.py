"""Behavioral holdouts (spec 073).

A spec may declare `<spec>/holdout.toml` scenarios the implementer never sees.
They run after the green gates; a declared scenario that is missing, stale or
failing blocks green. Holdouts are small, deterministic and hand-authored.

Schema (TOML):

    [[scenario]]
    name = "health"
    kind = "command"          # command | http | browser
    argv = ["python", "-c", "print('ok')"]
    timeout = 20
    expect_exit = 0
    expect_stdout = "ok"

    [[scenario]]
    name = "api"
    kind = "http"
    method = "GET"
    path = "/health"
    base_url = "http://127.0.0.1:8000"
    expect_status = 200
    expect_body = '"status"'

    [[scenario]]
    name = "browser"
    kind = "browser"
    command = ["npm", "--prefix", "frontend", "run", "test:e2e", "--", "e2e/x.spec.ts"]
    timeout = 120
    expect_exit = 0

A browser scenario delegates to the target's own browser command (the same
driver boundary as e2e/acceptance), so the factory never imports a browser.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python < 3.11
    tomllib = None  # type: ignore[assignment]

KINDS = ("command", "http", "browser")
DISABLE_ENV = "SWARM_HOLDOUT"


class HoldoutError(ValueError):
    """Invalid holdout.toml or an unsupported scenario."""


@dataclass(frozen=True)
class Scenario:
    name: str
    kind: str
    argv: list[str] = field(default_factory=list)
    command: list[str] = field(default_factory=list)
    timeout: float = 60.0
    expect_exit: int = 0
    expect_stdout: str = ""
    method: str = "GET"
    path: str = "/"
    base_url: str = "http://127.0.0.1:8000"
    body: str = ""
    expect_status: int = 200
    expect_body: str = ""


def load(spec_dir: Path | str) -> list[Scenario]:
    """Read and validate `<spec>/holdout.toml`; empty when absent."""
    path = Path(spec_dir) / "holdout.toml"
    if not path.is_file():
        return []
    if tomllib is None:  # pragma: no cover
        raise HoldoutError("holdout.toml needs Python 3.11+ (tomllib)")
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise HoldoutError(f"cannot read {path}: {exc}") from exc
    scenarios: list[Scenario] = []
    for raw in data.get("scenario", []) or []:
        if not isinstance(raw, dict):
            raise HoldoutError("each [[scenario]] must be a table")
        name = str(raw.get("name", "")).strip()
        kind = str(raw.get("kind", "")).strip()
        if not name:
            raise HoldoutError("scenario.name is required")
        if kind not in KINDS:
            raise HoldoutError(f"{name}: kind must be one of {', '.join(KINDS)}")
        argv = [str(part) for part in (raw.get("argv") or [])]
        command = [str(part) for part in (raw.get("command") or [])]
        if kind == "command" and not argv:
            raise HoldoutError(f"{name}: command scenario needs argv")
        if kind == "browser" and not command:
            raise HoldoutError(f"{name}: browser scenario needs command")
        scenarios.append(
            Scenario(
                name=name,
                kind=kind,
                argv=argv,
                command=command,
                timeout=float(raw.get("timeout", 60)),
                expect_exit=int(raw.get("expect_exit", 0)),
                expect_stdout=str(raw.get("expect_stdout", "")),
                method=str(raw.get("method", "GET")).upper(),
                path=str(raw.get("path", "/")),
                base_url=str(raw.get("base_url", "http://127.0.0.1:8000")).rstrip("/"),
                body=str(raw.get("body", "")),
                expect_status=int(raw.get("expect_status", 200)),
                expect_body=str(raw.get("expect_body", "")),
            )
        )
    return scenarios


def _run_command(argv: list[str], *, root: Path, timeout: float) -> dict[str, Any]:
    try:
        proc = subprocess.run(
            argv,
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return {
            "exit": proc.returncode,
            "stdout": proc.stdout[-4000:],
            "stderr": proc.stderr[-2000:],
        }
    except (OSError, subprocess.SubprocessError) as exc:
        return {"exit": 99, "stdout": "", "stderr": str(exc)}


def _run_http(scenario: Scenario) -> dict[str, Any]:
    url = scenario.base_url + scenario.path
    data = scenario.body.encode() if scenario.body else None
    request = urllib.request.Request(url, data=data, method=scenario.method)
    try:
        with urllib.request.urlopen(request, timeout=scenario.timeout) as response:
            body = response.read().decode("utf-8", errors="replace")
            return {"status": response.status, "body": body[-4000:]}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        return {"status": exc.code, "body": body[-4000:]}
    except (OSError, urllib.error.URLError) as exc:
        return {"status": 0, "body": str(exc)}


def run_scenario(
    scenario: Scenario,
    *,
    root: Path | str = ".",
    selftest: bool = False,
) -> dict[str, Any]:
    """Run one scenario; returns a record with `ok` and the observed result."""
    root = Path(root)
    if scenario.kind == "http":
        observed = _run_http(scenario)
        ok = (
            observed["status"] == scenario.expect_status
            and scenario.expect_body in observed["body"]
        )
    else:
        argv = scenario.command if scenario.kind == "browser" else scenario.argv
        observed = _run_command(argv, root=root, timeout=scenario.timeout)
        ok = (
            observed["exit"] == scenario.expect_exit
            and scenario.expect_stdout in observed["stdout"]
        )
    if selftest:
        # --selftest proves the oracle can fail: the scenario must NOT pass.
        ok = not ok
    return {"name": scenario.name, "kind": scenario.kind, "ok": ok, **observed}


def run_all(
    spec_dir: Path | str,
    *,
    root: Path | str = ".",
    selftest: bool = False,
    env: dict[str, str] | None = None,
) -> dict[str, Any]:
    import os

    source = os.environ if env is None else env
    if str(source.get(DISABLE_ENV, "1")).strip().lower() in {"0", "false", "no"}:
        return {"required": False, "executed": False, "disabled": True, "scenarios": []}
    scenarios = load(spec_dir)
    if not scenarios:
        return {"required": False, "executed": False, "scenarios": []}
    results = [run_scenario(s, root=root, selftest=selftest) for s in scenarios]
    failed = [r["name"] for r in results if not r["ok"]]
    return {
        "required": True,
        "executed": True,
        "selftest": selftest,
        "passed": not failed,
        "failed": failed,
        "scenarios": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hq holdout", description="behavioral holdouts")
    parser.add_argument("--spec", required=True)
    parser.add_argument("--root", default=".")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    from swarm.spec_loader import resolve_spec_dir

    spec_dir = resolve_spec_dir(Path(args.root), args.spec)
    if spec_dir is None:
        print(f"spec not found: {args.spec}", file=sys.stderr)
        return 2
    result = run_all(spec_dir, root=args.root, selftest=args.selftest)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for scenario in result["scenarios"]:
            print(f"{'PASS' if scenario['ok'] else 'FAIL'} {scenario['name']} ({scenario['kind']})")
    return 0 if result.get("passed") else 1


if __name__ == "__main__":
    raise SystemExit(main())
