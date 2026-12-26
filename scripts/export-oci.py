#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Export or verify an OCI 1.1 layout of the AgtMLS registry (Plan P2.17).

    python3 scripts/export-oci.py --out-dir dist/oci [--verify]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import oci_layout  # noqa: E402  (scripts path first)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, required=True, help="Target OCI 1.1 layout directory")
    parser.add_argument("--verify", action="store_true", help="Verify an existing OCI layout instead of exporting")
    args = parser.parse_args(argv)
    if args.verify:
        errors = oci_layout.verify_oci_layout(args.out_dir)
        if errors:
            for err in errors:
                print(f"FAIL: {err}")
            return 1
        print(f"OK: OCI 1.1 layout valid at {args.out_dir}")
        return 0
    oci_index = oci_layout.export_oci_layout(ROOT, args.out_dir)
    print(f"OK: wrote OCI 1.1 layout with {len(oci_index['manifests'])} manifest(s) to {args.out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
