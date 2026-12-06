"""Flake gate: run changed tests twice in fresh processes (067 AC-8).

A single pass cannot tell a real green from a test that passes intermittently.
`hq verify-flake --changed` finds the test files in the run delta, runs each
twice in a fresh process, and reports `flaky_test` when the exit codes differ.
The flow calls the same helper before a green is committed
(`SWARM_FLAKE_GATE=0` disables it).

E2E guidance (docs/testing.md): scope selectors with `data-testid`, freeze the
clock for TTL/quota cases, and never import a source module into the preview
bundle — the savedStore recall and quota failures were all three.
"""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path

TEST_SUFFIXES = (".py", ".ts", ".tsx", ".js", ".mjs", ".mts", ".cjs")
DISABLE_ENV = "SWARM_FLAKE_GATE"


@dataclass
class FlakeResult:
    path: str
    results: list[int] = field(default_factory=list)
    command: list[str] = field(default_factory=list)
    error: str = ""

    @property
    def flaky(self) -> bool:
        return bool(self.error) or (
            len(self.results) == 2 and self.results[0] != self.results[1]
        )


def is_test_path(path: str) -> bool:
    normalized = str(path).replace("\\", "/")
    if not normalized.endswith(TEST_SUFFIXES):
        return False
    name = normalized.rsplit("/", 1)[-1]
    return (
        normalized.startswith("tests/")
        or "/tests/" in normalized
        or name.startswith("test_")
        or ".spec." in name
        or ".test." in name
    )


def changed_test_files(changed: Iterable[str]) -> list[str]:
    return sorted({path for path in changed if is_test_path(path)})


def command_for(path: str, root: Path | str) -> list[str]:
    """The narrowest command that runs one changed test file.

    The package prefix and browser-spec root come from the target contract, not
    a hardcoded `frontend/` (065 AC-6).
    """
    from swarm import contract

    root = Path(root)
    current = contract.current()
    prefix = current.lock_dir or current.e2e_root or "."
    e2e_prefix = current.e2e_prefix() or "e2e"
    normalized = str(path).replace("\\", "/")
    if normalized.endswith(".py"):
        return [sys.executable, "-m", "pytest", normalized, "-q"]
    if ".spec." in normalized and (root / prefix).is_dir():
        return [
            "npm",
            "--prefix",
            prefix,
            "run",
            "test:e2e",
            "--",
            normalized.removeprefix(e2e_prefix + "/"),
        ]
    rel = normalized.removeprefix(prefix + "/")
    if (root / prefix).is_dir():
        return ["npm", "--prefix", prefix, "test", "--", "--run", rel]
    return ["npx", "vitest", "run", rel]


def run_twice(
    command: list[str],
    *,
    cwd: Path | str,
    timeout: int = 600,
    runner: Callable[[list[str], Path | str, int], int] | None = None,
) -> list[int]:
    """Two fresh-process runs; the caller compares the exit codes."""
    if runner is not None:
        return [runner(command, cwd, timeout), runner(command, cwd, timeout)]
    codes: list[int] = []
    for _ in range(2):
        try:
            codes.append(
                subprocess.run(
                    command,
                    cwd=str(cwd),
                    check=False,
                    timeout=timeout,
                    capture_output=True,
                    text=True,
                ).returncode
            )
        except (OSError, subprocess.SubprocessError):
            codes.append(127)
    return codes


def check_files(
    paths: Iterable[str],
    *,
    root: Path | str,
    runner: Callable[[list[str], Path | str, int], int] | None = None,
    timeout: int = 600,
) -> list[FlakeResult]:
    out: list[FlakeResult] = []
    for path in changed_test_files(paths):
        command = command_for(path, root)
        result = FlakeResult(path=path, command=command)
        result.results = run_twice(command, cwd=root, timeout=timeout, runner=runner)
        out.append(result)
    return out


def check_changed(
    root: Path | str,
    changed: Iterable[str],
    *,
    runner: Callable[[list[str], Path | str, int], int] | None = None,
    timeout: int = 600,
) -> list[FlakeResult]:
    return check_files(changed, root=root, runner=runner, timeout=timeout)


def main(argv: list[str] | None = None) -> int:
    import argparse

    from swarm.paths import REPO_ROOT

    parser = argparse.ArgumentParser(description="Run changed tests twice (067 AC-8).")
    parser.add_argument("--changed", action="store_true", help="use the git worktree delta")
    parser.add_argument("--run", default="", help="run one shell-free command twice")
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args(argv)

    if args.run:
        command = args.run.split()
        codes = run_twice(command, cwd=REPO_ROOT, timeout=args.timeout)
        print(f"verify-flake: {command} -> {codes}")
        if codes[0] != codes[1]:
            print(f"flaky_test: {command} ({codes[0]}/{codes[1]})")
            return 1
        return 0

    from swarm.paths import REPO_ROOT as root

    changed: list[str] = []
    try:
        completed = subprocess.run(
            ["git", "diff", "--name-only", "HEAD"],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
        changed += [line.strip() for line in completed.stdout.splitlines() if line.strip()]
        untracked = subprocess.run(
            ["git", "ls-files", "--others", "--exclude-standard"],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
        changed += [line.strip() for line in untracked.stdout.splitlines() if line.strip()]
    except (OSError, subprocess.SubprocessError):
        pass

    results = check_changed(root, changed, timeout=args.timeout)
    flaky = [result for result in results if result.flaky]
    for result in results:
        status = "FLAKY" if result.flaky else "ok"
        print(f"verify-flake: {result.path} -> {result.results} ({status})")
    if flaky:
        print(
            "flaky_test: " + ", ".join(result.path for result in flaky)
            + " — the two fresh-process runs disagreed"
        )
        return 1
    print(f"verify-flake: {len(results)} changed test file(s), all stable")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
