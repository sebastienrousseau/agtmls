# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Stdlib transcript claim verification against tool outputs (Plan P1.19).

Evaluates verification claims in a structured JSON transcript against recorded
tool executions, returning one of four deterministic verdicts per claim:
  SUPPORTED      Claim matches a passing tool output in the same transcript
  CONTRADICTED   A matching tool run failed (non-zero exit or FAIL/ERROR output)
  UNSUPPORTED    Claim asserts verification success with no matching tool run
  UNCHECKABLE    Claim is not an executable verification claim
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import NamedTuple

CHECKABLE_KINDS: tuple[tuple[str, re.Pattern[str], re.Pattern[str]], ...] = (
    ("tests", re.compile(r"\b(?:all\s+)?tests?\s+(?:pass|passed|green|succeed)", re.IGNORECASE), re.compile(r"\b(?:pytest|unittest|run-unit-tests|cargo\s+test|go\s+test|npm\s+test)\b", re.IGNORECASE)),
    ("lint", re.compile(r"\b(?:lint|ruff|clippy|flake8)\s+(?:pass|passed|clean|0\s+errors?)", re.IGNORECASE), re.compile(r"\b(?:ruff|clippy|eslint|flake8|markdownlint)\b", re.IGNORECASE)),
    ("coverage", re.compile(r"\bcoverage\b.*(?:100%|pass|passed|above\s+floor)", re.IGNORECASE), re.compile(r"\b(?:coverage|run-coverage)\b", re.IGNORECASE)),
    ("build", re.compile(r"\b(?:build|compile|gate|checks?)\s+(?:pass|passed|succeeded|green)", re.IGNORECASE), re.compile(r"\b(?:run-all-checks|build|make|cargo\s+build)\b", re.IGNORECASE)),
)
FAIL_TEXT = re.compile(r"\b(?:FAILED|FAIL:|AssertionError|Traceback|error:)\b")


class ClaimVerdict(NamedTuple):
    claim: str
    kind: str
    verdict: str
    reason: str


def _classify_claim(claim: str) -> tuple[str, re.Pattern[str]] | None:
    for kind, claim_re, cmd_re in CHECKABLE_KINDS:
        if claim_re.search(claim):
            return kind, cmd_re
    return None


def _tool_failed(run: dict) -> bool:
    code = run.get("exit_code", 0)
    output = f"{run.get('stdout', '')}\n{run.get('stderr', '')}"
    return code != 0 or bool(FAIL_TEXT.search(output))


def verify_claims(claims: list[str], tool_runs: list[dict]) -> list[ClaimVerdict]:
    """Verify every claim string against recorded tool execution dicts."""
    verdicts: list[ClaimVerdict] = []
    for claim in claims:
        matched_kind = _classify_claim(claim)
        if matched_kind is None:
            verdicts.append(ClaimVerdict(claim, "other", "UNCHECKABLE", "not a verifiable tool-output claim"))
            continue
        kind, cmd_re = matched_kind
        relevant = [run for run in tool_runs if cmd_re.search(str(run.get("command", "")))]
        if not relevant:
            verdicts.append(ClaimVerdict(claim, kind, "UNSUPPORTED", f"no {kind} tool run recorded in transcript"))
        elif any(_tool_failed(run) for run in relevant):
            verdicts.append(ClaimVerdict(claim, kind, "CONTRADICTED", f"{kind} tool run failed in transcript"))
        else:
            verdicts.append(ClaimVerdict(claim, kind, "SUPPORTED", f"corroborated by {len(relevant)} passing {kind} run(s)"))
    return verdicts


def load_transcript(path: Path) -> tuple[list[str], list[dict]]:
    """Load `{claims: [...], tool_runs: [...]}` from a JSON transcript file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise TypeError("transcript must be a JSON object")
    claims = [str(c) for c in data.get("claims", []) if isinstance(c, str)]
    runs = [r for r in data.get("tool_runs", []) if isinstance(r, dict)]
    return claims, runs


def format_verdicts(verdicts: list[ClaimVerdict], json_output: bool) -> str:
    """Format claim verdicts as JSON or human-readable lines."""
    if json_output:
        payload = {
            "total": len(verdicts),
            "verdicts": [v._asdict() for v in verdicts],
            "failed": sum(1 for v in verdicts if v.verdict in {"CONTRADICTED", "UNSUPPORTED"}),
        }
        return json.dumps(payload, indent=2)
    if not verdicts:
        return "OK: No claims found in transcript."
    return "\n".join(f"[{v.verdict}] ({v.kind}) {v.claim} -- {v.reason}" for v in verdicts)
