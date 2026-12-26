# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""The command surface: dispatch, JSON output, and the packaged shim."""

from __future__ import annotations

import ast
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import ClassVar
from unittest import mock

from .support import (  # noqa: F401  (used by the cases below)
    CLI,
    ROOT,
    load_script,
    skill_text,
)


class CliJsonTests(unittest.TestCase):
    def run_cli(self, *args: str) -> str:
        proc = subprocess.run(
            [sys.executable, str(CLI), *args],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout)
        return proc.stdout

    def test_version_prints_the_registry_version(self) -> None:
        """`agtmls --version` was a usage error in 0.0.7."""
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(self.run_cli("--version"), f"agtmls {plugin['version']}\n")

    def test_version_falls_back_to_the_index_where_plugin_json_is_not_shipped(self) -> None:
        """`make install` ships index.json but not .claude-plugin/plugin.json."""
        sys.path.insert(0, str(ROOT / "scripts"))
        self.addCleanup(lambda: sys.path.remove(str(ROOT / "scripts")))
        from _lib import cli_parser

        saved = (cli_parser.PLUGIN, cli_parser.INDEX)
        self.addCleanup(lambda: setattr(cli_parser, "PLUGIN", saved[0]))
        self.addCleanup(lambda: setattr(cli_parser, "INDEX", saved[1]))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cli_parser.PLUGIN = root / "plugin.json"
            cli_parser.INDEX = root / "index.json"
            self.assertEqual(cli_parser.registry_version(), "unknown")
            (root / "index.json").write_text('{}', encoding="utf-8")
            self.assertEqual(cli_parser.registry_version(), "unknown", "an index without a version")
            (root / "index.json").write_text('{"registry_version": "9.9.8"}', encoding="utf-8")
            self.assertEqual(cli_parser.registry_version(), "9.9.8")
            (root / "plugin.json").write_text('{"version": "9.9.9"}', encoding="utf-8")
            self.assertEqual(cli_parser.registry_version(), "9.9.9")

    def test_stats_json_has_full_coverage(self) -> None:
        payload = json.loads(self.run_cli("stats", "--json"))
        count = payload["skills"]
        self.assertEqual(payload["coverage"]["routing"], {"covered": count, "total": count})
        self.assertEqual(payload["coverage"]["behavioral"], {"covered": count, "total": count})

    def test_profiles_json_includes_required_profiles(self) -> None:
        payload = json.loads(self.run_cli("profiles", "--json"))
        self.assertTrue({"minimal", "polyglot", "noyalib", "security", "research"}.issubset(payload))

    def test_providers_json_includes_native_and_exports(self) -> None:
        payload = json.loads(self.run_cli("providers", "--json"))
        self.assertEqual(set(payload["native_agents"]), {"aider", "antigravity", "claude", "codex"})
        self.assertIn("generic", payload["export_targets"])
        self.assertIn("openai", payload["export_targets"])

    def test_show_resolves_a_general_skill(self) -> None:
        self.assertIn(
            "verification-before-completion", self.run_cli("show", "verification-before-completion")
        )

    def test_search_filters_to_matching_skills(self) -> None:
        self.assertIn("systematic-debugging", self.run_cli("search", "debugging"))


