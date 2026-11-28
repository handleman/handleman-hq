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
