# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Export supporting audit and invocation evidence in JSON or CSV (Plan P2.16).

Emits deterministic supporting evidence records from `.agtmls/runs/*.json`
and optional lockfile state. Output is explicitly labeled as supporting
evidence rather than compliance certification.
"""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path

CSV_FIELDS = ("run_id", "recorded_at", "skill", "outcome", "risk_level", "commands_count", "files_count")


def load_runs(runs_dir: Path) -> list[dict]:
    """Load recorded evidence JSON records sorted deterministically by `(recorded_at, run_id)`."""
    if not runs_dir.is_dir():
        return []
    records: list[dict] = []
    for path in sorted(runs_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("skill"), str):
            records.append(data)
    return sorted(records, key=lambda r: (str(r.get("recorded_at", "")), str(r.get("run_id", ""))))


def normalize_record(rec: dict) -> dict[str, object]:
    policy = rec.get("safety_policy") if isinstance(rec.get("safety_policy"), dict) else {}
    commands = rec.get("commands") if isinstance(rec.get("commands"), list) else []
    files = rec.get("files") if isinstance(rec.get("files"), list) else []
    return {
        "run_id": str(rec.get("run_id", "")),
        "recorded_at": str(rec.get("recorded_at", "")),
        "skill": str(rec.get("skill", "")),
        "outcome": str(rec.get("outcome", "")),
        "risk_level": str(policy.get("risk_level", "unknown")),
        "commands_count": len(commands),
        "files_count": len(files),
    }


def export_evidence(runs_dir: Path, fmt: str = "json") -> str:
    """Serialize supporting evidence records as deterministic JSON or CSV."""
    rows = [normalize_record(r) for r in load_runs(runs_dir)]
    if fmt == "json":
        payload = {
            "schema_version": 1,
            "kind": "supporting_evidence",
            "records_count": len(rows),
            "records": rows,
        }
        return json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if fmt == "csv":
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=CSV_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return buf.getvalue()
    raise ValueError(f"unsupported evidence export format: {fmt!r}")
