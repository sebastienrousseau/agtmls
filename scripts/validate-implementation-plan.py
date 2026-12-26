#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Validate docs/IMPLEMENTATION-PLAN.md against AGENTS.md section 13.

Checks title shape (`<repo> - Plan`), all 14 numbered sections in order, ISO
dates and review freshness (<= 30 days), zero em dashes, fixed label
vocabularies, finding-to-item-to-release-map chain, decision references, and
both scorecards with exact mean averages. Stdlib only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = ROOT / "docs" / "IMPLEMENTATION-PLAN.md"

SECTIONS = (
    "Status",
    "Decisions",
    "Snapshot",
    "Commercial Lens",
    "Scored Audit",
    "Findings",
    "The Plan",
    "Risks and Trade-offs",
    "Not to Build",
    "Definition of Done",
    "Method and Evidence",
    "Family Members",
    "Sources",
    "Plan History",
)
ENGINEERING = (
    "Architecture and Features",
    "Performance and Resources",
    "Security and Supply Chain",
    "Verification and Reliability",
    "Product, DX and Observability",
)
REPOSITORY = tuple(f"C{n}" for n in range(1, 9))
VOCAB = {
    "Mark": ("Kept", "Modified", "Added", "Cut"),
    "State": ("Done", "Partial", "Next", "Open", "Blocked", "Dropped"),
    "Severity": ("Critical", "High", "Medium", "Low"),
    "Provenance": ("Verified", "Read", "Claimed", "Inferred", "Unverified"),
}
CLOSED = {"Done", "Cut", "Dropped"}
H1 = re.compile(r"^# (.+?)\s*$", re.MULTILINE)
H2 = re.compile(r"^## (\d+)\. (.+?)\s*$", re.MULTILINE)
DETAIL = re.compile(r"^#### (P[0-2]\.\d+)\. ", re.MULTILINE)
ITEM_ID = re.compile(r"\bP[0-2]\.\d+\b")
DECISION_ID = re.compile(r"\bD\d+\b")
BASELINE = re.compile(r"`[^/`\s]+/([^`\s]+)`")


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _tables(text: str) -> list[list[dict[str, str]]]:
    found: list[list[dict[str, str]]] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        sep = i + 1 < len(lines) and set(lines[i + 1].strip()) <= set("|-: ")
        if lines[i].lstrip().startswith("|") and sep:
            header = _cells(lines[i])
            i += 2
            rows: list[dict[str, str]] = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(dict(zip(header, _cells(lines[i]))))
                i += 1
            found.append(rows)
        else:
            i += 1
    return found


def _sections(text: str) -> tuple[str, list[tuple[int, str, str]]]:
    heads = list(H2.finditer(text))
    preamble = text[: heads[0].start()] if heads else text
    result = []
    for idx, match in enumerate(heads):
        end = heads[idx + 1].start() if idx + 1 < len(heads) else len(text)
        result.append((int(match.group(1)), match.group(2), text[match.end() : end]))
    return preamble, result


def _fields(preamble: str) -> dict[str, str]:
    for rows in _tables(preamble):
        if rows and "Field" in rows[0]:
            return {row["Field"]: row.get("Value", "") for row in rows}
    return {}


def date_errors(meta: dict[str, str], today: dt.date) -> list[str]:
    try:
        as_of = dt.date.fromisoformat(meta.get("As of", "").strip())
        review = dt.date.fromisoformat(meta.get("Next review", "").strip())
    except ValueError:
        return ["As of and Next review must be ISO dates (YYYY-MM-DD)"]
    errors = []
    if review < today:
        errors.append(f"Next review {review} is in the past")
    if (review - as_of).days > 30:
        errors.append(f"Next review {review} is more than 30 days after As of {as_of}")
    return errors


def _vocab_errors(text: str) -> list[str]:
    errors = []
    for rows in _tables(text):
        for row in rows:
            for col in VOCAB.keys() & row.keys():
                first = re.split(r"[\s(,]", row[col].strip(), maxsplit=1)[0]
                if first not in VOCAB[col]:
                    errors.append(f"{col} {row[col]!r} is not in {', '.join(VOCAB[col])}")
    return errors


