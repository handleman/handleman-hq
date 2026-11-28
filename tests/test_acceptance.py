"""Spec acceptance pass (043, harness): the final greenlight.

Tests the parsing, discovery, verdict merge, report, and queue logic. The actual
browser pass is not unit-tested (it needs Chromium); the pure functions are.
"""

from __future__ import annotations

from swarm.drivers.acceptance import (
    AcceptanceRun,
    Check,
    Criterion,
    SpecReport,
    browser_plan,
    built_product_specs,
    global_failures,
    load_checks,
    merge_ac_verdicts,
    next_task_id,
    parse_criteria,
    parse_vision_json,
    queue_fix_tasks,
    render_report,
    run,
    spec_title,
    write_report,
)

# --- parsing ---------------------------------------------------------------


def test_parse_criteria_extracts_id_title_text():
    text = """
- **AC-1 — Full-bleed map.** The map fills the viewport at every size.
- **AC-2 — Floating top card.** The origin/destination fields render as one
  card over the map top (origin = my-location dot + "My location", destination =
  red pin).
"""
    out = parse_criteria(text)
    assert len(out) == 2
    assert out[0].id == "AC-1"
    assert out[0].title == "Full-bleed map"
    assert out[0].text == "The map fills the viewport at every size."
    assert out[1].id == "AC-2"
    assert out[1].text == 'The origin/destination fields render as one card over the map top (origin = my-location dot + "My location", destination = red pin).'


def test_parse_criteria_handles_empty():
    assert parse_criteria("") == []
    assert parse_criteria("# Heading\n\nNo ACs here.") == []


def test_spec_title_reads_first_heading(tmp_path):
    (tmp_path / "spec.md").write_text("# My Spec — Subtitle\n\nContent.\n")
    assert spec_title(tmp_path) == "My Spec — Subtitle"


def test_load_checks_from_toml(tmp_path):
    spec_dir = tmp_path / "specs" / "product" / "043-test"
    spec_dir.mkdir(parents=True)
    (spec_dir / "spec.md").write_text("# Test\n")
    (spec_dir / "acceptance.toml").write_text("""
[[check]]
ac = "AC-1"
kind = "exists"
selector = "#map"
viewport = "desktop"
""")
    checks = load_checks(spec_dir)
    assert len(checks) == 1
    assert checks[0].kind == "exists"
    assert checks[0].selector == "#map"
    assert checks[0].ac == "AC-1"


# --- discovery --------------------------------------------------------------


def test_built_product_specs_skips_harness_and_unbuilt(tmp_path):
    (tmp_path / "specs" / "product").mkdir(parents=True)
    built = tmp_path / "specs" / "product" / "001-built"
    built.mkdir()
    (built / "tasks.md").write_text("- [x] T1: did it\n- [ ] T2: next\n")
    (built / "spec.md").write_text("# Built\n")

    unbuilt = tmp_path / "specs" / "product" / "002-unbuilt"
    unbuilt.mkdir()
    (unbuilt / "tasks.md").write_text("- [ ] T1: not done\n")
    (unbuilt / "spec.md").write_text("# Unbuilt\n")

    (tmp_path / "specs" / "harness").mkdir(parents=True)
    harness = tmp_path / "specs" / "harness" / "042-own"
    harness.mkdir()
    (harness / "tasks.md").write_text("- [x] T1: harness\n")
    (harness / "spec.md").write_text("# Harness\n")

    out = built_product_specs(tmp_path)
    assert len(out) == 1
    assert out[0].name == "001-built"


# --- merge ------------------------------------------------------------------


def test_merge_ac_verdicts_probe_passes_and_fails():
    criteria = [Criterion("AC-1", "Exists", ""), Criterion("AC-2", "Absent", "")]
    checks = [
        Check("AC-1", "exists", selector="#x"),
        Check("AC-2", "absent", selector="#y"),
    ]
    browser_checks = [
        {"spec": "t", "ac": "AC-1", "ok": True, "detail": "found"},
        {"spec": "t", "ac": "AC-2", "ok": False, "detail": "found 1"},
    ]
    vision = {}
    out = merge_ac_verdicts(criteria, checks, browser_checks, vision)
    assert out["AC-1"]["verdict"] == "pass"
    assert out["AC-2"]["verdict"] == "fail"


