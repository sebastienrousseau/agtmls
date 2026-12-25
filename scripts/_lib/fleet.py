# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Read-only fleet scanner across repository trees (Plan P1.20).

Walks a parent directory to discover repositories and runs foreign skill
audits, agent-config / AGT-CI checks, lockfile verification, and licence
presence checks across each repository without modifying anything on disk.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import NamedTuple

from . import agent_config, capabilities, foreign, lockfile
from .analyzer import SKIP_PARTS
from .findings import Finding

REPO_MARKERS = (".git", ".agtmls", ".claude-plugin", "skills")
LICENCE_MARKERS = ("LICENSE", "LICENSE.md", "LICENSE-APACHE", "LICENSE-MIT", "COPYING", "REUSE.toml", "LICENSES")


class RepoAudit(NamedTuple):
    name: str
    path: Path
    licence_ok: bool
    skills_audited: int
    configs_audited: int
    lockfile_problems: list[tuple[str, str]]
    findings: list[Finding]

    @property
    def high_or_critical(self) -> int:
        return sum(1 for f in self.findings if f.suppressed is None and f.severity in {"HIGH", "CRITICAL"})

    @property
    def passed(self) -> bool:
        return self.high_or_critical == 0 and not self.lockfile_problems


def discover_repos(root: Path) -> list[Path]:
    """Find repositories under `root` without descending into found repos or caches."""
    root = root.resolve()
    if any((root / marker).exists() for marker in REPO_MARKERS):
        return [root]
    found: list[Path] = []
    for current, dirs, _ in os.walk(root, followlinks=False):
        cur_path = Path(current)
        if cur_path != root and any((cur_path / marker).exists() for marker in REPO_MARKERS):
            found.append(cur_path)
            dirs[:] = []
            continue
        dirs[:] = sorted(d for d in dirs if d not in SKIP_PARTS and not d.startswith("."))
    return sorted(found)


def has_licence(repo: Path) -> bool:
    """True if the repository declares a licence file or REUSE metadata."""
    return any((repo / marker).exists() for marker in LICENCE_MARKERS)


def _check_lockfiles(repo: Path) -> list[tuple[str, str]]:
    if not (repo / ".agtmls" / "manifest.json").is_file():
        return []
    problems: list[tuple[str, str]] = []
    for agent, sdir in capabilities.skills_dirs(repo).items():
        if sdir.is_dir():
            problems.extend(
                (f"{agent}:{name}", reason)
                for name, reason, _detail in lockfile.verify(repo, sdir, agent)
                if reason != "unmanaged"
            )
    return problems


def audit_repo(repo: Path, pedantic: bool = False) -> RepoAudit:
    """Audit one repository read-only for skills, agent config/CI, lockfiles, and licence."""
    try:
        reports = foreign.audit_foreign(repo, pedantic=pedantic)
    except foreign.ForeignLayoutError:
        reports = []
    configs = foreign.config_files(repo, reports)
    cfg_audit = agent_config.audit_config(repo, configs, pedantic=pedantic)
    findings = [f for rep in reports for f in rep.findings] + list(cfg_audit.findings)
    return RepoAudit(
        name=repo.name,
        path=repo,
        licence_ok=has_licence(repo),
        skills_audited=len(reports),
        configs_audited=len(configs),
        lockfile_problems=_check_lockfiles(repo),
        findings=findings,
    )


def scan_fleet(root: Path, pedantic: bool = False) -> list[RepoAudit]:
    """Discover and audit every repository under `root`."""
    return [audit_repo(repo, pedantic=pedantic) for repo in discover_repos(root)]


def fleet_json(root: Path, audits: list[RepoAudit]) -> dict:
    """Serialize fleet results to JSON-ready dict."""
    return {
        "root": str(root.resolve()),
        "repos_scanned": len(audits),
        "repos_failed": sum(1 for a in audits if not a.passed),
        "repos": [
            {
                "name": a.name,
                "path": str(a.path),
                "passed": a.passed,
                "licence_ok": a.licence_ok,
                "skills_audited": a.skills_audited,
                "configs_audited": a.configs_audited,
                "lockfile_problems": [{"skill": s, "reason": r} for s, r in a.lockfile_problems],
                "findings_count": sum(1 for f in a.findings if f.suppressed is None),
                "high_or_critical": a.high_or_critical,
            }
            for a in audits
        ],
    }


def fleet_sarif(audits: list[RepoAudit]) -> dict:
    """Serialize fleet findings to SARIF 2.1.0."""
    results = []
    for audit in audits:
        for f in audit.findings:
            if f.suppressed is not None:
                continue
            rel = f.file_path.relative_to(audit.path).as_posix() if f.file_path.is_relative_to(audit.path) else f.file_path.as_posix()
            results.append({
                "ruleId": f.rule,
                "level": "error" if f.severity in {"CRITICAL", "HIGH"} else "warning",
                "message": {"text": f"[{audit.name}] {f.message}"},
                "locations": [{
                    "physicalLocation": {
                        "artifactLocation": {"uri": f"{audit.name}/{rel}"},
                        "region": {"startLine": f.line},
                    }
                }],
            })
    return {"version": "2.1.0", "runs": [{"tool": {"driver": {"name": "agtmls-fleet"}}, "results": results}]}


def format_fleet(root: Path, audits: list[RepoAudit], fmt: str) -> str:
    """Render fleet report as text, json, or sarif."""
    if fmt == "json":
        return json.dumps(fleet_json(root, audits), indent=2)
    if fmt == "sarif":
        return json.dumps(fleet_sarif(audits), indent=2)
    if not audits:
        return f"No repositories found under {root}"
    lines = [f"Fleet audit of {root} ({len(audits)} repository/repositories):"]
    for a in audits:
        status = "PASS" if a.passed else "FAIL"
        lic = "licence=ok" if a.licence_ok else "licence=missing"
        lines.append(
            f"  [{status}] {a.name}: skills={a.skills_audited} configs={a.configs_audited} "
            f"findings={len(a.findings)} high/crit={a.high_or_critical} "
            f"lockfile_issues={len(a.lockfile_problems)} {lic}"
        )
    return "\n".join(lines)
