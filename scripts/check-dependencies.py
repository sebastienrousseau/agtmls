#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Enforce AGENTS.md section 11: zero runtime dependencies and a non-increasing
hash-pinned CI dependency baseline.

- pyproject.toml must declare `dependencies = []` (zero runtime dependencies).
- Every package in .github/requirements/*.txt must be exact-pinned (`==`),
  hashed (`--hash=sha256:...`), and sourced from PyPI (no git/URL/path refs).
- Package counts per requirements file must not exceed dependency-baseline.json.

    python3 scripts/check-dependencies.py
    python3 scripts/check-dependencies.py --write
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / "dependency-baseline.json"
PYPROJECT = ROOT / "pyproject.toml"
REQS_DIR = ROOT / ".github" / "requirements"

RUNTIME_EMPTY = re.compile(r"(?m)^dependencies\s*=\s*\[\s*\]\s*$")
PKG_LINE = re.compile(r"^([A-Za-z0-9._-]+)==\S+")
HASH_LINE = re.compile(r"--hash=sha256:[0-9a-f]{64}\b")
BAD_SOURCE = re.compile(r"(?:^|\s)(?:-e\s|git\+|https?://|file://)")


def _entries(text: str) -> list[tuple[str, str]]:
    """Logical (package_name, full_entry_text) pairs from a pip requirements file."""
    joined: list[str] = []
    current = ""
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.endswith("\\"):
            current += " " + line[:-1].strip()
        else:
            joined.append((current + " " + line).strip())
            current = ""
    if current.strip():
        joined.append(current.strip())
    result: list[tuple[str, str]] = []
    for entry in joined:
        match = PKG_LINE.match(entry)
        result.append((match.group(1).lower() if match else "", entry))
    return result


def file_problems(rel: str, text: str) -> tuple[int, list[str]]:
    """(package_count, errors) for one hashed requirements file."""
    errors: list[str] = []
    count = 0
    for name, entry in _entries(text):
        if BAD_SOURCE.search(entry):
            errors.append(f"{rel}: non-PyPI source is forbidden: {entry[:60]}")
        if not name:
            errors.append(f"{rel}: entry is not exact-pinned with `==`: {entry[:60]}")
            continue
        count += 1
        if not HASH_LINE.search(entry):
            errors.append(f"{rel}: {name} is missing a --hash=sha256:... pin")
    return count, errors


def measure(root: Path) -> tuple[dict[str, int], list[str]]:
    """(counts_by_rel_path, errors) across pyproject.toml and .github/requirements/*.txt."""
    errors: list[str] = []
    pyproject = (root / "pyproject.toml").read_text(encoding="utf-8")
    if not RUNTIME_EMPTY.search(pyproject):
        errors.append("pyproject.toml: runtime dependencies must stay empty (`dependencies = []`)")
    counts: dict[str, int] = {}
    for path in sorted((root / ".github" / "requirements").glob("*.txt")):
        rel = path.relative_to(root).as_posix()
        count, errs = file_problems(rel, path.read_text(encoding="utf-8"))
        counts[rel] = count
        errors.extend(errs)
    return counts, errors


def baseline_problems(counts: dict[str, int], baseline: dict[str, int]) -> list[str]:
    """Compare measured counts against committed ceilings (may only shrink)."""
    errors: list[str] = []
    for rel, count in sorted(counts.items()):
        if rel not in baseline:
            errors.append(f"{rel}: new requirements file ({count} packages) is not in dependency-baseline.json")
        elif count > baseline[rel]:
            errors.append(f"{rel}: {count} package(s) exceeds committed ceiling {baseline[rel]}")
    return errors


def write_baseline(path: Path, counts: dict[str, int]) -> None:
    payload = {
        "generated_by": "scripts/check-dependencies.py --write",
        "note": "Committed dependency count ceiling per lockfile (AGENTS.md section 11.4). "
                "Runtime dependencies stay 0; CI tooling ceilings may only shrink.",
        "requirements": counts,
        "runtime": 0,
        "schema_version": 1,
    }
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true", help="record current counts as the baseline")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    counts, errors = measure(args.root)
    baseline_path = args.root / "dependency-baseline.json"
    if args.write:
        if errors:
            for err in errors:
                print(f"FAIL: {err}")
            return 1
        write_baseline(baseline_path, counts)
        print(f"OK: wrote {baseline_path.name} ({sum(counts.values())} pinned CI packages across {len(counts)} files)")
        return 0
    if not baseline_path.is_file():
        print("FAIL: dependency-baseline.json is missing; run python3 scripts/check-dependencies.py --write")
        return 1
    committed = json.loads(baseline_path.read_text(encoding="utf-8")).get("requirements", {})
    errors.extend(baseline_problems(counts, committed))
    if errors:
        for err in errors:
            print(f"FAIL: {err}")
        return 1
    print(f"OK: 0 runtime deps; {sum(counts.values())} hashed CI packages within {len(counts)} file ceilings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
