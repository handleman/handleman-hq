"""067 AC-8: changed tests run twice; a differing exit code is flaky_test."""

from __future__ import annotations

from swarm import cli, flake


def test_test_paths_are_recognized():
    assert flake.is_test_path("tests/test_flow.py")
    assert flake.is_test_path("src/app/tests/test_unit.py")
    assert flake.is_test_path("frontend/e2e/build-route.spec.ts")
    assert flake.is_test_path("frontend/src/lib/savedStore.test.ts")
    assert not flake.is_test_path("app/main.py")
    assert not flake.is_test_path("frontend/src/lib/savedStore.ts")


def test_only_changed_test_files_are_selected():
    changed = [
        "app/main.py",
        "tests/test_flow.py",
        "frontend/e2e/x.spec.ts",
        "frontend/src/lib/store.ts",
    ]
    assert flake.changed_test_files(changed) == [
        "frontend/e2e/x.spec.ts",
        "tests/test_flow.py",
    ]


def test_two_identical_runs_are_stable(tmp_path):
    calls: list[int] = []

    def runner(command, cwd, timeout):
        calls.append(1)
        return 0

    results = flake.check_files(["tests/test_x.py"], root=tmp_path, runner=runner)

    assert len(calls) == 2
    assert results[0].results == [0, 0]
    assert results[0].flaky is False


def test_a_disagreeing_run_is_flaky(tmp_path):
    codes = iter([0, 1])

    def runner(command, cwd, timeout):
        return next(codes)

    result = flake.check_files(
        ["tests/test_x.py"], root=tmp_path, runner=runner
    )[0]

    assert result.results == [0, 1]
    assert result.flaky is True


def test_commands_are_narrow(tmp_path):
    (tmp_path / "frontend").mkdir()
    assert flake.command_for("tests/test_x.py", tmp_path)[1:3] == ["-m", "pytest"]
    assert flake.command_for("frontend/e2e/x.spec.ts", tmp_path)[3:5] == ["run", "test:e2e"]
    assert flake.command_for("frontend/src/lib/x.test.ts", tmp_path)[3:5] == ["test", "--"]


def test_the_cli_forwards_verify_flake(monkeypatch):
    calls: list[tuple[str, list[str]]] = []

    def fake_forward(module: str, args: list[str], *, target=None) -> int:
        calls.append((module, list(args)))
        return 0

    monkeypatch.setattr(cli, "_forward", fake_forward)
    assert cli.main(["verify-flake", "--changed"]) == 0
    assert calls == [("swarm.flake", ["--changed"])]
