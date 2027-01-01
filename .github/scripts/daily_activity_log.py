#!/usr/bin/env python3
"""Append one line per India (IST) calendar day to .github/automation-log/YYYY-MM.md.

Idempotent: if today's entry already exists nothing changes, so several scheduled runs per day
are safe. No network, no AI, no secrets. Writes `changed=true|false` to $GITHUB_OUTPUT.
"""
from __future__ import annotations

import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))     # India has no daylight saving
LOG_DIR = Path(".github") / "automation-log"


def clean(value: str, limit: int = 200) -> str:
    """Single line, printable, no markdown-breaking or control characters."""
    value = re.sub(r"[\r\n\t]+", " ", value or "")
    value = re.sub(r"[^\x20-\x7e]", "", value).strip()
    return value[:limit] or "unknown"


def write_output(changed: bool, date: str) -> None:
    target = os.environ.get("GITHUB_OUTPUT")
    lines = f"changed={'true' if changed else 'false'}\ndate={date}\n"
    if target:
        with open(target, "a", encoding="utf-8") as fh:
            fh.write(lines)
    else:
        print(lines, end="")


def record(root: Path, now: datetime, run_url: str, ai_status: str) -> bool:
    """Return True if a new entry was written."""
    now = now.astimezone(IST)
    day, month = now.strftime("%Y-%m-%d"), now.strftime("%Y-%m")
    path = root / LOG_DIR / f"{month}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    text = path.read_text(encoding="utf-8") if path.exists() else (
        f"# Automation log {month}\n\n"
        "One line per day, written by the scheduled `Daily activity log` workflow "
        "(dates are India time, IST). It records that the repository's automation ran "
        "and the result of the latest `Daily AI maintenance` run.\n\n"
    )
    if re.search(rf"^- {re.escape(day)} ", text, flags=re.M):
        return False
    if not text.endswith("\n"):
        text += "\n"
    text += (f"- {day} {now.strftime('%H:%M')} IST | log run: {clean(run_url)} "
             f"| latest AI maintenance: {clean(ai_status)}\n")
    path.write_text(text, encoding="utf-8")
    return True


def main() -> int:
    now = datetime.now(timezone.utc)
    changed = record(Path.cwd(), now, os.environ.get("RUN_URL", ""), os.environ.get("AI_SUMMARY", ""))
    day = now.astimezone(IST).strftime("%Y-%m-%d")
    print(f"{day}: {'entry written' if changed else 'entry already present, nothing to commit'}")
    write_output(changed, day)
    return 0


if __name__ == "__main__":
    sys.exit(main())
