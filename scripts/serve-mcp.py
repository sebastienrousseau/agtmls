#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Run the stdlib AgtMLS MCP server over stdio serving SEP-2640 skill:// resources (Plan P2.12).

    python3 scripts/serve-mcp.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import mcp_server  # noqa: E402  (scripts path first)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT, help="Registry root directory")
    args = parser.parse_args(argv)
    return mcp_server.serve_stdio(sys.stdin, sys.stdout, args.root.resolve())


if __name__ == "__main__":
    sys.exit(main())