def test_merge_ac_verdicts_vision_fills_gaps():
    criteria = [Criterion("AC-1", "Exists", ""), Criterion("AC-2", "Looks", "")]
    out = merge_ac_verdicts(
        criteria, [],
        [{"spec": "t", "ac": "AC-1", "ok": True, "detail": "found"}],
        {"AC-2": {"verdict": "fail", "note": "blank map"}}
    )
    assert out["AC-1"]["verdict"] == "pass"
    assert out["AC-2"]["verdict"] == "fail"
    assert out["AC-2"]["evidence"] == "blank map"


def test_merge_ac_verdicts_unverified_when_no_probe_or_vision():
    criteria = [Criterion("AC-1", "Exists", "")]
    out = merge_ac_verdicts(criteria, [], [], {})
    assert out["AC-1"]["verdict"] == "unverified"


def test_global_failures_catches_map_tile_and_dupes():
    views = {
        "desktop": {
            "leaflet": True,
            "tiles": 0,
            "duplicateButtons": ["My location"],
            "zeroSize": 2,
            "overflow": False,
            "consoleErrors": ["TypeError: foo"],
            "routeRequests": 0,
        },
        "mobile": {
            "leaflet": True,
            "tiles": 4,
            "duplicateButtons": [],
            "zeroSize": 0,
            "overflow": True,
            "consoleErrors": [],
            "routeRequests": 0,
        },
    }
    fails = global_failures(views)
    assert any("0 tiles" in f for f in fails)
    assert any("console error" in f for f in fails)
    assert any("duplicate" in f for f in fails)
    assert any("zero size" in f for f in fails)
    assert any("overflow" in f for f in fails)


# --- report + queue ---------------------------------------------------------


def test_spec_report_verdict_fail_on_global_failures():
    report = SpecReport(
        spec="t",
        title="T",
        criteria=[Criterion("AC-1", "One", "")],
        checks=[],
        global_failures=["map has 0 tiles"],
    )
    assert report.verdict == "FAIL"


def test_spec_report_verdict_pass_when_all_pass():
    report = SpecReport(
        spec="t",
        title="T",
        criteria=[Criterion("AC-1", "One", "")],
        checks=[],
    )
    report.ac_verdicts = {"AC-1": {"verdict": "pass", "evidence": "", "source": "probe"}}
    assert report.verdict == "PASS"


def test_spec_report_verdict_unverified_when_no_votes():
    report = SpecReport(
        spec="t",
        title="T",
        criteria=[Criterion("AC-1", "One", "")],
        checks=[],
    )
    assert report.verdict == "UNVERIFIED"


def test_render_report_outputs_markdown():
    report = SpecReport(
        spec="t",
        title="Test",
        criteria=[Criterion("AC-1", "Full-bleed map", "")],
        checks=[],
    )
    report.ac_verdicts = {
        "AC-1": {"verdict": "pass", "evidence": "exists", "source": "probe"},
    }
    out = render_report(report, generated="2026-11-22T00:00:00Z")
    assert "# t — Acceptance" in out
    assert "| AC-1 | PASS | probe | exists |" in out
    assert "Verdict: **PASS**" in out


def test_write_report(tmp_path):
    report = SpecReport(
        spec="t",
        title="Test",
        criteria=[],
        checks=[],
    )
    report.ac_verdicts = {"AC-1": {"verdict": "pass", "evidence": "", "source": "probe"}}
    path = write_report(tmp_path, report)
    assert path.name == "acceptance.md"
    assert path.exists()
    assert "AC-1" in path.read_text()


def test_next_task_id():
    assert next_task_id("- [ ] T1: a\n- [ ] T2: b\n- [ ] T3: c\n") == 4
    assert next_task_id("- [ ] T1: a\n") == 2
    assert next_task_id("") == 1
    assert next_task_id("- [x] T1: done\n") == 2


