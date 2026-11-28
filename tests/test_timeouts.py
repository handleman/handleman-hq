"""Timeout economics tests (022 T3): fix calls get their own budget."""

from __future__ import annotations

from pathlib import Path

import swarm
from swarm import llms
from swarm.events import llm_failure_type


def test_fix_timeout_default_and_override(monkeypatch):
    monkeypatch.delenv("SWARM_LLM_FIX_TIMEOUT_SECONDS", raising=False)
    assert llms._fix_timeout() == 180
    monkeypatch.setenv("SWARM_LLM_FIX_TIMEOUT_SECONDS", "240")
    assert llms._fix_timeout() == 240
    monkeypatch.setenv("SWARM_LLM_FIX_TIMEOUT_SECONDS", "nonsense")
    assert llms._fix_timeout() == 180


def test_a_fix_call_gets_the_long_timeout_and_chat_does_not(monkeypatch):
    gate = "openrouter/nvidia/nemotron-3.5-super-vl:free"
    monkeypatch.setenv("SWARM_CODER_MODEL", gate)
    # 066: senior was left on whatever the ambient default was. conftest defaults it to
    # an `ollama/` model, which takes the Ollama override below, so this assertion only
    # ever passed where a foreign `.env` set SWARM_OLLAMA_TIMEOUT_SECONDS=180.
    monkeypatch.setenv("SWARM_SENIOR_MODEL", gate)
    monkeypatch.setenv("SWARM_LLM_TIMEOUT_SECONDS", "90")
    monkeypatch.setenv("SWARM_LLM_FIX_TIMEOUT_SECONDS", "180")
    monkeypatch.delenv("SWARM_OLLAMA_TIMEOUT_SECONDS", raising=False)
    assert llms.coder_llm().timeout == 90
    assert llms.coder_llm(fix=True).timeout == 180
    assert llms.senior_llm().timeout == 180


def test_ollama_models_take_the_ollama_timeout_not_the_fix_one(monkeypatch):
    """066: the `ollama/` branch (llms.py:386) ignores a caller-supplied timeout.

    Asserted rather than left to accident: a local model that answers in minutes needs
    its own budget, and that rule must not be visible only through a leaked `.env`.
    """
    monkeypatch.setenv("SWARM_SENIOR_MODEL", "ollama/qwen3.5:9b")
    monkeypatch.setenv("SWARM_LLM_FIX_TIMEOUT_SECONDS", "180")
    monkeypatch.delenv("SWARM_OLLAMA_TIMEOUT_SECONDS", raising=False)
    assert llms.senior_llm().timeout == 1800

    monkeypatch.setenv("SWARM_OLLAMA_TIMEOUT_SECONDS", "240")
    assert llms.senior_llm().timeout == 240


def test_a_timed_out_llm_call_is_its_own_event():
    assert llm_failure_type("Request timed out after 90s") == "llm_timeout"
    assert llm_failure_type("Timeout while reading response") == "llm_timeout"
    assert llm_failure_type("429 rate limit") == "llm_failed"


def test_retries_are_recorded_in_run_json():
    source = (Path(swarm.__file__).resolve().parent / "flow.py").read_text()
    assert "if attempt > 1:" in source
    assert "self.state.retries += 1" in source
    assert '"retries": self.state.retries' in source