"""076 AC-3: localization always; repo map behind SWARM_REPOMAP=1."""

from __future__ import annotations

from swarm import prompts, repomap
from swarm.spec_loader import SpecTask


def test_feedback_is_localized(spec_repo, monkeypatch) -> None:
    monkeypatch.setattr(prompts, "REPO_ROOT", spec_repo)
    task = SpecTask(id="T1", ac_refs=("AC-1",), brief="Add `app/x.py`.")
    text = prompts.implementer_prompt(
        task, "001-example-app", feedback="FAILED tests/test_x.py::test_y - boom"
    )
    assert "Localized failure evidence" in text
    assert "tests/test_x.py" in text


def test_repo_map_is_behind_the_flag(spec_repo, monkeypatch) -> None:
    monkeypatch.setattr(prompts, "REPO_ROOT", spec_repo)
    monkeypatch.setattr(repomap, "render", lambda *a, **k: "app/x.py: x")
    task = SpecTask(id="T1", ac_refs=("AC-1",), brief="Add `app/x.py`.")
    monkeypatch.setenv("SWARM_REPOMAP", "0")
    assert "Repository map" not in prompts.implementer_prompt(task, "001-example-app")
    monkeypatch.setenv("SWARM_REPOMAP", "1")
    assert "app/x.py: x" in prompts.implementer_prompt(task, "001-example-app")
