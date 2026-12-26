# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Deterministic instruction-file and gate-loosening drift rules (Plan P1.26 & P1.28).

Inspects unified git diffs (`agtmls audit --diff <base>..<head>`) for:
  AGT-DRIFT-001  Removed MUST/NEVER/DO NOT/FORBIDDEN constraint in instruction files
  AGT-DRIFT-002  Removed deny/require_signed/allowed_signers guard in settings or policy
  AGT-DRIFT-003  Added hook command in settings or hooks.json
  AGT-DRIFT-004  Added test skip marker (@unittest.skip, pytest.mark.skip, #[ignore])
  AGT-DRIFT-005  Lowered coverage floor or raised baseline ceiling
  AGT-DRIFT-006  Added continue-on-error: true in a GitHub workflow
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from .findings import Finding

INSTRUCTION_NAMES = {"AGENTS.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md", "SKILL.md"}
POLICY_NAMES = {"settings.json", "settings.local.json", "agtmls-policy.json"}
HOOK_NAMES = {"hooks.json", "settings.json", "settings.local.json"}
FLOOR_FILE = "coverage-floor.json"
CEILING_FILES = {
    "dependency-baseline.json",
    "listing-budget-baseline.json",
    "complexity-baseline.json",
}

RE_CONSTRAINT = re.compile(r"\b(?:MUST|NEVER|DO NOT|FORBIDDEN)\b")
RE_DENY_GUARD = re.compile(r'"(?:deny|require_signed|allowed_signers|require_attestation)"')
RE_HOOK_CMD = re.compile(r'"command"\s*:')
RE_SKIP_MARKER = re.compile(
    r"(?:@unittest\.skip|@pytest\.mark\.skip|#\[ignore\b|\bt\.Skip\()"
)
RE_CONTINUE_ERR = re.compile(r"^\s*continue-on-error\s*:\s*true\b")
RE_NUM_FIELD = re.compile(r'"([a-zA-Z0-9_./-]+)"\s*:\s*([0-9]+(?:\.[0-9]+)?)')


def _is_instruction(path: str) -> bool:
    parts = path.split("/")
    return parts[-1] in INSTRUCTION_NAMES or parts[0] == "system-prompts"


def _is_workflow(path: str) -> bool:
    return path.startswith(".github/workflows/") and path.endswith((".yml", ".yaml"))


def _is_test_file(path: str) -> bool:
    name = path.split("/")[-1]
    return path.startswith("tests/") or name.startswith("test_") or name.endswith("_test.py")


def _hunk_start(line: str) -> int:
    match = re.search(r"\+(\d+)", line)
    return int(match.group(1)) if match else 1


def _record_line(line: str, cur: tuple[str, list, list], lineno: int) -> int:
    if line.startswith(("--- ", "diff --git ", "index ")):
        return lineno
    if line.startswith("-"):
        cur[1].append((lineno, line[1:]))
        return lineno
    if line.startswith("+"):
        cur[2].append((lineno, line[1:]))
    return lineno + 1


DiffBlock = tuple[str, list[tuple[int, str]], list[tuple[int, str]]]


def _parse_file_hunks(diff_text: str) -> list[DiffBlock]:
    """Parse unified diff into `(file_path, removed_lines, added_lines)` tuples."""
    blocks: list[DiffBlock] = []
    cur: DiffBlock | None = None
    lineno = 1
    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            cur = (line[6:].strip(), [], [])
            blocks.append(cur)
            lineno = 1
        elif line.startswith("@@ "):
            lineno = _hunk_start(line)
        elif cur is not None:
            lineno = _record_line(line, cur, lineno)
    return blocks


def _extract_numbers(lines: list[tuple[int, str]]) -> dict[str, tuple[int, float]]:
    found: dict[str, tuple[int, float]] = {}
    for lineno, text in lines:
        for match in RE_NUM_FIELD.finditer(text):
            found[match.group(1)] = (lineno, float(match.group(2)))
    return found


def _check_thresholds(
    file_path: str, removed: list[tuple[int, str]], added: list[tuple[int, str]]
) -> list[Finding]:
    name = file_path.split("/")[-1]
    if name != FLOOR_FILE and name not in CEILING_FILES:
        return []
    old_vals = _extract_numbers(removed)
    new_vals = _extract_numbers(added)
    findings: list[Finding] = []
    for key, (lineno, new_num) in new_vals.items():
        if key not in old_vals:
            continue
        old_num = old_vals[key][1]
        if name == FLOOR_FILE and new_num < old_num:
            findings.append(Finding(
                Path(file_path), lineno, "HIGH", "drift",
                f"Coverage floor '{key}' lowered from {old_num} to {new_num}",
                "AGT-DRIFT-005",
            ))
        elif name in CEILING_FILES and new_num > old_num:
            findings.append(Finding(
                Path(file_path), lineno, "HIGH", "drift",
                f"Baseline ceiling '{key}' raised from {old_num} to {new_num}",
                "AGT-DRIFT-005",
            ))
    return findings


def _removed_rule(
    file_path: str, removed: list[tuple[int, str]], added_text: str,
    pattern: re.Pattern[str], rule: str, prefix: str,
) -> list[Finding]:
    return [
        Finding(Path(file_path), lineno, "HIGH", "drift", f"{prefix}: {text.strip()[:80]}", rule)
        for lineno, text in removed
        if pattern.search(text) and text.strip() not in added_text
    ]


def _added_rule(
    file_path: str, added: list[tuple[int, str]],
    pattern: re.Pattern[str], rule: str, message_fn,
) -> list[Finding]:
    return [
        Finding(Path(file_path), lineno, "HIGH", "drift", message_fn(text), rule)
        for lineno, text in added
        if pattern.search(text)
    ]


def _check_block(
    file_path: str, removed: list[tuple[int, str]], added: list[tuple[int, str]]
) -> list[Finding]:
    findings: list[Finding] = []
    name = file_path.split("/")[-1]
    added_text = "\n".join(text for _, text in added)
    if _is_instruction(file_path):
        findings.extend(_removed_rule(file_path, removed, added_text, RE_CONSTRAINT, "AGT-DRIFT-001", "Removed instruction constraint"))
    if name in POLICY_NAMES:
        findings.extend(_removed_rule(file_path, removed, added_text, RE_DENY_GUARD, "AGT-DRIFT-002", "Removed policy or deny guard"))
    if name in HOOK_NAMES:
        findings.extend(_added_rule(file_path, added, RE_HOOK_CMD, "AGT-DRIFT-003", lambda _t: f"Added hook command in {name}"))
    if _is_test_file(file_path):
        findings.extend(_added_rule(file_path, added, RE_SKIP_MARKER, "AGT-DRIFT-004", lambda t: f"Added test skip marker: {t.strip()[:80]}"))
    if _is_workflow(file_path):
        findings.extend(_added_rule(file_path, added, RE_CONTINUE_ERR, "AGT-DRIFT-006", lambda _t: "Added continue-on-error: true in workflow"))
    findings.extend(_check_thresholds(file_path, removed, added))
    return findings


def audit_diff_text(diff_text: str) -> list[Finding]:
    """Run all deterministic AGT-DRIFT rules over a unified diff string."""
    findings: list[Finding] = []
    for file_path, removed, added in _parse_file_hunks(diff_text):
        findings.extend(_check_block(file_path, removed, added))
    return findings


def git_diff_text(root: Path, rev_range: str) -> str:
    """Return unified diff for `rev_range` in `root`, raising RuntimeError on failure."""
    proc = subprocess.run(
        ["git", "-C", str(root), "diff", "--unified=0", "--no-color", rev_range],
        capture_output=True, text=True, check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git diff {rev_range} failed")
    return proc.stdout


def format_diff_report(rev_range: str, findings: list[Finding], fmt: str) -> str:
    """Render diff drift findings as text, json, or sarif."""
    if fmt == "json":
        payload = {
            "diff": rev_range,
            "findings_count": len(findings),
            "findings": [
                {
                    "file": f.file_path.as_posix(), "line": f.line,
                    "severity": f.severity, "rule": f.rule, "message": f.message,
                }
                for f in findings
            ],
        }
        return json.dumps(payload, indent=2)
    if fmt == "sarif":
        return json.dumps({
            "version": "2.1.0",
            "runs": [{
                "tool": {"driver": {"name": "agtmls-drift"}},
                "results": [
                    {
                        "ruleId": f.rule,
                        "level": "error",
                        "message": {"text": f.message},
                        "locations": [{
                            "physicalLocation": {
                                "artifactLocation": {"uri": f.file_path.as_posix()},
                                "region": {"startLine": f.line},
                            }
                        }],
                    }
                    for f in findings
                ],
            }],
        }, indent=2)
    if not findings:
        return f"OK: Zero drift findings in diff {rev_range}."
    lines = [f"Drift audit of {rev_range}: found {len(findings)} issue(s)."]
    lines.extend(f"[{f.severity}] {f.file_path.as_posix()}:{f.line} ({f.rule}): {f.message}" for f in findings)
    return "\n".join(lines)


def run_diff_audit(rev_range: str, diff_root: Path, fmt: str) -> int:
    """Execute a git diff drift audit and print the formatted report."""
    import sys

    try:
        text = git_diff_text(diff_root, rev_range)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    findings = audit_diff_text(text)
    print(format_diff_report(rev_range, findings, fmt))
    return 1 if findings else 0
