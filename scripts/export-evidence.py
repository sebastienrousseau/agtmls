#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Export supporting evidence records as JSON or CSV (Plan P2.16).

    python3 scripts/export-evidence.py --format json [--runs-dir .agtmls/runs] [--output out.json]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import evidence_export  # noqa: E402  (scripts path first)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--format", choices=["json", "csv"], default="json")
    parser.add_argument("--runs-dir", type=Path, default=Path.cwd() / ".agtmls" / "runs")
    parser.add_argument("--output", type=Path, help="Write export to file instead of stdout")
    args = parser.parse_args(argv)
    rendered = evidence_export.export_evidence(args.runs_dir, args.format)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
        print(f"OK: wrote {args.format} evidence export to {args.output}")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
