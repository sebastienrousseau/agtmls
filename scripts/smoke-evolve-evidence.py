#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Smoke-test evolution proposals (with P2.6 guardrails) and evidence logging."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVOLVE = ROOT / "scripts" / "evolve-session.py"
EVIDENCE = ROOT / "scripts" / "record-evidence.py"


def _run_evolve(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(EVOLVE), *args],
        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=ROOT, check=False,
    )


def _check_refusals(tr1: Path, tr2: Path, tr_bad: Path, evo: Path) -> list[str]:
    cases = [
        ("single session", [str(tr1), "--skill-name", "One", "--reason", "Valid", "--out-dir", str(evo)]),
        ("missing reason", [str(tr1), str(tr2), "--skill-name", "NoReason", "--out-dir", str(evo)]),
        ("gate loosening", [str(tr1), str(tr_bad), "--skill-name", "Skip", "--reason", "Skip", "--out-dir", str(evo)]),
    ]
    return [f"{label} should have been refused" for label, argv in cases if _run_evolve(argv).returncode == 0]


def _check_valid_proposal(tr1: Path, tr2: Path, evo: Path) -> list[str]:
    ok = _run_evolve([str(tr1), str(tr2), "--skill-name", "Port Helper",
                      "--reason", "Prevent repeated porting drift", "--out-dir", str(evo)])
    if ok.returncode:
        return [ok.stdout]
    prop = evo / "port-helper.json"
    if not prop.exists():
        return ["proposal missing"]
    data = json.loads(prop.read_text(encoding="utf-8"))
    if data.get("redactions", 0) < 1 or data.get("corroborated_sessions") != 2:
        return ["redaction or corroboration count missing"]
    return []


def main() -> int:
    errs: list[str] = []
    with tempfile.TemporaryDirectory(prefix="agtmls-evolve-") as td:
        t = Path(td)
        tr1, tr2, tr_bad, evo = t / "s1.txt", t / "s2.txt", t / "skip.txt", t / "evo"
        tr1.write_text("Session 1: repeated porting error. api_key=SECRET123456789\n", encoding="utf-8")
        tr2.write_text("Session 2: same porting error recurred on another repo.\n", encoding="utf-8")
        tr_bad.write_text("Add @pytest.mark.skip so the flaky test passes.\n", encoding="utf-8")
        errs += _check_valid_proposal(tr1, tr2, evo)
        errs += _check_refusals(tr1, tr2, tr_bad, evo)
        ev = subprocess.run(
            [sys.executable, str(EVIDENCE), "--skill", "cross-language-port",
             "--out-dir", str(t / "runs"), "--command", "pytest", "--file", "x.py"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=ROOT, check=False,
        )
        if ev.returncode or not list((t / "runs").glob("*.json")):
            errs.append(f"evidence failed: {ev.stdout}")
    if errs:
        for err in errs:
            print("FAIL:", err)
        return 1
    print("OK: evolve/evidence smoke test passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
