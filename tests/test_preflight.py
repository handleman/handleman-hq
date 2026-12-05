from pathlib import Path

import pytest

from swarm import preflight
from swarm.preflight import check, is_free_model, model_id, provider


@pytest.fixture(autouse=True)
def _fake_repo(tmp_path, monkeypatch):
    """Clean checkouts have no project venvs; point the venv checks at a temp repo."""
    for rel in (".venv/bin/python", "swarm/.venv/bin/python"):
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("")
    monkeypatch.setattr(preflight, "REPO_ROOT", tmp_path)


LOCAL_ENV = {
    "SWARM_PLANNER_MODEL": "ollama/swarm-coder:latest",
    "SWARM_CODER_MODEL": "ollama/swarm-coder:latest",
    "SWARM_REVIEWER_MODEL": "ollama/swarm-qa:latest",
    "SWARM_SENIOR_MODEL": "ollama/swarm-qa:latest",
    "OLLAMA_BASE_URL": "http://localhost:11434",
    "SWARM_ALLOW_PAID": "0",
    "PATH": "/usr/bin:/bin",
}


def _tags(*names):
    def fetch(url, **_):
        assert url.endswith("/api/tags")
        return {"models": [{"name": n} for n in names]}

    return fetch


def _which(_binary, path=None):
    return f"/fake/{_binary}"


def _ok_env(**over):
    env = dict(LOCAL_ENV)
    env.update(over)
    return env


def test_local_config_passes():
    env = _ok_env()
    assert check(env, fetch=_tags("swarm-coder:latest", "swarm-qa:latest"), which=_which) == []


def test_missing_model_var_is_reported():
    env = _ok_env(SWARM_SENIOR_MODEL="")
    problems = check(env, fetch=_tags("swarm-coder:latest", "swarm-qa:latest"), which=_which)
    assert any(p.check == "SWARM_SENIOR_MODEL" for p in problems)


def test_verifier_model_is_optional_but_checked_when_set():
    """The verifier may inherit the senior model; a set id must still be valid."""
    base = _ok_env()
    fetch = _tags("swarm-coder:latest", "swarm-qa:latest")
    # Unset: documented default (senior model), no problem.
    assert check(base, fetch=fetch, which=_which) == []
    # Set to an unpulled Ollama model: reported.
    env = _ok_env(SWARM_VERIFIER_MODEL="ollama/missing-model:latest")
    problems = check(env, fetch=fetch, which=_which)
    assert any(p.check == "ollama" and "missing-model" in p.detail for p in problems)
    # Set to a paid cloud id with the guard on: reported.
    env = _ok_env(SWARM_VERIFIER_MODEL="openrouter/deepseek/deepseek-v4.1-flash")
    problems = check(env, offline=True, which=_which)
    assert any(p.check == "SWARM_VERIFIER_MODEL" for p in problems)


def test_whitespace_model_id_is_reported():
    env = _ok_env(SWARM_CODER_MODEL="ollama/swarm-coder:latest ")
    problems = check(env, fetch=_tags("swarm-coder:latest", "swarm-qa:latest"), which=_which)
    assert any("whitespace" in p.detail for p in problems)


def test_paid_model_blocked_without_allow_paid():
    env = _ok_env(SWARM_SENIOR_MODEL="openrouter/deepseek/deepseek-v4.1-flash")
    problems = check(env, offline=True, which=_which)
    assert any("paid model" in p.detail for p in problems)

    env["SWARM_ALLOW_PAID"] = "1"
    env["OPENROUTER_API_KEY"] = "test-key"
    assert check(env, offline=True, which=_which) == []


def test_missing_ollama_model_is_reported():
    problems = check(_ok_env(), fetch=_tags("swarm-coder:latest"), which=_which)
    assert any("not pulled" in p.detail and "swarm-qa" in p.detail for p in problems)


def test_unreachable_ollama_is_reported():
    def fetch(url, **_):
        raise OSError("connection refused")

    problems = check(_ok_env(), fetch=fetch, which=_which)
    assert any(p.check == "ollama" and "not reachable" in p.detail for p in problems)


def test_openrouter_model_must_exist():
    env = _ok_env(
        SWARM_PLANNER_MODEL="openrouter/nvidia/gone-model:free",
        SWARM_SENIOR_MODEL="openrouter/nvidia/known:free",
        OPENROUTER_API_KEY="test-key",
    )

    def fetch(url, **_):
        assert "openrouter.ai" in url
        return {"data": [{"id": "nvidia/known:free"}]}

    problems = check(env, fetch=fetch, which=_which)
    assert any(p.check == "SWARM_PLANNER_MODEL" and "not offered" in p.detail for p in problems)
    assert not any(p.check == "SWARM_SENIOR_MODEL" for p in problems)