def scorecard_errors(rows: list[dict[str, str]], key: str, names: tuple[str, ...]) -> list[str]:
    body = [r for r in rows if "Average" not in " ".join(r.values())]
    avg = [r for r in rows if "Average" in " ".join(r.values())]
    if tuple(r.get(key, "") for r in body) != names:
        return [f"scorecard categories do not match {names}"]
    if not avg:
        return ["scorecard missing Average row"]
    scores = [int(r["Score"].strip("*").split("/")[0]) for r in body]
    expected = f"{sum(scores) / len(scores):.1f}"
    shown = avg[0]["Score"].strip("*")
    return [] if shown == expected else [f"scorecard average {shown} != {expected}"]


def _known_items(sec7: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for rows in _tables(sec7):
        for row in rows:
            match = ITEM_ID.match(row.get("Item", ""))
            if match and "State" in row:
                found[match.group(0)] = row["State"].split()[0]
    return found


def _finding_chain_errors(sec6: str, known: dict[str, str]) -> list[str]:
    errors = []
    for rows in _tables(sec6):
        for row in rows:
            for item in ITEM_ID.findall(row.get("Fixed By", "")):
                if item not in known:
                    errors.append(f"{row.get('ID', '?')}: unknown item {item}")
    return errors


def _open_item_errors(sec7: str, known: dict[str, str]) -> list[str]:
    details = set(DETAIL.findall(sec7))
    pos = sec7.find("### Release Map")
    mapped = set(ITEM_ID.findall(sec7[pos:])) if pos >= 0 else set()
    errors = []
    for item, state in known.items():
        if state in CLOSED:
            continue
        if item not in details:
            errors.append(f"{item} ({state}) has no detail block")
        if item not in mapped:
            errors.append(f"{item} ({state}) is missing from Release Map")
    return errors


def _chain_errors(sec_map: dict[int, str]) -> list[str]:
    sec7 = sec_map.get(7, "")
    known = _known_items(sec7)
    listed_d = set(DECISION_ID.findall(sec_map.get(2, "")))
    decision_errs = [f"{d} named in section 7 but missing from section 2"
                     for d in sorted(set(DECISION_ID.findall(sec7)) - listed_d)]
    return _finding_chain_errors(sec_map.get(6, ""), known) + _open_item_errors(sec7, known) + decision_errs


def _title_and_structure(text: str, meta: dict[str, str], secs: list[tuple[int, str, str]]) -> list[str]:
    match = H1.search(text)
    base = BASELINE.search(meta.get("Baseline", ""))
    errors = []
    if not match or not base or match.group(1) != f"{base.group(1)} - Plan":
        errors.append("H1 title must match `<repo> - Plan` from Baseline")
    if [(n, t) for n, t, _ in secs] != list(enumerate(SECTIONS, start=1)):
        errors.append("plan sections must match the 14 standard sections in order")
    if "\u2014" in text:
        errors.append("plan contains an em dash (U+2014)")
    return errors


def _all_scorecards(preamble: str, sec5: str) -> list[str]:
    eng = [rows for rows in _tables(preamble) if rows and "Category" in rows[0]]
    repo = [rows for rows in _tables(sec5) if rows and rows[0].get("#") == "C1"]
    errors = scorecard_errors(eng[0], "Category", ENGINEERING) if eng else ["missing Engineering Scorecard"]
    errors += scorecard_errors(repo[0], "#", REPOSITORY) if repo else ["missing Repository Standard table"]
    return errors


def check_plan(text: str, today: dt.date) -> list[str]:
    preamble, secs = _sections(text)
    meta = _fields(preamble)
    sec_map = {n: body for n, _, body in secs}
    return (
        _title_and_structure(text, meta, secs)
        + date_errors(meta, today)
        + _vocab_errors(text)
        + _chain_errors(sec_map)
        + _all_scorecards(preamble, sec_map.get(5, ""))
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plan", nargs="?", type=Path, default=PLAN)
    parser.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    args = parser.parse_args(argv)
    if not args.plan.is_file():
        print(f"FAIL: {args.plan} not found")
        return 1
    errors = check_plan(args.plan.read_text(encoding="utf-8"), args.today)
    if errors:
        for err in errors:
            print(f"FAIL: {err}")
        return 1
    print(f"OK: {args.plan.name} conforms to IMPLEMENTATION-PLAN-TEMPLATE.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
