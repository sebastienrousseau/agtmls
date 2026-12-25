# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Local policy enforcement for agtmls-policy.json (Plan P1.21).

Enforces org or repository constraints locally without telemetry or network:
allowed_signers, max_severity, required_attestations, denied_capabilities,
allowed_targets, pins, forbidden_rules and trusted_publishers.
"""

from __future__ import annotations

import json
from pathlib import Path

SEVERITY_RANK = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3}
ALLOWED_KEYS = {
    "schema_version",
    "allowed_signers",
    "max_severity",
    "required_attestations",
    "denied_capabilities",
    "allowed_targets",
    "pins",
    "forbidden_rules",
    "trusted_publishers",
}
LIST_KEYS = (
    "allowed_signers",
    "required_attestations",
    "denied_capabilities",
    "allowed_targets",
    "forbidden_rules",
    "trusted_publishers",
)


def load_policy(path: Path) -> dict[str, object]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise TypeError("policy must be a JSON object")
    return data


def _is_str_list(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _is_str_map(value: object) -> bool:
    return isinstance(value, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in value.items())


def validate_policy(policy: dict[str, object]) -> list[str]:
    """Schema validation for agtmls-policy.json."""
    errors = [f"unknown policy key: {k}" for k in sorted(set(policy) - ALLOWED_KEYS)]
    if "max_severity" in policy and str(policy["max_severity"]).upper() not in SEVERITY_RANK:
        errors.append(f"invalid max_severity: {policy['max_severity']!r}")
    errors += [f"{key} must be a list of strings" for key in LIST_KEYS if key in policy and not _is_str_list(policy[key])]
    if "pins" in policy and not _is_str_map(policy["pins"]):
        errors.append("pins must map skill names to digest strings")
    return errors


def _finding_denials(policy: dict[str, object], findings: list[dict[str, object]]) -> list[str]:
    denials: list[str] = []
    max_sev = policy.get("max_severity")
    limit = SEVERITY_RANK[str(max_sev).upper()] if isinstance(max_sev, str) and max_sev.upper() in SEVERITY_RANK else None
    forbidden = set(policy.get("forbidden_rules") or [])
    for item in findings:
        rule = str(item.get("rule", ""))
        sev = str(item.get("severity", "LOW")).upper()
        if rule in forbidden:
            denials.append(f"forbidden rule fired: {rule}")
        if limit is not None and SEVERITY_RANK.get(sev, 0) > limit:
            denials.append(f"finding {rule} severity {sev} exceeds max_severity {str(max_sev).upper()}")
    return denials


def _trust_denials(policy: dict[str, object], signed: bool, signer: str | None, publisher: str | None) -> list[str]:
    denials: list[str] = []
    allowed_signers = list(policy.get("allowed_signers") or [])
    if allowed_signers:
        if not signed:
            denials.append("unsigned index or artifact refused: policy requires allowed_signers")
        elif signer not in allowed_signers:
            denials.append(f"signer {signer!r} is not in allowed_signers")
    trusted = list(policy.get("trusted_publishers") or [])
    if trusted and publisher not in trusted:
        denials.append(f"publisher {publisher!r} is not in trusted_publishers")
    return denials


def _pin_denials(pins: dict[str, str], digests: dict[str, str]) -> list[str]:
    return [
        f"pin mismatch for {name}: got {digests.get(name)!r}, expected {expected!r}"
        for name, expected in sorted(pins.items())
        if digests.get(name) != expected
    ]


def _surface_denials(
    policy: dict[str, object],
    target: str | None,
    capabilities: list[str],
    attestations: list[str],
    digests: dict[str, str],
) -> list[str]:
    allowed_targets = list(policy.get("allowed_targets") or [])
    denials = [f"target {target!r} is not in allowed_targets"] if allowed_targets and target not in allowed_targets else []
    denials += [f"capability {cap!r} is denied by policy"
                for cap in sorted(set(capabilities) & set(policy.get("denied_capabilities") or []))]
    denials += [f"required attestation missing: {req}"
                for req in sorted(set(policy.get("required_attestations") or []) - set(attestations))]
    return denials + _pin_denials(dict(policy.get("pins") or {}), digests)


def evaluate_policy(
    policy: dict[str, object],
    findings: list[dict[str, object]] | None = None,
    *,
    target: str | None = None,
    signed: bool = False,
    signer: str | None = None,
    publisher: str | None = None,
    capabilities: list[str] | None = None,
    attestations: list[str] | None = None,
    digests: dict[str, str] | None = None,
) -> list[str]:
    """Return a list of explicit denial reasons; empty means policy passed."""
    return (
        _finding_denials(policy, findings or [])
        + _trust_denials(policy, signed, signer, publisher)
        + _surface_denials(policy, target, capabilities or [], attestations or [], digests or {})
    )