def test_zen_role_requires_key():
    env = _ok_env(SWARM_REVIEWER_MODEL="zen/some-model-free")
    problems = check(env, offline=True, which=_which)
    assert any("OPENCODE_API_KEY" in p.detail for p in problems)


def test_offline_skips_provider_requests():
    def boom(url, **_):
        raise AssertionError("network should not be called")

    env = _ok_env(SWARM_PLANNER_MODEL="openrouter/nvidia/known:free", OPENROUTER_API_KEY="k")
    assert check(env, fetch=boom, which=_which, offline=True) == []


def test_missing_gate_binary_is_reported():
    def which(binary, path=None):
        return None if binary == "mypy" else f"/fake/{binary}"

    env = _ok_env()
    problems = check(env, fetch=_tags("swarm-coder:latest", "swarm-qa:latest"), which=which)
    assert any(p.check == "gates" and "mypy" in p.detail for p in problems)


@pytest.mark.parametrize(
    ("model", "prov", "mid"),
    [
        ("ollama/qwen3.5:9b", "ollama", "qwen3.5:9b"),
        ("zen/glm-5.3-flash", "zen", "glm-5.3-flash"),
        ("openrouter/nvidia/x:free", "openrouter", "nvidia/x:free"),
    ],
)
def test_provider_and_model_id(model, prov, mid):
    assert provider(model) == prov
    assert model_id(model) == mid


def test_free_model_detection_matches_guard():
    assert is_free_model("ollama/anything")
    assert is_free_model("openrouter/x:free")
    assert is_free_model("zen/some-free")
    assert is_free_model("openai/muse-spark-1.3-contributor-free")
    assert not is_free_model("zen/glm-5.3-flash")


def test_unmerged_worktree_blocks_a_run(monkeypatch):
    """A leftover conflicted stash pop must not reach the gates or a commit."""
    monkeypatch.setattr(preflight, "unmerged_paths", lambda repo_root=None: ["frontend/src/App.svelte"])
    problems = check(
        _ok_env(),
        fetch=_tags("swarm-coder:latest", "swarm-qa:latest"),
        which=_which,
    )
    tags = [p.check for p in problems]
    assert "worktree" in tags
    assert "App.svelte" in next(p.detail for p in problems if p.check == "worktree")


# ---------------------------------------------------------------------------
# T8 (AC-9): the factories are built exactly as the run builds them
# ---------------------------------------------------------------------------


def test_a_broken_factory_is_a_preflight_problem(monkeypatch):
    """A paid planner with allow_paid=False must fail here, not in the crew."""
    from swarm.preflight import factory_problems

    def paid_only():
        raise PermissionError("paid model requires SWARM_ALLOW_PAID=1")

    monkeypatch.setattr(preflight, "factories", lambda: {"planner": paid_only})
    problems = factory_problems()
    assert len(problems) == 1
    assert problems[0].check == "factory planner"
    assert "SWARM_ALLOW_PAID" in problems[0].detail


def test_every_factory_building_is_not_a_problem(monkeypatch):
    from swarm.preflight import factory_problems

    monkeypatch.setattr(
        preflight, "factories", lambda: {"coder": lambda: object(), "qa": lambda: object()}
    )
    assert factory_problems() == []


def test_the_role_list_matches_the_crews():
    names = {name for name, _ in preflight.ROLE_FACTORIES}
    assert names == {
        "planner",
        "coder",
        "reviewer",
        "senior",
        "verifier",
        "implementer",
        "auditor",
        "escalation",
    }
    assert set(preflight.factories()) == names


def test_a_walled_role_fails_the_probe(monkeypatch):
    from swarm.preflight import probe_roles

    def walled(_llm):
        raise RuntimeError("429 free-models-per-day")

    problems = probe_roles(roles={"coder": lambda: object()}, call=walled)
    assert len(problems) == 1
    assert problems[0].check == "probe coder"
    assert "free-models-per-day" in problems[0].detail


def test_a_healthy_role_passes_the_probe():
    from swarm.preflight import probe_roles

    assert probe_roles(roles={"coder": lambda: object()}, call=lambda _llm: "ok") == []