def test_queue_fix_tasks_appends_and_dedupes():
    text = "- [ ] T1: original\n"
    failures = [
        {"ac": "AC-2", "title": "No route trigger", "evidence": "/route missing", "file": ""},
        {"ac": "AC-2", "title": "Dup route", "evidence": "dup", "file": ""},
    ]
    new_text, added = queue_fix_tasks(text, failures, date="2026-11-22")
    assert len(added) == 1
    assert "T2" in added[0]
    assert "AC-2" in added[0]
    assert "acceptance" in added[0]
    assert "- [ ] T1: original\n" in new_text
    assert "- [ ] T2" in new_text


def test_queue_fix_tasks_respects_open_dedup():
    text = "- [ ] T5 (AC-2): acceptance pass says fix\n"
    new_text, added = queue_fix_tasks(text, [{"ac": "AC-2", "title": "x", "evidence": "y"}], date="2026-11-22")
    assert len(added) == 0
    assert new_text == text


# --- vision parse -----------------------------------------------------------


def test_parse_vision_json():
    raw = '{"AC-1": {"verdict": "pass", "note": "fine"}}'
    out = parse_vision_json(raw)
    assert out["AC-1"]["verdict"] == "pass"
    assert out["AC-1"]["note"] == "fine"


def test_parse_vision_json_ignores_garbage():
    assert parse_vision_json("not json") == {}
    assert parse_vision_json("{}") == {}


# --- browser plan -----------------------------------------------------------


def test_browser_plan_builds_check_list(tmp_path):
    specs = [tmp_path]
    plan = browser_plan(specs, base_url="http://localhost:5173/", out_dir=tmp_path / "out")
    assert plan["baseUrl"] == "http://localhost:5173/"
    assert len(plan["views"]) == 2
    assert plan["views"][0]["width"] == 1280
    assert plan["views"][1]["width"] == 390


# --- run() smoke ------------------------------------------------------------


def test_run_returns_unverified_when_no_specs(tmp_path, monkeypatch):
    monkeypatch.setenv("SWARM_ACCEPT_VISION", "0")
    monkeypatch.setattr("swarm.drivers.acceptance.built_product_specs", lambda repo: [])
    result = run(repo=tmp_path, queue=False, build=False, base_url="http://x/")
    assert result.verdict == "UNVERIFIED"
    assert len(result.reports) == 0


def test_run_with_mock_browser_and_vision(tmp_path, monkeypatch):
    spec_dir = tmp_path / "specs" / "product" / "043-test"
    spec_dir.mkdir(parents=True)
    (spec_dir / "spec.md").write_text("- **AC-1 — Exists.** Element #x.\n")
    (spec_dir / "tasks.md").write_text("- [x] T1: built\n- [ ] T2: next\n")
    (spec_dir / "acceptance.toml").write_text("""
[[check]]
ac = "AC-1"
kind = "exists"
selector = "#x"
""")

    monkeypatch.setattr("swarm.drivers.acceptance.built_product_specs", lambda repo: [spec_dir])
    monkeypatch.setattr(
        "swarm.drivers.acceptance.judge_vision",
        lambda report: {"AC-1": {"verdict": "pass", "note": "saw it"}},
    )

    def fake_browser(plan):
        return {
            "shots": {},
            "views": {"desktop": {"leaflet": True, "tiles": 3, "duplicateButtons": [], "zeroSize": 0, "overflow": False, "consoleErrors": [], "routeRequests": 0}},
            "checks": [{"spec": "043-test", "ac": "AC-1", "ok": True, "detail": "exists"}],
        }

    monkeypatch.setattr("swarm.drivers.acceptance.run_browser", fake_browser)
    result = run(repo=tmp_path, queue=False, build=False, base_url="http://x/", browser_runner=fake_browser)
    assert result.verdict == "PASS"
    assert len(result.reports) == 1
    assert result.reports[0].ac_verdicts["AC-1"]["verdict"] == "pass"


