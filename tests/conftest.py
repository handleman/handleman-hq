"""Test defaults: clean checkouts have no `.env`, so provide non-secret placeholder models.

Real `.env` values (when present) always win; this only fills the gaps so tests
that build CrewAI LLM objects do not depend on a developer machine's keys.
"""

import os
import sys
from pathlib import Path

import pytest

_MODEL_DEFAULTS = {
    "SWARM_PLANNER_MODEL": "ollama/qwen3.5:9b",
    "SWARM_CODER_MODEL": "ollama/swarm-coder:latest",
    "SWARM_REVIEWER_MODEL": "ollama/swarm-qa:latest",
    "SWARM_SENIOR_MODEL": "ollama/qwen3.5:9b",
    "OLLAMA_BASE_URL": "http://localhost:11434",
    "SWARM_ALLOW_PAID": "0",
    # 075: policy tests set this explicitly; the mechanics tests run the
    # pre-policy commit path so they stay focused.
    "SWARM_RISK_APPROVAL": "0",
}
_KEY_DEFAULTS = {
    "OPENROUTER_API_KEY": "test-openrouter-key",
    "OPENCODE_API_KEY": "test-opencode-key",
}




_PROVIDER_KEYS = (
    "OPENROUTER_API_KEY",
    "OPENCODE_API_KEY",
    "OPENCODE_GO_API_KEY",
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "MAPBOX_TOKEN",
)


@pytest.fixture(autouse=True, scope="session")
def _hermetic_config():
    """066 AC-4: no ambient SWARM_* or provider key may leak into the suite."""
    saved: dict[str, str] = {}
    for key in list(os.environ):
        if key.startswith("SWARM_") or key in _PROVIDER_KEYS:
            saved[key] = os.environ.pop(key)
    yield
    os.environ.update(saved)


@pytest.fixture(autouse=True)
def _default_swarm_env(monkeypatch):
    for key, value in {**_MODEL_DEFAULTS, **_KEY_DEFAULTS}.items():
        if not os.environ.get(key):
            monkeypatch.setenv(key, value)


@pytest.fixture(autouse=True, scope="session")
def _venv_tools_on_path():
    """066 AC-2: a tool a test shells out to comes from this venv, not ambient PATH.

    `ruff` is declared in the `dev` extra, so it is guaranteed here. The suite used to
    pass only because the interpreter it happened to run under had `ruff` on PATH; from a
    clean venv `test_shell_allows_extended_readonly` failed on a missing binary.
    """
    bin_dir = str(Path(sys.executable).resolve().parent)
    previous = os.environ.get("PATH", "")
    os.environ["PATH"] = f"{bin_dir}{os.pathsep}{previous}" if previous else bin_dir
    yield
    os.environ["PATH"] = previous


_SPEC_MD = """# 020 harness efficiency

- **AC-2 — cache hints.** Prompt cache hints lower the cost of every step.
- **AC-3 — prompt size.** The prefix stays byte-identical across steps.
"""

_PLAN_MD = """# Plan

STEP 1: add `swarm/bench/corpus.py` with the replay cases.
STEP 2: wire the corpus into the bench entry point.
"""

_TASKS_MD = """# Tasks

- [x] T1 (AC-1): Add `swarm/bench/corpus.py`.
- [ ] T2 (AC-2, AC-3): Keep the prompt prefix stable.
"""


@pytest.fixture
def spec_repo(tmp_path, monkeypatch):
    """A repo root with product specs, for name/AC/plan resolution.

    The factory ships no `specs/product/` (those stay in the app repo), so tests
    that resolve a spec directory or read its AC/plan text need a fixture root.
    """
    root = tmp_path / "repo"
    for name in ("001-example-app", "020-harness-efficiency"):
        spec = root / "specs" / "product" / name
        spec.mkdir(parents=True)
        (spec / "spec.md").write_text(_SPEC_MD)
        (spec / "plan.md").write_text(_PLAN_MD)
        (spec / "tasks.md").write_text(_TASKS_MD)
    from swarm import flow, prompts

    monkeypatch.setattr(prompts, "REPO_ROOT", root, raising=False)
    monkeypatch.setattr(flow, "REPO_ROOT", root, raising=False)
    return root


APP_CONTRACT = """\
# The comfort-walking-router contract, used by tests that assert app behaviour.
specs_dir: specs/product
scope:
  - app/
  - frontend/
  - tests/
  - contracts/
  - requirements-dev.txt
  - requirements.txt
  - pyproject.toml
  - .gitignore
frontend_dirs: [app/, frontend/src/, frontend/lib/, frontend/]
e2e_root: frontend
e2e_dir: e2e
lock_dir: frontend
gates:
  - pytest -q
  - ruff check .
  - mypy app tests
  - npm --prefix frontend run check
  - npm --prefix frontend run lint
  - npm --prefix frontend test -- --run
  - npm --prefix frontend ci --dry-run
e2e: npm --prefix frontend run test:e2e
risk:
  profile: comfort-walking-router
  classes:
    1: [tests/, frontend/e2e/, e2e/]
    2: [app/, frontend/src/, frontend/lib/, contracts/]
    3: [swarm/, specs/, .github/, docker/, requirements, pyproject.toml, app/auth, auth, migrations, payments, secrets, infra]
gate_map:
  'app/**': [pytest -q, ruff check ., mypy app tests]
  'tests/**': [pytest -q, ruff check ., mypy app tests]
  'contracts/**': [pytest -q]
  'frontend/**': [npm --prefix frontend run check, npm --prefix frontend run lint, npm --prefix frontend test -- --run]
db:
  script: swarm/db.sh
python:
  venv: .venv
"""


@pytest.fixture
def app_contract(tmp_path, monkeypatch):
    """Point the contract at an app-shaped `swarm.yaml` (the app is a target repo).

    The factory's own defaults are generic (`src/`, `tests/`); tests that assert
    the comfort-walking-router's scope/gates/risk exercise its declared contract.
    """
    from swarm import contract

    root = tmp_path / "app-repo"
    root.mkdir()
    (root / "swarm.yaml").write_text(APP_CONTRACT)
    monkeypatch.setattr(contract, "REPO_ROOT", root)
    contract._cached.cache_clear()
    yield root
    contract._cached.cache_clear()