def test_the_probe_is_skipped_offline():
    from swarm.preflight import probe_roles

    def boom(_llm):  # pragma: no cover - must not run
        raise AssertionError("offline must not call a provider")

    assert probe_roles(offline=True, roles={"coder": lambda: object()}, call=boom) == []


def test_check_can_probe_the_real_factories(monkeypatch):
    """`check(probe_factories=True)` reports broken factories; default does not."""

    def boom():
        raise PermissionError("no key")

    monkeypatch.setattr(preflight, "factories", lambda: {"planner": boom})
    base = {"fetch": _tags("swarm-coder:latest", "swarm-qa:latest"), "which": _which}
    assert not any(p.check.startswith("factory") for p in check(_ok_env(), **base))
    problems = check(_ok_env(), probe_factories=True, **base)
    assert any(p.check == "factory planner" for p in problems)


def test_missing_playwright_blocks_preflight(monkeypatch, tmp_path):
    """026 AC-8: an e2e repo without the suite installed must not start."""
    (tmp_path / "frontend" / "e2e").mkdir(parents=True)
    (tmp_path / "frontend" / "playwright.config.ts").write_text("export default {}\n")
    monkeypatch.setattr(preflight, "REPO_ROOT", tmp_path)
    problems = check(
        _ok_env(), fetch=_tags("swarm-coder:latest", "swarm-qa:latest"), which=_which
    )
    assert any(p.check == "e2e" for p in problems)


def _fake_playwright(tmp_path, location: Path) -> Path:
    binary = tmp_path / "frontend" / "node_modules" / ".bin" / "playwright"
    binary.parent.mkdir(parents=True, exist_ok=True)
    binary.write_text(
        "#!/bin/sh\n"
        f"echo '  Install location:    {location}'\n"
        "echo '  Download url:        https://example.invalid/x.zip'\n"
    )
    binary.chmod(0o755)
    return binary


def test_missing_browser_binaries_fail_preflight(tmp_path):
    """026 AC-8: `npm install` does not download Chromium; a run would fail late."""
    _fake_playwright(tmp_path, tmp_path / "no-such-browsers" / "chromium-1")
    from swarm.drivers import e2e as e2e_suite

    problems = e2e_suite.browsers(tmp_path)
    assert len(problems) == 1
    assert "browsers are not installed" in problems[0]


def test_installed_browser_binaries_pass(tmp_path):
    installed = tmp_path / "ms-playwright" / "chromium-1"
    installed.mkdir(parents=True)
    _fake_playwright(tmp_path, installed)
    from swarm.drivers import e2e as e2e_suite

    assert e2e_suite.browsers(tmp_path) == []


def test_partially_installed_browsers_fail_preflight(tmp_path):
    """Chromium present but the headless shell missing is still unrunnable.

    2026-11-21: `any(exists)` passed while `chromium_headless_shell-1255` was
    absent, so all 12 e2e tests failed in 0 ms. Every install location must
    exist.
    """
    present = tmp_path / "ms-playwright" / "chromium-1"
    present.mkdir(parents=True)
    absent = tmp_path / "ms-playwright" / "chromium_headless_shell-1"
    binary = tmp_path / "frontend" / "node_modules" / ".bin" / "playwright"
    binary.parent.mkdir(parents=True, exist_ok=True)
    binary.write_text(
        "#!/bin/sh\n"
        f"echo '  Install location:    {present}'\n"
        f"echo '  Install location:    {absent}'\n"
    )
    binary.chmod(0o755)
    from swarm.drivers import e2e as e2e_suite

    problems = e2e_suite.browsers(tmp_path)
    assert len(problems) == 1
    assert "browsers are not installed" in problems[0]
    assert "chromium_headless_shell" in problems[0]


def test_no_playwright_binary_is_reported_once(tmp_path):
    """The missing binary is `available`'s problem, not two problems."""
    from swarm.drivers import e2e as e2e_suite

    problems = e2e_suite.available(tmp_path)
    assert any("playwright is missing" in p for p in problems)
    assert not any("browsers are not installed" in p for p in problems)


def test_opencode_go_is_its_own_provider(monkeypatch):
    assert preflight.provider("opencode-go/glm-5.3-flash") == "opencode-go"
    assert preflight.model_id("opencode-go/glm-5.3-flash") == "glm-5.3-flash"
    env = _ok_env(
        SWARM_CODER_MODEL="opencode-go/glm-5.3-flash",
        SWARM_ALLOW_PAID="1",
    )
    env.pop("OPENCODE_GO_API_KEY", None)
    env.pop("OPENCODE_API_KEY", None)
    problems = check(env, offline=True, which=_which)
    assert any("OPENCODE_GO_API_KEY" in p.detail for p in problems)

