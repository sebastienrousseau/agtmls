#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Flag skill descriptions that have drifted into each other.

The router picks skills by description. As a catalog grows, two descriptions
can become so similar that the router can't tell them apart — the dominant
real-world failure mode for a bundle like noyalib's. This computes pairwise
TF-IDF cosine similarity across every skill `description` and flags pairs that
are too close.

Zero-dependency (stdlib only). WARN at >= WARN_AT, FAIL at >= FAIL_AT.
Idea adopted from addyosmani/agent-skills (MIT); implementation original.
"""

from __future__ import annotations

import math
import re
import sys
from collections import Counter
from pathlib import Path

WARN_AT = 0.50
FAIL_AT = 0.75

# Built-in slash/skill names reserved by Claude Code and OpenAI Codex (Plan P2.5).
BUILTIN_NAMES: dict[str, str] = {
    "batch": "Claude Code",
    "code-review": "Claude Code",
    "debug": "Claude Code",
    "loop": "Claude Code",
    "plugin-creator": "OpenAI Codex",
    "run": "Claude Code",
    "security-review": "Claude Code",
    "skill-creator": "OpenAI Codex",
    "skill-installer": "OpenAI Codex",
    "verify": "Claude Code",
}

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import frontmatter, skill_roots  # noqa: E402  (scripts path first)

SKILLS_DIR = ROOT / "skills"

# Terms shared by every skill in a single-project family carry no signal and
# would inflate similarity; drop the obvious stopwords + project boilerplate.
STOP = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "with", "when", "this", "that", "is", "are", "be", "it", "its", "as", "at", "by", "from", "into", "you", "your", "load", "use", "uses", "using", "skill", "covers", "see", "also", "not", "need", "needs", "which", "what", "how", "do", "does", "noyalib", "repo", "v0", "0", "14", "date", "stamped", "branch", "feat", "release"
}
TOKEN = re.compile(r"[a-z0-9_]+")


def frontmatter_description(text: str) -> str:
    """The description, continuation lines joined by spaces; "" when absent."""
    return (frontmatter.fields(text, " ") or {}).get("description", "")


def vector(desc: str) -> Counter:
    toks = [t for t in TOKEN.findall(desc.lower()) if t not in STOP and len(t) > 1]
    return Counter(toks)


def tfidf(vectors: list[Counter]) -> list[dict[str, float]]:
    n = len(vectors)
    df: Counter = Counter()
    for v in vectors:
        df.update(v.keys())
    out = []
    for v in vectors:
        total = sum(v.values()) or 1
        vec = {}
        for term, count in v.items():
            idf = math.log((n + 1) / (df[term] + 1)) + 1.0
            vec[term] = (count / total) * idf
        out.append(vec)
    return out


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    common = set(a) & set(b)
    dot = sum(a[t] * b[t] for t in common)
    na = math.sqrt(sum(x * x for x in a.values()))
    nb = math.sqrt(sum(x * x for x in b.values()))
    return dot / (na * nb) if na and nb else 0.0


def similarity_pairs(names: list[str], descs: list[str]) -> list[tuple[float, str, str]]:
    """(cosine similarity, name, name) for every pair of skills, most similar first."""
    vecs = tfidf([vector(d) for d in descs])
    pairs = [
        (cosine(vecs[i], vecs[j]), names[i], names[j])
        for i in range(len(names))
        for j in range(i + 1, len(names))
    ]
    pairs.sort(reverse=True)
    return pairs


def print_top(pairs: list[tuple[float, str, str]], count: int) -> None:
    print(f"Top description similarities ({count} skills):")
    for sim, a, b in pairs[:8]:
        flag = "FAIL" if sim >= FAIL_AT else "warn" if sim >= WARN_AT else "ok"
        print(f"  {sim:.2f} [{flag}]  {a}  <->  {b}")


def builtin_collisions(names: list[str]) -> list[tuple[str, str]]:
    """(skill_name, agent) pairs that collide with a built-in agent skill."""
    return [(name, BUILTIN_NAMES[name]) for name in sorted(names) if name in BUILTIN_NAMES]


def _print_builtins(builtins: list[tuple[str, str]]) -> None:
    for name, agent in builtins:
        print(f"FAIL: skill {name!r} collides with {agent} built-in command/skill")


def main() -> int:
    skills = skill_roots.skill_files(ROOT)
    names = [s.parent.name for s in skills]
    descs = [frontmatter_description(s.read_text(encoding="utf-8")) for s in skills]
    pairs = similarity_pairs(names, descs)
    builtins = builtin_collisions(names)

    warns = [p for p in pairs if p[0] >= WARN_AT]
    fails = [p for p in pairs if p[0] >= FAIL_AT]
    print_top(pairs, len(skills))

    print()
    if builtins:
        _print_builtins(builtins)
        return 1
    if fails:
        print(f"FAIL: {len(fails)} pair(s) >= {FAIL_AT:.2f} — descriptions too similar to route between")
        return 1
    if warns:
        print(f"WARN: {len(warns)} pair(s) >= {WARN_AT:.2f} (advisory) — watch for drift")
    print("OK: no description collisions above the fail threshold")
    return 0


if __name__ == "__main__":
    sys.exit(main())