def test_run_vision_called_for_no_probe(tmp_path, monkeypatch):
    spec_dir = tmp_path / "specs" / "product" / "043-v"
    spec_dir.mkdir(parents=True)
    (spec_dir / "spec.md").write_text("- **AC-1 — Looks fine.** Screenshot shows map.\n")
    (spec_dir / "tasks.md").write_text("- [x] T1: built\n")

    monkeypatch.setattr("swarm.drivers.acceptance.built_product_specs", lambda repo: [spec_dir])
    monkeypatch.setattr(
        "swarm.drivers.acceptance.judge_vision",
        lambda report: {"AC-1": {"verdict": "fail", "note": "blank map"}},
    )

    def fake_browser(plan):
        return {
            "shots": {"desktop": "/tmp/desktop.png"},
            "views": {"desktop": {"leaflet": True, "tiles": 0, "duplicateButtons": [], "zeroSize": 0, "overflow": False, "consoleErrors": [], "routeRequests": 0}},
            "checks": [],
        }

    result = run(repo=tmp_path, queue=False, build=False, base_url="http://x/", browser_runner=fake_browser)
    assert result.verdict == "FAIL"
    assert result.reports[0].ac_verdicts["AC-1"]["verdict"] == "fail"
    assert result.reports[0].ac_verdicts["AC-1"]["evidence"] == "blank map"


# --- acceptance run ---------------------------------------------------------


def test_acceptance_run_exit_code():
    assert AcceptanceRun("PASS", [], 0).exit_code == 0
    assert AcceptanceRun("FAIL", [], 0).exit_code == 1
    assert AcceptanceRun("UNVERIFIED", [], 0).exit_code == 0


# --- entrypoint -------------------------------------------------------------


def test_main_disabled(monkeypatch):
    monkeypatch.setenv("SWARM_ACCEPT", "0")
    from swarm.drivers.acceptance import main
    assert main([]) == 0


def test_main_returns_exit_code(monkeypatch):
    monkeypatch.setenv("SWARM_ACCEPT", "1")
    monkeypatch.setenv("SWARM_ACCEPT_VISION", "0")
    from swarm.drivers.acceptance import main
    # No specs built → UNVERIFIED, exit 0
    result = main(["--spec", "999-no-such-spec"])
    assert result == 0

# ---------------------------------------------------------------------------
# 051: the pass commits its own artifacts
# ---------------------------------------------------------------------------


def test_should_commit_switch():
    from swarm.drivers.acceptance import COMMIT_ENV, _should_commit

    assert _should_commit(None, {}) is True
    assert _should_commit(True, {}) is True
    assert _should_commit(False, {}) is False  # held run / explicit opt-out
    assert _should_commit(None, {COMMIT_ENV: "0"}) is False
    assert _should_commit(True, {COMMIT_ENV: "off"}) is False


def _git_repo(tmp_path):
    import subprocess

    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.email", "t@example.test"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.name", "t"], cwd=tmp_path, check=True)
    return tmp_path


def _commit_count(root):
    import subprocess

    out = subprocess.run(
        ["git", "rev-list", "--count", "HEAD"],
        check=False,
        cwd=root,
        capture_output=True,
        text=True,
    )
    return int(out.stdout.strip() or 0)


def _committed_names(root):
    import subprocess

    out = subprocess.run(
        ["git", "show", "--name-only", "--format=", "HEAD"],
        check=False,
        cwd=root,
        capture_output=True,
        text=True,
    )
    return set(out.stdout.split())


def test_commit_artifacts_commits_only_the_given_paths(tmp_path):
    from swarm.drivers.acceptance import _commit_artifacts

    root = _git_repo(tmp_path)
    (root / "specs").mkdir()
    artifact = root / "specs" / "acceptance.md"
    artifact.write_text("# verdict\n")
    unrelated = root / "unrelated.txt"
    unrelated.write_text("dirty\n")
    logs: list[str] = []

    result = _commit_artifacts(root, [artifact], "acceptance: test", logs.append)

    assert result.get("commit") == "ok"
    assert _commit_count(root) == 1
    names = _committed_names(root)
    assert "specs/acceptance.md" in names
    assert "unrelated.txt" not in names


