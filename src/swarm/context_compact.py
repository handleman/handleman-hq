"""V2 conversation compaction (spec 079).

Deterministic observation masking first: keep the stable/protected messages and
the last N observations, write older observations to disk, and replace them with
a one-line digest + path. A handoff is the fallback when masking is not enough.
No model call is required.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

DEFAULT_KEEP_LAST = 5
DEFAULT_MAX_CHARS = 60_000
DEFAULT_POLLING = 1
_ONE_LINE = re.compile(r"\s+")


@dataclass
class Message:
    role: str
    content: str
    protected: bool = False
    tag: str = ""


@dataclass(frozen=True)
class MaskRecord:
    enabled: bool
    before_chars: int
    after_chars: int
    kept: int
    masked: int
    files: list[str] = field(default_factory=list)


def _chars(messages: list[Message]) -> int:
    return sum(len(message.content) for message in messages)


def _summary(message: Message) -> str:
    text = " ".join(_ONE_LINE.split(message.content or "")).strip()
    return text[:160] or "(empty)"


def mask(
    messages: list[Message],
    run_dir: Path | str,
    *,
    keep_last: int = DEFAULT_KEEP_LAST,
    max_chars: int = DEFAULT_MAX_CHARS,
    polling: int = DEFAULT_POLLING,
) -> tuple[list[Message], MaskRecord]:
    """Keep protected + the last N observations; digest the older middle."""
    before = _chars(messages)
    if before <= max_chars or len(messages) <= keep_last:
        return list(messages), MaskRecord(False, before, before, len(messages), 0)

    # Polling keeps the boundary stable for a few rounds, protecting caches.
    keep_last = max(0, keep_last + (len(messages) % max(1, polling)))
    protected = [message for message in messages if message.protected]
    protected_ids = {id(message) for message in protected}
    rest = [message for message in messages if id(message) not in protected_ids]
    tail = rest[-keep_last:] if keep_last else []
    middle = rest[:-keep_last] if keep_last else rest
    if not middle:
        return list(messages), MaskRecord(False, before, before, len(messages), 0)

    out_dir = Path(run_dir) / "context"
    out_dir.mkdir(parents=True, exist_ok=True)
    masked: list[Message] = []
    files: list[str] = []
    for index, message in enumerate(middle, 1):
        path = out_dir / f"obs-{index:03d}.txt"
        path.write_text(message.content or "", encoding="utf-8")
        rel = f"context/{path.name}"
        files.append(rel)
        masked.append(
            Message(
                role=message.role,
                content=f"[masked {message.tag or message.role}: {len(message.content or '')} chars; "
                f"{_summary(message)}; full: {rel}]",
                tag=message.tag,
            )
        )
    # Preserve the original order: protected + masked middle + tail.
    result: list[Message] = []
    for message in messages:
        if id(message) in protected_ids:
            result.append(message)
    result.extend(masked)
    result.extend(tail)
    after = _chars(result)
    return result, MaskRecord(
        enabled=True,
        before_chars=before,
        after_chars=after,
        kept=len(protected) + len(tail),
        masked=len(masked),
        files=files,
    )


def handoff(
    *,
    goal: str,
    acs: list[str],
    changed: list[str],
    checks: list[str],
    failing: str,
    next_step: str,
    recent: list[Message] | None = None,
    run_dir: Path | str = ".",
) -> str:
    """A fresh-context work state; never includes the author's transcript."""
    lines = [
        "# Work state",
        f"## Goal\n{goal}",
        "## Acceptance criteria\n" + ("\n".join(f"- {ac}" for ac in acs) or "- (none)"),
        "## Files changed\n" + ("\n".join(f"- {path}" for path in changed) or "- (none)"),
        "## Checks and real results\n" + ("\n".join(f"- {check}" for check in checks) or "- (none)"),
        f"## Failing evidence\n{failing or '(none)'}",
        f"## Next step\n{next_step}",
    ]
    if recent:
        lines.append("## Recent observations")
        lines.extend(f"- {message.tag or message.role}: {_summary(message)}" for message in recent)
    text = "\n\n".join(lines) + "\n"
    path = Path(run_dir) / "context"
    path.mkdir(parents=True, exist_ok=True)
    (path / "handoff.md").write_text(text, encoding="utf-8")
    return text


def record(record: MaskRecord) -> dict[str, object]:
    return asdict(record)


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="hq compact", description="v2 context compaction")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    # A tiny self-check for an operator: two messages, mask one.
    messages = [
        Message("user", "task " + "x" * 100, protected=True),
        Message("tool", "old " + "y" * 1000),
        Message("tool", "recent"),
    ]
    _, record_value = mask(messages, ".", keep_last=1, max_chars=100)
    if args.json:
        print(json.dumps(asdict(record_value), indent=2))
    else:
        print(f"masked {record_value.masked}, kept {record_value.kept}, "
              f"{record_value.before_chars}->{record_value.after_chars} chars")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