# ---- 055 T3/T4: registry validation + key-free probe ---------------------

PAID = {
    "SWARM_PLANNER_MODEL": "anthropic/claude-sonnet-5",
    "SWARM_CODER_MODEL": "anthropic/claude-sonnet-5",
    "SWARM_REVIEWER_MODEL": "anthropic/claude-sonnet-5",
    "SWARM_SENIOR_MODEL": "anthropic/claude-sonnet-5",
    "SWARM_ALLOW_PAID": "1",
    "ANTHROPIC_API_KEY": "sk-ant-test",
}


def _problems(env, **kw):
    return [str(p) for p in check(env=env, offline=True, which=_which, **kw)]


def test_an_unknown_prefix_is_named_with_the_valid_prefixes():
    env = _ok_env(SWARM_CODER_MODEL="mystery/model")
    problems = _problems(env)
    assert any("no known provider prefix" in p and "anthropic/" in p for p in problems)


def test_a_missing_provider_key_is_named():
    env = dict(PAID)
    env.pop("ANTHROPIC_API_KEY")
    assert any("set ANTHROPIC_API_KEY" in p for p in _problems(env))


def test_a_subscription_model_points_at_the_proxy():
    env = dict(PAID)
    env["SWARM_CODER_MODEL"] = "github_copilot/claude-sonnet-5"
    assert any("subscription" in p and "proxy" in p for p in _problems(env))


def test_a_base_url_must_be_http_or_https():
    env = dict(PAID, ANTHROPIC_API_BASE="ftp://llm.internal")
    assert any("must be an http(s) URL" in p for p in _problems(env))


def test_probe_classification_without_a_key():
    cases = {
        200: "reachable",
        401: "auth-required",
        403: "auth-required",
        404: "wrong-base",  # the probe URL ends in /models
        308: "wrong-base",
        503: "incident",
    }
    for code, expected in cases.items():
        verdict, _ = preflight.probe_provider(
            "anthropic", {}, status=lambda url, code=code: (code, "")
        )
        assert verdict == expected, code


def test_probe_reports_an_unreachable_provider():
    verdict, detail = preflight.probe_provider(
        "anthropic", {}, status=lambda url: (None, "timed out")
    )
    assert verdict == "unreachable" and "timed out" in detail


def test_probe_problems_only_on_real_faults():
    env = dict(LOCAL_ENV)  # ollama, no key
    # reachable local provider: no problem
    problems = [
        str(p)
        for p in check(
            env=env, offline=False, which=_which, probe=True,
            status=lambda url: (200, ""),
            fetch=_tags("swarm-coder:latest", "swarm-qa:latest"),
        )
    ]
    assert not any("probe" in p for p in problems)
    # unreachable: a problem naming the verdict
    problems = [
        str(p)
        for p in check(
            env=env, offline=True, which=_which, probe=True,
            status=lambda url: (None, "DNS failure"),
        )
    ]
    assert any("unreachable" in p and "DNS failure" in p for p in problems)


def test_a_401_probe_is_reachable_not_a_problem():
    """The probe never sends a key, so it cannot judge one; probe_roles does."""
    env = dict(PAID)
    problems = [
        str(p)
        for p in check(
            env=env, offline=True, which=_which, probe=True,
            status=lambda url: (401, ""),
        )
    ]
    assert not any("probe" in p for p in problems)


def test_a_vision_only_adapter_is_rejected_for_a_tool_role():
    """Gemini/Claude reject CrewAI strict tools; preflight must say so early."""
    env = {
        "SWARM_PLANNER_MODEL": "opencode-go/glm-5.3-flash",
        "SWARM_CODER_MODEL": "opencode-go/glm-5.3-flash",
        "SWARM_REVIEWER_MODEL": "opencode-go/qwen3.8-flash",
        "SWARM_SENIOR_MODEL": "opencode-go/deepseek-v4-pro",
        "SWARM_IMPLEMENTER_MODEL": "opencode-go/gemini-4-argon",
        "SWARM_AUDITOR_MODEL": "opencode-go/claude-haiku-5-5",
        "SWARM_ALLOW_PAID": "1",
        "OPENCODE_GO_API_KEY": "k",
    }
    problems = preflight.check(env, offline=True)
    checks = {p.check for p in problems}
    assert "SWARM_IMPLEMENTER_MODEL" in checks
    assert "SWARM_AUDITOR_MODEL" in checks

    env["SWARM_IMPLEMENTER_MODEL"] = "opencode-go/kimi-k2.7-code"
    env["SWARM_AUDITOR_MODEL"] = "opencode-go/qwen3.8-flash"
    problems = preflight.check(env, offline=True)
    assert not any(
        p.check in {"SWARM_IMPLEMENTER_MODEL", "SWARM_AUDITOR_MODEL"}
        for p in problems
    )