def test_commit_artifacts_makes_no_empty_commit(tmp_path):
    from swarm.drivers.acceptance import _commit_artifacts

    root = _git_repo(tmp_path)
    artifact = root / "acceptance.md"
    artifact.write_text("# verdict\n")
    _commit_artifacts(root, [artifact], "acceptance: one", print)
    assert _commit_count(root) == 1

    # Same content: no second commit, no error.
    assert _commit_artifacts(root, [artifact], "acceptance: two", print) == {}
    assert _commit_count(root) == 1


def test_commit_artifacts_ignores_paths_outside_the_repo(tmp_path):
    from swarm.drivers.acceptance import _commit_artifacts

    repo = tmp_path / "repo"
    repo.mkdir()
    root = _git_repo(repo)
    outside = tmp_path / "outside.md"
    outside.write_text("# x\n")
    # Never raises, and nothing staged -> no commit.
    assert _commit_artifacts(root, [outside], "acceptance: outside", print) == {}
    assert _commit_count(root) == 0

# ---- not_applicable: a non-UI AC is declared, not guessed ------------------


def test_a_declared_non_ui_ac_is_na_not_unverified(tmp_path):
    from swarm.drivers.acceptance import load_not_applicable

    spec = tmp_path / "040-x"
    spec.mkdir()
    (spec / "acceptance.toml").write_text(
        '[[not_applicable]]\nac = "AC-5"\nnote = "deploy config"\n'
    )
    assert load_not_applicable(spec) == {"AC-5": "deploy config"}


def test_na_counts_as_na_and_renders(tmp_path):
    from swarm.drivers.acceptance import SpecReport, render_report

    report = SpecReport(spec="x", title="x", criteria=[], checks=[])
    report.ac_verdicts = {"AC-5": {"verdict": "n/a", "evidence": "no UI", "source": "declared"}}
    report.not_applicable = {"AC-5": "no UI"}
    assert report.counts["n/a"] == 1
    assert "N/A" in render_report(report)


def test_strict_makes_an_uncovered_ac_fatal(monkeypatch):
    from swarm.drivers.acceptance import SpecReport

    report = SpecReport(spec="x", title="x", criteria=[], checks=[])
    report.ac_verdicts = {"AC-1": {"verdict": "pass", "evidence": "", "source": "probe"}}
    report.config_errors = ["no check for AC-2"]
    monkeypatch.delenv("SWARM_ACCEPT_STRICT", raising=False)
    assert report.verdict == "PASS"
    monkeypatch.setenv("SWARM_ACCEPT_STRICT", "1")
    assert report.verdict == "FAIL"


def test_an_always_passing_check_fails_the_spec():
    from swarm.drivers.acceptance import SpecReport

    report = SpecReport(spec="x", title="x", criteria=[], checks=[])
    report.ac_verdicts = {"AC-1": {"verdict": "pass", "evidence": "", "source": "probe"}}
    report.oracle = [{"ac": "AC-1", "kind": "exists", "verdict": "always_passes"}]
    assert report.verdict == "FAIL"
    assert report.oracle_failures


def test_an_ok_or_unsupported_oracle_does_not_fail():
    from swarm.drivers.acceptance import SpecReport

    report = SpecReport(spec="x", title="x", criteria=[], checks=[])
    report.ac_verdicts = {"AC-1": {"verdict": "pass", "evidence": "", "source": "probe"}}
    report.oracle = [
        {"ac": "AC-1", "kind": "exists", "verdict": "ok"},
        {"ac": "AC-2", "kind": "absent", "verdict": "unsupported"},
    ]
    assert report.verdict == "PASS"


def test_route_checks_accept_an_explicit_origin(tmp_path):
    from swarm.drivers.acceptance import browser_plan, load_checks

    spec = tmp_path / "001-spec"
    spec.mkdir()
    (spec / "spec.md").write_text("# Spec\n")
    (spec / "acceptance.toml").write_text("""
[[check]]
ac = "AC-1"
kind = "route_request"
selector = "#dest"
value = "Marienplatz, Munich"
origin = "Englischer Garten"
""")
    checks = load_checks(spec)
    assert checks[0].origin == "Englischer Garten"
    plan = browser_plan([spec], base_url="http://x/", out_dir=tmp_path / "out")
    assert plan["checks"][0]["origin"] == "Englischer Garten"


