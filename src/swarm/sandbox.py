"""Sandbox-required mode (spec 075 AC-2).

The validated backend is the whole-flow Docker sandbox (`sandbox.sh` +
`swarm-sandbox`). When required, a host run refuses; preflight reports the
backend and fails closed. The default is opt-in because a target's toolchain
(macOS venv, node_modules, Playwright browsers) must be validated in the image
first.
"""

from __future__ import annotations

import os
from pathlib import Path

ENV = "SWARM_SANDBOX_REQUIRED"
INSIDE_ENV = "SWARM_SANDBOX"


def required(env: dict[str, str] | None = None) -> bool:
    source = os.environ if env is None else env
    return str(source.get(ENV, "0")).strip().lower() not in {"0", "false", "no", ""}


def inside(env: dict[str, str] | None = None) -> bool:
    source = os.environ if env is None else env
    if str(source.get(INSIDE_ENV, "")).strip() == "1":
        return True
    return Path("/.dockerenv").is_file()


def backend(env: dict[str, str] | None = None) -> str:
    return "docker" if inside(env) else ""


def note(env: dict[str, str] | None = None) -> str:
    if not required(env):
        return "sandbox: off (SWARM_SANDBOX_REQUIRED=0)"
    if inside(env):
        return "sandbox: docker (whole-flow)"
    return (
        "sandbox: REQUIRED but not inside ./sandbox.sh — run it there or set "
        "SWARM_SANDBOX_REQUIRED=0"
    )


def enforce(env: dict[str, str] | None = None) -> None:
    if required(env) and not inside(env):
        raise SystemExit(note(env))
