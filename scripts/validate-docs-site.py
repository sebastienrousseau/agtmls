#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Validate generated static docs site."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import docs_render  # noqa: E402  (scripts path first)

SITE = ROOT / "site" / "index.html"
# Every published page names its author and links the name
# (~/Code/AGENTS.md section 7.1.2).
AUTHOR_LINE = '© 2026 <a href="https://sebastienrousseau.com/" rel="author">Sebastien Rousseau</a>'


def manual_problems() -> list[str]:
    errors: list[str] = []
    for slug, _, rel in docs_render.MANUAL_DOCS:
        if not (ROOT / rel).is_file():
            continue
        page = ROOT / "site" / "docs" / f"{slug}.html"
        if not page.is_file():
            errors.append(f"site/docs/{slug}.html missing")
            continue
        body = page.read_text(encoding="utf-8")
        if AUTHOR_LINE not in body:
            errors.append(f"site/docs/{slug}.html missing author attribution")
        if "<script" in body.lower():
            errors.append(f"site/docs/{slug}.html must remain static without inline scripts")
    return errors


def main() -> int:
    errors: list[str] = []
    if not SITE.exists():
        errors.append("site/index.html missing")
    else:
        text = SITE.read_text(encoding="utf-8")
        for needle in ["AgtMLS Registry Catalog", "Documentation Manual", "Quality", "Export Targets",
                       "cross-language-port", "providers.json", AUTHOR_LINE]:
            if needle not in text:
                errors.append(f"site/index.html missing {needle!r}")
        if "<script" in text.lower():
            errors.append("site/index.html must remain static without inline scripts")
    errors += manual_problems()
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        print()
        print(f"FAIL: {len(errors)} docs site issue(s)")
        return 1
    print("OK: docs site valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
