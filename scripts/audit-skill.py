#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Static security, steganography, and prompt injection analyzer for AgtMLS skills."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import skill_roots  # noqa: E402  (scripts path first)

SKILLS_DIR = ROOT / "skills"

# The analyzer itself lives in _lib/analyzer.py, under the core coverage
# floor. main() audits through analyzer.audit_targets; the names below are
# re-exported because the unit tests load this script and call them.
from _lib import analyzer  # noqa: E402  (needs the scripts path first)
from _lib.agent_config import audit_config  # noqa: E402  (same path insertion)
from _lib.analyzer import (  # noqa: E402, F401  (needs the scripts path first; re-exported)
    MAX_AUDIT_BYTES,
    Finding,
    audit_file,
    audit_skill_target,
    check_dangerous_shell,
    check_prompt_injection,
    check_steganography,
    flatten,
    line_map,
)
from _lib.cli_parser import registry_version  # noqa: E402  (same path insertion)
from _lib.foreign import (  # noqa: E402  (same path insertion)
    ForeignLayoutError,
    audit_foreign,
    config_files,
)
from _lib.rules import RULES  # noqa: E402  (same path insertion)

SARIF_SCHEMA = "https://json.schemastore.org/sarif-2.1.0.json"
GIT_TARGET = re.compile(r"^(?P<url>(?:https?|ssh|git)://\S+?|git@\S+?)@(?P<ref>[^@]+)$")
COMMIT_SHA = re.compile(r"^[0-9a-f]{40}$")


def fetch_foreign(target: str, workspace: Path) -> Path | str:
    """A local path as given, or a clone of `<git-url>@<sha>`; a str is the refusal.

    Network fetch is opt-in by giving a URL, and only by exact commit: a
    branch or tag can move between the audit and the install.
    """
    match = GIT_TARGET.match(target)
    if match is None:
        return Path(target).resolve()
    url, ref = match.group("url"), match.group("ref")
    if not COMMIT_SHA.match(ref):
        return f"refusing to fetch {url}@{ref}: give an exact 40-hex commit, not a branch or tag"
    clone = workspace / "foreign"
    for argv in (
        ["git", "clone", "--quiet", url, str(clone)],
        ["git", "-C", str(clone), "checkout", "--quiet", ref],
    ):
        proc = subprocess.run(argv, text=True, capture_output=True, check=False)
        if proc.returncode != 0:
            return f"{' '.join(argv[:2])} failed: {proc.stderr.strip() or proc.stdout.strip()}"
    return clone


LISTED_FILES = 20


def _listed(paths: list[str]) -> str:
    """Paths in one line, so an agent can read them all in one call."""
    shown = ", ".join(paths[:LISTED_FILES])
    rest = len(paths) - LISTED_FILES
    return f"{shown}, and {rest} more (--format json lists every one)" if rest > 0 else shown


def print_coverage(coverage: dict) -> None:
    """What the foreign audit read and what it did not: an unscanned file is
    not a clean one."""
    print("\nCoverage:")
    commit = coverage.get("source_commit")
    print(f"  source: git commit {commit}" if commit else "  source: not a git checkout, so it cannot be pinned to a commit")
    print(f"  {coverage['skills_audited']} distinct skill(s) audited from {coverage['skills_found']} location(s) "
          f"({coverage['duplicate_copies']} identical copies), {coverage['files_audited']} file(s) read")
    binaries = coverage.get("binary_files") or {}
    if binaries.get("count"):
        print(f"  {binaries['count']} binary file(s) skipped: {_listed(binaries['paths'])}")
    if coverage["agent_configs_audited"]:
        print(f"  {len(coverage['agent_configs_audited'])} agent configuration file(s) audited")
    for name, paths in coverage["divergent_copies"].items():
        print(f"  DIVERGENT {name}: copies differ at {', '.join(paths)}")
    if coverage["files_not_audited"]:
        areas = ", ".join(f"{area} ({count})" for area, count in list(coverage["not_audited_by_area"].items())[:6])
        print(f"  NOT AUDITED: {coverage['files_not_audited']} auditable file(s) outside any skill: {areas}")
        print(f"  NOT AUDITED files: {_listed(coverage['not_audited_files'])}")
    if coverage["skipped_directories"]:
        skipped = ", ".join(f"{name} ({count})" for name, count in coverage["skipped_directories"].items())
        print(f"  skipped directories: {skipped}")


