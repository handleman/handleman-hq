"""067 AC-2: file-tool telemetry and the v1 landing-pass switch."""

from __future__ import annotations

import json

from swarm import flow, tool_log


def test_tool_log_records_paths_outcomes_and_round_counts(tmp_path):
    tool_log.configure(tmp_path)
    tool_log.set_agent("implementer")
    tool_log.start_round()

    tool_log.record("Read a file's content", "app/x.py", True, chars=120)
    tool_log.record("Repo Edit", "app/x.py", False, write=True)
    tool_log.record("Repo Edit", "app/x.py", True, chars=42, write=True)
    tool_log.record("Repo Search", ".", True, chars=80)

    assert tool_log.counts() == {
        "read_calls": 2,
        "write_calls": 2,
        "landed": 1,
        "blocked": 1,
    }
    lines = [
        json.loads(line)
        for line in (tmp_path / "tool_log.jsonl").read_text().splitlines()
    ]
    assert len(lines) == 4
    assert lines[0]["agent"] == "implementer"
    assert lines[1]["write"] is True and lines[1]["ok"] is False
    assert lines[2]["chars"] == 42
    assert "content" not in lines[2]


def test_a_new_round_resets_the_counters(tmp_path):
    tool_log.configure(tmp_path)
    tool_log.record("Read a file's content", "app/x.py", True, chars=10)
    assert tool_log.counts()["read_calls"] == 1

    tool_log.start_round()

    assert tool_log.counts() == {
        "read_calls": 0,
        "write_calls": 0,
        "landed": 0,
        "blocked": 0,
    }


def test_configure_none_disables_the_file(tmp_path):
    tool_log.configure(tmp_path)
    tool_log.configure(None)
    tool_log.record("Repo Edit", "app/x.py", True, chars=5, write=True)

    assert not (tmp_path / "tool_log.jsonl").exists()


def test_the_v1_landing_pass_is_on_and_can_be_disabled():
    assert flow.guard_landing_pass({}) is True
    for value in ("0", "false", "off", "OFF"):
        assert flow.guard_landing_pass({"SWARM_LANDING_PASS": value}) is False


def test_read_budget_blocks_writers_and_resets(tmp_path, monkeypatch):
    monkeypatch.setenv("SWARM_ROUND_READ_CHARS", "100")
    tool_log.configure(tmp_path)
    tool_log.set_agent("implementer")
    tool_log.start_round()

    tool_log.record("Read a file's content", "app/x.py", True, chars=60)
    assert tool_log.read_blocked() is False
    tool_log.record("Read a file's content", "app/x.py", True, chars=50)
    assert tool_log.read_blocked() is True

    # The auditor needs the whole scenario and is not a writer role.
    tool_log.set_agent("auditor")
    assert tool_log.read_blocked() is False

    tool_log.set_agent("implementer")
    tool_log.start_round()
    assert tool_log.read_blocked() is False


def test_the_read_budget_can_be_disabled(tmp_path, monkeypatch):
    monkeypatch.setenv("SWARM_ROUND_READ_CHARS", "0")
    tool_log.configure(tmp_path)
    tool_log.set_agent("implementer")
    tool_log.start_round()
    tool_log.record("Read a file's content", "app/x.py", True, chars=10_000)

    assert tool_log.read_blocked() is False


def test_a_writer_read_tool_returns_a_short_block(tmp_path, monkeypatch):
    from swarm import tools_guarded

    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "x.py").write_text("x" * 10)
    monkeypatch.setattr(tools_guarded, "REPO_ROOT", tmp_path)
    monkeypatch.setenv("SWARM_ROUND_READ_CHARS", "1")
    tool_log.configure(tmp_path / "run")
    tool_log.set_agent("implementer")
    tool_log.start_round()
    tool = tools_guarded.TrimmedFileReadTool()

    first = tool._run(file_path="app/x.py")
    assert "read budget exhausted" not in first
    assert "read budget exhausted" in tool._run(file_path="app/x.py")
