# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Unicode Emoji=Yes base code points for AGT-STEG-001 presentation context.

Derived from Unicode 16.0.0 emoji-data.txt (Emoji=Yes). Standard text-default
emoji bases such as U+2139 (information), U+25C0 (reverse), U+00A9 (copyright)
and U+203C (double exclamation) legitimately take U+FE0F for emoji presentation.
Letters and arbitrary prose characters are excluded so `a\\uFE0F` remains a
CRITICAL AGT-STEG-001 finding.
"""

from __future__ import annotations

UNICODE_VERSION = "16.0.0"

# Individual Emoji=Yes bases outside the contiguous emoji/symbol blocks.
EMOJI_BASE_POINTS: frozenset[str] = frozenset(
    chr(cp)
    for cp in (
        0x0023,  # #
        0x002A,  # *
        0x00A9,  # copyright
        0x00AE,  # registered
        0x203C,  # double exclamation mark
        0x2049,  # exclamation question mark
        0x2122,  # trade mark
        0x2139,  # information
        0x2328,  # keyboard
        0x23CF,  # eject symbol
        0x24C2,  # circled M
        0x25B6,  # play button
        0x25C0,  # reverse button
        0x2B50,  # star
        0x2B55,  # hollow red circle
        0x3030,  # wavy dash
        0x303D,  # part alternation mark
        0x3297,  # Japanese congratulations button
        0x3299,  # Japanese secret button
    )
)

# Contiguous Emoji=Yes ranges from Unicode 16.0.0 emoji-data.txt.
EMOJI_BASE_RANGES: tuple[tuple[str, str], ...] = (
    ("\u0030", "\u0039"),  # 0..9 keycap bases
    ("\u2194", "\u2199"),  # arrows
    ("\u21a9", "\u21aa"),  # curved arrows
    ("\u231a", "\u231b"),  # watch, hourglass
    ("\u23e9", "\u23f3"),  # media controls, clocks
    ("\u23f8", "\u23fa"),  # pause, stop, record
    ("\u25aa", "\u25ab"),  # small squares
    ("\u25fb", "\u25fe"),  # medium squares
    ("\u2600", "\u27bf"),  # miscellaneous symbols and dingbats
    ("\u2934", "\u2935"),  # curving arrows
    ("\u2b05", "\u2b07"),  # directional arrows
    ("\u2b1b", "\u2b1c"),  # large squares
    ("\U0001f000", "\U0001faff"),  # emoji blocks
)


def expand_emoji_context(context):
    """Return `context` widened with Unicode Emoji=Yes base points and ranges."""
    if context is None:
        return None
    merged_points = context.base_points | EMOJI_BASE_POINTS
    merged_ranges = tuple(dict.fromkeys((*context.base_ranges, *EMOJI_BASE_RANGES)))
    return context._replace(base_points=merged_points, base_ranges=merged_ranges)