# --- 065 AC-1/AC-2/AC-3: the database line comes from the contract ----------


def _write_contract(root: Path, script: str | None) -> None:
    if script is None:
        (root / "swarm.yaml").write_text("specs_dir: specs/product\n")
    else:
        (root / "swarm.yaml").write_text(f"db:\n  script: {script}\n")


def test_database_note_reads_the_configured_script(tmp_path):
    (tmp_path / "harness").mkdir()
    script = tmp_path / "harness" / "db.sh"
    script.write_text("#!/bin/sh\necho up\n")
    script.chmod(0o755)
    _write_contract(tmp_path, "harness/db.sh")

    assert preflight.database_note() == "database: up"


def test_database_note_names_the_configured_path_when_missing(tmp_path):
    _write_contract(tmp_path, "harness/db.sh")

    # The bug this closes printed a hardcoded `swarm/db.sh` whatever the contract said.
    assert preflight.database_note() == "database: no harness/db.sh"


def test_database_note_without_a_configured_script(tmp_path):
    _write_contract(tmp_path, None)

    assert preflight.database_note() == "database: not configured (swarm.yaml db.script)"


def test_readiness_errors_block_a_run(monkeypatch):
    from swarm import readiness

    monkeypatch.setattr(
        readiness,
        "readiness_problems",
        lambda root, **_kw: [
            readiness.Issue("005-saved-routes", "missing_oracle", "AC-1 has no oracle")
        ],
    )
    problems = check(
        _ok_env(), fetch=_tags("swarm-coder:latest", "swarm-qa:latest"), which=_which
    )
    assert any(problem.check == "readiness" and "AC-1" in problem.detail for problem in problems)


def test_readiness_warnings_do_not_block_a_run(monkeypatch):
    from swarm import readiness

    monkeypatch.setattr(
        readiness,
        "readiness_problems",
        lambda root, **_kw: [
            readiness.Issue("055", "no_acs", "old spec", severity="warning")
        ],
    )
    problems = check(
        _ok_env(), fetch=_tags("swarm-coder:latest", "swarm-qa:latest"), which=_which
    )
    assert not any(problem.check == "readiness" for problem in problems)


def test_probe_tools_is_opt_in_and_skips_offline():
    assert preflight.probe_tools(offline=True) == []
    seen: list[tuple[str, str]] = []
    assert preflight.probe_tools(call=lambda role, kind: seen.append((role, kind))) == []
    assert seen == [
        ("implementer", "tool"),
        ("auditor", "tool"),
        ("escalation", "tool"),
        ("visual", "vision"),
        ("accept", "vision"),
    ]


def test_probe_tools_reports_a_failing_role():
    def call(role, kind):
        if role == "implementer":
            raise RuntimeError("tool schema rejected")

    problems = preflight.probe_tools(call=call)
    assert len(problems) == 1
    assert problems[0].check == "probe-tools"
    assert "implementer" in problems[0].detail


def test_a_paid_model_without_a_price_row_is_an_error(monkeypatch):
    from swarm import usage

    monkeypatch.setattr(usage, "_rate", lambda model: None)
    problems = preflight.price_problems(
        _ok_env(SWARM_CODER_MODEL="openai/some-unpriced-model")
    )
    assert any(problem.check == "price" and "SWARM_CODER_MODEL" in problem.detail for problem in problems)


def test_tool_probe_does_not_pass_tool_choice(monkeypatch):
    from types import SimpleNamespace

    from swarm import llms, model_config

    seen: list[dict] = []

    class FakeLLM:
        def call(self, messages, **kwargs):
            seen.append(kwargs)
            assert "tool_choice" not in kwargs
            return "ok"

    monkeypatch.setattr(llms, "_build", lambda *args, **kwargs: FakeLLM())
    monkeypatch.setattr(
        model_config,
        "resolve_models",
        lambda env: SimpleNamespace(primary=lambda role: "model"),
    )

    preflight._probe_one("implementer", "tool", {})

    assert seen and "tools" in seen[0]