def fails(findings: list[Finding], strict: bool) -> bool:
    """HIGH or CRITICAL always fails; MEDIUM or LOW only under --strict."""
    return any(f.severity in {"CRITICAL", "HIGH"} for f in findings) or (
        strict and any(f.severity in {"MEDIUM", "LOW"} for f in findings)
    )


def rebased(report, root: Path):
    """The report with each finding's path relative to the audited tree. A
    git target is cloned into a fresh temporary directory on every run, so a
    fingerprint that held the absolute path would never match a baseline."""
    return report._replace(findings=[
        f._replace(file_path=f.file_path.relative_to(root)) if f.file_path.is_relative_to(root) else f
        for f in report.findings
    ])


def foreign_skill_json(report, root: Path, notes: list[str], baseline: set[str] | None) -> dict:
    return {
        "plugin": report.plugin,
        "path": report.path.relative_to(root).as_posix(),
        "digest": report.digest,
        "copies": [c.relative_to(root).as_posix() for c in report.copies],
        "policy": report.policy,
        "findings": [finding_record(f, baseline) for f in report.findings if f.suppressed is None],
        "suppressed": [{**finding_record(f, baseline), "justification": f.suppressed}
                       for f in report.findings if f.suppressed is not None],
        "portability": notes,
    }


def print_foreign_skill(report, root: Path, notes: list[str], known: list[Finding]) -> None:
    from _lib import portability

    policy = ", ".join(f"{k}={str(v).lower()}" for k, v in report.policy.items() if k not in {"provisional", "basis"})
    kind = "provisional policy" if report.policy.get("provisional") else "declared policy"
    print(f"plugin {report.plugin}: {report.path.relative_to(root).as_posix()} ({kind}: {policy})")
    if report.policy.get("basis"):
        print(f"  policy basis: {', '.join(f'{k} from {v}' for k, v in report.policy['basis'].items())}")
    if report.copies:
        print(f"  identical copies: {', '.join(c.relative_to(root).as_posix() for c in report.copies)}")
    for f in report.findings:
        print(foreign_line(f, known))
    for note in portability.summarize(notes):
        print(f"  portability: {note}")


def foreign_line(f: Finding, known: list[Finding]) -> str:
    where = f"{relative(f.file_path)}:{f.line} ({f.rule} {f.category}): {f.message}"
    mark = " [baseline]" if f in known else ""
    if f.suppressed is None:
        return f"  [{f.severity}] {where}{mark}"
    return f"  [suppressed] {where} -- {f.suppressed}{mark}"


def untrusted(suppressed: list[Finding], baseline: set[str] | None) -> list[Finding]:
    """The suppressed findings that still count. A foreign tree's author wrote
    its suppression comments, so only the auditor's own baseline excuses one."""
    recorded = baseline or set()
    return [f for f in suppressed if fingerprint(f) not in recorded]


def foreign_reports(target: str, root: Path, pedantic: bool, fmt: str, baseline: set[str] | None) -> int | tuple:
    """Audit and print a fetched tree; its classified findings plus the
    suppressed ones that still count, or 2 when its layout cannot be read."""
    from _lib import portability
    from _lib.foreign import foreign_coverage, foreign_layout

    reports = foreign_skill_reports(root, pedantic)
    if reports is None:
        return 2
    config = rebased(audit_config(root, config_files(root, reports), pedantic), root)
    layout = foreign_layout(root)
    coverage = foreign_coverage(root, reports)
    found = classify([f for report in reports for f in report.findings] + config.findings, baseline)
    suppressed, active, _, _ = found
    counted = untrusted(suppressed, baseline)
    # Notes, not findings: a skill that works in one agent only is not a
    # security risk, so portability never changes the exit code.
    notes = {r.path: portability.problems(r.path) for r in reports}
    if fmt == "sarif":
        print(json.dumps(sarif_log(active, suppressed, baseline, {"inventory": config.inventory}), indent=2))
    elif fmt == "json":
        print(json.dumps({
            "target": target, "layout": layout, "coverage": coverage,
            "skills": [foreign_skill_json(r, root, notes[r.path], baseline) for r in reports],
            "agent_config": config_json(config, baseline),
        }, indent=2))
    else:
        shape = layout or ("discovered skills" if reports else "agent configuration only")
        print(f"Foreign audit of {target} ({shape}): "
              f"{coverage['skills_audited']} distinct skill(s) in {coverage['skills_found']} location(s), "
              f"{configured(coverage)}{len(active)} finding(s)\n")
        print_foreign_text(reports, root, notes, coverage, found, counted, config)
    return (*found, counted)


