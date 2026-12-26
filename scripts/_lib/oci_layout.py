# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Stdlib OCI 1.1 Image Layout exporter and verifier for AgtMLS registries (Plan P2.17).

Produces a deterministic OCI 1.1 layout directory readable by `oras` and other
OCI tools, with zero external dependencies:
  oci-layout
  index.json
  blobs/sha256/<digest>   (config, tar.gz registry layer, manifest, optional referrer)
"""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import tarfile
from pathlib import Path

ARTIFACT_TYPE = "application/vnd.agtmls.registry.v1+json"
LAYER_MEDIA_TYPE = "application/vnd.oci.image.layer.v1.tar+gzip"
CONFIG_MEDIA_TYPE = "application/vnd.oci.empty.v1+json"
MANIFEST_MEDIA_TYPE = "application/vnd.oci.image.manifest.v1+json"
INDEX_MEDIA_TYPE = "application/vnd.oci.image.index.v1+json"
SIG_MEDIA_TYPE = "application/vnd.agtmls.signature.v1"


def _write_blob(blobs_dir: Path, data: bytes) -> tuple[str, int]:
    digest_hex = hashlib.sha256(data).hexdigest()
    (blobs_dir / digest_hex).write_bytes(data)
    return f"sha256:{digest_hex}", len(data)


def _deterministic_tar_gz(root: Path) -> bytes:
    """Create a reproducible tar.gz containing index.json and skills/."""
    buf = io.BytesIO()
    with (
        gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as gz,
        tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tar,
    ):
        candidates = [root / "index.json"]
        if (root / "skills").is_dir():
            candidates.extend(sorted(p for p in (root / "skills").rglob("*") if p.is_file()))
        for path in candidates:
            if not path.is_file():
                continue
            data = path.read_bytes()
            info = tarfile.TarInfo(name=path.relative_to(root).as_posix())
            info.size = len(data)
            info.mtime = 0
            info.uid = 0
            info.gid = 0
            info.uname = ""
            info.gname = ""
            info.mode = 0o644
            tar.addfile(info, io.BytesIO(data))
    return buf.getvalue()


def _descriptor(media_type: str, digest_str: str, size: int, extra: dict | None = None) -> dict:
    desc = {"mediaType": media_type, "digest": digest_str, "size": size}
    if extra:
        desc.update(extra)
    return desc


def export_oci_layout(root: Path, out_dir: Path) -> dict:
    """Export an AgtMLS registry checkout into a deterministic OCI 1.1 layout."""
    blobs_dir = out_dir / "blobs" / "sha256"
    blobs_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "oci-layout").write_text(json.dumps({"imageLayoutVersion": "1.0.0"}) + "\n", encoding="utf-8")

    cfg_digest, cfg_size = _write_blob(blobs_dir, b"{}")
    layer_digest, layer_size = _write_blob(blobs_dir, _deterministic_tar_gz(root))

    index_data = json.loads((root / "index.json").read_text(encoding="utf-8"))
    version = str(index_data.get("registry_version", "0.0.0"))
    manifest = {
        "schemaVersion": 2,
        "mediaType": MANIFEST_MEDIA_TYPE,
        "artifactType": ARTIFACT_TYPE,
        "config": _descriptor(CONFIG_MEDIA_TYPE, cfg_digest, cfg_size),
        "layers": [_descriptor(LAYER_MEDIA_TYPE, layer_digest, layer_size)],
        "annotations": {
            "org.opencontainers.image.title": "agtmls",
            "org.opencontainers.image.version": version,
        },
    }
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    m_digest, m_size = _write_blob(blobs_dir, manifest_bytes)
    manifests = [_descriptor(MANIFEST_MEDIA_TYPE, m_digest, m_size, {"artifactType": ARTIFACT_TYPE})]

    sig_path = root / "index.json.sig"
    if sig_path.is_file():
        sig_digest, sig_size = _write_blob(blobs_dir, sig_path.read_bytes())
        ref_manifest = {
            "schemaVersion": 2,
            "mediaType": MANIFEST_MEDIA_TYPE,
            "artifactType": SIG_MEDIA_TYPE,
            "subject": _descriptor(MANIFEST_MEDIA_TYPE, m_digest, m_size),
            "config": _descriptor(CONFIG_MEDIA_TYPE, cfg_digest, cfg_size),
            "layers": [_descriptor(SIG_MEDIA_TYPE, sig_digest, sig_size)],
        }
        ref_bytes = (json.dumps(ref_manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
        r_digest, r_size = _write_blob(blobs_dir, ref_bytes)
        manifests.append(_descriptor(MANIFEST_MEDIA_TYPE, r_digest, r_size, {"artifactType": SIG_MEDIA_TYPE}))

    oci_index = {"schemaVersion": 2, "mediaType": INDEX_MEDIA_TYPE, "manifests": manifests}
    (out_dir / "index.json").write_text(json.dumps(oci_index, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return oci_index


def verify_oci_layout(out_dir: Path) -> list[str]:
    """Verify oci-layout marker, index.json, and every referenced blob digest."""
    errors: list[str] = []
    marker = out_dir / "oci-layout"
    if not marker.is_file() or json.loads(marker.read_text(encoding="utf-8")).get("imageLayoutVersion") != "1.0.0":
        return ["invalid or missing oci-layout marker"]
    idx_path = out_dir / "index.json"
    if not idx_path.is_file():
        return ["missing OCI index.json"]
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    for entry in idx.get("manifests", []):
        digest_str = str(entry.get("digest", ""))
        hex_part = digest_str.removeprefix("sha256:")
        blob = out_dir / "blobs" / "sha256" / hex_part
        if not blob.is_file():
            errors.append(f"missing blob {digest_str}")
            continue
        actual = f"sha256:{hashlib.sha256(blob.read_bytes()).hexdigest()}"
        if actual != digest_str:
            errors.append(f"blob digest mismatch: expected {digest_str}, got {actual}")
    return errors
