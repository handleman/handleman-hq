"""`hq` — the factory entry point (048 AC-3).

Thin by design: every command is the module the app already ran by hand, with
`SWARM_TARGET` set to the directory `hq` was invoked in (so the core reads the
app's `swarm.yaml`, specs and gates from there, never from the factory).

    hq init                 write a starter swarm.yaml in this repo
    hq run [--spec S --task T]...
    hq preflight            validate models/keys/catalogues/venvs
    hq report               the ledger dashboard
    hq bench ...            the replay benchmark
    hq up / stop / dash     supervise / stop / dashboard the queue
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version
from pathlib import Path


def _version() -> str:
    try:
        return _dist_version("handleman-hq")
    except PackageNotFoundError:
        return "0.2.0"


def _forward(module: str, args: list[str], *, target: Path | None = None) -> int:
    env = dict(os.environ)
    if target is not None:
        env["SWARM_TARGET"] = str(target.resolve())
    return subprocess.call([sys.executable, "-m", module, *args], env=env)


_STARTER = """\
# swarm.yaml — what the harness needs to know about this repo (048 AC-4).
specs_dir: specs/product
scope:
  - src/
  - tests/
gates:
  - pytest -q
  - ruff check .
e2e:
  command: npm run test:e2e
risk:
  profile: my-app
db:
  script: scripts/db.sh
python:
  venv: .venv
"""


def _init(target: Path) -> int:
    path = target / "swarm.yaml"
    if path.exists():
        print(f"{path} already exists — left untouched")
        return 0
    path.write_text(_STARTER)
    print(f"wrote {path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # 077: forwarding verbs own their flags. The parent argparse used to reject
    # an option after the verb (`hq preflight --probe-tools`) before the child
    # module saw it. Dispatch the verb first; keep the parser only for
    # --version/--help/init/up/stop/dash.
    forward = {
        "run": "swarm.flow",
        "preflight": "swarm.preflight",
        "accept": "swarm.drivers.acceptance",
        "verify-flake": "swarm.flake",
        "bench": "swarm.drivers.bench",
        "spec-check": "swarm.readiness",
        "report": "swarm.report",
        "route": "swarm.routing",
        "trace": "swarm.trace",
        "status": "swarm.lanes",
        "retrospect": "swarm.retro",
        "localize": "swarm.localize",
        "repomap": "swarm.repomap",
    }
    if argv and argv[0] in forward:
        return _forward(forward[argv[0]], argv[1:], target=Path.cwd())
    if argv[:1] in (["figma"], ["design"]):
        return _forward("swarm.design.cli", argv, target=Path.cwd())

    parser = argparse.ArgumentParser(prog="hq", description=__doc__)
    parser.add_argument("--version", action="store_true", help="print the harness version")
    sub = parser.add_subparsers(dest="command")
    run = sub.add_parser("run", help="run the queue (arguments pass to swarm.flow)")
    run.add_argument("rest", nargs=argparse.REMAINDER)
    for name, text in (
        ("preflight", "validate models/keys/venvs"),
        ("accept", "spec acceptance + live release gate (067)"),
        ("verify-flake", "run changed tests twice and report flaky_test (067)"),
        ("spec-check", "spec readiness: every AC/task names its oracle (067)"),
        ("report", "the ledger dashboard"),
        ("route", "measured model routing"),
        ("trace", "spec traceability"),
        ("status", "work-package lanes"),
        ("retrospect", "read-only retrospective"),
        ("localize", "failure localization"),
        ("repomap", "bounded repo map"),
        ("bench", "the replay benchmark"),
        ("figma", "Figma authorization and token status (057)"),
        ("design", "design cache, checks and brief (057)"),
    ):
        child = sub.add_parser(name, help=text)
        if name == "report":
            child.add_argument(
                "--fail-on-manual",
                action="store_true",
                help="exit 1 when a task was recorded by hand (release gate)",
            )
        if name == "spec-check":
            child.add_argument("--strict", action="store_true")
            child.add_argument("--json", action="store_true")
            child.add_argument("--spec", default="")
        if name == "accept":
            child.add_argument("--live", action="store_true")
            child.add_argument("--strict", action="store_true")
        child.add_argument("rest", nargs=argparse.REMAINDER)
    init = sub.add_parser("init", help="write a starter swarm.yaml")
    init.add_argument("rest", nargs=argparse.REMAINDER)
    for name, text in (
        ("up", "start the queue and attach the dashboard"),
        ("stop", "stop the running queue"),
        ("dash", "attach the dashboard"),
    ):
        sub.add_parser(name, help=text)

    # 067: `hq run` forwards its whole option list to swarm.flow. argparse's
    # REMAINDER does not reliably capture leading options (`hq run --spec 040`
    # failed with "unrecognized arguments"), so split the verb here.
    if argv[:1] == ["run"]:
        if "--help" in argv or "-h" in argv:
            return subprocess.call([sys.executable, "-m", "swarm.flow", "--help"])
        target = Path.cwd()
        return _forward("swarm.flow", argv[1:], target=target)
    if argv[:1] == ["accept"]:
        return _forward(
            "swarm.drivers.acceptance", argv[1:], target=Path.cwd()
        )
    if argv[:1] == ["verify-flake"]:
        return _forward("swarm.flake", argv[1:], target=Path.cwd())

    args = parser.parse_args(argv)
    if args.version or not args.command:
        print(f"hq {_version()}")
        return 0

    target = Path.cwd()
    if args.command == "init":
        return _init(target)
    if args.command == "run":
        return _forward("swarm.flow", args.rest, target=target)
    if args.command == "preflight":
        return _forward("swarm.preflight", args.rest, target=target)
    if args.command == "accept":
        rest = list(args.rest)
        if getattr(args, "live", False):
            rest.insert(0, "--live")
        if getattr(args, "strict", False):
            rest.insert(0, "--strict")
        return _forward("swarm.drivers.acceptance", rest, target=target)
    if args.command == "spec-check":
        rest = list(args.rest)
        if getattr(args, "strict", False):
            rest.insert(0, "--strict")
        if getattr(args, "json", False):
            rest.insert(0, "--json")
        if getattr(args, "spec", ""):
            rest += ["--spec", args.spec]
        return _forward("swarm.readiness", rest, target=target)
    if args.command == "report":
        rest = list(args.rest)
        if getattr(args, "fail_on_manual", False):
            rest.insert(0, "--fail-on-manual")
        return _forward("swarm.report", rest, target=target)
    if args.command == "bench":
        return _forward("swarm.drivers.bench", args.rest, target=target)
    if args.command in {"figma", "design"}:
        return _forward("swarm.design.cli", [args.command, *args.rest], target=target)
    script = target / "swarm" / f"{args.command}.sh"
    if not script.is_file():
        print(
            f"hq {args.command}: {script} not found — run `hq {args.command}` in the "
            "repo that owns the queue scripts",
            file=sys.stderr,
        )
        return 1
    return subprocess.call([str(script)], cwd=target)


if __name__ == "__main__":
    raise SystemExit(main())