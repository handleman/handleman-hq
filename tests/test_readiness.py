"""067 AC-1: spec readiness — every AC has an oracle, every task names one."""

from __future__ import annotations

from pathlib import Path

from swarm import readiness


def _spec(
    root: Path,
    *,
    name: str = "001-demo",
    kind: str = "product",
    spec: str | None = None,
    acceptance: str | None = None,
    tasks: str = "",
) -> Path:
    (root / "swarm.yaml").write_text(f"specs_dir: specs/{kind}\n")
    spec_dir = root / "specs" / kind / name
    spec_dir.mkdir(parents=True)
    (spec_dir / "spec.md").write_text(
        spec
        or """# Demo

- [ ] AC-1: **First.** It works.
- [ ] AC-2: **Second.** It still works.
"""
    )
    if acceptance is not None:
        (spec_dir / "acceptance.toml").write_text(acceptance)
    (spec_dir / "tasks.md").write_text(tasks or "# Tasks\n")
    return spec_dir


def _codes(issues: list[readiness.Issue]) -> set[str]:
    return {issue.code for issue in issues}


def test_ready_spec_has_no_issues(tmp_path: Path) -> None:
    _spec(
        tmp_path,
        acceptance='[[check]]\nac = "AC-1"\nkind = "exists"\nselector = "#map"\n\n'
        '[[not_applicable]]\nac = "AC-2"\nnote = "unit tested"\n',
        tasks="- [ ] T1 (AC-1): Wire it in `src/app.py`; verify with `pytest -q`.\n",
    )

    assert readiness.readiness_problems(tmp_path) == []


def test_missing_ac_oracle_is_an_error(tmp_path: Path) -> None:
    _spec(
        tmp_path,
        acceptance='[[check]]\nac = "AC-1"\nkind = "exists"\nselector = "#map"\n',
    )

    issues = readiness.readiness_problems(tmp_path)

    assert [(issue.code, issue.severity) for issue in issues] == [
        ("missing_oracle", "error")
    ]
    assert "AC-2" in issues[0].detail


def test_task_without_oracle_warns_and_strict_fails(tmp_path: Path) -> None:
    _spec(
        tmp_path,
        acceptance='[[check]]\nac = "AC-1"\nkind = "exists"\nselector = "#map"\n\n'
        '[[check]]\nac = "AC-2"\nkind = "exists"\nselector = "#map"\n',
        tasks="- [ ] T1 (AC-1): Make it nicer.\n",
    )

    lax = readiness.readiness_problems(tmp_path)
    assert [(issue.code, issue.severity) for issue in lax] == [
        ("task_no_oracle", "warning")
    ]

    strict = readiness.readiness_problems(tmp_path, strict_tasks=True)
    assert [(issue.code, issue.severity) for issue in strict] == [
        ("task_no_oracle", "error")
    ]


def test_archive_specs_dir_is_rejected(tmp_path: Path) -> None:
    _spec(tmp_path, kind="archive")

    issues = readiness.readiness_problems(tmp_path)

    assert _codes(issues) == {"specs_dir_archive"}
    assert issues[0].severity == "error"


def test_nested_archive_is_rejected(tmp_path: Path) -> None:
    _spec(tmp_path)
    (tmp_path / "specs" / "product" / "archive").mkdir()

    issues = readiness.readiness_problems(tmp_path)

    assert "nested_archive" in _codes(issues)


def test_covered_by_missing_file_is_an_error(tmp_path: Path) -> None:
    _spec(
        tmp_path,
        acceptance='[[covered_by]]\nac = "AC-1"\ntest = "e2e/missing.spec.ts"\n\n'
        '[[not_applicable]]\nac = "AC-2"\nnote = "unit"\n',
    )

    issues = readiness.readiness_problems(tmp_path)

    assert _codes(issues) == {"covered_by_missing"}


def test_harness_specs_are_not_required_to_have_acceptance(tmp_path: Path) -> None:
    _spec(
        tmp_path,
        kind="harness",
        tasks="- [ ] T1 (AC-1): Add `src/swarm/thing.py`; test in `tests/test_thing.py`.\n",
    )

    assert readiness.readiness_problems(tmp_path) == []


def test_grandfathered_no_acs_is_a_warning(tmp_path: Path) -> None:
    _spec(tmp_path, spec="# Old\n\nNothing to see.\n")

    issues = readiness.readiness_problems(tmp_path)

    assert [(issue.code, issue.severity) for issue in issues] == [
        ("no_acs", "warning")
    ]


def test_an_oversized_task_is_a_warning(tmp_path: Path) -> None:
    _spec(
        tmp_path,
        acceptance='[[check]]\nac = "AC-1"\nkind = "exists"\nselector = "#map"\n\n'
        '[[check]]\nac = "AC-2"\nkind = "exists"\nselector = "#map"\n',
        tasks=(
            "- [ ] T1 (AC-1, AC-2): Touch `app/a.py`, `app/b.py`, `app/c.py` "
            "and `app/d.py`.\n"
        ),
    )

    issues = readiness.readiness_problems(tmp_path)

    assert any(issue.code == "task_oversized" for issue in issues)


def test_task_brief_may_not_name_a_run_artifact(tmp_path: Path) -> None:
    """080: a brief that names a path under the runs dir makes the delta guard
    demand that artifact be created (delta_incomplete). Reject it at readiness,
    before a paid run."""
    _spec(
        tmp_path,
        acceptance='[[covered_by]]\nac = "AC-1"\ntest = "tests/test_x.py"\n\n'
        '[[not_applicable]]\nac = "AC-2"\nnote = "n/a"\n',
        tasks=(
            "# Tasks\n\n"
            "- [ ] T1 (AC-1): Fix the config. Files: `frontend/vite.config.ts`.\n"
            "  Evidence: a copy at `harness/runs/20261206-170939-30738-5c15/"
            "reverted/x.test.ts` made the suite red; run `pytest -q`.\n"
        ),
    )
    (tmp_path / "swarm.yaml").write_text(
        "specs_dir: specs/product\nruns_dir: harness/runs\n"
    )
    issues = readiness.readiness_problems(tmp_path)
    assert "task_names_run_artifact" in _codes(issues)


def test_task_brief_without_run_paths_is_clean(tmp_path: Path) -> None:
    _spec(
        tmp_path,
        acceptance='[[covered_by]]\nac = "AC-1"\ntest = "tests/test_x.py"\n\n'
        '[[not_applicable]]\nac = "AC-2"\nnote = "n/a"\n',
        tasks=(
            "# Tasks\n\n"
            "- [ ] T1 (AC-1): Fix the config. Files: `frontend/vite.config.ts`.\n"
            "  Run `pytest -q`.\n"
        ),
    )
    issues = readiness.readiness_problems(tmp_path)
    assert "task_names_run_artifact" not in _codes(issues)
