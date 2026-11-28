"""068 AC-1: the public `hq` verbs, exercised as an operator types them.

The suite tested modules; `hq run --spec …` was still broken in 0.8.2 because
argparse's REMAINDER dropped leading options. These tests run the real CLI in a
subprocess against the working tree (`PYTHONPATH=src`), so a public-entry
regression fails here, not after a paid run.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "src"


def _run(args: list[str], target: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(SRC) + os.pathsep + env.get("PYTHONPATH", "")
    env["SWARM_TARGET"] = str(target)
    return subprocess.run(
        [sys.executable, "-m", "swarm.cli", *args],
        cwd=target,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
        env=env,
    )


def _target(tmp_path: Path) -> Path:
    (tmp_path / "swarm.yaml").write_text("specs_dir: specs/product\n")
    spec = tmp_path / "specs" / "product" / "001-demo"
    spec.mkdir(parents=True)
    (spec / "spec.md").write_text("# Demo\n\n- **AC-1 — works.** Body.\n")
    (spec / "acceptance.toml").write_text(
        '[[check]]\nac = "AC-1"\nkind = "exists"\nselector = "#map"\n'
    )
    (spec / "tasks.md").write_text("# Tasks\n")
    return tmp_path


def test_run_accepts_leading_options_and_help(tmp_path: Path) -> None:
    result = _run(
        ["run", "--spec", "001", "--task", "T1", "--verify-only", "--help"],
        _target(tmp_path),
    )
    assert result.returncode == 0, result.stderr
    assert "--verify-only" in result.stdout


def test_preflight_and_accept_help_are_reachable(tmp_path: Path) -> None:
    target = _target(tmp_path)
    for verb in ("preflight", "accept"):
        result = _run([verb, "--help"], target)
        assert result.returncode == 0, f"{verb}: {result.stderr}"
        assert "usage" in result.stdout.lower()


def test_spec_check_forwards_spec_and_runs_readiness(tmp_path: Path) -> None:
    result = _run(["spec-check", "--strict", "--spec", "001-demo"], _target(tmp_path))
    assert result.returncode == 0, result.stderr
    assert "spec-check: 0 error(s)" in result.stdout
    assert "ready" in result.stdout


def test_verify_flake_runs_the_command_twice(tmp_path: Path) -> None:
    command = f"{sys.executable} -c pass"
    result = _run(["verify-flake", "--run", command], _target(tmp_path))
    assert result.returncode == 0, result.stderr
    assert "verify-flake:" in result.stdout
    assert "[0, 0]" in result.stdout