def test_route_checks_default_to_an_empty_origin(tmp_path):
    from swarm.drivers.acceptance import load_checks

    spec = tmp_path / "001-spec"
    spec.mkdir()
    (spec / "spec.md").write_text("# Spec\n")
    (spec / "acceptance.toml").write_text("""
[[check]]
ac = "AC-1"
kind = "route_request"
selector = "#dest"
""")
    assert load_checks(spec)[0].origin == ""


def test_served_app_fixtures_flag_is_documented():
    import inspect

    from swarm.drivers.acceptance import served_app

    signature = inspect.signature(served_app)
    assert signature.parameters["fixtures"].default is True


def test_select_and_no_match_are_known_check_kinds():
    from swarm.drivers.acceptance import CHECK_KINDS

    assert "select" in CHECK_KINDS
    assert "no_match" in CHECK_KINDS


def test_location_and_geo_kinds_are_known():
    from swarm.drivers.acceptance import CHECK_KINDS

    assert "location_denied" in CHECK_KINDS
    assert "geo_step" in CHECK_KINDS


def _design_spec(tmp_path):
    spec_dir = tmp_path / "specs" / "product" / "044-design"
    spec_dir.mkdir(parents=True)
    (spec_dir / "spec.md").write_text("- **AC-1 — Exists.** Element #x.\n")
    (spec_dir / "tasks.md").write_text("- [x] T1: built\n")
    (spec_dir / "acceptance.toml").write_text(
        '[[check]]\nac = "AC-1"\nkind = "exists"\nselector = "#x"\n'
    )
    (spec_dir / "design.toml").write_text(
        '[figma]\nfile_key = "abc"\nnode = "1:2"\n\n'
        '[[token]]\nname = "--bg"\nvalue = "#ffffff"\nac = "AC-1"\n'
    )
    return spec_dir


def _design_browser(spec: str, bg: str):
    def fake(plan):
        return {
            "shots": {},
            "views": {
                "desktop": {"leaflet": True, "tiles": 3, "duplicateButtons": [], "zeroSize": 0, "overflow": False, "consoleErrors": [], "routeRequests": 0}
            },
            "checks": [{"spec": spec, "ac": "AC-1", "ok": True, "detail": "exists"}],
            "design": {spec: {"desktop": {"tokens": {"--bg": bg}, "regions": {}, "screenshots": {}}}},
        }
    return fake


def test_a_design_issue_is_written_to_the_fail_report(tmp_path, monkeypatch):
    spec_dir = _design_spec(tmp_path)
    monkeypatch.setattr("swarm.drivers.acceptance.built_product_specs", lambda repo: [spec_dir])
    result = run(
        repo=tmp_path,
        queue=False,
        build=False,
        base_url="http://x/",
        browser_runner=_design_browser("044-design", "#000000"),
        commit=False,
    )
    assert result.verdict == "FAIL"
    assert result.reports[0].design_issues
    report = (spec_dir / "acceptance.md").read_text()
    assert "Verdict: **FAIL**" in report
    assert "design_token" in report


def test_short_hex_and_long_hex_tokens_agree(tmp_path, monkeypatch):
    spec_dir = _design_spec(tmp_path)
    monkeypatch.setattr("swarm.drivers.acceptance.built_product_specs", lambda repo: [spec_dir])
    result = run(
        repo=tmp_path,
        queue=False,
        build=False,
        base_url="http://x/",
        browser_runner=_design_browser("044-design", "#fff"),
        commit=False,
    )
    assert result.reports[0].design_issues == []


