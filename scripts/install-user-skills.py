#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Install AgtMLS skills into an agent's user-level skills directory (Plan P2.14).

    python3 scripts/install-user-skills.py claude [--copy] [--dry-run] [--upgrade] [--force]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import capabilities, installer, selection  # noqa: E402  (scripts path first)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("agent", help="Native agent name from providers.json")
    parser.add_argument("--profile")
    parser.add_argument("--bundle", action="append", default=[])
    parser.add_argument("--copy", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--upgrade", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    try:
        user_dir = capabilities.user_skills_dir(args.agent, ROOT)
        skills, bundles = selection.resolve(ROOT, args.profile, list(args.bundle))
    except (ValueError, selection.UnknownProfile) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if not args.dry_run:
        user_dir.mkdir(parents=True, exist_ok=True)
    count = installer.install_skills(ROOT, user_dir, args.copy, args.dry_run, set(bundles), skills, args.upgrade, args.force)
    print(f"OK: installed {count} skill(s) into {user_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
