"""074 AC-4: the retrospective is deduped, ranked and read-only."""

from __future__ import annotations

import json
from pathlib import Path

from swarm import retro


def test_retro_counts_reasons_and_dedupes_lessons(tmp_path: Path) -> None:
    (tmp_path / "swarm.yaml").write_text("runs_dir: runs\n")
    run = tmp_path / "runs" / "20260101-1"
    run.mkdir(parents=True)
    (run / "run.json").write_text(
        json.dumps({"spec": "001", "task": "T1", "status": "needs_human", "reason_code": "e2e_missing"})
    )
    run2 = tmp_path / "runs" / "20260102-1"
    run2.mkdir(parents=True)
    (run2 / "run.json").write_text(
        json.dumps({"spec": "001", "task": "T2", "status": "needs_human", "reason_code": "e2e_missing"})
    )
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "lessons.md").write_text(
        "- *Improve:* keep the e2e evidence.\n- *Improve:* keep the e2e evidence.\n"
    )
    recs = retro.recommendations(tmp_path)
    assert recs[0].count == 2
    assert "e2e_missing" in recs[0].text
    assert sum("keep the e2e evidence" in rec.text for rec in recs) == 1
