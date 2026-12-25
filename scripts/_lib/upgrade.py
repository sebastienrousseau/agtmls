# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Released-digest and rename ledgers for safe upgrades (Plan P1.1 & P1.2).

`released-digests.json` is an add-only ledger of every digest AgtMLS has
published for each skill. On `--upgrade`, a skill whose on-disk digest matches
an earlier published digest is stale-but-ours and can be replaced safely; a
skill whose on-disk digest matches no released digest is a local hand edit and
is preserved unless `--force` is passed.

`renames.json` maps retired skill names to their current canonical name so
upgrades converge cleanly without leaving orphan links or lockfile entries.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import NamedTuple

from . import digest

RELEASED_FILE = "released-digests.json"
RENAMES_FILE = "renames.json"


class UpgradePlan(NamedTuple):
    replace: list[Path]
    preserve_edits: list[str]
    renames: list[tuple[str, str]]


def load_released_digests(root: Path) -> dict[str, set[str]]:
    """Return `{skill_name: {sha256:...}}` from released-digests.json."""
    path = root / RELEASED_FILE
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    skills = data.get("skills", {}) if isinstance(data, dict) else {}
    return {
        name: {str(item) for item in digests}
        for name, digests in skills.items()
        if isinstance(digests, list)
    }


def load_renames(root: Path) -> dict[str, str]:
    """Return `{old_name: new_name}` from renames.json."""
    path = root / RENAMES_FILE
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    mapping = data.get("renames", {}) if isinstance(data, dict) else {}
    return {str(old): str(new) for old, new in mapping.items()}


def resolve_alias(name: str, renames: dict[str, str]) -> str:
    """Follow a rename chain safely, stopping if a cycle is encountered."""
    seen: set[str] = set()
    current = name
    while current in renames and current not in seen:
        seen.add(current)
        current = renames[current]
    return current


def classify_installed(
    dst: Path,
    name: str,
    current_digest: str,
    released: dict[str, set[str]],
) -> str:
    """Classify an installed skill path as missing, current, stale_ours, or hand_edited."""
    if not dst.exists() and not dst.is_symlink():
        return "missing"
    if dst.is_symlink():
        return "stale_ours"
    actual = digest.skill_digest(dst)
    if actual == current_digest:
        return "current"
    if actual in released.get(name, set()):
        return "stale_ours"
    return "hand_edited"


def detect_renames(skills_dir: Path, renames: dict[str, str]) -> list[tuple[str, str]]:
    """Return `(old_name, canonical_new_name)` pairs currently present on disk."""
    found: list[tuple[str, str]] = []
    for old_name in sorted(renames):
        old_path = skills_dir / old_name
        if old_path.exists() or old_path.is_symlink():
            found.append((old_name, resolve_alias(old_name, renames)))
    return found


def remove_renamed(skills_dir: Path, pairs: list[tuple[str, str]], dry_run: bool) -> int:
    """Remove retired skill paths after converging their replacements."""
    removed = 0
    for old_name, _ in pairs:
        old_path = skills_dir / old_name
        if not (old_path.exists() or old_path.is_symlink()):
            continue
        if not dry_run:
            if old_path.is_symlink() or old_path.is_file():
                old_path.unlink()
            else:
                shutil.rmtree(old_path)
        removed += 1
    return removed


def plan_upgrade(
    root: Path,
    skills_dir: Path,
    selected: list[Path],
    force: bool = False,
) -> UpgradePlan:
    """Decide which skills to replace, which hand edits to keep, and which renames to drop."""
    released = load_released_digests(root)
    renames = load_renames(root)
    replace: list[Path] = []
    preserve: list[str] = []
    for skill_path in selected:
        dst = skills_dir / skill_path.name
        current_digest = digest.skill_digest(skill_path)
        state = classify_installed(dst, skill_path.name, current_digest, released)
        if state == "hand_edited" and not force:
            preserve.append(skill_path.name)
        else:
            replace.append(skill_path)
    return UpgradePlan(replace, preserve, detect_renames(skills_dir, renames))
