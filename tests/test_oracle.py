"""067 AC-5: the auditor sees the acceptance oracle and a PASS must cite it."""

from __future__ import annotations

from pathlib import Path

from swarm import oracle


def _spec(tmp_path: Path, acceptance: str) -> Path:
    spec_dir = tmp_path / "specs" / "product" / "001-demo"
    spec_dir.mkdir(parents=True)
    (spec_dir / "acceptance.toml").write_text(acceptance)
    return spec_dir


def test_declared_oracles_are_rendered_for_the_auditor(tmp_path: Path) -> None:
    spec_dir = _spec(
        tmp_path,
        '[[covered_by]]\nac = "AC-1"\ntest = "frontend/e2e/x.spec.ts"\n\n'
        '[[not_applicable]]\nac = "AC-2"\nnote = "unit tested"\n\n'
        '[[check]]\nac = "AC-3"\nkind = "exists"\nselector = "#map"\n',
    )

    text = oracle.render(spec_dir, ["AC-1", "AC-2", "AC-3"], "Add `tests/test_x.py`.")

    assert "AC-1: covered_by — frontend/e2e/x.spec.ts" in text
    assert "AC-2: not_applicable — unit tested" in text
    assert "AC-3: check" in text
    assert "tests/test_x.py" in text


def test_a_missing_covered_by_is_unsupported(tmp_path: Path) -> None:
    spec_dir = _spec(
        tmp_path,
        '[[covered_by]]\nac = "AC-1"\ntest = "frontend/e2e/x.spec.ts"\n',
    )

    reason = oracle.unsupported_reason(
        "Wire the route.", spec_dir, ["AC-1"], changed=["app/main.py"], transcript="pytest -q"
    )

    assert "frontend/e2e/x.spec.ts" in reason


def test_a_run_or_changed_covered_by_is_supported(tmp_path: Path) -> None:
    spec_dir = _spec(
        tmp_path,
        '[[covered_by]]\nac = "AC-1"\ntest = "frontend/e2e/x.spec.ts"\n',
    )

    assert (
        oracle.unsupported_reason(
            "Wire the route.",
            spec_dir,
            ["AC-1"],
            changed=["frontend/e2e/x.spec.ts"],
            transcript="",
        )
        == ""
    )
    assert (
        oracle.unsupported_reason(
            "Wire the route.",
            spec_dir,
            ["AC-1"],
            changed=[],
            transcript="$ npm run test:e2e\nfrontend/e2e/x.spec.ts passed",
        )
        == ""
    )


def test_check_only_and_not_applicable_need_no_per_task_run(tmp_path: Path) -> None:
    spec_dir = _spec(
        tmp_path,
        '[[check]]\nac = "AC-1"\nkind = "exists"\nselector = "#map"\n\n'
        '[[not_applicable]]\nac = "AC-2"\nnote = "unit tested"\n',
    )

    assert oracle.unsupported_reason("Wire it.", spec_dir, ["AC-1", "AC-2"], [], "") == ""


def test_a_brief_named_test_must_appear(tmp_path: Path) -> None:
    spec_dir = _spec(tmp_path, "")

    assert "tests/test_x.py" in oracle.unsupported_reason(
        "Add `tests/test_x.py`.", spec_dir, [], changed=["app/x.py"], transcript=""
    )
    assert (
        oracle.unsupported_reason(
            "Add `tests/test_x.py`.", spec_dir, [], changed=[], transcript="pytest tests/test_x.py"
        )
        == ""
    )


# ---- 078: the recorded e2e execution is the browser oracle ----------------


def _e2e(**overrides: object) -> dict[str, object]:
    state: dict[str, object] = {
        "required": True,
        "recorded": True,
        "current": True,
        "exit": 0,
        "argv": ["npm", "--prefix", "frontend", "run", "test:e2e"],
        "at": "2026-12-06T15:49:53",
    }
    state.update(overrides)
    return state


def test_a_current_green_e2e_supports_a_browser_covered_by(tmp_path: Path) -> None:
    spec_dir = _spec(
        tmp_path,
        '[[covered_by]]\nac = "AC-1"\ntest = "frontend/e2e/x.spec.ts"\n',
    )

    assert (
        oracle.unsupported_reason(
            "Wire the route.",
            spec_dir,
            ["AC-1"],
            changed=["frontend/src/App.svelte"],
            transcript="pytest -q\nexit=0",
            e2e=_e2e(),
        )
        == ""
    )


def test_a_browser_spec_named_by_the_brief_is_supported_by_the_e2e(tmp_path: Path) -> None:
    spec_dir = _spec(tmp_path, "")

    assert (
        oracle.unsupported_reason(
            "Keep `frontend/e2e/x.spec.ts` green.",
            spec_dir,
            [],
            changed=["frontend/src/App.svelte"],
            transcript="pytest -q\nexit=0",
            e2e=_e2e(),
        )
        == ""
    )


def test_a_stale_or_missing_e2e_does_not_support_a_browser_oracle(tmp_path: Path) -> None:
    spec_dir = _spec(
        tmp_path,
        '[[covered_by]]\nac = "AC-1"\ntest = "frontend/e2e/x.spec.ts"\n',
    )

    for state in (_e2e(current=False), _e2e(recorded=False), _e2e(exit=1)):
        reason = oracle.unsupported_reason(
            "Wire the route.",
            spec_dir,
            ["AC-1"],
            changed=["frontend/src/App.svelte"],
            transcript="pytest -q\nexit=0",
            e2e=state,
        )
        assert "frontend/e2e/x.spec.ts" in reason


def test_a_unit_test_oracle_is_not_supported_by_an_e2e_run(tmp_path: Path) -> None:
    spec_dir = _spec(
        tmp_path,
        '[[covered_by]]\nac = "AC-1"\ntest = "tests/test_x.py"\n',
    )

    reason = oracle.unsupported_reason(
        "Wire the route.",
        spec_dir,
        ["AC-1"],
        changed=["frontend/src/App.svelte"],
        transcript="pytest -q\nexit=0",
        e2e=_e2e(),
    )
    assert "tests/test_x.py" in reason
    assert (
        oracle.unsupported_reason(
            "Wire the route.",
            spec_dir,
            ["AC-1"],
            changed=["tests/test_x.py"],
            transcript="",
            e2e=_e2e(),
        )
        == ""
    )


def test_render_names_the_current_e2e_execution(tmp_path: Path) -> None:
    spec_dir = _spec(
        tmp_path,
        '[[covered_by]]\nac = "AC-1"\ntest = "frontend/e2e/x.spec.ts"\n',
    )

    text = oracle.render(spec_dir, ["AC-1"], "Wire it.", e2e=_e2e())

    assert "current recorded execution (exit 0)" in text
    assert "do not demand a second run" in text


def test_render_e2e_shows_argv_exit_and_current() -> None:
    text = oracle.render_e2e(_e2e())

    assert "E2E EVIDENCE" in text
    assert "npm --prefix frontend run test:e2e" in text
    assert "exit: 0" in text
    assert "current: true" in text


def test_render_e2e_reports_a_stale_or_missing_run() -> None:
    assert "not current" in oracle.render_e2e(_e2e(current=False))
    assert "not current" in oracle.render_e2e(_e2e(recorded=False, note="stale"))
    assert oracle.render_e2e(None) == ""
    assert oracle.render_e2e({}) == ""
