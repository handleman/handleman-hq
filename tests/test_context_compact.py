"""079: deterministic masking and a transcript-free handoff."""

from __future__ import annotations

from pathlib import Path

from swarm import context_compact as cc


def test_under_budget_is_unchanged(tmp_path: Path) -> None:
    messages = [cc.Message("tool", "short")]
    out, record = cc.mask(messages, tmp_path, keep_last=5, max_chars=1000)
    assert out == messages and record.enabled is False


def test_protected_and_last_are_kept_and_middle_is_masked(tmp_path: Path) -> None:
    messages = [
        cc.Message("system", "task", protected=True),
        cc.Message("tool", "old " + "x" * 500, tag="read"),
        cc.Message("tool", "recent"),
    ]
    out, record = cc.mask(messages, tmp_path, keep_last=1, max_chars=100)
    assert out[0].content == "task"
    assert out[1].content.startswith("[masked read:")
    assert out[-1].content == "recent"
    assert record.enabled and record.masked == 1
    assert (tmp_path / "context" / "obs-001.txt").read_text() == "old " + "x" * 500


def test_masking_is_deterministic(tmp_path: Path) -> None:
    messages = [cc.Message("tool", "old " + "x" * 500), cc.Message("tool", "recent")]
    first, _ = cc.mask(messages, tmp_path, keep_last=1, max_chars=100)
    second, _ = cc.mask(messages, tmp_path, keep_last=1, max_chars=100)
    assert [m.content for m in first] == [m.content for m in second]


def test_handoff_has_state_and_no_transcript(tmp_path: Path) -> None:
    text = cc.handoff(
        goal="fix the route",
        acs=["AC-1: route works"],
        changed=["app/main.py"],
        checks=["pytest -q exit=1"],
        failing="FAILED tests/test_route.py",
        next_step="fix the parser",
        run_dir=tmp_path,
    )
    assert "fix the route" in text and "AC-1" in text
    assert "FAILED tests/test_route.py" in text
    assert "assistant reasoning" not in text
    assert (tmp_path / "context" / "handoff.md").is_file()