def test_covered_by_declares_the_e2e_oracle(tmp_path, monkeypatch):
    spec_dir = tmp_path / "specs" / "product" / "045-e2e"
    spec_dir.mkdir(parents=True)
    (spec_dir / "spec.md").write_text("- **AC-1 — Flow.** Map flow.\n")
    (spec_dir / "tasks.md").write_text("- [x] T1: built\n")
    (spec_dir / "acceptance.toml").write_text(
        '[[covered_by]]\nac = "AC-1"\ntest = "frontend/e2e/flow.spec.ts"\n'
    )
    test_file = tmp_path / "frontend" / "e2e" / "flow.spec.ts"
    test_file.parent.mkdir(parents=True)
    test_file.write_text("// e2e\n")
    monkeypatch.setattr("swarm.drivers.acceptance.built_product_specs", lambda repo: [spec_dir])
    result = run(
        repo=tmp_path,
        queue=False,
        build=False,
        base_url="http://x/",
        browser_runner=_design_browser("045-e2e", "#fff"),
        commit=False,
    )
    report = result.reports[0]
    assert report.ac_verdicts["AC-1"]["verdict"] == "e2e"
    assert report.ac_verdicts["AC-1"]["source"] == "e2e"
    assert report.config_errors == []
    assert "E2E" in (spec_dir / "acceptance.md").read_text()


def test_covered_by_missing_test_is_a_config_error(tmp_path, monkeypatch):
    spec_dir = tmp_path / "specs" / "product" / "046-e2e-missing"
    spec_dir.mkdir(parents=True)
    (spec_dir / "spec.md").write_text("- **AC-1 — Flow.** Map flow.\n")
    (spec_dir / "tasks.md").write_text("- [x] T1: built\n")
    (spec_dir / "acceptance.toml").write_text(
        '[[covered_by]]\nac = "AC-1"\ntest = "frontend/e2e/missing.spec.ts"\n'
    )
    monkeypatch.setattr("swarm.drivers.acceptance.built_product_specs", lambda repo: [spec_dir])
    result = run(
        repo=tmp_path,
        queue=False,
        build=False,
        base_url="http://x/",
        browser_runner=_design_browser("046-e2e-missing", "#fff"),
        commit=False,
    )
    assert any("test not found" in err for err in result.reports[0].config_errors)


def test_a_low_similarity_visual_region_fails_the_spec(tmp_path, monkeypatch):
    from PIL import Image

    spec_dir = _design_spec(tmp_path)
    (spec_dir / "design.toml").write_text(
        '[figma]\nfile_key = "abc"\nnode = "1:2"\n\n'
        '[[token]]\nname = "--bg"\nvalue = "#ffffff"\nac = "AC-1"\n\n'
        '[[visual]]\nframe = "mobile"\nbaseline = "baseline.png"\n'
        'min_similarity = 0.90\nac = "AC-1"\n'
    )
    Image.new("RGB", (100, 100), (255, 255, 255)).save(tmp_path / "baseline.png")
    actual = tmp_path / "actual.png"
    Image.new("RGB", (100, 100), (0, 0, 0)).save(actual)

    def fake(plan):
        return {
            "shots": {"mobile": str(actual)},
            "views": {
                "mobile": {
                    "leaflet": True,
                    "tiles": 3,
                    "duplicateButtons": [],
                    "zeroSize": 0,
                    "overflow": False,
                    "consoleErrors": [],
                    "routeRequests": 0,
                }
            },
            "checks": [{"spec": spec_dir.name, "ac": "AC-1", "ok": True, "detail": "exists"}],
            "design": {
                spec_dir.name: {
                    "desktop": {
                        "tokens": {"--bg": "#ffffff"},
                        "regions": {},
                        "screenshots": {},
                    }
                }
            },
        }

    monkeypatch.setattr("swarm.drivers.acceptance.built_product_specs", lambda repo: [spec_dir])
    result = run(
        repo=tmp_path,
        queue=False,
        build=False,
        base_url="http://x/",
        browser_runner=fake,
        commit=False,
    )
    assert result.verdict == "FAIL"
    assert any(
        issue.get("check") == "design_visual"
        for issue in result.reports[0].design_issues
    )
    report = (spec_dir / "acceptance.md").read_text()
    assert "design_visual" in report


