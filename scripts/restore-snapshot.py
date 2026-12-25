#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""List or restore pre-write workspace snapshots (Plan P1.3)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import snapshot  # noqa: E402  (scripts path first)


def _print_list(items: list[dict[str, object]], as_json: bool) -> int:
    if as_json:
        print(json.dumps(items, indent=2, sort_keys=True))
        return 0
    if not items:
        print("no snapshots found")
        return 0
    for item in items:
        print(f"{item['id']}  {item.get('reason', '')}  files={len(item.get('files', []))}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot_id", nargs="?", help="snapshot ID to restore")
    parser.add_argument("--list", action="store_true", help="list available snapshots")
    parser.add_argument("--target", type=Path, default=Path.cwd(), help="target workspace")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args(argv)
    if args.list or not args.snapshot_id:
        return _print_list(snapshot.list_snapshots(args.target), args.json)
    try:
        result = snapshot.restore_snapshot(args.target, args.snapshot_id)
    except (FileNotFoundError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"OK: restored snapshot {result['id']} ({len(result['restored'])} file(s), "
              f"{len(result['removed'])} removed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