class NativeAgentParityTests(unittest.TestCase):
    """providers.json names the native agents; every other surface follows it.

    The installer accepted `antigravity`, the completions offered it, and the
    CLI rejected it: four hand-kept lists, three of them wrong.
    """

    def native(self) -> set[str]:
        data = json.loads((ROOT / "providers.json").read_text(encoding="utf-8"))
        return set(data["native_agents"])

    def test_every_agent_argument_offers_exactly_the_native_agents(self) -> None:
        import argparse

        parser = load_script("agtmls.py").build_parser()
        subparsers = next(
            action for action in parser._subparsers._group_actions  # noqa: SLF001  (argparse exposes no public accessor)
            if isinstance(action, argparse._SubParsersAction)  # noqa: SLF001  (the class is private too)
        )
        offered = {}
        for name, sub in subparsers.choices.items():
            for action in sub._actions:  # noqa: SLF001  (a subparser exposes no action list)
                if action.dest == "agent":
                    offered[name] = set(action.choices)
        self.assertTrue(offered, "no subcommand takes an agent")
        for name, choices in offered.items():
            self.assertEqual(choices, self.native(), f"`{name}` disagrees with providers.json")

    def test_the_installer_script_accepts_every_native_agent(self) -> None:
        text = (ROOT / "scripts" / "setup-workspace.sh").read_text(encoding="utf-8")
        self.assertIn("capabilities.py", text)
        from _lib import capabilities

        for name in self.native():
            dot, prompt = capabilities.agent_config(name, ROOT)
            self.assertTrue(dot and prompt)

    def test_agent_paths_come_from_providers_json(self) -> None:
        data = json.loads((ROOT / "providers.json").read_text(encoding="utf-8"))
        module = load_script("agtmls.py")
        for name, item in data["native_agents"].items():
            dot, prompt = module.agent_paths(name)
            self.assertEqual((dot, prompt), (str(Path(item["skills_dir"]).parent), item["prompt_file"]))

    def test_completions_offer_exactly_the_native_agents(self) -> None:
        text = (ROOT / "completions" / "agtmls.bash").read_text(encoding="utf-8")
        offered = set()
        for line in text.splitlines():
            if "claude" in line and "compgen -W" in line:
                offered.update(line.split('"')[1].split())
        self.assertEqual(offered, self.native())

    def test_run_delegates_to_installer_on_windows(self) -> None:
        module = load_script("agtmls.py")
        with mock.patch.object(module.sys, "platform", "win32"), \
             mock.patch.object(module.installer, "run_argv", return_value=42) as mock_installer:
            rc = module.run(["/path/to/setup-workspace.sh", "rust", "claude"])
            self.assertEqual(rc, 42)
            mock_installer.assert_called_once_with(["rust", "claude"], cwd=ROOT, root=ROOT)


class PackagedCliTests(unittest.TestCase):
    """src/agtmls/cli.py — the uvx entry point."""

    def setUp(self) -> None:
        sys.path.insert(0, str(ROOT / "src"))
        self.addCleanup(lambda: sys.path.remove(str(ROOT / "src")))

    def test_a_dispatcher_exit_message_reaches_stderr(self) -> None:
        """`SystemExit("why")` prints its reason when Python handles it; the
        entry point caught it, returned 1 and dropped the reason."""
        from agtmls.cli import run_dispatcher

        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "agtmls.py"
            script.write_text('raise SystemExit("the reason the run stopped")\n', encoding="utf-8")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                code = run_dispatcher(script, [])
        self.assertEqual(code, 1)
        self.assertEqual(stderr.getvalue(), "the reason the run stopped\n")

    def test_a_dispatcher_exit_code_passes_through_silently(self) -> None:
        from agtmls.cli import run_dispatcher

        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "agtmls.py"
            script.write_text("raise SystemExit(3)\n", encoding="utf-8")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                code = run_dispatcher(script, [])
        self.assertEqual((code, stderr.getvalue()), (3, ""))

    def test_checkout_is_preferred_over_a_bundled_registry(self) -> None:
        from agtmls.cli import registry_root

        root, packaged = registry_root()
        self.assertFalse(packaged)
        self.assertTrue((root / "scripts" / "agtmls.py").exists())

    def test_agtmls_home_override_rejects_a_non_checkout(self) -> None:
        from agtmls.cli import registry_root

        with tempfile.TemporaryDirectory() as tmp:
            os.environ["AGTMLS_HOME"] = tmp
            try:
                with self.assertRaises(SystemExit):
                    registry_root()
            finally:
                del os.environ["AGTMLS_HOME"]

    def test_checkout_only_commands_exclude_consumer_commands(self) -> None:
        from agtmls.cli import _CHECKOUT_ONLY

        self.assertIn("check", _CHECKOUT_ONLY)
        self.assertIn("release-pack", _CHECKOUT_ONLY)
        self.assertNotIn("install", _CHECKOUT_ONLY)
        self.assertNotIn("list", _CHECKOUT_ONLY)

    def test_package_version_matches_the_registry(self) -> None:
        import agtmls

        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(agtmls.__version__, plugin["version"])


