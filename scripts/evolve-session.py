#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Create a redacted, corroborated skill-evolution proposal from session transcripts.

Guardrails (Plan P2.6):
- Every proposal requires a human-written `--reason` and is refused without one.
- Every proposal requires at least two independent session transcripts (distinct
  redacted content digests), preventing single-session noise from becoming rules.
- Any proposal that loosens a gate (test skip markers, `continue-on-error: true`,
  `|| true`, lowering a coverage floor, softening `MUST` to `should`/`may`) is
  refused and logged under `.agtmls/evolution/refusals.jsonl`.
- Proposals are never auto-applied.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{12,}"),
    re.compile(r"(?i)(api[_-]?key|token|secret|password)\s*[:=]\s*\S+"),
]
LOOSENING_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("test skip marker", re.compile(r"(?:pytest\.mark\.(?:skip|xfail)|#\[ignore\]|\bt\.Skip\b|\b(?:it|describe)\.skip\b|\bxit\b|@Disabled)")),
    ("CI error suppression", re.compile(r"(?:continue-on-error\s*:\s*true|\|\|\s*true\b)")),
    ("coverage floor reduction", re.compile(r"(?i)(?:lower|reduce|drop)\s+(?:the\s+)?coverage\s+floor")),
    ("MUST softened", re.compile(r"(?i)(?:soften|relax|change)\s+MUST\s+to\s+(?:should|may)")),
)
MIN_SESSIONS = 2


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "candidate-skill"


def redact(text: str) -> tuple[str, int]:
    count = 0
    for pattern in SECRET_PATTERNS:
        text, hits = pattern.subn("[REDACTED]", text)
        count += hits
    return text, count


def gate_loosening_hits(text: str) -> list[str]:
    """Named gate-loosening patterns found in `text`."""
    return [label for label, pattern in LOOSENING_PATTERNS if pattern.search(text)]


def log_refusal(out_dir: Path, skill_name: str, reason: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "skill_name": skill_name,
        "refused": reason,
    }
    with (out_dir / "refusals.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True) + "\n")


def _read_sessions(paths: list[Path]) -> tuple[list[str], list[str], int]:
    """(redacted_texts, unique_digests, total_redactions)."""
    texts: list[str] = []
    digests: list[str] = []
    seen: set[str] = set()
    redactions = 0
    for path in paths:
        clean, count = redact(path.read_text(encoding="utf-8", errors="replace"))
        redactions += count
        digest = hashlib.sha256(clean.encode("utf-8")).hexdigest()
        if digest not in seen:
            seen.add(digest)
            digests.append(digest)
            texts.append(clean)
    return texts, digests, redactions


def refuse(out_dir: Path, name: str, message: str) -> int:
    log_refusal(out_dir, name, message)
    print(f"REFUSED: {message}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("transcripts", nargs="+", type=Path, help="two or more independent session transcripts")
    parser.add_argument("--skill-name", required=True)
    parser.add_argument("--reason", default="", help="human-authored reason for proposing this rule or check")
    parser.add_argument("--out-dir", type=Path, default=ROOT / ".agtmls" / "evolution")
    args = parser.parse_args(argv)

    name = slug(args.skill_name)
    human_reason = args.reason.strip()
    if not human_reason:
        return refuse(args.out_dir, name, "missing --reason; state the human reason in your own words")

    texts, digests, redactions = _read_sessions(args.transcripts)
    if len(digests) < MIN_SESSIONS:
        return refuse(args.out_dir, name, f"need at least {MIN_SESSIONS} independent sessions; got {len(digests)}")

    combined = "\n\n---\n\n".join(texts)
    hits = gate_loosening_hits(human_reason + "\n" + combined)
    if hits:
        return refuse(args.out_dir, name, f"proposal would loosen a gate ({', '.join(hits)})")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    proposal = {
        "schema_version": 1,
        "skill_name": name,
        "status": "candidate",
        "human_review_required": True,
        "auto_applied": False,
        "reason": human_reason,
        "corroborated_sessions": len(digests),
        "session_sha256s": digests,
        "source_sha256": hashlib.sha256(combined.encode("utf-8")).hexdigest(),
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "redactions": redactions,
        "summary": "Candidate skill proposal generated from corroborated, redacted local transcripts.",
        "regression_requirements": [
            "routing positive case",
            "routing negative case",
            "behavioral contract case",
            "human approval",
        ],
    }
    out = args.out_dir / f"{name}.json"
    out.write_text(json.dumps(proposal, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (args.out_dir / f"{name}.redacted.txt").write_text(combined, encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
