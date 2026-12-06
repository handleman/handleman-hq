"""075 AC-4: a failed merge never discards operator work."""

from __future__ import annotations

import subprocess
from pathlib import Path
from types import SimpleNamespace

from swarm import flow


def test_rollback_archives_and_keeps_operator_work(tmp_path: Path, monkeypatch) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    (repo / "app.py").write_text("a\n")
    subprocess.run(["git", "add", "app.py"], cwd=repo, check=True)
    subprocess.run(
        ["git", "-c", "user.email=t@example.com", "-c", "user.name=T", "commit", "-qm", "base"],
        cwd=repo,
        check=True,
    )
    base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()
    (repo / "app.py").write_text("merged\n")
    subprocess.run(["git", "add", "app.py"], cwd=repo, check=True)
    subprocess.run(
        ["git", "-c", "user.email=t@example.com", "-c", "user.name=T", "commit", "-qm", "merge"],
        cwd=repo,
        check=True,
    )
    (repo / "operator.md").write_text("operator\n")

    monkeypatch.setattr(flow, "REPO_ROOT", repo)
    run_dir = tmp_path / "run"
    stub = SimpleNamespace(run_dir=run_dir)
    stub._rollback_merge = flow.SwarmFlow._rollback_merge.__get__(stub, object)
    result = stub._rollback_merge(base)

    assert "reset --keep" in result
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()
    assert head == base
    assert (repo / "operator.md").read_text() == "operator\n"
    assert (run_dir / "rollback" / "merge.patch").is_file()
    source = (Path(flow.__file__)).read_text()
    assert 'reset", "--hard"' not in source
