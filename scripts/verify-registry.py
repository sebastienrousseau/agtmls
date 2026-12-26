#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Verify a private file:// or https:// AgtMLS registry mirror (Plan P2.15).

    python3 scripts/verify-registry.py --registry file:///path/to/mirror [--policy agtmls-policy.json] [--json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import private_registry  # noqa: E402  (scripts path first)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registry", required=True, help="Registry URI (file:// or https://)")
    parser.add_argument("--policy", type=Path, help="Optional agtmls-policy.json to enforce")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    args = parser.parse_args(argv)
    try:
        report = private_registry.verify_registry_uri(args.registry, args.policy)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report._asdict(), indent=2, sort_keys=True))
    elif report.ok:
        print(f"OK: verified {report.skills_checked} skill(s) in {report.registry}")
    else:
        print(f"FAIL: registry verification failed for {report.registry}")
        for item in report.drift:
            print(f"  drift {item['skill']}: expected={item['expected']} actual={item['actual']}")
        for err in report.errors:
            print(f"  error: {err}")
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
