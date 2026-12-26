# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Discover unmanaged workspace skills and compute consent fingerprints (Plan P2.18).

Scans every native agent skills directory in a target workspace for skills not
recorded in `.agtmls/manifest.json`, computes each skill's SHA-256 consent
fingerprint, and audits its files with the static analyzer.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import NamedTuple

from . import analyzer, capabilities, digest, lockfile
from .findings import Finding


class DiscoveredSkill(NamedTuple):
    agent: str
    name: str
    path: Path
    consent_fingerprint: str
    findings: list[Finding]


def scan_discovered(target: Path, extra_dirs: list[Path] | None = None) -> list[DiscoveredSkill]:
    """Return every unmanaged skill found under native agent dirs or `extra_dirs`."""
    target = target.resolve()
    try:
        lock = lockfile.read(target)
    except lockfile.LockfileError:
        lock = None
    managed = {entry["name"] for entry in lockfile.entries_for(lock, None)} if lock else set()

    roots: list[tuple[str, Path]] = list(capabilities.skills_dirs(target).items())
    for extra in extra_dirs or []:
        roots.append(("extra", extra.resolve()))

    found: list[DiscoveredSkill] = []
    for agent, sdir in roots:
        if not sdir.is_dir():
            continue
        for skill_md in sorted(sdir.glob("*/SKILL.md")):
            skill_dir = skill_md.parent
            if skill_dir.name in managed:
                continue
            fp = digest.skill_digest(skill_dir)
            findings = analyzer.audit_skill_target(skill_dir)
            found.append(DiscoveredSkill(agent, skill_dir.name, skill_dir, fp, findings))
    return found


def format_discovered(items: list[DiscoveredSkill], fmt: str) -> str:
    """Format discovered unmanaged skills as text, json, or sarif."""
    if fmt == "json":
        payload = {
            "discovered_count": len(items),
            "skills": [
                {
                    "agent": i.agent,
                    "name": i.name,
                    "path": str(i.path),
                    "consent_fingerprint": i.consent_fingerprint,
                    "findings_count": len(i.findings),
                    "findings": [
                        {"rule": f.rule, "severity": f.severity, "line": f.line, "message": f.message}
                        for f in i.findings
                    ],
                }
                for i in items
            ],
        }
        return json.dumps(payload, indent=2, sort_keys=True)
    if fmt == "sarif":
        results = [
            {
                "ruleId": f.rule,
                "level": "error" if f.severity in {"CRITICAL", "HIGH"} else "warning",
                "message": {"text": f"[unmanaged:{i.name}] {f.message}"},
                "locations": [{
                    "physicalLocation": {
                        "artifactLocation": {"uri": str(f.file_path)},
                        "region": {"startLine": f.line},
                    }
                }],
            }
            for i in items for f in i.findings
        ]
        return json.dumps({"version": "2.1.0", "runs": [{"tool": {"driver": {"name": "agtmls-discovered"}}, "results": results}]}, indent=2)
    if not items:
        return "OK: No unmanaged discovered skills found."
    lines = [f"Discovered {len(items)} unmanaged skill(s):"]
    for i in items:
        lines.append(f"  [{i.agent}] {i.name} fingerprint={i.consent_fingerprint} findings={len(i.findings)}")
    return "\n".join(lines)


def run_discovered_audit(target: Path, fmt: str, strict: bool) -> int:
    """Scan unmanaged skills in `target` and print report; fail on findings or --strict."""
    if not target.is_dir():
        print(f"error: directory not found: {target}", file=sys.stderr)
        return 2
    items = scan_discovered(target)
    print(format_discovered(items, fmt))
    has_high = any(f.severity in {"CRITICAL", "HIGH"} for i in items for f in i.findings)
    return 1 if has_high or (strict and bool(items)) else 0
