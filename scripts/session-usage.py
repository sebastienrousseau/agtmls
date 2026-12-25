#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Opt-in local skill usage recorder and summary (Plan P1.19).

Stores zero prompt text; writes only `{timestamp, skill, outcome}` locally
under `<target>/.agtmls/usage.jsonl`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import usage  # noqa: E402  (scripts path first)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--target", type=Path, default=Path.cwd(), help="Workspace directory")
    parser.add_argument("--record", action="store_true", help="Record a local skill usage event")
    parser.add_argument("--skill", help="Skill name (required with --record)")
    parser.add_argument("--outcome", choices=list(usage.ALLOWED_OUTCOMES), default="invoked")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)
    if args.record:
        if not args.skill:
            print("error: --skill is required with --record", file=sys.stderr)
            return 2
        try:
            entry = usage.record_usage(args.target, args.skill, args.outcome)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(entry, indent=2) if args.json else f"OK: recorded usage for {entry['skill']} ({entry['outcome']})")
        return 0
    summary = usage.summarize_usage(args.target)
    if args.json:
        print(json.dumps(summary, indent=2))
        return 0
    print(f"Local skill usage ({summary['total_events']} event(s), no prompt text stored):")
    for name, data in summary["skills"].items():
        outcomes = ", ".join(f"{k}={v}" for k, v in data["outcomes"].items())
        print(f"  {name}: {data['total']} ({outcomes})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
