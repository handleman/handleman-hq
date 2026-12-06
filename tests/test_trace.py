"""074: D -> REQ -> task -> check trace and citations."""

from __future__ import annotations

from pathlib import Path

from swarm import trace


def _spec(tmp_path: Path, spec: str, tasks: str, acceptance: str = "") -> Path:
    root = tmp_path / "repo"
    spec_dir = root / "specs" / "product" / "001-demo"
    spec_dir.mkdir(parents=True)
    (spec_dir / "spec.md").write_text(spec)
    (spec_dir / "tasks.md").write_text(tasks)
    (spec_dir / "acceptance.toml").write_text(acceptance)
    return spec_dir


def test_a_traced_spec_builds_the_chain(tmp_path: Path) -> None:
    spec_dir = _spec(
        tmp_path,
        "# Demo\n\nD-1: use the parser.\nREQ-1: parse input.\n\n"
        "- [ ] AC-1: REQ-1 parses the input.\n",
        "# Tasks\n\n- [ ] T1 (AC-1, REQ-1): implement parsing in `app/parse.py`.\n",
        '[[covered_by]]\nac = "AC-1"\ntest = "tests/test_parse.py"\n',
    )
    (spec_dir.parents[3] / "tests").mkdir()
    (spec_dir.parents[3] / "tests" / "test_parse.py").write_text("")
    (spec_dir.parents[3] / "app").mkdir()
    (spec_dir.parents[3] / "app" / "parse.py").write_text("")
    rows = trace.build(spec_dir)
    assert rows[0].requirement == "REQ-1"
    assert rows[0].tasks == ["T1"] and rows[0].checks == ["AC-1"]
    assert trace.validate(spec_dir, root=spec_dir.parents[3]) == []


def test_a_missing_task_or_check_is_reported(tmp_path: Path) -> None:
    spec_dir = _spec(
        tmp_path,
        "# Demo\n\nD-1: use the parser.\nREQ-1: parse input.\nREQ-2: validate input.\n\n"
        "- [ ] AC-1: REQ-1 parses the input.\n",
        "# Tasks\n\n- [ ] T1 (AC-1, REQ-1): implement parsing.\n",
        '[[covered_by]]\nac = "AC-1"\ntest = "tests/test_parse.py"\n',
    )
    findings = trace.validate(spec_dir, root=spec_dir.parents[3])
    assert any("REQ-2 has no task" in f.detail for f in findings)
    assert any("REQ-2 has no AC" in f.detail for f in findings)


def test_a_missing_citation_is_reported(tmp_path: Path) -> None:
    spec_dir = _spec(
        tmp_path,
        "# Demo\n\nD-1: see `app/missing.py:12`.\nREQ-1: parse input.\n\n"
        "- [ ] AC-1: REQ-1 parses.\n",
        "# Tasks\n\n- [ ] T1 (AC-1, REQ-1): implement.\n",
        '[[covered_by]]\nac = "AC-1"\ntest = "tests/test_parse.py"\n',
    )
    findings = trace.validate(spec_dir, root=spec_dir.parents[3])
    assert any(f.code == "spec_citation_missing" for f in findings)


def test_an_old_spec_is_grandfathered(tmp_path: Path) -> None:
    spec_dir = _spec(
        tmp_path,
        "# Old\n\n- [ ] AC-1: something.\n",
        "# Tasks\n\n- [ ] T1 (AC-1): do it.\n",
    )
    assert trace.build(spec_dir) == []
    assert trace.validate(spec_dir, root=spec_dir.parents[3]) == []
