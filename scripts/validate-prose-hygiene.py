#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Enforce prose hygiene and family completeness (Plan P0.7).

- Zero U+2014 em dashes in README.md, docs/*.md, pyproject.toml, CITATION.cff
  and SCOPE.md (house tone rule: use commas, colons or parentheses).
- Every repository in the eight-member AgtMLS family is named in README.md
  and docs/ECOSYSTEM.md.

    python3 scripts/validate-prose-hygiene.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EM_DASH = "\u2014"
FAMILY = (
    "agtmls",
    "agtmls-action",
    "agtmls-core",
    "agtmls-lsp",
    "agtmls-mcp",
    "agtmls-scorecard",
    "agtmls-spec",
    "agtmls-wasm",
)


def prose_files(root: Path) -> list[Path]:
    """Authored primary docs and package metadata held to the no-em-dash rule."""
    fixed = [root / name for name in ("README.md", "pyproject.toml", "CITATION.cff", "SCOPE.md")]
    docs = sorted((root / "docs").glob("*.md")) if (root / "docs").is_dir() else []
    return [path for path in (*fixed, *docs) if path.is_file()]


def em_dash_problems(root: Path) -> list[str]:
    errors: list[str] = []
    for path in prose_files(root):
        rel = path.relative_to(root).as_posix()
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if EM_DASH in line:
                errors.append(f"{rel}:{lineno}: contains em dash (U+2014); use commas, colons or parentheses")
    return errors


def family_problems(root: Path) -> list[str]:
    errors: list[str] = []
    for rel in ("README.md", "docs/ECOSYSTEM.md", "docs/IMPLEMENTATION-PLAN.md"):
        path = root / rel
        if not path.is_file():
            errors.append(f"{rel}: missing")
            continue
        text = path.read_text(encoding="utf-8")
        for member in FAMILY:
            if member not in text:
                errors.append(f"{rel}: missing family member {member!r}")
    return errors


def main(root: Path = ROOT) -> int:
    errors = em_dash_problems(root) + family_problems(root)
    if errors:
        for err in errors:
            print(f"FAIL: {err}")
        print(f"\nFAIL: {len(errors)} prose hygiene issue(s)")
        return 1
    print(f"OK: prose hygiene valid across {len(prose_files(root))} file(s) and {len(FAMILY)} family members")
    return 0


if __name__ == "__main__":
    sys.exit(main())