class CliDispatchTests(unittest.TestCase):
    """Every declared subcommand must reach its handler without raising.

    Both dispatch bugs that shipped were invisible to the gate:
    `args.copy` raised AttributeError on doctor/status, and the
    `evidence --command` dest collision overwrote the subcommand name with a
    list so every comparison in main() missed and it fell through to
    `return 2`. validate-cli-surface.py could not see either, because it reads
    add_parser() calls out of the AST and greps the README -- it never calls
    main().

    This drives the real argparse namespace and the real dispatch chain with
    run() stubbed, so nothing is executed and the test stays fast. Falling
    through to `return 2`, or never reaching run(), is the failure.
    """

    # Every subcommand, with arguments sufficient to satisfy its parser.
    # A subcommand added without an entry here fails
    # test_every_declared_subcommand_is_covered, so coverage closes itself.
    INVOCATIONS: ClassVar[dict[str, list[str]]] = {
        "audit": ["--all"],
        "bench": [],
        "bump-version": ["--check"],
        "check": [],
        "check-claims": ["transcript.json"],
        "diff": ["--from", "index.json"],
        "docs-site": ["--check"],
        "doctor": [],
        "evidence": ["--skill", "probe", "--command", "make test"],
        "evidence-export": ["--format", "json"],
        "evolve": ["transcript.md", "transcript2.md", "--skill-name", "probe", "--reason", "repeated"],
        "export": ["--provider", "generic"],
        "fleet": ["."],
        "import-skill": ["source.md"],
        "index": ["--check"],
        "install": ["rust", "claude"],
        "interop": ["--check"],
        "list": [],
        "mcp-resources": ["--check"],
        "next-version": [],
        "oci-export": ["--out-dir", "dist/oci"],
        "packaging": ["--check"],
        "plugin-manifests": ["--check"],
        "policy": ["--policy", "agtmls-policy.json"],
        "profiles": [],
        "propose-skill": ["transcript.md", "--skill-name", "probe"],
        "providers": [],
        "provenance": ["--check"],
        "provider-install": ["--provider", "openai", "--target", "."],
        "registry-verify": ["--registry", "file:///tmp/mirror"],
        "release-check": [],
        "release-dry-run": [],
        "release-pack": [],
        "restore": ["--list"],
        "sbom": ["--check"],
        "scaffold-skill": ["probe"],
        "search": ["yaml"],
        "serve-mcp": [],
        "show": ["cross-language-port"],
        "stats": [],
        "status": [],
        "uninstall": ["claude"],
        "usage": ["--json"],
        "verify": ["claude"],
        "verify-release-assets": ["--tag", "v0.0.1"],
        "optimize": ["--check"],
        "pack": ["--max-tokens", "1000"],
    }

    # Handlers that answer from index.json in-process instead of shelling out.
    LOCAL_HANDLERS: ClassVar[set[str]] = {
        "list", "search", "show", "stats", "profiles", "providers", "uninstall",
        "verify", "optimize", "pack",
    }

    def setUp(self) -> None:
        self.module = load_script("agtmls.py")
        self.calls: list[list[str]] = []
        self.module.run = lambda argv, cwd=None: self.calls.append(list(argv)) or 0
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self._argv = sys.argv
        self.addCleanup(lambda: setattr(sys, "argv", self._argv))

    def dispatch(self, name: str, extra: list[str]) -> int:
        # --target is where a subcommand would write; keep it in a tmpdir.
        argv = ["agtmls", name, *extra]
        if name in {"install", "uninstall", "doctor", "status", "verify"}:
            argv += ["--target", self.tmp.name]
        sys.argv = argv
        self.calls.clear()
        return self.module.main()

    def optional_flags(self, name: str) -> list:
        """Every optional flag a subcommand declares, with a usable value.

        Derived from the parser so a new flag is exercised the day it is
        added. Each is dispatched on its own rather than all at once: some
        pairs are mutually exclusive, and one flag per dispatch reaches the
        same branches without having to know which.
        """
        import argparse

        parser = load_script("agtmls.py").build_parser()
        subparsers = next(
            action for action in parser._subparsers._group_actions  # noqa: SLF001  (argparse exposes no public accessor)
            if isinstance(action, argparse._SubParsersAction)  # noqa: SLF001  (the class is private too)
        )
        out = []
        for action in subparsers.choices[name]._actions:  # noqa: SLF001  (a subparser exposes no action list)
            if not action.option_strings or action.dest == "help":
                continue
            flag = action.option_strings[-1]
            if action.nargs == 0:
                out.append([flag])
            elif action.choices:
                out.append([flag, str(min(action.choices))])
            elif "dir" in action.dest or "target" in action.dest or "output" in action.dest:
                out.append([flag, str(Path(self.tmp.name) / "probe")])
            else:
                out.append([flag, "probe"])
        return out

    def test_every_optional_flag_reaches_a_dispatch_branch(self) -> None:
        """The forwarding branches are `if args.x:` -- minimal args skip them all.

        Dispatching each subcommand with only its required arguments left
        roughly a third of this file unexecuted: every `--out-dir`,
        `--profile` and `--provider` forward was untested, so a dispatcher
        that silently dropped a flag would have looked fine.
        """
        exercised = 0
        for name, required in sorted(self.INVOCATIONS.items()):
            for flag in self.optional_flags(name):
                with self.subTest(subcommand=name, flag=flag[0]):
                    try:
                        code = self.dispatch(name, [*required, *flag])
                    except SystemExit:
                        continue  # mutually exclusive with a required argument
                    self.assertNotEqual(
                        code, 2, f"{name} {flag[0]} fell through every dispatch branch"
                    )
                    exercised += 1
        self.assertGreater(exercised, 30, f"only {exercised} flag dispatches ran")

    def test_a_forwarded_flag_actually_reaches_the_command_line(self) -> None:
        """A dispatcher that accepts a flag and drops it is worse than one that refuses it."""
        self.dispatch("export", ["--provider", "generic", "--out-dir", self.tmp.name])
        forwarded = " ".join(self.calls[0])
        self.assertIn("--out-dir", forwarded)
        self.assertIn(self.tmp.name, forwarded)

    def test_every_declared_subcommand_is_covered(self) -> None:
        declared = load_script("validate-cli-surface.py").subcommands()
        self.assertEqual(
            declared - set(self.INVOCATIONS),
            set(),
            "subcommand declared but never dispatched in a test",
        )
        self.assertEqual(
            set(self.INVOCATIONS) - declared,
            set(),
            "test dispatches a subcommand the CLI no longer declares",
        )

    def test_no_subcommand_raises_or_falls_through(self) -> None:
        for name, extra in sorted(self.INVOCATIONS.items()):
            with self.subTest(subcommand=name):
                try:
                    rc = self.dispatch(name, extra)
                except SystemExit as exc:  # argparse rejected our arguments
                    self.fail(f"{name}: parser rejected its own invocation: {exc}")
                self.assertNotEqual(rc, 2, f"{name} fell through every dispatch branch")
                if name not in self.LOCAL_HANDLERS:
                    self.assertTrue(self.calls, f"{name} never reached run()")

    @staticmethod
    def declared_flags(script: str) -> set[str]:
        """Option strings a script's argparse actually accepts."""
        tree = ast.parse((ROOT / "scripts" / script).read_text(encoding="utf-8"))
        flags: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "add_argument":
                for arg in node.args:
                    if isinstance(arg, ast.Constant) and str(arg.value).startswith("-"):
                        flags.add(arg.value)
        return flags

    def test_audit_forwards_pedantic(self) -> None:
        sys.argv = ["agtmls", "audit", "--all", "--pedantic"]
        self.calls.clear()
        self.assertEqual(self.module.main(), 0)
        self.assertIn("--pedantic", self.calls[0])

    def test_audit_forwards_a_foreign_path_resolved_and_a_url_as_given(self) -> None:
        sys.argv = ["agtmls", "audit", "--foreign", "."]
        self.calls.clear()
        self.assertEqual(self.module.main(), 0)
        self.assertEqual(self.calls[0][self.calls[0].index("--foreign") + 1], str(Path.cwd().resolve()))
        url = "https://example.test/o/r@" + "b" * 40
        sys.argv = ["agtmls", "audit", "--foreign", url]
        self.calls.clear()
        self.module.main()
        self.assertEqual(self.calls[0][self.calls[0].index("--foreign") + 1], url)

    def test_audit_changed_agent_config_runs_its_own_script_in_this_repository(self) -> None:
        sys.argv = ["agtmls", "audit", "--changed-agent-config", "origin/main", "--json"]
        self.calls.clear()
        self.assertEqual(self.module.main(), 0)
        forwarded = self.calls[0]
        self.assertTrue(forwarded[1].endswith("audit-changed-config.py"))
        self.assertEqual(forwarded[2:], ["origin/main", "--root", str(Path.cwd()), "--format", "json"])

    def test_audit_forwards_its_format_and_baseline_flags(self) -> None:
        sys.argv = ["agtmls", "audit", "--all", "--format", "sarif", "--baseline", "known.json",
                    "--write-baseline", "next.json"]
        self.calls.clear()
        self.assertEqual(self.module.main(), 0)
        forwarded = self.calls[0]
        self.assertEqual(forwarded[forwarded.index("--format") + 1], "sarif")
        self.assertEqual(forwarded[forwarded.index("--baseline") + 1], str(Path("known.json").resolve()))
        self.assertEqual(forwarded[forwarded.index("--write-baseline") + 1], str(Path("next.json").resolve()))
        sys.argv = ["agtmls", "audit", "--all", "--json"]
        self.calls.clear()
        self.module.main()
        self.assertEqual(self.calls[0][-2:], ["--format", "json"])

    def test_a_relative_doctor_target_is_resolved_against_the_callers_directory(self) -> None:
        """The doctor runs with the registry as its cwd; `doctor --target .`
        from a wheel inspected the registry and called the user's repo missing."""
        for name in ("doctor", "status"):
            with self.subTest(subcommand=name):
                sys.argv = ["agtmls", name, "--target", "."]
                self.calls.clear()
                self.assertEqual(self.module.main(), 0)
                forwarded = self.calls[0]
                self.assertIn("--target", forwarded)
                self.assertEqual(forwarded[forwarded.index("--target") + 1], str(Path.cwd().resolve()))

    def test_forwarded_flags_are_accepted_by_the_target_script(self) -> None:
        """A dispatcher may only forward flags the receiving script declares.

        `doctor`/`status` forwarded --copy, which agtmls-doctor.py has never
        declared -- so even past the AttributeError it would have died in the
        child's argparse.
        """
        accepted = self.declared_flags("agtmls-doctor.py")
        for name in ("doctor", "status"):
            with self.subTest(subcommand=name):
                self.dispatch(name, [])
                forwarded = {a for a in self.calls[0] if a.startswith("--")}
                self.assertEqual(
                    forwarded - accepted,
                    set(),
                    f"{name} forwards flags agtmls-doctor.py does not accept",
                )

    def test_diff_resolves_the_callers_paths_and_defaults_to_the_registry(self) -> None:
        """registry-diff runs with the checkout as its working directory, so a
        relative path the caller typed was looked up in the wrong place. Paths
        that exist from the caller's directory are made absolute; a revision
        spec such as v0.0.5:index.json passes through untouched; and --to is
        left to registry-diff, whose default is this registry's index.json."""
        cwd = os.getcwd()
        os.chdir(self.tmp.name)
        self.addCleanup(os.chdir, cwd)
        Path("old.json").write_text("{}", encoding="utf-8")
        self.assertEqual(self.dispatch("diff", ["--from", "old.json"]), 0)
        self.assertEqual(self.calls[0][2:], ["--from", str(Path(self.tmp.name, "old.json").resolve())])
        self.dispatch("diff", ["--from", "v0.0.5:index.json", "--to", "old.json", "--json"])
        self.assertEqual(self.calls[0][2:], [
            "--from", "v0.0.5:index.json", "--to", str(Path(self.tmp.name, "old.json").resolve()), "--json",
        ])

    def test_evidence_forwards_its_repeatable_command_flag(self) -> None:
        """The dest collision made --command unreachable; prove it arrives."""
        self.dispatch("evidence", ["--skill", "probe", "--command", "make test"])
        forwarded = self.calls[0]
        self.assertIn("--skill", forwarded)
        self.assertIn("make test", forwarded)


class ContextOptimizerCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.module = load_script("agtmls.py")
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_optimize_missing_file_fails(self) -> None:
        missing = Path(self.tmp.name) / "NONEXISTENT.md"
        with mock.patch("sys.argv", ["agtmls", "optimize", str(missing)]):
            self.assertEqual(self.module.main(), 1)

    def optimize(self, *argv: str) -> tuple[int, str]:
        out = io.StringIO()
        with mock.patch("sys.argv", ["agtmls", "optimize", *argv]), contextlib.redirect_stdout(out):
            code = self.module.main()
        return code, out.getvalue()

    def test_optimize_reports_and_write_changes_only_blank_lines(self) -> None:
        target = Path(self.tmp.name) / "AGENTS.md"
        original = "Please make sure to follow instructions.\n\n\n\nTask list.\n"
        target.write_text(original, encoding="utf-8")
        code, out = self.optimize(str(target), "--check")
        self.assertEqual(code, 1)
        self.assertIn("1: filler phrase 'Please make sure to '", out)

        code, out = self.optimize(str(target))
        self.assertEqual(code, 0)
        self.assertIn("1: filler phrase", out)
        self.assertEqual(target.read_text(encoding="utf-8"), original, "a report wrote the file")

        code, out = self.optimize(str(target), "--write")
        self.assertEqual(code, 0)
        self.assertEqual(target.read_text(encoding="utf-8"),
                         "Please make sure to follow instructions.\n\nTask list.\n")
        self.assertIn("left for you to edit", out)

        target.write_text("- rule\n", encoding="utf-8")
        code, out = self.optimize(str(target), "--check")
        self.assertEqual(code, 0, out)
        code, out = self.optimize(str(target), "--write")
        self.assertEqual(code, 0, out)
        self.assertIn("nothing to rewrite", out)

    def test_pack_subcommand_with_filter_and_output(self) -> None:
        out_file = Path(self.tmp.name) / "packed.xml"
        with mock.patch(
            "sys.argv",
            [
                "agtmls",
                "pack",
                "cross-language-port",
                "--output",
                str(out_file),
                "--max-tokens",
                "100000",
            ],
        ):
            self.assertEqual(self.module.main(), 0)
        self.assertTrue(out_file.is_file())
        self.assertIn("<context_pack", out_file.read_text(encoding="utf-8"))

    def pack(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("sys.argv", ["agtmls", "pack", *argv]), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = self.module.main()
        return code, out.getvalue(), err.getvalue()

    def test_pack_finds_pack_skills_and_refuses_unknown_names(self) -> None:
        """pack walked skills/ only, so a packs/<bundle> skill was silently missing."""
        code, out, _ = self.pack("noyalib-config-and-flags")
        self.assertEqual(code, 0)
        self.assertIn('path="packs/noyalib/skills/noyalib-config-and-flags/SKILL.md"', out)
        code, _, err = self.pack("no-such-skill")
        self.assertEqual(code, 1)
        self.assertIn("unknown skill(s): no-such-skill", err)

    def test_an_over_budget_pack_writes_nothing_unless_partial_is_allowed(self) -> None:
        """A failed pack exited 1 but still replaced --output with the partial
        pack, so a pipeline reading the file got less than it asked for."""
        target = Path(self.tmp.name) / "pack.xml"
        target.write_text("previous", encoding="utf-8")
        budget = str(self.full_pack_tokens("cross-language-port") - 1)
        code, out, err = self.pack("cross-language-port", "--max-tokens", budget, "--output", str(target))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("skills/cross-language-port/SKILL.md; nothing written (--allow-partial", err)
        self.assertEqual(target.read_text(encoding="utf-8"), "previous")

        code, out, err = self.pack("cross-language-port", "--max-tokens", budget, "--output", str(target),
                                   "--allow-partial")
        self.assertEqual(code, 0, err)
        self.assertIn("WARN: partial pack", err)
        written = target.read_text(encoding="utf-8")
        self.assertIn("omitted over the", written)
        self.assertIn('path="AGENTS.md"', written)
        from _lib.context_optimizer import estimate_tokens

        self.assertLessEqual(estimate_tokens(written), int(budget))

    def test_agents_md_is_never_left_out(self) -> None:
        code, out, err = self.pack("using-agtmls", "--max-tokens", "200", "--allow-partial")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("required file(s) do not fit the 200-token budget: AGENTS.md; nothing written", err)

    def full_pack_tokens(self, *skills: str) -> int:
        code, out, _ = self.pack(*skills)
        self.assertEqual(code, 0)
        from _lib.context_optimizer import estimate_tokens

        return estimate_tokens(out.rstrip("\n"))

    def test_pack_when_paths_do_not_exist(self) -> None:
        empty_dir = Path(self.tmp.name) / "empty"
        empty_dir.mkdir()
        with (
            mock.patch.object(self.module, "ROOT", empty_dir),
            mock.patch("sys.argv", ["agtmls", "pack"]),
        ):
            self.assertEqual(self.module.main(), 0)

        fake_skills = empty_dir / "skills"
        fake_skills.mkdir()
        (fake_skills / "no_skill_md").mkdir()
        with (
            mock.patch.object(self.module, "ROOT", empty_dir),
            mock.patch("sys.argv", ["agtmls", "pack"]),
        ):
            self.assertEqual(self.module.main(), 0)



def main() -> int:
    # Discovery, not a hand-maintained tuple: a TestCase added without being
    # registered would otherwise never run, and a gate that silently skips
    # tests is the failure mode this whole suite exists to prevent.
    loader = unittest.defaultTestLoader
    suite = loader.loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    if not result.wasSuccessful():
        return 1
    print(f"OK: {result.testsRun} unit test(s) passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
