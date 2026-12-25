# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Pre-write snapshots and byte-exact restore for target workspaces (Plan P1.3).

Every install, upgrade or uninstall snapshots files it will touch under
`<target>/.agtmls/snapshots/<id>/`, keeping the five most recent snapshots.
Restoring returns user-authored files (CLAUDE.md, AGENTS.md) byte for byte.
"""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

SNAPSHOTS_REL = Path(".agtmls") / "snapshots"
MAX_SNAPSHOTS = 5


def _safe_rel(target: Path, rel: str) -> Path:
    candidate = (target / rel).resolve()
    if not candidate.is_relative_to(target.resolve()):
        raise ValueError(f"path escapes target workspace: {rel!r}")
    return candidate


def _unique_id(base: Path) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    if not (base / stamp).exists():
        return stamp
    seq = 1
    while (base / f"{stamp}-{seq:02d}").exists():
        seq += 1
    return f"{stamp}-{seq:02d}"


def _prune(base: Path, keep: int) -> None:
    dirs = sorted(p for p in base.iterdir() if p.is_dir())
    for old in dirs[:-keep] if len(dirs) > keep else []:
        shutil.rmtree(old)


def create_snapshot(target: Path, rel_paths: list[str], reason: str = "install", keep: int = MAX_SNAPSHOTS) -> Path:
    """Record existing bytes (and absent markers) for `rel_paths` under `target`."""
    root = target.resolve()
    base = root / SNAPSHOTS_REL
    base.mkdir(parents=True, exist_ok=True)
    snap_id = _unique_id(base)
    snap_dir = base / snap_id
    files_dir = snap_dir / "files"
    files_dir.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []
    absent: list[str] = []
    for rel in sorted(set(rel_paths)):
        src = _safe_rel(root, rel)
        if src.is_file() and not src.is_symlink():
            dst = files_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            saved.append(rel)
        elif not src.exists():
            absent.append(rel)
    manifest = {
        "schema_version": 1,
        "id": snap_id,
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "reason": reason,
        "files": saved,
        "absent": absent,
    }
    (snap_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _prune(base, keep)
    return snap_dir


def list_snapshots(target: Path) -> list[dict[str, object]]:
    """Return snapshot manifests under `target`, newest first."""
    base = target.resolve() / SNAPSHOTS_REL
    if not base.is_dir():
        return []
    found: list[dict[str, object]] = []
    for snap_dir in sorted((p for p in base.iterdir() if p.is_dir()), reverse=True):
        manifest = snap_dir / "manifest.json"
        if manifest.is_file():
            found.append(json.loads(manifest.read_text(encoding="utf-8")))
    return found


def restore_snapshot(target: Path, snapshot_id: str) -> dict[str, object]:
    """Restore files recorded in `snapshot_id` byte for byte into `target`."""
    root = target.resolve()
    snap_dir = _safe_rel(root / SNAPSHOTS_REL, snapshot_id)
    manifest_path = snap_dir / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"snapshot not found: {snapshot_id}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    restored: list[str] = []
    removed: list[str] = []
    for rel in manifest.get("files", []):
        dst = _safe_rel(root, rel)
        src = snap_dir / "files" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        restored.append(rel)
    for rel in manifest.get("absent", []):
        dst = _safe_rel(root, rel)
        if dst.is_file() or dst.is_symlink():
            dst.unlink()
            removed.append(rel)
    return {"id": snapshot_id, "restored": restored, "removed": removed}
