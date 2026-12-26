# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Private registry mirror verification over file:// or https:// (Plan P2.15).

Verifies an external or air-gapped registry mirror's skill digests against its
`index.json` and enforces `agtmls-policy.json` allowed-signer rules offline.
Plain `http://` URIs are refused.
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urlparse

from . import digest, policy_file, signatures


class MirrorReport(NamedTuple):
    registry: str
    ok: bool
    skills_checked: int
    drift: list[dict[str, str]]
    errors: list[str]


def parse_registry_uri(uri: str) -> tuple[str, str]:
    """Return `(scheme, location)` for `file://` or `https://`; refuse others."""
    parsed = urlparse(uri)
    if parsed.scheme == "file":
        path = parsed.path
        if not path:
            raise ValueError(f"empty file:// registry path: {uri!r}")
        return "file", path
    if parsed.scheme == "https" and parsed.netloc:
        return "https", uri.rstrip("/")
    raise ValueError(f"unsupported or insecure registry URI (use file:// or https://): {uri!r}")


def _check_signature_policy(mirror_root: Path, policy_path: Path | None) -> list[str]:
    if policy_path is None:
        return []
    policy = policy_file.load_policy(policy_path)
    errors = policy_file.validate_policy(policy)
    if errors:
        return errors
    sig_path = mirror_root / "index.json.sig"
    if policy.get("allowed_signers") and not sig_path.is_file():
        return ["mirror index.json is unsigned and policy requires allowed_signers"]
    if sig_path.is_file() and (mirror_root / "ALLOWED_SIGNERS").is_file():
        status = signatures.verify(
            mirror_root / "index.json", sig_path, mirror_root / "ALLOWED_SIGNERS", signatures.INDEX_NAMESPACE
        )
        if status != "verified":
            return [f"mirror signature verification failed: {status}"]
    return []


def verify_local_mirror(mirror_root: Path, policy_path: Path | None = None) -> MirrorReport:
    """Verify every skill digest in a local mirror directory against its index.json."""
    uri = f"file://{mirror_root.resolve().as_posix()}"
    index_path = mirror_root / "index.json"
    if not index_path.is_file():
        return MirrorReport(uri, False, 0, [], [f"missing index.json in {mirror_root}"])
    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
    except ValueError as exc:
        return MirrorReport(uri, False, 0, [], [f"invalid index.json: {exc}"])
    skills = index.get("skills", []) if isinstance(index, dict) else []
    drift: list[dict[str, str]] = []
    for skill in skills:
        expected = str(skill.get("integrity") or "")
        sdir = mirror_root / str(skill.get("path", ""))
        if not sdir.is_dir():
            drift.append({"skill": str(skill.get("name")), "expected": expected, "actual": "<missing>"})
            continue
        actual = digest.skill_digest(sdir)
        if actual != expected:
            drift.append({"skill": str(skill.get("name")), "expected": expected, "actual": actual})
    errors = _check_signature_policy(mirror_root, policy_path)
    return MirrorReport(uri, not drift and not errors, len(skills), drift, errors)


def verify_https_registry(base_url: str, timeout: int = 15) -> MirrorReport:
    """Fetch and structurally verify an HTTPS registry's index.json."""
    url = f"{base_url.rstrip('/')}/index.json"
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "agtmls"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (OSError, ValueError) as exc:
        return MirrorReport(base_url, False, 0, [], [f"failed to fetch {url}: {exc}"])
    skills = data.get("skills", []) if isinstance(data, dict) else []
    missing_digest = [
        {"skill": str(s.get("name")), "expected": "<sha256>", "actual": "<missing>"}
        for s in skills
        if not str(s.get("integrity", "")).startswith("sha256:")
    ]
    return MirrorReport(base_url, bool(skills) and not missing_digest, len(skills), missing_digest, [])


def verify_registry_uri(uri: str, policy_path: Path | None = None) -> MirrorReport:
    """Dispatch private registry verification by validated scheme."""
    scheme, location = parse_registry_uri(uri)
    if scheme == "file":
        return verify_local_mirror(Path(location), policy_path)
    return verify_https_registry(location)
