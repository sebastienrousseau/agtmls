#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Validate and evaluate an agtmls-policy.json file (Plan P1.21)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import policy_file  # noqa: E402  (scripts path first)


def _load_findings(path: Path | None) -> list[dict[str, object]]:
    if path is None:
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return list(data.get("findings", [])) if isinstance(data, dict) else []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", type=Path, required=True, help="path to agtmls-policy.json")
    parser.add_argument("--audit-json", type=Path, help="optional audit JSON report to check")
    parser.add_argument("--target", help="install target agent name")
    parser.add_argument("--signed", action="store_true", help="mark index/artifact signature verified")
    parser.add_argument("--signer", help="verified signer identity")
    parser.add_argument("--publisher", help="verified publisher identity")
    parser.add_argument("--json", action="store_true", help="emit JSON verdict")
    args = parser.parse_args(argv)
    try:
        policy = policy_file.load_policy(args.policy)
    except (OSError, ValueError, TypeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    schema_errors = policy_file.validate_policy(policy)
    denials = schema_errors or policy_file.evaluate_policy(
        policy,
        _load_findings(args.audit_json),
        target=args.target,
        signed=args.signed,
        signer=args.signer,
        publisher=args.publisher,
    )
    if args.json:
        print(json.dumps({"ok": not denials, "denials": denials}, indent=2, sort_keys=True))
    elif denials:
        for reason in denials:
            print(f"DENY: {reason}")
    else:
        print(f"OK: policy {args.policy.name} satisfied")
    return 1 if denials else 0


if __name__ == "__main__":
    sys.exit(main())
