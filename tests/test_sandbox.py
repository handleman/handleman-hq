"""075 AC-2: sandbox-required mode is fail-closed and reports the backend."""

from __future__ import annotations

import pytest

from swarm import sandbox


def test_off_by_default() -> None:
    assert sandbox.required(env={}) is False
    assert "off" in sandbox.note(env={})


def test_required_refuses_a_host_run() -> None:
    env = {"SWARM_SANDBOX_REQUIRED": "1"}
    assert sandbox.required(env) is True
    assert sandbox.inside(env) is False
    assert "REQUIRED" in sandbox.note(env)
    with pytest.raises(SystemExit):
        sandbox.enforce(env)


def test_inside_the_sandbox_passes() -> None:
    env = {"SWARM_SANDBOX_REQUIRED": "1", "SWARM_SANDBOX": "1"}
    assert sandbox.inside(env) is True
    assert sandbox.backend(env) == "docker"
    assert "docker" in sandbox.note(env)
