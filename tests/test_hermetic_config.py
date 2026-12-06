"""066 AC-4: the factory suite cannot see config above the repo under test."""

from __future__ import annotations

from pathlib import Path


def test_parent_swarm_yaml_is_not_visible(tmp_path: Path, monkeypatch) -> None:
    from swarm import contract

    parent = tmp_path
    (parent / "swarm.yaml").write_text("specs_dir: evil-parent\nscope: [evil/]\n")
    repo = parent / "repo"
    repo.mkdir()

    monkeypatch.setattr(contract, "REPO_ROOT", repo)
    contract._cached.cache_clear()
    try:
        current = contract.current()
        assert current.specs_dir != "evil-parent"
        assert current.source == "defaults"
    finally:
        contract._cached.cache_clear()


def test_provider_keys_are_placeholders_not_ambient() -> None:
    import os

    # conftest deliberately sets non-secret placeholders; a real ambient key
    # must never survive into the suite.
    assert os.environ.get("OPENROUTER_API_KEY") in (None, "test-openrouter-key")
    assert os.environ.get("OPENCODE_API_KEY") in (None, "test-opencode-key")
    assert "SWARM_TARGET" not in os.environ
