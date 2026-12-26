# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Unit tests for v0.0.36 standards and implementation-plan enhancements."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from .support import ROOT, load_script, run_main

sys.path.insert(0, str(ROOT / "scripts"))
from _lib import (
    analyzer,
    binary,
    emoji_data,
    foreign,
    policy_file,
    release_notes,
    snapshot,
    stats,
)


class EmojiAndBinaryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="agtmls-v36-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))

    def test_expand_emoji_context_handles_none_and_text_default_bases(self) -> None:
        self.assertIsNone(emoji_data.expand_emoji_context(None))
        self.assertEqual(analyzer.check_steganography(Path("SKILL.md"), "Info \u2139\ufe0f back \u25c0\ufe0f\n"), [])
        findings = analyzer.check_steganography(Path("SKILL.md"), "Plain a\ufe0f\n")
        self.assertEqual([(f.rule, f.severity) for f in findings], [("AGT-STEG-001", "CRITICAL")])

    def test_binary_detection_covers_nul_magic_webp_text_and_missing(self) -> None:
        self.assertTrue(binary.is_binary_bytes(b"abc\x00def"))
        self.assertTrue(binary.is_binary_bytes(b"\x89PNG\r\n\x1a\n"))
        self.assertTrue(binary.is_binary_bytes(b"RIFFxxxxWEBPdata"))
        self.assertFalse(binary.is_binary_bytes(b"RIFFxxxxWAVEdata"))
        self.assertFalse(binary.is_binary_bytes(b"# Markdown\n"))
        png = self.tmp / "img.png"
        png.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\xd8\x9c\xc2\xad")
        self.assertTrue(binary.is_binary(png))
        self.assertEqual(analyzer.audit_file(png), [])
        self.assertFalse(binary.is_binary(self.tmp / "missing.png"))

    def test_foreign_coverage_records_and_prints_binary_files(self) -> None:
        skill = self.tmp / "skills" / "one"
        (skill / "images").mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: one\ndescription: Use when testing.\n---\n\n# One\n", encoding="utf-8")
        img = skill / "images" / "pic.png"
        img.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\xd8\x9c\xc2\xad")
        img.chmod(0o755)
        link = skill / "images" / "link.png"
        link.symlink_to(img)
        reports = foreign.audit_foreign(self.tmp)
        self.assertEqual(reports[0].findings, [])
        cov = foreign.foreign_coverage(self.tmp, reports)
        self.assertEqual(cov["binary_files"], {"count": 1, "paths": ["skills/one/images/pic.png"]})
        mod = load_script("audit-skill.py")
        code, out = run_main(mod, "--foreign", str(self.tmp))
        self.assertEqual(code, 0, out)
        self.assertIn("1 binary file(s) skipped: skills/one/images/pic.png", out)


class ForeignAcceptanceExtensionTests(unittest.TestCase):
    def test_must_not_report_and_extensions_checks(self) -> None:
        mod = load_script("run-foreign-acceptance.py")
        entry = {
            "repo": "o/r",
            "rules": [],
            "must_not_report": ["AGT-STEG-001"],
            "must_not_report_in_extensions": [".png"],
            "policy": {"skills/a": {"executes_commands": True}},
        }
        bad_report = {
            "skills": [{
                "path": "skills/a",
                "policy": {"executes_commands": False},
                "findings": [{"rule": "AGT-STEG-001", "file": "skills/a/pic.png"}],
                "suppressed": [],
            }],
            "agent_config": {"findings": [], "suppressed": []},
        }
        problems = mod.check(entry, bad_report)
        self.assertEqual(len(problems), 3)
        self.assertEqual(mod.reported(bad_report), {"AGT-STEG-001"})
        good_report = {
            "skills": [{"path": "skills/a", "policy": {"executes_commands": True}, "findings": [], "suppressed": []}],
            "agent_config": {"findings": [], "suppressed": []},
        }
        self.assertEqual(mod.check(entry, good_report), [])


class ReleaseHardeningTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="agtmls-rel-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))

    def test_em_dash_rejected_and_self_checksum_accepted(self) -> None:
        notes = "## Highlights ⭐️\n\n* **One**: fine — bad.\n* **Two**: ok.\n"
        self.assertTrue(any("em dash" in p for p in release_notes.highlight_problems("n", notes)))
        d1 = "a" * 64
        d2 = "f" * 64
        sums = f"{d1}  wheel.whl\n"
        body = (
            "## Highlights ⭐️\n\n* **One**: fine.\n* **Two**: ok.\n\n"
            "## Checksums\n\nSHA-256 of every asset attached to this release:\n\n"
            f"```text\n{d1}  wheel.whl\n{d2}  SHA256SUMS\n```\n"
        )
        self.assertEqual(release_notes.notes_problems("n", body, sums, sums_digest=d2), [])
        self.assertEqual(release_notes.notes_problems("n", body, sums, sums_digest=None), [])
        self.assertTrue(release_notes.notes_problems("n", body, sums, sums_digest="0" * 64))
        bad_body = body.replace(f"{d2}  SHA256SUMS\n", f"{d2}  other.bin\n")
        self.assertTrue(release_notes.notes_problems("n", bad_body, sums, sums_digest=d2))

    def test_release_body_hashes_assets_directory(self) -> None:
        mod = load_script("release-body.py")
        assets = self.tmp / "assets"
        assets.mkdir()
        (assets / "wheel.whl").write_bytes(b"wheel")
        (assets / "SHA256SUMS").write_text("dummy\n", encoding="utf-8")
        (assets / "subdir").mkdir()
        notes_dir = self.tmp / "notes"
        notes_dir.mkdir()
        (notes_dir / "v0.0.9.md").write_text(
            "## Highlights ⭐️\n\n* **One**: a.\n* **Two**: b.\n\n## Checksums\n\npending\n",
            encoding="utf-8",
        )
        gen = self.tmp / "gen.md"
        gen.write_text("## What's Changed\n* fix: a by @u in https://x/1\n\n**Full Changelog**: https://x/c\n",
                       encoding="utf-8")
        out = self.tmp / "body.md"
        code, _ = run_main(mod, "--tag", "v0.0.9", "--notes-dir", str(notes_dir),
                           "--assets", str(assets), "--generated", str(gen), "--out", str(out))
        self.assertEqual(code, 0)
        text = out.read_text(encoding="utf-8")
        expected_sha = hashlib.sha256(b"dummy\n").hexdigest()
        self.assertIn(f"{expected_sha}  SHA256SUMS", text)

    def test_release_preflight_check_remote(self) -> None:
        mod = load_script("release-preflight.py")
        ok_proc = subprocess.CompletedProcess([], 0, "[]", "")
        with mock.patch.object(mod, "gh", return_value=ok_proc):
            self.assertEqual(mod.check_remote("o/r"), [])
        bad_alert = subprocess.CompletedProcess([], 0, '[{"number": 1}]', "")
        err_proc = subprocess.CompletedProcess([], 1, "", "boom")
        with mock.patch.object(mod, "gh", side_effect=[bad_alert, err_proc, ok_proc, bad_alert]):
            errs = mod.check_remote("o/r")
            self.assertEqual(len(errs), 3)
        with mock.patch.object(mod, "gh", side_effect=[ok_proc, ok_proc, ok_proc, err_proc]):
            self.assertEqual(len(mod.check_remote("o/r")), 1)
        # Exercise main() with --check-remote wired through.
        notes = self.tmp / "v0.0.9.md"
        notes.write_text("## Highlights ⭐️\n\n* **One**: a.\n* **Two**: b.\n\n## Checksums\n\npending\n", encoding="utf-8")
        with mock.patch.object(mod, "check_tag", return_value=[]), mock.patch.object(mod, "gh", return_value=ok_proc):
            code, _ = run_main(mod, "--tag", "v0.0.9", "--commit", "a" * 40, "--notes", str(notes),
                               "--pending-checksums", "--check-remote")
            self.assertEqual(code, 0)
        with mock.patch.object(mod.subprocess, "run", return_value=ok_proc) as mocked_run:
            self.assertEqual(mod.gh("--version").returncode, 0)
            mocked_run.assert_called_once()
        # Exercise run-security-evals binary_files materialisation in unit scope.
        sec = load_script("run-security-evals.py")
        mat = sec.materialise({"name": "bin-case", "files": {}, "binary_files": {"img.png": "iVBORw0KGgo="}}, self.tmp)
        self.assertTrue((mat / "img.png").is_file())


class DependencyAndListingBudgetTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="agtmls-deps-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))

    def _mini_repo(self) -> Path:
        (self.tmp / ".github" / "requirements").mkdir(parents=True)
        (self.tmp / "pyproject.toml").write_text('dependencies = []\n', encoding="utf-8")
        (self.tmp / ".github" / "requirements" / "a.txt").write_text(
            f"# comment\n\npkg==1.0.0 \\\n    --hash=sha256:{'a' * 64}\n",
            encoding="utf-8",
        )
        return self.tmp

    def test_check_dependencies_paths(self) -> None:
        mod = load_script("check-dependencies.py")
        repo = self._mini_repo()
        code, out = run_main(mod, "--root", str(repo))
        self.assertEqual(code, 1)
        self.assertIn("missing", out)
        code, _ = run_main(mod, "--write", "--root", str(repo))
        self.assertEqual(code, 0)
        code, _ = run_main(mod, "--root", str(repo))
        self.assertEqual(code, 0)
        # Exceed ceiling and add new file.
        (repo / ".github" / "requirements" / "a.txt").write_text(
            f"pkg==1.0.0 --hash=sha256:{'a' * 64}\npkg2==2.0.0 --hash=sha256:{'b' * 64}\n",
            encoding="utf-8",
        )
        (repo / ".github" / "requirements" / "b.txt").write_text(
            f"pkg3==1.0.0 --hash=sha256:{'c' * 64}\n",
            encoding="utf-8",
        )
        code, out = run_main(mod, "--root", str(repo))
        self.assertEqual(code, 1)
        self.assertIn("exceeds committed ceiling", out)
        self.assertIn("not in dependency-baseline.json", out)
        # Bad source, unpinned, missing hash, non-empty runtime deps, trailing continuation.
        (repo / "pyproject.toml").write_text('dependencies = ["x"]\n', encoding="utf-8")
        (repo / ".github" / "requirements" / "a.txt").write_text(
            "git+https://example/x.git\nunpinned\nnohash==1.0.0 \\\n",
            encoding="utf-8",
        )
        code, out = run_main(mod, "--write", "--root", str(repo))
        self.assertEqual(code, 1)
        self.assertIn("runtime dependencies", out)

    def test_check_listing_budget_paths(self) -> None:
        mod = load_script("check-listing-budget.py")
        self.assertEqual(run_main(mod, "--root", str(self.tmp))[0], 1)
        skill = self.tmp / "skills" / "demo"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: demo\ndescription: Use when testing.\n---\n\n# Demo\n", encoding="utf-8")
        (skill / "metadata.json").write_text(json.dumps({"bundle": None}), encoding="utf-8")
        (self.tmp / "profiles.json").write_text(json.dumps({"profiles": {"minimal": {"skills": ["demo"], "bundles": []}}}),
                                                encoding="utf-8")
        self.assertEqual(run_main(mod, "--root", str(self.tmp))[0], 1)
        self.assertEqual(run_main(mod, "--write", "--root", str(self.tmp))[0], 0)
        self.assertEqual(run_main(mod, "--root", str(self.tmp))[0], 0)
        # Grow description beyond baseline and remove profile from baseline.
        (skill / "SKILL.md").write_text(
            "---\nname: demo\ndescription: " + ("Use when testing. " * 20) + "\n---\n\n# Demo\n",
            encoding="utf-8",
        )
        data = json.loads((self.tmp / "listing-budget-baseline.json").read_text(encoding="utf-8"))
        data["profiles"].pop("minimal")
        (self.tmp / "listing-budget-baseline.json").write_text(json.dumps(data), encoding="utf-8")
        code, out = run_main(mod, "--root", str(self.tmp))
        self.assertEqual(code, 1)
        self.assertIn("grew by", out)
        self.assertIn("missing from listing-budget-baseline.json", out)


class DoctorExportMetadataCollisionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="agtmls-meta-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))

    def test_doctor_json_output_and_failure_status(self) -> None:
        mod = load_script("agtmls-doctor.py")
        code, out = run_main(mod, "--skip-gate", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertTrue(payload["ok"])
        self.assertGreater(len(payload["skills"]), 0)
        self.assertFalse(payload["skills"][0]["exact"])
        code_fail, out_fail = run_main(mod, "--skip-gate", "--json", "--target", str(self.tmp / "nope"))
        self.assertEqual(code_fail, 1)
        self.assertFalse(json.loads(out_fail)["ok"])

    def test_metadata_invocation_and_argument_hint(self) -> None:
        mod = load_script("validate-skill-metadata.py")
        self.assertEqual(mod.invocation_problems({"invocation": "user", "argument_hint": "<path>"}), [])
        self.assertEqual(len(mod.invocation_problems({"invocation": "invalid", "argument_hint": "  "})), 2)

    def test_export_invocation_claude_and_codex(self) -> None:
        mod = load_script("export-registry.py")
        for prov in ("anthropic", "openai", "generic"):
            d = self.tmp / prov
            d.mkdir()
            (d / "SKILL.md").write_text("---\nname: s\ndescription: Use when x.\n---\n\n# S\n", encoding="utf-8")
            (d / "metadata.json").write_text(json.dumps({"invocation": "user", "argument_hint": "<file>"}), encoding="utf-8")
            mod.apply_invocation_exports(d, prov)
        self.assertIn("disable-model-invocation: true", (self.tmp / "anthropic" / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIn('argument-hint: "<file>"', (self.tmp / "anthropic" / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIn("allow_implicit_invocation: false", (self.tmp / "openai" / "agents" / "openai.yaml").read_text(encoding="utf-8"))
        # Early exits: missing metadata, model-only without hint, non-frontmatter SKILL.md.
        empty = self.tmp / "empty"
        empty.mkdir()
        mod.apply_invocation_exports(empty, "anthropic")
        (empty / "metadata.json").write_text(json.dumps({"invocation": "model"}), encoding="utf-8")
        mod.apply_invocation_exports(empty, "anthropic")
        (empty / "metadata.json").write_text(json.dumps({"invocation": "user"}), encoding="utf-8")
        (empty / "SKILL.md").write_text("no frontmatter\n", encoding="utf-8")
        mod.apply_invocation_exports(empty, "anthropic")
        (empty / "SKILL.md").write_text("---\nunterminated\n", encoding="utf-8")
        mod.apply_invocation_exports(empty, "anthropic")
        # Hint-only on Claude and Codex, and user-only without hint on Codex.
        hint_only = self.tmp / "hint-only"
        hint_only.mkdir()
        (hint_only / "SKILL.md").write_text("---\nname: h\ndescription: Use when x.\n---\n\n# H\n", encoding="utf-8")
        (hint_only / "metadata.json").write_text(json.dumps({"invocation": "model", "argument_hint": "<id>"}), encoding="utf-8")
        mod.apply_invocation_exports(hint_only, "anthropic")
        mod.apply_invocation_exports(hint_only, "openai")
        user_only = self.tmp / "user-only"
        user_only.mkdir()
        (user_only / "SKILL.md").write_text("---\nname: u\ndescription: Use when x.\n---\n\n# U\n", encoding="utf-8")
        (user_only / "metadata.json").write_text(json.dumps({"invocation": "user"}), encoding="utf-8")
        mod.apply_invocation_exports(user_only, "openai")

    def test_builtin_skill_collision_fails(self) -> None:
        mod = load_script("check-skill-collisions.py")
        self.assertEqual(mod.builtin_collisions(["security-review", "custom"]), [("security-review", "Claude Code")])
        fake = self.tmp / "security-review" / "SKILL.md"
        fake.parent.mkdir(parents=True)
        fake.write_text("---\nname: security-review\ndescription: Use when reviewing.\n---\n", encoding="utf-8")
        with mock.patch.object(mod.skill_roots, "skill_files", return_value=[fake]):
            code, out = run_main(mod)
            self.assertEqual(code, 1)
            self.assertIn("collides with Claude Code", out)


class SnapshotPolicyStatsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="agtmls-snap-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))

    def test_snapshot_create_prune_restore_and_cli(self) -> None:
        self.assertEqual(snapshot.list_snapshots(self.tmp), [])
        claude = self.tmp / "CLAUDE.md"
        original = b"hand-written CLAUDE.md\n"
        claude.write_bytes(original)
        (self.tmp / "existing-dir").mkdir()
        for _ in range(6):
            snap = snapshot.create_snapshot(self.tmp, ["CLAUDE.md", "NEW.md", "existing-dir"], reason="install")
        items = snapshot.list_snapshots(self.tmp)
        self.assertEqual(len(items), snapshot.MAX_SNAPSHOTS)
        claude.write_bytes(b"overwritten\n")
        (self.tmp / "NEW.md").write_text("created\n", encoding="utf-8")
        res = snapshot.restore_snapshot(self.tmp, snap.name)
        self.assertEqual(claude.read_bytes(), original)
        self.assertFalse((self.tmp / "NEW.md").exists())
        self.assertEqual(res["removed"], ["NEW.md"])
        with self.assertRaises(ValueError):
            snapshot.create_snapshot(self.tmp, ["../escape.txt"])
        with self.assertRaises(FileNotFoundError):
            snapshot.restore_snapshot(self.tmp, "missing-id")
        # CLI script paths.
        cli = load_script("restore-snapshot.py")
        self.assertEqual(run_main(cli, "--list", "--target", str(self.tmp / "empty"))[0], 0)
        self.assertEqual(run_main(cli, "--list", "--target", str(self.tmp))[0], 0)
        self.assertEqual(run_main(cli, "--list", "--json", "--target", str(self.tmp))[0], 0)
        self.assertEqual(run_main(cli, snap.name, "--target", str(self.tmp))[0], 0)
        self.assertEqual(run_main(cli, snap.name, "--json", "--target", str(self.tmp))[0], 0)
        self.assertEqual(run_main(cli, "nope", "--target", str(self.tmp))[0], 1)

    def test_policy_file_validation_evaluation_and_cli(self) -> None:
        self.assertTrue(policy_file.validate_policy({"bad": 1, "max_severity": "NOPE", "allowed_signers": "x", "pins": []}))
        policy = {
            "schema_version": 1,
            "allowed_signers": ["agtmls-release"],
            "max_severity": "MEDIUM",
            "required_attestations": ["manifest"],
            "denied_capabilities": ["executes_commands"],
            "allowed_targets": ["claude"],
            "pins": {"demo": "sha256:aaa"},
            "forbidden_rules": ["AGT-STEG-001"],
            "trusted_publishers": ["sebastienrousseau"],
        }
        self.assertEqual(policy_file.validate_policy(policy), [])
        denials = policy_file.evaluate_policy(
            policy,
            [{"rule": "AGT-STEG-001", "severity": "CRITICAL"}],
            target="codex", signed=False, publisher="other",
            capabilities=["executes_commands"], attestations=[], digests={"demo": "sha256:bbb"},
        )
        self.assertEqual(len(denials), 8)
        self.assertTrue(policy_file.evaluate_policy(policy, [], target="claude", signed=True, signer="wrong",
                                                    publisher="sebastienrousseau", attestations=["manifest"],
                                                    digests={"demo": "sha256:aaa"}))
        self.assertEqual(policy_file.evaluate_policy(policy, [], target="claude", signed=True, signer="agtmls-release",
                                                     publisher="sebastienrousseau", attestations=["manifest"],
                                                     digests={"demo": "sha256:aaa"}), [])
        self.assertEqual(policy_file.evaluate_policy({"max_severity": "HIGH", "forbidden_rules": ["AGT-STEG-001"]},
                                                     [{"rule": "AGT-INJ-001", "severity": "LOW"}]), [])
        p_path = self.tmp / "agtmls-policy.json"
        p_path.write_text(json.dumps({"allowed_signers": ["agtmls-release"]}), encoding="utf-8")
        a_path = self.tmp / "audit.json"
        a_path.write_text(json.dumps({"findings": []}), encoding="utf-8")
        cli = load_script("policy-check.py")
        self.assertEqual(run_main(cli, "--policy", str(p_path), "--signed", "--signer", "agtmls-release",
                                  "--audit-json", str(a_path))[0], 0)
        self.assertEqual(run_main(cli, "--policy", str(p_path))[0], 1)
        self.assertEqual(run_main(cli, "--policy", str(p_path), "--json")[0], 1)
        bad_p = self.tmp / "bad.json"
        bad_p.write_text("[]", encoding="utf-8")
        self.assertEqual(run_main(cli, "--policy", str(bad_p))[0], 1)

    def test_paired_stats_and_pinned_evidence(self) -> None:
        self.assertEqual(stats.mcnemar_exact(0, 0), 1.0)
        self.assertLess(stats.mcnemar_exact(0, 8), 0.01)
        with self.assertRaises(ValueError):
            stats.mcnemar_exact(-1, 0)
        self.assertEqual(stats.paired_ci([]), (0.0, 0.0, 0.0))
        self.assertEqual(stats.paired_ci([0.5]), (0.5, 0.5, 0.5))
        with self.assertRaises(ValueError):
            stats.paired_verdict([1.0], [1.0, 0.0])
        imp = stats.paired_verdict([0.0] * 8, [1.0] * 8)
        self.assertEqual(imp["verdict"], "improved")
        reg = stats.paired_verdict([1.0] * 8, [0.0] * 8)
        self.assertEqual(reg["verdict"], "regressed")
        null = stats.paired_verdict([1.0, 0.0], [1.0, 0.0])
        self.assertEqual(null["verdict"], "no_detectable_change")
        good_ev = {"model_id": "m", "cli_version": "1", "date": "2026-12-25",
                   "case_set_sha256": "a" * 64, "verdict": "improved"}
        self.assertEqual(stats.validate_pinned_evidence(good_ev), [])
        self.assertEqual(len(stats.validate_pinned_evidence({"verdict": "bogus"})), 5)


class ProseAndPlanValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="agtmls-prose-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))

    def test_validate_prose_hygiene_paths(self) -> None:
        mod = load_script("validate-prose-hygiene.py")
        self.assertEqual(mod.main(ROOT), 0)
        (self.tmp / "README.md").write_text("bad \u2014 dash\n", encoding="utf-8")
        self.assertEqual(mod.main(self.tmp), 1)

    def test_validate_implementation_plan_paths(self) -> None:
        mod = load_script("validate-implementation-plan.py")
        self.assertEqual(run_main(mod, str(ROOT / "docs" / "IMPLEMENTATION-PLAN.md"), "--today", "2026-12-25")[0], 0)
        self.assertEqual(run_main(mod, str(self.tmp / "missing.md"))[0], 1)
        bad = self.tmp / "bad.md"
        bad.write_text(
            "# Wrong\n\n| Field | Value |\n| --- | --- |\n| As of | bad |\n| Next review | bad |\n\n"
            "## 1. Status\n\n\u2014\n\n| State |\n| --- |\n| Bogus |\n\n"
            "## 6. Findings\n\n| ID | Fixed By |\n| --- | --- |\n| F1 | P2.99 |\n\n"
            "## 7. The Plan\n\n| Item | State |\n| --- | --- |\n| P0.1 X | Open |\n| P0.2 Y | Done |\n\nD99\n",
            encoding="utf-8",
        )
        self.assertEqual(run_main(mod, str(bad), "--today", "2026-12-25")[0], 1)
        self.assertTrue(mod.check_plan("# NoMeta\n\n| Col | Val |\n| --- | --- |\n| a | b |\n", dt.date(2026, 12, 25)))
        # Date edge cases + scorecard edge cases.
        self.assertEqual(len(mod.date_errors({"As of": "2026-01-01", "Next review": "2026-03-01"}, dt.date(2026, 4, 1))), 2)
        self.assertTrue(mod.scorecard_errors([{"Category": "X", "Score": "5"}], "Category", mod.ENGINEERING))
        self.assertTrue(mod.scorecard_errors([{"Category": c, "Score": "5"} for c in mod.ENGINEERING],
                                             "Category", mod.ENGINEERING))
        rows = [{"Category": c, "Score": "5"} for c in mod.ENGINEERING] + [{"Category": "**Average**", "Score": "**9.9**"}]
        self.assertTrue(mod.scorecard_errors(rows, "Category", mod.ENGINEERING))
