#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Enforce a non-increasing always-loaded listing budget per profile (P1.8).

Every session loads every installed skill's name and description. This gate
sums those characters across each profile in profiles.json (plus general-only
and all skills) and compares against listing-budget-baseline.json, whose
ceilings may only shrink.

    python3 scripts/check-listing-budget.py
    python3 scripts/check-listing-budget.py --write
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import context_cost, selection, skill_roots  # noqa: E402  (scripts path first)


def measure_profiles(root: Path) -> dict[str, dict[str, int]]:
    """{profile: {skills, chars, approx_tokens}} for general, all, and each profile."""
    rows = context_cost.skill_token_inventory(root)
    by_name = {str(row["name"]): row for row in rows}
    profiles = json.loads((root / "profiles.json").read_text(encoding="utf-8")).get("profiles", {})
    measured: dict[str, dict[str, int]] = {}
    sets: dict[str, list[dict[str, object]]] = {
        "general": [r for r in rows if r["bundle"] is None],
        "all": rows,
    }
    for name in sorted(profiles):
        skills, bundles = selection.resolve(root, name, [])
        sets[name] = [
            by_name[n] for n in sorted(by_name)
            if selection.wanted(n, by_name[n]["bundle"], skills, bundles)
        ]
    for label, group in sorted(sets.items()):
        chars = sum(int(item["description_chars"]) for item in group)
        measured[label] = {
            "skills": len(group),
            "chars": chars,
            "approx_tokens": context_cost.approx_tokens(chars),
        }
    return measured


def budget_problems(measured: dict[str, dict[str, int]], committed: dict[str, dict[str, int]]) -> list[str]:
    """Errors where any profile's always-loaded chars grew past its baseline."""
    errors: list[str] = []
    for name, stats in sorted(measured.items()):
        if name not in committed:
            errors.append(f"profile {name!r}: missing from listing-budget-baseline.json ({stats['chars']} chars)")
        elif stats["chars"] > committed[name]["chars"]:
            delta = stats["chars"] - committed[name]["chars"]
            errors.append(
                f"profile {name!r}: always-loaded listing grew by {delta} chars "
                f"({stats['chars']} > {committed[name]['chars']})"
            )
    return errors


def write_baseline(path: Path, measured: dict[str, dict[str, int]]) -> None:
    payload = {
        "generated_by": "scripts/check-listing-budget.py --write",
        "note": "Always-loaded listing character ceilings per profile (Plan P1.8). Ceilings may only shrink.",
        "profiles": measured,
        "schema_version": 1,
    }
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true", help="write current budgets to listing-budget-baseline.json")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if not skill_roots.skill_dirs(args.root):
        print("FAIL: no skills found")
        return 1
    measured = measure_profiles(args.root)
    baseline_path = args.root / "listing-budget-baseline.json"
    if args.write:
        write_baseline(baseline_path, measured)
        print(f"OK: wrote {baseline_path.name} ({len(measured)} profile budgets)")
        return 0
    if not baseline_path.is_file():
        print("FAIL: listing-budget-baseline.json missing; run python3 scripts/check-listing-budget.py --write")
        return 1
    committed = json.loads(baseline_path.read_text(encoding="utf-8")).get("profiles", {})
    errors = budget_problems(measured, committed)
    if errors:
        for err in errors:
            print(f"FAIL: {err}")
        return 1
    print(f"OK: always-loaded listing budgets hold across {len(measured)} profile(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