def test_live_release_gate_requires_a_pass_report(tmp_path):
    from swarm.drivers.acceptance import live_report_problems

    spec = tmp_path / "specs" / "product" / "008-live"
    spec.mkdir(parents=True)
    (spec / "live.toml").write_text(
        '[target]\nkind = "remote"\n\n[[check]]\nac = "AC-1"\nkind = "exists"\n'
    )

    assert "acceptance-live.md is missing" in live_report_problems([spec])[0]

    (spec / "acceptance-live.md").write_text(
        "# 008 — Live acceptance\n\n| AC | Verdict | Evidence |\n| --- | --- | --- |\n"
        "| AC-1 | PASS | live |\n"
    )
    assert live_report_problems([spec]) == []

    (spec / "acceptance-live.md").write_text(
        "# 008 — Live acceptance\n\n| AC | Verdict | Evidence |\n| --- | --- | --- |\n"
        "| AC-1 | SKIPPED | no URL |\n"
    )
    assert "no PASS row" in live_report_problems([spec])[0]


def test_strict_makes_a_missing_visual_config_fatal(monkeypatch):
    from swarm.drivers.acceptance import STRICT_ENV, SpecReport

    report = SpecReport(spec="041", title="", criteria=[], checks=[])
    report.config_errors.append("design 041: no [[visual]] check (062 AC-2)")

    monkeypatch.delenv(STRICT_ENV, raising=False)
    assert report.verdict == "UNVERIFIED"
    monkeypatch.setenv(STRICT_ENV, "1")
    assert report.verdict == "FAIL"


def _live_spec(tmp_path):
    spec = tmp_path / "specs" / "product" / "008-live"
    spec.mkdir(parents=True)
    (spec / "live.toml").write_text(
        '[target]\nkind = "remote"\n\n[[check]]\nac = "AC-1"\nkind = "exists"\n'
    )
    return spec


def test_live_release_gate_rejects_an_old_report(tmp_path):
    from swarm.drivers.acceptance import live_report_problems

    spec = _live_spec(tmp_path)
    (spec / "acceptance-live.md").write_text(
        "# 008\n\nGenerated: 2020-01-01T00:00:00Z\n\n"
        "| AC | Verdict | Evidence |\n| --- | --- | --- |\n| AC-1 | PASS | live |\n"
    )

    problems = live_report_problems([spec], root=tmp_path)

    assert any("days old" in problem for problem in problems)


def _commit_repo(tmp_path):
    import subprocess

    (tmp_path / "swarm.yaml").write_text("specs_dir: specs/product\nscope: [src/]\n")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("x")
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.email", "t@t"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.name", "t"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=tmp_path, check=True)
    sha = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=tmp_path, check=True, capture_output=True, text=True
    ).stdout.strip()
    return sha


def test_live_release_gate_uses_the_recorded_commit(tmp_path):
    from swarm.drivers.acceptance import live_report_problems

    sha = _commit_repo(tmp_path)
    spec = _live_spec(tmp_path)
    report = spec / "acceptance-live.md"
    report.write_text(
        "# 008\n\nGenerated: 2026-11-29T00:00:00Z\n"
        f"Commit: {sha}\n\n"
        "| AC | Verdict | Evidence |\n| --- | --- | --- |\n| AC-1 | PASS | live |\n"
    )
    env = {"SWARM_ACCEPT_LIVE_MAX_AGE_DAYS": "0"}

    assert live_report_problems([spec], root=tmp_path, env=env) == []

    (tmp_path / "src" / "app.py").write_text("changed")
    import subprocess

    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "change"], cwd=tmp_path, check=True)

    problems = live_report_problems([spec], root=tmp_path, env=env)
    assert any("source changed since the report" in problem for problem in problems)


def test_live_release_gate_rejects_an_unknown_commit(tmp_path):
    from swarm.drivers.acceptance import live_report_problems

    _commit_repo(tmp_path)
    spec = _live_spec(tmp_path)
    (spec / "acceptance-live.md").write_text(
        "# 008\n\nGenerated: 2026-11-29T00:00:00Z\nCommit: deadbeef\n\n"
        "| AC | Verdict | Evidence |\n| --- | --- | --- |\n| AC-1 | PASS | live |\n"
    )

    problems = live_report_problems(
        [spec], root=tmp_path, env={"SWARM_ACCEPT_LIVE_MAX_AGE_DAYS": "0"}
    )

    assert any("not an ancestor" in problem for problem in problems)
