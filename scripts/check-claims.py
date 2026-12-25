#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Verify session transcript claims against recorded tool outputs (Plan P1.19).

    python3 scripts/check-claims.py transcript.json [--json]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import claims  # noqa: E402  (scripts path first)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("transcript", type=Path, help="JSON transcript containing claims and tool_runs")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)
    try:
        claim_list, tool_runs = claims.load_transcript(args.transcript)
    except (OSError, ValueError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    verdicts = claims.verify_claims(claim_list, tool_runs)
    print(claims.format_verdicts(verdicts, args.json))
    failed = any(v.verdict in {"CONTRADICTED", "UNSUPPORTED"} for v in verdicts)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
