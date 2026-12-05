"""070: the queue finishes a green, capped delta with a verify-only audit."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from swarm import flow


def _repo(tmp_path: Path) -> Path:
    (tmp_path / "swarm.yaml").write_text("specs_dir: specs/product\n")
    spec = tmp_path / "specs" / "product" / "001-demo"
    spec.mkdir(parents=True)
    (spec / "spec.md").write_text("# Demo\n\n- **AC-1 — works.** Body.\n")
    (spec / "plan.md").write_text("# Plan\n")
    (spec / "tasks.md").write_text("- [ ] T1 (AC-1): Add `app/x.py`.\n")
    return tmp_path


def test_a_green_cap_runs_the_verify_only_audit(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    monkeypatch.setattr(flow, "REPO_ROOT", repo)
    created: list[object] = []

    class FakeFlow:
        def __init__(self, spec, task_id, *, verify_only=False, **_kwargs):
            self.verify_only = verify_only
            self.state = SimpleNamespace(
                budget_note="",
                resume_ready=False,
                changed_files=["app/x.py"],
            )
            created.append(self)

        def kickoff(self):
            if not self.verify_only:
                self.state.budget_note = "task 001-demo/T1: cost budget exceeded"
                self.state.resume_ready = True
                return "budget_exhausted"
            return "green"

    monkeypatch.setattr(flow, "SwarmFlow", FakeFlow)
    yielded = list(flow.run_tasks("001-demo", "T1", single=True))

    assert len(yielded) == 1
    final_flow, status = yielded[0]
    assert status == "green"
    assert final_flow.verify_only is True
    assert len(created) == 2


def test_a_timed_out_gate_is_retried_once(tmp_path, monkeypatch):
    from swarm import tools_guarded

    monkeypatch.setattr(tools_guarded, "run_delta", lambda baseline: [])
    monkeypatch.setattr(
        tools_guarded.ShellTool, "_run", lambda self, command, **_kw: "exit=0"
    )
    responses = iter(
        [
            ({"pytest -q": 124, "scope": 0}, "timeout", []),
            ({"pytest -q": 0, "scope": 0}, "ok", []),
        ]
    )
    stub = SimpleNamespace(
        state=SimpleNamespace(gate_timeouts={}, evidence_note=""),
        run_dir=tmp_path,
        _baseline={},
        _revert_out_of_scope=lambda paths: [],
        _autofix_style=lambda gates, transcript: False,
        _evidence_hash=lambda: "h",
        _gate_evidence=lambda changed, **_kw: next(responses),
    )

    gates, _transcript, missing = flow.SwarmFlow._gates_or_evidence(stub, ["app/x.py"])

    assert gates["pytest -q"] == 0
    assert missing == []
    assert stub.state.gate_timeouts["first"] == {"pytest -q": 124}
    assert stub.state.gate_timeouts["retry"] == {"pytest -q": 0}