def configured(coverage: dict) -> str:
    count = len(coverage["agent_configs_audited"])
    return f"{count} agent configuration file(s), " if count else ""


def foreign_skill_reports(root: Path, pedantic: bool) -> list | None:
    """The tree's skill reports; [] for a tree that ships only agent
    configuration, None (and an error printed) for one with neither."""
    try:
        return [rebased(r, root) for r in audit_foreign(root, pedantic)]
    except ForeignLayoutError as exc:
        if not config_files(root, []):
            print(f"error: {exc}", file=sys.stderr)
            return None
        # The header says "agent configuration only"; nothing on stderr, so
        # --format json stays one JSON document even with 2>&1.
        return []


def config_json(config, baseline: set[str] | None) -> dict:
    return {
        "files": config.files,
        "findings": [finding_record(f, baseline) for f in config.findings if f.suppressed is None],
        "suppressed": [{**finding_record(f, baseline), "justification": f.suppressed}
                       for f in config.findings if f.suppressed is not None],
        "inventory": config.inventory,
    }


def print_inventory(inventory: dict) -> None:
    """What runs: each hook (when, gated or not, hosts, writes outside the
    repository) and each MCP server, before any finding about them."""
    for h in inventory["hooks"]:
        when = f"{h['event']} matcher={h['matcher']!r}" if h["gated"] else f"{h['event']} UNGATED"
        extra = "".join([f" hosts={','.join(h['hosts'])}" if h["hosts"] else "",
                         " WRITES OUTSIDE THE REPO" if h["writes_outside_repo"] else ""])
        print(f"  hook {h['file']}: {when}: {h['command']}{extra}")
    for s in inventory["mcp_servers"]:
        hosts = f" hosts={','.join(s['hosts'])}" if s["hosts"] else ""
        print(f"  mcp {s['file']}: {s['name']} ({s['transport']}): {s['target']}{hosts}")


def print_config(config, known: list[Finding]) -> None:
    if not config.files:
        return
    print(f"agent configuration: {len(config.files)} file(s): {_listed(config.files)}")
    print_inventory(config.inventory)
    for f in config.findings:
        print(foreign_line(f, known))


def print_foreign_text(reports: list, root: Path, notes: dict, coverage: dict, found: tuple, counted: list,
                       config) -> None:
    suppressed, _, known, new = found
    excused = known + [f for f in suppressed if f not in counted]
    for r in reports:
        print_foreign_skill(r, root, notes[r.path], excused)
    print_config(config, excused)
    print_coverage(coverage)
    print_tallies(known, new, suppressed)
    if counted:
        print(f"{len(counted)} suppressed finding(s) still count: a foreign tree's own suppressions "
              "are not trusted; baseline any you accept.")


def foreign_audit(target: str, fmt: str, strict: bool, pedantic: bool = False,
                  baseline: set[str] | None = None, write_to: Path | None = None) -> int:
    with tempfile.TemporaryDirectory(prefix="agtmls-foreign-") as raw:
        root = fetch_foreign(target, Path(raw))
        if isinstance(root, str):
            print(f"error: {root}", file=sys.stderr)
            return 2
        found = foreign_reports(target, root, pedantic, fmt, baseline)
        if isinstance(found, int):
            return found
        suppressed, active, _, new, counted = found
        if write_to:
            write_baseline(write_to, active + suppressed)
        return 1 if fails(new + counted, strict) else 0


SARIF_LEVEL = {"CRITICAL": "error", "HIGH": "error", "MEDIUM": "warning", "LOW": "note"}
BASELINE_SCHEMA_VERSION = 1


def relative(path: Path) -> str:
    return (path.relative_to(ROOT) if path.is_relative_to(ROOT) else path).as_posix()


