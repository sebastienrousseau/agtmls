#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Budget-capped paired trigger evaluation gate (Plan P1.13, Decision D10).

    python3 scripts/run-real-trigger-evals.py --evidence run.json [--estimated-usd 2.0] [--spend-ledger spend.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import trigger_gate  # noqa: E402  (scripts path first)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--evidence", type=Path, required=True, help="Pinned paired trigger evidence JSON")
    parser.add_argument("--estimated-usd", type=float, default=0.0, help="Estimated USD spend for budget gate")
    parser.add_argument("--spend-ledger", type=Path, help="Optional monthly spend ledger JSON")
    parser.add_argument("--json", action="store_true", help="Emit JSON verdict")
    args = parser.parse_args(argv)

    spent = trigger_gate.load_spend_ledger(args.spend_ledger) if args.spend_ledger else 0.0
    budget_errors = trigger_gate.check_budget(args.estimated_usd, spent)
    if budget_errors:
        for err in budget_errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1
    try:
        record = json.loads(args.evidence.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"error: cannot read evidence: {exc}", file=sys.stderr)
        return 2
    if not isinstance(record, dict):
        print("error: evidence must be a JSON object", file=sys.stderr)
        return 2
    result = trigger_gate.evaluate_evidence(record)
    if args.json:
        print(json.dumps(result._asdict(), indent=2, sort_keys=True))
    else:
        print(f"{result.verdict}: delta={result.delta:+.3f} CI=[{result.ci_low:+.3f}, {result.ci_high:+.3f}] p={result.p_value:.4f}")
        for err in result.errors:
            print(f"  error: {err}")
    return 1 if result.verdict in {"REGRESSED", "INVALID"} else 0


if __name__ == "__main__":
    sys.exit(main())
