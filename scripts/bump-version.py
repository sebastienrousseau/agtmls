#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Bump AgtMLS metadata to the next allowed patch-line version."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# The registry version lives here and nowhere else that is authored. Skills
# used to be in this list -- every metadata.json rewritten on every release --
# which made a release a 129-file diff and put the version inside each skill's
# content address. A skill's identity is its digest now, and index.json records
# which release last moved it.
VERSION_FILES = [
    ROOT / ".claude-plugin" / "plugin.json",
]
TEXT_DEFAULT_FILES = [
    # import-skill.py, generate-skill-index.py and generate-manpage.py are
    # deliberately absent: each reads the version from plugin.json rather than
    # carrying a literal for this script to patch.
    # The published package version must move with the registry version, or a
    # PyPI release ships a wheel whose metadata contradicts its contents.
    ROOT / "pyproject.toml",
    ROOT / "src" / "agtmls" / "__init__.py",
    # marketplace.json pins the version twice (catalog + plugin entry) and
    # validate-plugin-manifest.py fails if either drifts from plugin.json.
    ROOT / ".claude-plugin" / "marketplace.json",
]
# CITATION.cff writes the version unquoted (`version: N.N.N`), so the
# quoted-string replacement above cannot reach it; one release was bumped
# with the citation left a version behind.
YAML_VERSION_FILES = [
    ROOT / "CITATION.cff",
]
# The README's install commands name the release they install, so a reader
# runs what was audited and signed rather than whatever is newest (the
# unpinned-runner and unpinned-plugin-source rules this registry enforces).
PIN_FILES = [
    ROOT / "README.md",
]
PIN_FORMS = ("agtmls=={}", "agtmls#v{}")
GENERATORS = [
    ["sync-skill-frontmatter.py", "--write"],
    ["generate-plugin-manifests.py", "--write"],
    ["generate-skill-index.py", "--write"],
    ["generate-released-digests.py", "--write"],
    ["generate-catalog.py", "--write"],
    ["generate-docs-site.py", "--write"],
    ["generate-mcp-resources.py", "--write"],
    ["generate-packaging.py", "--write"],
    ["generate-interop.py", "--write"],
    # Before the SBOM, which describes the manpage among the shipped files.
    ["generate-manpage.py", "--write"],
    ["generate-sbom.py", "--write"],
    ["generate-provenance.py", "--write"],
]


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)


def current_version() -> str:
    return json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]


def next_version() -> str:
    proc = run([sys.executable, str(ROOT / "scripts" / "next-version.py")])
    if proc.returncode != 0:
        raise SystemExit(proc.stdout)
    return proc.stdout.strip()


def replace_json_version(path: Path, version: str) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    data["version"] = version
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def replace_text_default(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    text = text.replace(f'"{old}"', f'"{new}"')
    path.write_text(text, encoding="utf-8")


def replace_yaml_version(path: Path, old: str, new: str) -> bool:
    """Move an unquoted `version:` line; False, with a FAIL line, if there is none."""
    text = path.read_text(encoding="utf-8")
    if f"version: {old}\n" not in text:
        print(f"FAIL: {path.relative_to(ROOT)} does not say `version: {old}`")
        return False
    path.write_text(text.replace(f"version: {old}\n", f"version: {new}\n"), encoding="utf-8")
    return True


def replace_install_pins(path: Path, old: str, new: str) -> bool:
    """Move every install pin from `old` to `new`; False when there is none,
    so a README that lost its pins fails the bump rather than shipping one."""
    text = path.read_text(encoding="utf-8")
    pins = [form.format(old) for form in PIN_FORMS]
    if not any(pin in text for pin in pins):
        print(f"FAIL: {path.name} names no install pin for {old} ({', '.join(pins)})")
        return False
    for form in PIN_FORMS:
        text = text.replace(form.format(old), form.format(new))
    path.write_text(text, encoding="utf-8")
    return True


def move_versions(old: str, target: str) -> bool:
    """Every authored version string from `old` to `target`; False on a carrier that has none."""
    for path in VERSION_FILES:
        replace_json_version(path, target)
    for path in TEXT_DEFAULT_FILES:
        replace_text_default(path, old, target)
    if not all(replace_yaml_version(path, old, target) for path in YAML_VERSION_FILES):
        return False
    return all(replace_install_pins(path, old, target) for path in PIN_FILES)


def update_changelog(version: str, today: str) -> None:
    path = ROOT / "CHANGELOG.md"
    text = path.read_text(encoding="utf-8")
    heading = f"## {version} - "
    if heading in text:
        return
    marker = "## Unreleased\n"
    if marker not in text:
        raise SystemExit("CHANGELOG.md missing ## Unreleased")
    # Move whatever accumulated under Unreleased into the new version, rather
    # than inserting boilerplate above it. Otherwise a release that adds four
    # skills is headlined "bumped release metadata", and the real entries read
    # as if they belong to an older version.
    head, _, rest = text.partition(marker)
    body, sep, tail = rest.partition("\n## ")
    accumulated = body.strip()
    notes = accumulated or (
        "### Changed\n\n"
        "- Bumped release metadata through the guarded patch-line release flow."
    )
    entry = f"## Unreleased\n\n## {version} - {today}\n\n{notes}\n"
    # One blank line before the previous release, one newline at the end: the
    # old join left two blank lines, which markdownlint (MD012) rejects.
    path.write_text(head + entry + (f"\n## {tail}" if sep else ""), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", help="target version; defaults to scripts/next-version.py")
    parser.add_argument("--date", default=datetime.now(timezone.utc).date().isoformat())
    parser.add_argument("--check", action="store_true", help="only validate that the requested version is the next allowed version")
    args = parser.parse_args()

    target = args.version or next_version()
    allowed = next_version()
    if target != allowed:
        print(f"FAIL: requested {target}; next allowed version is {allowed}")
        return 1
    if args.check:
        print(f"OK: bump target {target} is valid")
        return 0

    old = current_version()
    if not move_versions(old, target):
        return 1
    update_changelog(target, args.date)
    for item in GENERATORS:
        proc = run([sys.executable, str(ROOT / "scripts" / item[0]), *item[1:]])
        print(proc.stdout, end="")
        if proc.returncode != 0:
            return proc.returncode
    print(f"OK: bumped AgtMLS from {old} to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
