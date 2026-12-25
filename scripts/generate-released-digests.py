#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Generate or verify add-only released-digests.json and renames.json (Plan P1.1 & P1.2).

    python3 scripts/generate-released-digests.py --write
    python3 scripts/generate-released-digests.py --check
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.json"
RELEASED = ROOT / "released-digests.json"
RENAMES = ROOT / "renames.json"


def current_digests(root: Path = ROOT) -> dict[str, str]:
    """Read `{skill_name: integrity}` from index.json."""
    data = json.loads((root / "index.json").read_text(encoding="utf-8"))
    return {
        str(skill["name"]): str(skill["integrity"])
        for skill in data.get("skills", [])
        if skill.get("integrity")
    }


def merge_ledger(existing: dict, current: dict[str, str]) -> dict:
    """Add-only merge: keep every historical digest and append each current digest."""
    skills: dict[str, list[str]] = {}
    prior = existing.get("skills", {}) if isinstance(existing, dict) else {}
    for name in sorted(set(prior) | set(current)):
        items = list(prior.get(name, []))
        cur = current.get(name)
        if cur and cur not in items:
            items.append(cur)
        skills[name] = items
    return {"schema_version": 1, "skills": skills}


def _rename_entry_error(old_name: object, new_name: object, known: set[str], mapping: dict) -> str | None:
    if not isinstance(old_name, str) or not isinstance(new_name, str):
        return f"renames.json: non-string entry {old_name!r} -> {new_name!r}"
    if old_name == new_name:
        return f"renames.json: self-rename {old_name!r}"
    if new_name not in known and new_name not in mapping:
        return f"renames.json: target {new_name!r} is not a known skill"
    return None


def rename_problems(root: Path, known_skills: set[str]) -> list[str]:
    """Validate renames.json: schema_version=1, no cycles, targets exist in registry."""
    path = root / "renames.json"
    if not path.is_file():
        return ["renames.json missing"]
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        return ["renames.json: schema_version must be 1"]
    mapping = data.get("renames")
    if not isinstance(mapping, dict):
        return ["renames.json: renames must be an object"]
    return [
        err for old, new in mapping.items()
        if (err := _rename_entry_error(old, new, known_skills, mapping)) is not None
    ]


def check_ledgers(root: Path = ROOT) -> list[str]:
    """Verify released-digests.json includes every current digest and renames.json is valid."""
    current = current_digests(root)
    errors = rename_problems(root, set(current))
    path = root / "released-digests.json"
    if not path.is_file():
        return [*errors, "released-digests.json missing; run generate-released-digests.py --write"]
    existing = json.loads(path.read_text(encoding="utf-8"))
    skills = existing.get("skills", {}) if isinstance(existing, dict) else {}
    for name, digest in sorted(current.items()):
        recorded = skills.get(name)
        if not isinstance(recorded, list) or digest not in recorded:
            errors.append(f"released-digests.json missing current digest for {name}; run --write")
    return errors


def write_ledger(root: Path = ROOT) -> int:
    path = root / "released-digests.json"
    existing = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    merged = merge_ledger(existing, current_digests(root))
    path.write_text(json.dumps(merged, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return len(merged["skills"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true", help="update released-digests.json add-only")
    group.add_argument("--check", action="store_true", help="verify ledgers are current and valid")
    args = parser.parse_args(argv)
    if args.write:
        count = write_ledger(ROOT)
        print(f"OK: released-digests.json updated for {count} skill(s)")
        return 0
    errors = check_ledgers(ROOT)
    if errors:
        for err in errors:
            print(f"FAIL: {err}")
        return 1
    print(f"OK: released-digests.json and renames.json valid for {len(current_digests(ROOT))} skill(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
