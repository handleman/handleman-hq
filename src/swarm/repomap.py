"""Bounded, deterministic repo map (spec 076 AC-2).

Python/TS symbol definitions and imports, ranked by brief terms. No network,
no model, bounded output. Enabled in prompts behind `SWARM_REPOMAP=1`.
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path

DEFAULT_CHARS = 4000
_PY_DEF = re.compile(r"^(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)", re.MULTILINE)
_TS_DEF = re.compile(
    r"^(?:export\s+)?(?:async\s+)?(?:function|class|const|let|interface|type)\s+([A-Za-z_$][\w$]*)",
    re.MULTILINE,
)
_IMPORT = re.compile(r"^(?:from\s+([\w.]+)\s+import|import\s+([\w.]+))", re.MULTILINE)
_TS_IMPORT = re.compile(r"""from\s+['"]([^'"]+)['"]""")
_SKIP = {".git", "node_modules", "dist", "build", "__pycache__", ".venv", "test-results"}


@dataclass(frozen=True)
class Entry:
    path: str
    symbols: tuple[str, ...]
    imports: tuple[str, ...]


def _files(root: Path) -> list[Path]:
    out: list[Path] = []
    for path in root.rglob("*"):
        if any(part in _SKIP for part in path.parts):
            continue
        if path.suffix in {".py", ".ts", ".tsx"} and path.is_file():
            out.append(path)
    return sorted(out)


def build(root: Path | str = ".") -> list[Entry]:
    root = Path(root)
    entries: list[Entry] = []
    for path in _files(root):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if path.suffix == ".py":
            symbols = tuple(sorted(set(_PY_DEF.findall(text))))
            imports = tuple(sorted({a or b for a, b in _IMPORT.findall(text)}))
        else:
            symbols = tuple(sorted(set(_TS_DEF.findall(text))))
            imports = tuple(sorted(set(_TS_IMPORT.findall(text))))
        if symbols or imports:
            entries.append(Entry(str(path.relative_to(root)), symbols, imports))
    return entries


def render(root: Path | str = ".", *, brief: str = "", max_chars: int = DEFAULT_CHARS) -> str:
    terms = {term.lower() for term in re.findall(r"[A-Za-z_]\w{2,}", brief or "")}
    scored: list[tuple[int, Entry]] = []
    for entry in build(root):
        text = f"{entry.path} {' '.join(entry.symbols)}".lower()
        score = sum(1 for term in terms if term in text)
        scored.append((score, entry))
    scored.sort(key=lambda pair: (-pair[0], pair[1].path))
    lines: list[str] = []
    for _, entry in scored:
        line = f"{entry.path}: " + ", ".join(entry.symbols[:12])
        if entry.imports:
            line += " | imports " + ", ".join(entry.imports[:6])
        lines.append(line)
        if len("\n".join(lines)) >= max_chars:
            break
    return "\n".join(lines)[:max_chars]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hq repomap", description="bounded repo map")
    parser.add_argument("--root", default=".")
    parser.add_argument("--brief", default="")
    parser.add_argument("--max-chars", type=int, default=DEFAULT_CHARS)
    args = parser.parse_args(argv)
    print(render(args.root, brief=args.brief, max_chars=args.max_chars))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
