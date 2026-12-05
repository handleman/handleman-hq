"""The report exposes manual completions and can gate a release on them (059)."""

from __future__ import annotations

from swarm import report
from swarm.done import DoneEntry


def test_report_prints_the_manual_share(monkeypatch, capsys):
    monkeypatch.setattr(report, "collect", list)
    monkeypatch.setattr(
        "swarm.done.done_entries",
        lambda: {
            "001-example-app/T1": DoneEntry(task_hash="a", manual=True, manual_reason="by hand"),
            "001-example-app/T2": DoneEntry(task_hash="b"),
        },
    )
    assert report.main([]) == 0
    out = capsys.readouterr().out
    assert "manual completions: 1/2" in out
    assert "001-example-app/T1" in out
    assert "by hand" in out


def test_fail_on_manual_is_a_release_gate(monkeypatch):
    monkeypatch.setattr(report, "collect", list)
    monkeypatch.setattr(
        "swarm.done.done_entries",
        lambda: {"001-example-app/T1": DoneEntry(task_hash="a", manual=True)},
    )
    assert report.main(["--fail-on-manual"]) == 1


def test_fail_on_manual_passes_when_none_are_manual(monkeypatch):
    monkeypatch.setattr(report, "collect", list)
    monkeypatch.setattr(
        "swarm.done.done_entries",
        lambda: {"001-example-app/T1": DoneEntry(task_hash="a")},
    )
    assert report.main(["--fail-on-manual"]) == 0


def test_report_groups_manual_reasons_and_pending_verification(monkeypatch, capsys):
    monkeypatch.setattr(report, "collect", list)
    monkeypatch.setattr(
        "swarm.done.done_entries",
        lambda: {
            "045/T6": DoneEntry(
                task_hash="a",
                manual=True,
                manual_reason="operator verification",
                manual_reason_code="verification",
            ),
            "045/T7": DoneEntry(
                task_hash="b",
                manual=True,
                manual_reason="cap",
                manual_reason_code="cap",
            ),
            "045/T8": DoneEntry(task_hash="c"),
        },
    )
    assert report.main([]) == 0
    out = capsys.readouterr().out
    assert "manual reasons: cap=1 verification=1" in out
    assert "manual_pending_verification: 1" in out
    assert "cap                cap" in out


def test_the_report_headlines_the_operator_rescue_rate(monkeypatch, capsys):
    monkeypatch.setattr(report, "collect", list)
    monkeypatch.setattr(
        "swarm.done.done_entries",
        lambda: {
            "045/T6": DoneEntry(task_hash="a", manual=True, manual_reason_code="verification"),
            "045/T7": DoneEntry(task_hash="b", manual=True, manual_reason_code="cap"),
            "045/T8": DoneEntry(task_hash="c"),
            "045/T9": DoneEntry(task_hash="d"),
        },
    )
    assert report.main([]) == 0
    out = capsys.readouterr().out
    assert "operator-rescue: 2/4 (50% by hand)" in out
    assert "manual reasons: cap=1 verification=1" in out


def test_report_splits_hard_rescue_from_verification(monkeypatch, capsys):
    monkeypatch.setattr(report, "collect", list)
    monkeypatch.setattr(
        "swarm.done.done_entries",
        lambda: {
            "046/T1": DoneEntry(task_hash="a", manual=True, manual_reason_code="cap"),
            "046/T2": DoneEntry(
                task_hash="b", manual=True, manual_reason_code="verification"
            ),
            "046/T3": DoneEntry(task_hash="c"),
        },
    )
    assert report.main([]) == 0
    out = capsys.readouterr().out
    assert "hard-rescue: 1/3 (33%) · verification: 1" in out
