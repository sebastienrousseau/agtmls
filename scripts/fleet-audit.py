#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Read-only fleet audit across repositories (Plan P1.20).

    python3 scripts/fleet-audit.py <dir> [--format text|json|sarif] [--strict]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import fleet  # noqa: E402  (scripts path first)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("directory", type=Path, help="Parent directory of repositories to scan")
    parser.add_argument("--format", choices=["text", "json", "sarif"], default="text")
    parser.add_argument("--strict", action="store_true", help="Fail on missing licences or MEDIUM/LOW findings")
    args = parser.parse_args(argv)
    if not args.directory.is_dir():
        print(f"error: directory not found: {args.directory}", file=sys.stderr)
        return 2
    audits = fleet.scan_fleet(args.directory)
    print(fleet.format_fleet(args.directory, audits, args.format))
    failed = any(not a.passed for a in audits)
    if args.strict:
        failed = failed or any(not a.licence_ok or bool(a.findings) for a in audits)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
