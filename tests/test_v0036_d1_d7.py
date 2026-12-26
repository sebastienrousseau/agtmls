# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Unit tests for D1 (Homebrew/Nix packaging) and D7 (SEP-2640 MCP server,
CycloneDX 1.7 skill components, APM/skills.sh/gh-skill interop, install --user,
and JSON/CSV evidence export)."""

from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from .support import ROOT, load_script

sys.path.insert(0, str(ROOT / "scripts"))
from _lib import capabilities, cli_args, cli_parser, evidence_export, mcp_server


class PackagingGeneratorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="agtmls-pkg-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        (self.tmp / ".claude-plugin").mkdir()
        (self.tmp / ".claude-plugin" / "plugin.json").write_text(
            json.dumps({
                "name": "agtmls",
                "version": "0.0.35",
                "description": "Agent skills registry",
                "homepage": "https://github.com/sebastienrousseau/agtmls",
            }),
            encoding="utf-8",
        )

    def test_homebrew_and_nix_generation_and_check(self) -> None:
        mod = load_script("generate-packaging.py")
        out = io.StringIO()
        with mock.patch.object(mod, "ROOT", self.tmp), contextlib.redirect_stdout(out):
            self.assertEqual(mod.main(["--check"]), 1)
            self.assertEqual(mod.main(["--write"]), 0)
            self.assertEqual(mod.main(["--check"]), 0)
            # Re-write idempotently hits already-current branch.
            self.assertEqual(mod.main(["--write"]), 0)
        formula = (self.tmp / "pkg" / "homebrew" / "agtmls.rb").read_text(encoding="utf-8")
        flake = (self.tmp / "pkg" / "nix" / "flake.nix").read_text(encoding="utf-8")
        self.assertIn("class Agtmls < Formula", formula)
        self.assertIn('pname = "agtmls"', flake)


class InteropAndUserInstallTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="agtmls-interop-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        (self.tmp / "skills" / "demo").mkdir(parents=True)
        (self.tmp / "skills" / "demo" / "SKILL.md").write_text("---\nname: demo\ndescription: hi\n---\n# demo\n", encoding="utf-8")
        (self.tmp / "index.json").write_text(
            json.dumps({
                "skills": [{
                    "name": "demo",
                    "description": "hi",
                    "path": "skills/demo",
                    "bundle": None,
                    "integrity": "sha256:" + "a" * 64,
                }]
            }),
            encoding="utf-8",
        )

    def test_interop_generators_and_layout_failure(self) -> None:
        mod = load_script("generate-interop.py")
        out = io.StringIO()
        with mock.patch.object(mod, "ROOT", self.tmp), contextlib.redirect_stdout(out):
            self.assertEqual(mod.main(["--check"]), 1)
            self.assertEqual(mod.main(["--write"]), 0)
            self.assertEqual(mod.main(["--check"]), 0)
            self.assertEqual(mod.main(["--write"]), 0)
            (self.tmp / "skills" / "demo" / "SKILL.md").unlink()
            self.assertEqual(mod.main(["--check"]), 1)
        self.assertIn("apm.yml", out.getvalue())
        self.assertIn("gh-skill layout", out.getvalue())

    def test_user_skills_dir_and_install_user_script(self) -> None:
        with self.assertRaises(ValueError):
            capabilities.user_skills_dir("ghost", ROOT)
        with self.assertRaises(ValueError):
            capabilities.user_skills_dir("aider", ROOT)
        self.assertTrue(str(capabilities.user_skills_dir("claude", ROOT)).endswith(".claude/skills"))

        mod = load_script("install-user-skills.py")
        user_target = self.tmp / "home" / ".claude" / "skills"
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(mod.main(["aider"]), 1)
            with mock.patch.object(mod.capabilities, "user_skills_dir", return_value=user_target):
                self.assertEqual(mod.main(["claude", "--profile", "minimal", "--copy", "--dry-run"]), 0)
                self.assertEqual(mod.main(["claude", "--profile", "minimal", "--copy"]), 0)
        self.assertTrue(user_target.is_dir())
        self.assertIn("OK: installed", out.getvalue())

        # Dispatcher --user drift refusal and forwarding
        agtmls = load_script("agtmls.py")
        parser = cli_parser.build_parser()
        args = parser.parse_args(["install", "rust", "claude", "--user", "--copy"])
        with mock.patch.object(agtmls, "refuse_drift", return_value=3):
            self.assertEqual(agtmls.install_command(args), 3)
        calls: list[list[str]] = []
        with mock.patch.object(agtmls, "refuse_drift", return_value=None), \
             mock.patch.object(agtmls, "run", side_effect=lambda cmd, cwd=ROOT: calls.append(cmd) or 0):
            self.assertEqual(agtmls.install_command(args), 0)
        self.assertTrue(calls[0][1].endswith("install-user-skills.py"))


class McpServerGoldenTranscriptTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="agtmls-mcp-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        sdir = self.tmp / "skills" / "demo"
        sdir.mkdir(parents=True)
        (sdir / "SKILL.md").write_text("---\nname: demo\ndescription: sample skill\n---\n# Demo\n", encoding="utf-8")
        (sdir / "metadata.json").write_text(
            json.dumps({
                "name": "demo",
                "safety_policy": {
                    "risk_level": "low",
                    "network_access": "none",
                    "executes_commands": False,
                    "writes_files": False,
                    "handles_secrets": False,
                    "requires_human_review": True,
                },
            }),
            encoding="utf-8",
        )
        from _lib import digest as digest_mod

        (self.tmp / "index.json").write_text(
            json.dumps({
                "registry_version": "0.0.35",
                "skills": [{
                    "name": "demo",
                    "description": "sample skill",
                    "path": "skills/demo",
                    "bundle": None,
                    "tags": ["test"],
                    "integrity": digest_mod.skill_digest(sdir),
                }],
            }),
            encoding="utf-8",
        )

    def test_golden_stdio_transcript_and_error_paths(self) -> None:
        transcript = [
            "",
            "{not json",
            "[]",
            json.dumps({"jsonrpc": "2.0", "id": 0}),
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
            json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "ping"}),
            json.dumps({"jsonrpc": "2.0", "id": 3, "method": "resources/list"}),
            json.dumps({"jsonrpc": "2.0", "id": 4, "method": "resources/read", "params": {"uri": "skill://demo"}}),
            json.dumps({"jsonrpc": "2.0", "id": 5, "method": "resources/read", "params": {"uri": "agtmls://skill/demo"}}),
            json.dumps({"jsonrpc": "2.0", "id": 6, "method": "resources/read", "params": {"uri": "skill://missing"}}),
            json.dumps({"jsonrpc": "2.0", "id": 7, "method": "resources/read", "params": {"uri": "http://bad"}}),
            json.dumps({"jsonrpc": "2.0", "id": 8, "method": "tools/list"}),
            json.dumps({"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": {"name": "search_skills", "arguments": {"query": "sample"}}}),
            json.dumps({"jsonrpc": "2.0", "id": 10, "method": "tools/call", "params": {"name": "inspect_skill", "arguments": {"name": "demo"}}}),
            json.dumps({"jsonrpc": "2.0", "id": 11, "method": "tools/call", "params": {"name": "inspect_skill", "arguments": {"name": "nope"}}}),
            json.dumps({"jsonrpc": "2.0", "id": 12, "method": "tools/call", "params": {"name": "audit_skill", "arguments": {"name": "demo"}}}),
            json.dumps({"jsonrpc": "2.0", "id": 13, "method": "tools/call", "params": {"name": "audit_skill", "arguments": {"name": "nope"}}}),
            json.dumps({"jsonrpc": "2.0", "id": 14, "method": "tools/call", "params": {"name": "verify_registry"}}),
            json.dumps({"jsonrpc": "2.0", "id": 15, "method": "tools/call", "params": {"name": "unknown_tool"}}),
            json.dumps({"jsonrpc": "2.0", "id": 16, "method": "unknown/method"}),
        ]
        stdin = io.StringIO("\n".join(transcript) + "\n")
        stdout = io.StringIO()
        self.assertEqual(mcp_server.serve_stdio(stdin, stdout, self.tmp), 0)
        responses = [json.loads(line) for line in stdout.getvalue().splitlines()]
        by_id = {r["id"]: r for r in responses if r["id"] is not None}
        self.assertEqual(by_id[1]["result"]["serverInfo"]["name"], "agtmls")
        self.assertEqual(by_id[3]["result"]["resources"][0]["uri"], "skill://demo")
        self.assertIn("# Demo", by_id[4]["result"]["contents"][0]["text"])
        self.assertIn("# Demo", by_id[5]["result"]["contents"][0]["text"])
        self.assertEqual(by_id[6]["error"]["code"], -32002)
        self.assertEqual(by_id[7]["error"]["code"], -32002)
        self.assertEqual(len(by_id[8]["result"]["tools"]), 4)
        self.assertEqual(json.loads(by_id[9]["result"]["content"][0]["text"])["count"], 1)
        self.assertFalse(by_id[10]["result"]["isError"])
        self.assertTrue(by_id[11]["result"]["isError"])
        self.assertEqual(json.loads(by_id[12]["result"]["content"][0]["text"])["findings_count"], 0)
        self.assertTrue(by_id[13]["result"]["isError"])
        self.assertTrue(json.loads(by_id[14]["result"]["content"][0]["text"])["ok"])
        self.assertEqual(by_id[15]["error"]["code"], -32601)
        self.assertEqual(by_id[16]["error"]["code"], -32601)

        # Tamper skill -> verify_registry reports drift
        (self.tmp / "skills" / "demo" / "SKILL.md").write_text("# tampered\n", encoding="utf-8")
        drift_resp = mcp_server.handle_request(
            {"jsonrpc": "2.0", "id": 99, "method": "tools/call", "params": {"name": "verify_registry"}}, self.tmp
        )
        self.assertFalse(json.loads(drift_resp["result"]["content"][0]["text"])["ok"])

        # CLI wrapper script
        serve_mod = load_script("serve-mcp.py")
        with mock.patch.object(sys, "stdin", io.StringIO(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping"}) + "\n")), \
             mock.patch.object(sys, "stdout", io.StringIO()):
            self.assertEqual(serve_mod.main(["--root", str(self.tmp)]), 0)


class EvidenceExportAndSbom17Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="agtmls-ev-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))

    def test_evidence_export_json_csv_and_cli(self) -> None:
        runs = self.tmp / "runs"
        self.assertEqual(evidence_export.load_runs(runs), [])
        runs.mkdir()
        (runs / "bad.json").write_text("[]", encoding="utf-8")
        (runs / "r1.json").write_text(
            json.dumps({
                "run_id": "id-1",
                "recorded_at": "2026-12-25T00:00:00Z",
                "skill": "demo",
                "outcome": "recorded",
                "commands": ["pytest"],
                "files": ["a.py", "b.py"],
                "safety_policy": {"risk_level": "low"},
            }),
            encoding="utf-8",
        )
        as_json = json.loads(evidence_export.export_evidence(runs, "json"))
        self.assertEqual(as_json["kind"], "supporting_evidence")
        self.assertEqual(as_json["records_count"], 1)
        self.assertEqual(as_json["records"][0]["commands_count"], 1)
        as_csv = evidence_export.export_evidence(runs, "csv")
        self.assertIn("run_id,recorded_at,skill,outcome,risk_level,commands_count,files_count", as_csv)
        self.assertIn("id-1,2026-12-25T00:00:00Z,demo,recorded,low,1,2", as_csv)
        with self.assertRaises(ValueError):
            evidence_export.export_evidence(runs, "xml")

        mod = load_script("export-evidence.py")
        out_file = self.tmp / "out" / "evidence.csv"
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(mod.main(["--runs-dir", str(runs), "--format", "json"]), 0)
            self.assertEqual(mod.main(["--runs-dir", str(runs), "--format", "csv", "--output", str(out_file)]), 0)
        self.assertTrue(out_file.is_file())

    def test_cyclonedx_17_skill_components_and_missing_index_branch(self) -> None:
        sbom_mod = load_script("generate-sbom.py")
        doc = json.loads((ROOT / "SBOM.cyclonedx.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["specVersion"], "1.7")
        data_comps = [c for c in doc["components"] if c["type"] == "data"]
        self.assertTrue(data_comps)
        self.assertTrue(all(c["bom-ref"].startswith("skill://") for c in data_comps))

        # Cover missing index.json and skill without sha256 integrity prefix
        with mock.patch.object(sbom_mod, "ROOT", self.tmp):
            self.assertEqual(sbom_mod._skill_components(), [])  # noqa: SLF001
            (self.tmp / "index.json").write_text(
                json.dumps({"skills": [{"name": "bare", "integrity": "none"}]}), encoding="utf-8"
            )
            comps = sbom_mod._skill_components()  # noqa: SLF001
            self.assertEqual(len(comps), 1)
            self.assertNotIn("hashes", comps[0])

    def test_cli_arg_builders(self) -> None:
        parser = cli_parser.build_parser()
        m_args = parser.parse_args(["serve-mcp", "--root", str(self.tmp)])
        self.assertIn("--root", cli_args.serve_mcp_args(m_args))
        e_args = parser.parse_args(["evidence-export", "--format", "csv", "--runs-dir", str(self.tmp), "--output", str(self.tmp / "e.csv")])
        self.assertIn("--output", cli_args.evidence_export_args(e_args))
