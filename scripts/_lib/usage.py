# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Opt-in local-only skill usage ledger storing zero prompt text (Plan P1.19).

Records `{timestamp, skill, outcome}` entries in `.agtmls/usage.jsonl` only
when explicitly invoked. Prompt text, file contents, and user identifiers are
never accepted or stored.
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

USAGE_REL = Path(".agtmls") / "usage.jsonl"
ALLOWED_OUTCOMES = ("invoked", "pass", "fail", "skipped")


def usage_path(target: Path) -> Path:
    return target / USAGE_REL


def record_usage(target: Path, skill: str, outcome: str = "invoked") -> dict[str, str]:
    """Append one local usage record with no prompt text."""
    if not skill or "/" in skill or "\\" in skill:
        raise ValueError(f"invalid skill name: {skill!r}")
    if outcome not in ALLOWED_OUTCOMES:
        raise ValueError(f"outcome must be one of {ALLOWED_OUTCOMES}")
    entry = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "skill": skill,
        "outcome": outcome,
    }
    path = usage_path(target)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, sort_keys=True) + "\n")
    return entry


def read_usage(target: Path) -> list[dict[str, str]]:
    """Read local usage entries from `.agtmls/usage.jsonl`."""
    path = usage_path(target)
    if not path.is_file():
        return []
    entries: list[dict[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        if isinstance(item, dict) and isinstance(item.get("skill"), str):
            entries.append({
                "timestamp": str(item.get("timestamp", "")),
                "skill": item["skill"],
                "outcome": str(item.get("outcome", "invoked")),
            })
    return entries


def summarize_usage(target: Path) -> dict:
    """Aggregate local skill invocation counts by skill and outcome."""
    entries = read_usage(target)
    by_skill: dict[str, Counter[str]] = {}
    for item in entries:
        by_skill.setdefault(item["skill"], Counter())[item["outcome"]] += 1
    return {
        "total_events": len(entries),
        "skills": {
            name: {"total": sum(counts.values()), "outcomes": dict(sorted(counts.items()))}
            for name, counts in sorted(by_skill.items())
        },
    }
