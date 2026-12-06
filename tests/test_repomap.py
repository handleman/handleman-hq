"""076 AC-2: deterministic, bounded repo map."""

from __future__ import annotations

from pathlib import Path

from swarm import repomap


def test_map_finds_python_and_ts_symbols(tmp_path: Path) -> None:
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "main.py").write_text("import os\n\ndef handler():\n    pass\n")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "App.tsx").write_text("export function App() { return null }\n")
    text = repomap.render(tmp_path, brief="handler App", max_chars=500)
    assert "app/main.py" in text and "handler" in text
    assert "src/App.tsx" in text and "App" in text
    assert len(text) <= 500
