# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Binary file detection for the static security analyzer.

Text-pattern and steganography rules must not scan binary files as UTF-8 text:
random compressed bytes in PNG images decode to U+061C or U+00AD sequences and
produce false CRITICAL AGT-STEG-001 findings. A file is binary when its first
8 KiB contain a NUL byte or start with a known binary magic header.
"""

from __future__ import annotations

from pathlib import Path

BINARY_PROBE_BYTES = 8192

MAGIC_PREFIXES: tuple[bytes, ...] = (
    b"\x89PNG\r\n\x1a\n",
    b"\xff\xd8\xff",
    b"GIF87a",
    b"GIF89a",
    b"%PDF-",
    b"PK\x03\x04",
    b"PK\x05\x06",
    b"\x1f\x8b",
    b"BZh",
    b"\xfd7zXZ\x00",
    b"\x28\xb5\x2f\xfd",
    b"7z\xbc\xaf\x27\x1c",
    b"\x7fELF",
    b"\x00asm",
    b"SQLite format 3\x00",
    b"wOFF",
    b"wOF2",
    b"OggS",
    b"fLaC",
    b"ID3",
)


def is_binary_bytes(head: bytes) -> bool:
    """True when `head` contains a NUL byte or a known binary magic signature."""
    if b"\x00" in head:
        return True
    if any(head.startswith(magic) for magic in MAGIC_PREFIXES):
        return True
    return head.startswith(b"RIFF") and head[8:12] == b"WEBP"


def is_binary(path: Path) -> bool:
    """True when `path` is a binary file; False if text or unreadable."""
    try:
        with path.open("rb") as handle:
            head = handle.read(BINARY_PROBE_BYTES)
    except OSError:
        return False
    return is_binary_bytes(head)
