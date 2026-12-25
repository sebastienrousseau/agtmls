# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Paired evaluation statistics and pinned evidence schema validation (P1.15, P1.16).

Stdlib-only exact two-sided McNemar test on paired pass/fail outcomes, paired
difference confidence interval, and evidence pinning checks.
"""

from __future__ import annotations

import math

REQUIRED_EVIDENCE_FIELDS = ("model_id", "cli_version", "date", "case_set_sha256", "verdict")
VALID_VERDICTS = {"improved", "no_detectable_change", "regressed"}
Z_95 = 1.959963984540054


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact binomial McNemar p-value for discordant counts (b, c)."""
    if b < 0 or c < 0:
        raise ValueError("discordant counts must be non-negative")
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def paired_ci(diffs: list[float]) -> tuple[float, float, float]:
    """(mean, low_95, high_95) for paired score differences."""
    n = len(diffs)
    if n == 0:
        return 0.0, 0.0, 0.0
    mean = sum(diffs) / n
    if n == 1:
        return round(mean, 4), round(mean, 4), round(mean, 4)
    var = sum((x - mean) ** 2 for x in diffs) / (n - 1)
    margin = Z_95 * math.sqrt(var / n)
    return round(mean, 4), round(mean - margin, 4), round(mean + margin, 4)


def _discordant(without_scores: list[float], with_scores: list[float]) -> tuple[int, int]:
    b = sum(1 for wo, w in zip(without_scores, with_scores) if wo >= 1.0 and w < 1.0)
    c = sum(1 for wo, w in zip(without_scores, with_scores) if wo < 1.0 and w >= 1.0)
    return b, c


def _classify(mean_diff: float, ci_low: float, ci_high: float, p_value: float, alpha: float) -> str:
    significant = p_value < alpha or ci_low > 0.0 or ci_high < 0.0
    if not significant or mean_diff == 0.0:
        return "no_detectable_change"
    return "improved" if mean_diff > 0.0 else "regressed"


def paired_verdict(without_scores: list[float], with_scores: list[float], alpha: float = 0.05) -> dict[str, object]:
    """Paired McNemar + score-difference interval verdict at `alpha`."""
    if len(without_scores) != len(with_scores):
        raise ValueError("without_scores and with_scores must have equal length")
    diffs = [w - wo for wo, w in zip(without_scores, with_scores)]
    b, c = _discordant(without_scores, with_scores)
    p_value = mcnemar_exact(b, c)
    mean_diff, ci_low, ci_high = paired_ci(diffs)
    return {
        "n": len(diffs),
        "alpha": alpha,
        "b": b,
        "c": c,
        "p_value": round(p_value, 6),
        "mean_diff": mean_diff,
        "ci_low": ci_low,
        "ci_high": ci_high,
        "verdict": _classify(mean_diff, ci_low, ci_high, p_value, alpha),
    }


def validate_pinned_evidence(record: dict[str, object]) -> list[str]:
    """Reject evidence records lacking model_id, cli_version, date, case_set_sha256 or verdict."""
    errors = [
        f"missing pinned evidence field: {field}"
        for field in REQUIRED_EVIDENCE_FIELDS
        if not isinstance(record.get(field), str) or not str(record.get(field)).strip()
    ]
    verdict = record.get("verdict")
    if isinstance(verdict, str) and verdict.strip() and verdict not in VALID_VERDICTS:
        errors.append(f"invalid verdict {verdict!r}; expected one of {sorted(VALID_VERDICTS)}")
    return errors
