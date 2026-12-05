"""Task budget profiles (060): e2e/visual get 2x, coding 1x."""

from __future__ import annotations

from swarm.budget import profile_multiplier, resume_ready, scaled_caps, task_profile


def test_profiles_from_briefs_and_spec_names() -> None:
    assert task_profile("Add frontend/e2e/build-route.spec.ts") == "e2e"
    assert task_profile("Update Playwright coverage") == "e2e"
    assert task_profile("Capture a screenshot and compare it") == "visual"
    assert task_profile("Implement the map interaction") == "coding"
    assert task_profile("Implement the route", "040-google-maps-layout") == "visual"
    assert task_profile("Write the e2e spec for the design", "041-figma-redesign") == "e2e"


def test_multiplier_defaults_and_floor(monkeypatch) -> None:
    monkeypatch.delenv("SWARM_E2E_CAP_MULTIPLIER", raising=False)
    monkeypatch.delenv("SWARM_VISUAL_CAP_MULTIPLIER", raising=False)
    assert profile_multiplier("coding") == 1.0
    assert profile_multiplier("e2e") == 2.0
    assert profile_multiplier("visual") == 2.0
    monkeypatch.setenv("SWARM_E2E_CAP_MULTIPLIER", "0.5")
    assert profile_multiplier("e2e") == 1.0
    monkeypatch.setenv("SWARM_E2E_CAP_MULTIPLIER", "2.5")
    assert profile_multiplier("e2e") == 2.5


def test_all_six_caps_scale_together() -> None:
    caps = scaled_caps(
        tokens=4_000_000,
        cost=3.0,
        seconds=14_400,
        cost_task=3.0,
        seconds_task=3_600,
        wall=1_800,
        multiplier=2.0,
    )
    assert caps == {
        "tokens": 8_000_000,
        "cost": 6.0,
        "seconds": 28_800,
        "cost_task": 6.0,
        "seconds_task": 7_200,
        "wall": 3_600,
    }


def test_coding_multiplier_leaves_caps_alone() -> None:
    caps = scaled_caps(
        tokens=4_000_000,
        cost=3.0,
        seconds=14_400,
        cost_task=3.0,
        seconds_task=3_600,
        wall=1_800,
        multiplier=1.0,
    )
    assert caps["tokens"] == 4_000_000
    assert caps["cost_task"] == 3.0


def test_frontend_and_multi_file_profiles():
    assert task_profile("Update `frontend/src/App.svelte`") == "frontend"
    assert task_profile("Wire the component") == "frontend"
    brief = (
        "Touch `a.py`, `b.py` and `c.py` for AC-1, AC-2 and AC-3."
    )
    assert task_profile(brief) == "multi-file"
    assert task_profile("Touch `a.py` and `b.py` for AC-1 and AC-2") == "coding"


def test_frontend_and_multi_file_get_headroom(monkeypatch):
    assert profile_multiplier("frontend") == 1.5
    assert profile_multiplier("multi-file") == 2.0
    monkeypatch.setenv("SWARM_FRONTEND_CAP_MULTIPLIER", "1.8")
    monkeypatch.setenv("SWARM_MULTIFILE_CAP_MULTIPLIER", "2.5")
    assert profile_multiplier("frontend") == 1.8
    assert profile_multiplier("multi-file") == 2.5


def test_resume_ready_only_after_a_green_reviewed_delta():
    assert resume_ready(True, True, True) is True
    assert resume_ready(False, True, True) is False
    assert resume_ready(True, False, True) is False
    assert resume_ready(True, True, False) is False


def test_a_multi_line_brief_reaches_the_profile():
    brief = (
        "**Alternative API.** Add the selection.\n"
        "  Touch `app/main.py`, `contracts/route.json` and\n"
        "  `tests/test_route_alternatives.py`."
    )
    assert task_profile(brief) == "multi-file"
