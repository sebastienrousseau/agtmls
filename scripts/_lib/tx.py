# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Crash-safe workspace install transactions with locking and journaling (Plan P1.4).

Stages files beside their live destination, records phases in
`.agtmls/tx-journal.json`, swaps atomically with `os.replace`, and rolls back
or recovers cleanly if an earlier install was interrupted.
"""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

from . import digest

LOCK_REL = Path(".agtmls") / ".install.lock"
JOURNAL_REL = Path(".agtmls") / "tx-journal.json"
STAGE_SUFFIX = ".agtmls-stage"
BACKUP_SUFFIX = ".agtmls-prev"


class TransactionError(RuntimeError):
    """Raised when a workspace install lock or swap cannot proceed safely."""


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _remove_path(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def _write_json_atomic(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp.{os.getpid()}")
    tmp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)


class WorkspaceLock:
    """Exclusive per-workspace lockfile using atomic O_CREAT|O_EXCL creation."""

    def __init__(self, target: Path) -> None:
        self.lock_path = target / LOCK_REL

    def __enter__(self):
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
        try:
            fd = os.open(self.lock_path, flags, 0o600)
        except FileExistsError as exc:
            raise TransactionError(f"concurrent install lock active: {self.lock_path}") from exc
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(f"{os.getpid()}\n{_now_iso()}\n")
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if self.lock_path.exists():
            self.lock_path.unlink()


def _stage_entry(src: Path, staged: Path, copy: bool) -> None:
    _remove_path(staged)
    staged.parent.mkdir(parents=True, exist_ok=True)
    if copy:
        if src.is_dir():
            digest.copy_tree(src, staged)
        else:
            shutil.copy2(src, staged)
        return
    try:
        staged.symlink_to(src, target_is_directory=src.is_dir())
    except OSError:
        if src.is_dir():
            digest.copy_tree(src, staged)
        else:
            shutil.copy2(src, staged)


def _restore_entry(dst: Path, backup: Path) -> None:
    if backup.exists() or backup.is_symlink():
        _remove_path(dst)
        os.replace(backup, dst)


def recover(target: Path) -> bool:
    """Recover an unfinished transaction journal if one exists. Returns True if recovered."""
    journal_path = target / JOURNAL_REL
    if not journal_path.is_file():
        return False
    try:
        data = json.loads(journal_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        journal_path.unlink(missing_ok=True)
        return True
    for entry in reversed(data.get("entries", [])):
        dst = Path(entry["dst"])
        staged = Path(entry["staged"])
        backup = Path(entry["backup"])
        _remove_path(staged)
        _restore_entry(dst, backup)
    journal_path.unlink(missing_ok=True)
    return True


class InstallTransaction:
    """Stage-beside-live transaction with journaled rollback."""

    def __init__(self, target: Path) -> None:
        self.target = target
        self.journal_path = target / JOURNAL_REL
        self.entries: list[dict[str, str]] = []
        self.phase = "staging"

    def _save_journal(self) -> None:
        _write_json_atomic(
            self.journal_path,
            {"schema_version": 1, "phase": self.phase, "updated_at": _now_iso(), "entries": self.entries},
        )

    def stage(self, src: Path, dst: Path, copy: bool) -> Path:
        """Stage `src` beside `dst` and record the entry in the phase journal."""
        staged = dst.with_name(f"{dst.name}{STAGE_SUFFIX}")
        backup = dst.with_name(f"{dst.name}{BACKUP_SUFFIX}")
        _stage_entry(src, staged, copy)
        self.entries.append({"dst": str(dst), "staged": str(staged), "backup": str(backup)})
        self._save_journal()
        return staged

    def commit(self) -> None:
        """Swap every staged entry into its live path, rolling back on any failure."""
        self.phase = "swapping"
        self._save_journal()
        try:
            for entry in self.entries:
                dst, staged, backup = Path(entry["dst"]), Path(entry["staged"]), Path(entry["backup"])
                _remove_path(backup)
                if dst.exists() or dst.is_symlink():
                    os.replace(dst, backup)
                os.replace(staged, dst)
        except OSError:
            self.rollback()
            raise
        for entry in self.entries:
            _remove_path(Path(entry["backup"]))
        self.phase = "committed"
        self.journal_path.unlink(missing_ok=True)

    def rollback(self) -> None:
        """Undo staged and swapped entries and remove the transaction journal."""
        self.phase = "rolled_back"
        for entry in reversed(self.entries):
            dst, staged, backup = Path(entry["dst"]), Path(entry["staged"]), Path(entry["backup"])
            _remove_path(staged)
            _restore_entry(dst, backup)
        self.journal_path.unlink(missing_ok=True)