def fingerprint(finding: Finding) -> str:
    """Stable across edits elsewhere in the file: no line number in it."""
    key = f"{finding.rule}|{relative(finding.file_path)}|{finding.message}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:32]


def read_baseline(path: Path) -> set[str] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return set(data["fingerprints"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def sarif_log(active: list[Finding], suppressed: list[Finding], baseline: set[str] | None,
              properties: dict | None = None) -> dict:
    """SARIF 2.1.0: one run, every rule described, one result per finding."""
    results = []
    for finding in [*active, *suppressed]:
        location = finding.file_path
        uri = relative(location) if location.is_relative_to(ROOT) or not location.is_absolute() else location.resolve().as_uri()
        result: dict = {
            "ruleId": finding.rule,
            "level": SARIF_LEVEL[finding.severity],
            "message": {"text": finding.message},
            "locations": [{
                "physicalLocation": {
                    "artifactLocation": {"uri": uri},
                    "region": {"startLine": finding.line},
                }
            }],
            "partialFingerprints": {"agtmls/v1": fingerprint(finding)},
        }
        if finding.suppressed is not None:
            result["suppressions"] = [{"kind": "inSource", "justification": finding.suppressed}]
        if baseline is not None:
            result["baselineState"] = "unchanged" if fingerprint(finding) in baseline else "new"
        results.append(result)
    return {
        "$schema": SARIF_SCHEMA,
        "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {
                "name": "agtmls",
                "version": registry_version(),
                "informationUri": "https://github.com/sebastienrousseau/agtmls",
                "rules": [{
                    "id": rule["id"],
                    "name": rule.get("title", rule["id"]),
                    "shortDescription": {"text": rule.get("title", rule["id"])},
                    "fullDescription": {"text": rule.get("description", "")},
                    "defaultConfiguration": {"level": SARIF_LEVEL.get(str(rule.get("severity", "")).upper(), "warning")},
                } for rule in RULES],
            }},
            "results": results,
            **({"properties": properties} if properties else {}),
        }],
    }


def parse_args() -> tuple[argparse.ArgumentParser, argparse.Namespace]:
    parser = argparse.ArgumentParser(
        description="Static security, steganography, and prompt injection analyzer for AgtMLS skills."
    )
    parser.add_argument("path", nargs="?", type=Path, help="Path to a skill directory or Markdown file")
    parser.add_argument("--all", action="store_true", help="Audit all skills in the registry")
    parser.add_argument("--foreign", metavar="PATH|GIT-URL@SHA", help="Audit every skill in a repository that is not this registry")
    parser.add_argument("--diff", metavar="BASE..HEAD", help="Audit a git diff for instruction-file and gate-loosening drift")
    parser.add_argument("--diff-root", type=Path, default=ROOT, help="Git repository root for --diff")
    parser.add_argument("--discovered", metavar="DIR", type=Path, help="Audit unmanaged skills discovered in a workspace")
    parser.add_argument("--strict", action="store_true", help="Fail on warnings (MEDIUM/LOW) as well as HIGH/CRITICAL")
    parser.add_argument("--pedantic", action="store_true", help="Also report emoji-presentation selectors (AGT-STEG-002, LOW)")
    parser.add_argument("--format", choices=["text", "json", "sarif"], default="text", help="Output format")
    parser.add_argument("--baseline", type=Path, help="fingerprints of known findings; only new ones fail the audit")
    parser.add_argument("--write-baseline", type=Path, help="record the fingerprints of this audit's findings")
    return parser, parser.parse_args()


def audit_targets(args: argparse.Namespace) -> list[Path]:
    if not args.all:
        return [args.path.resolve()]  # a path is present: its absence returned earlier
    targets = list(skill_roots.skill_dirs(ROOT))
    agents_dir = ROOT / "agents"
    if agents_dir.exists():
        targets.extend(sorted(p for p in agents_dir.glob("*.md")))
    return targets


def finding_record(f: Finding, baseline: set[str] | None) -> dict:
    return {
        "file": relative(f.file_path),
        "line": f.line,
        "severity": f.severity,
        "category": f.category,
        "rule": f.rule,
        "message": f.message,
        "fingerprint": fingerprint(f),
        "baseline": baseline is not None and fingerprint(f) in baseline,
    }


