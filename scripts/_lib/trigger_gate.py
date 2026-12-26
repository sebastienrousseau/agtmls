# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Budget-capped paired trigger evaluation gate (Plan P1.13 & Decision D10).

Enforces Decision D10 hard caps before any paid real-model trigger run starts
(USD 25 per experiment, USD 100 per month) and grades paired before/after
results with exact McNemar + 95% paired CI via `_lib/stats.py`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import NamedTuple

from . import stats

MAX_EXPERIMENT_USD = 25.0
MAX_MONTH_USD = 100.0


class GateResult(NamedTuple):
    verdict: str
    delta: float
    ci_low: float
    ci_high: float
    p_value: float
    errors: list[str]


def check_budget(estimated_usd: float, month_spend_usd: float) -> list[str]:
    """Enforce Decision D10 hard spend ceilings before launching a model run."""
    errors: list[str] = []
    if estimated_usd < 0 or month_spend_usd < 0:
        return ["spend values must be non-negative"]
    if estimated_usd > MAX_EXPERIMENT_USD:
        errors.append(f"estimated cost ${estimated_usd:.2f} exceeds D10 per-experiment cap of ${MAX_EXPERIMENT_USD:.2f}")
    if month_spend_usd + estimated_usd > MAX_MONTH_USD:
        errors.append(
            f"projected monthly spend ${month_spend_usd + estimated_usd:.2f} exceeds D10 monthly cap of ${MAX_MONTH_USD:.2f}"
        )
    return errors


def evaluate_evidence(record: dict) -> GateResult:
    """Validate pinned evidence metadata and compute paired trigger verdict."""
    errors = stats.validate_pinned_evidence(record)
    before = record.get("before")
    after = record.get("after")
    if not isinstance(before, list) or not isinstance(after, list) or len(before) != len(after) or not before:
        return GateResult("INVALID", 0.0, 0.0, 0.0, 1.0, [*errors, "before and after must be equal non-empty bool lists"])
    if errors:
        return GateResult("INVALID", 0.0, 0.0, 0.0, 1.0, errors)
    result = stats.paired_verdict([1.0 if x else 0.0 for x in before], [1.0 if x else 0.0 for x in after])
    return GateResult(
        str(result["verdict"]).upper(),
        float(result["mean_diff"]),
        float(result["ci_low"]),
        float(result["ci_high"]),
        float(result["p_value"]),
        [],
    )


def load_spend_ledger(path: Path) -> float:
    """Read cumulative monthly spend from a JSON ledger, or 0.0 if absent."""
    if not path.is_file():
        return 0.0
    data = json.loads(path.read_text(encoding="utf-8"))
    return float(data.get("month_spend_usd", 0.0)) if isinstance(data, dict) else 0.0