def severity_counts(findings: list[Finding]) -> dict[str, int]:
    return {level.lower(): sum(1 for f in findings if f.severity == level)
            for level in ("CRITICAL", "HIGH", "MEDIUM", "LOW")}


def print_json_report(scanned: int, active: list[Finding], suppressed: list[Finding], baseline: set[str] | None) -> None:
    counts = severity_counts(active)
    print(json.dumps({
        "scanned_targets": scanned,
        "findings_count": len(active),
        **counts,
        "findings": [finding_record(f, baseline) for f in active],
        "suppressed": [{**finding_record(f, baseline), "justification": f.suppressed} for f in suppressed],
    }, indent=2))


def print_text_report(scanned: int, active: list[Finding], suppressed: list[Finding], known: list[Finding], new: list[Finding]) -> None:
    if not (active or suppressed):
        print(f"OK: Audited {scanned} target(s). Zero security or steganography findings detected.")
        return
    print(f"Audited {scanned} target(s): found {len(active)} issue(s).\n")
    for f in active:
        mark = " [baseline]" if f in known else ""
        print(f"[{f.severity}] {relative(f.file_path)}:{f.line} ({f.rule} {f.category}): {f.message}{mark}")
    for f in suppressed:
        print(f"[suppressed] {relative(f.file_path)}:{f.line} ({f.rule} {f.category}): {f.message} -- {f.suppressed}")
    counts = severity_counts(active)
    print(f"\nSummary: {counts['critical']} critical, {counts['high']} high, {counts['medium']} medium, {counts['low']} low.")
    print_tallies(known, new, suppressed)


def print_tallies(known: list[Finding], new: list[Finding], suppressed: list[Finding]) -> None:
    if known:
        print(f"{len(known)} finding(s) in the baseline; {len(new)} new.")
    if suppressed:
        print(f"{len(suppressed)} finding(s) suppressed in source.")


def write_baseline(path: Path, active: list[Finding]) -> None:
    payload = {
        "schema_version": BASELINE_SCHEMA_VERSION,
        "fingerprints": sorted({fingerprint(f) for f in active}),
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def classify(every: list[Finding], baseline: set[str] | None) -> tuple[list, list, list, list]:
    """(suppressed, active, known, new) findings."""
    # Suppressed in source: shown, never counted. In the baseline: counted,
    # never failed. Only a new, unsuppressed finding decides the exit code.
    suppressed = [f for f in every if f.suppressed is not None]
    active = [f for f in every if f.suppressed is None]
    recorded = baseline or set()
    known = [f for f in active if fingerprint(f) in recorded]
    new = [f for f in active if fingerprint(f) not in recorded]
    return suppressed, active, known, new


def load_baseline(path: Path | None) -> tuple[set[str] | None, bool]:
    """(the baseline, whether it could be read); no path is no baseline."""
    if not path:
        return None, True
    baseline = read_baseline(path)
    if baseline is None:
        print(f"error: cannot read the baseline at {path}", file=sys.stderr)
    return baseline, baseline is not None


def report(fmt: str, scanned: int, found: tuple[list, list, list, list], baseline: set[str] | None) -> None:
    suppressed, active, known, new = found
    if fmt == "sarif":
        print(json.dumps(sarif_log(active, suppressed, baseline), indent=2))
    elif fmt == "json":
        print_json_report(scanned, active, suppressed, baseline)
    else:
        print_text_report(scanned, active, suppressed, known, new)


def main() -> int:
    parser, args = parse_args()
    if args.diff:
        from _lib import drift
        return drift.run_diff_audit(args.diff, args.diff_root, args.format)
    if args.discovered:
        from _lib import discovered
        return discovered.run_discovered_audit(args.discovered, args.format, args.strict)
    if not (args.foreign or args.path or args.all):
        parser.print_help(sys.stderr)
        return 2
    baseline, readable = load_baseline(args.baseline)
    if not readable:
        return 2
    if args.foreign:
        return foreign_audit(args.foreign, args.format, args.strict, args.pedantic, baseline, args.write_baseline)
    targets = audit_targets(args)
    found = classify(analyzer.audit_targets(targets, args.pedantic), baseline)
    if args.write_baseline:
        write_baseline(args.write_baseline, found[1])
    report(args.format, len(targets), found, baseline)
    return 1 if fails(found[3], args.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
