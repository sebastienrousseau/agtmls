# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""The command surface, declared in one place.

Every subcommand and flag agtmls accepts. Separated from the dispatch so
the surface can be read -- and parsed -- without wading through what each
command then does. validate-cli-surface.py reads this file to check the
surface against docs/cli.md, and run-unit-tests.py reads it to check that
every declared subcommand has a dispatch case.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

PROVIDERS = Path(__file__).resolve().parents[2] / "providers.json"
PLUGIN = Path(__file__).resolve().parents[2] / ".claude-plugin" / "plugin.json"
INDEX = Path(__file__).resolve().parents[2] / "index.json"


def registry_version() -> str:
    """The version `--version` prints.

    plugin.json is the one authored copy, but `make install` ships the
    registry without it; index.json restates the version and is shipped
    everywhere. Read only when asked, so no other command pays for it.
    """
    for path, key in ((PLUGIN, "version"), (INDEX, "registry_version")):
        if path.exists():
            value = json.loads(path.read_text(encoding="utf-8")).get(key)
            if value:
                return str(value)
    return "unknown"


class _Version(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        print(f"agtmls {registry_version()}")
        parser.exit()


def native_agents() -> list[str]:
    """The agents `install`, `verify` and friends accept, from providers.json.

    Hand-kept copies of this list drifted: the installer script accepted
    `antigravity` while every `choices=` here rejected it.
    """
    data = json.loads(PROVIDERS.read_text(encoding="utf-8"))
    return sorted(data["native_agents"])


def _inspection_commands(sub, agents: list[str]) -> None:
    """Inspecting the registry and a target: doctor, status, check, list, search, show, stats, profiles, providers."""
    doctor = sub.add_parser("doctor", help="health checks for a checkout, or with --installed the installed registry and a target")
    doctor.add_argument("--target", type=Path)
    doctor.add_argument("--agent", choices=agents)
    doctor.add_argument("--skills-only", action="store_true")
    doctor.add_argument("--bundle", action="append", default=[])
    doctor.add_argument("--installed", action="store_true")
    doctor.add_argument("--json", action="store_true")

    status = sub.add_parser("status", help="the same checks as doctor")
    status.add_argument("--target", type=Path)
    status.add_argument("--agent", choices=agents)
    status.add_argument("--skills-only", action="store_true")
    status.add_argument("--bundle", action="append", default=[])
    status.add_argument("--installed", action="store_true")
    status.add_argument("--json", action="store_true")

    sub.add_parser("check", help="run every check in checks.json, the gate CI runs")

    list_cmd = sub.add_parser("list", help="list the registry's skills, or its commands")
    list_cmd.add_argument("kind", nargs="?", choices=["skills", "commands"], default="skills")
    list_cmd.add_argument("--bundle")
    list_cmd.add_argument("--json", action="store_true")

    search = sub.add_parser("search", help="find skills and commands whose name, description, bundle, path or tags hold every term")
    search.add_argument("query")
    search.add_argument("--json", action="store_true")

    show = sub.add_parser("show", help="print one skill's or command's index entry")
    show.add_argument("name")
    show.add_argument("--json", action="store_true")

    stats_cmd = sub.add_parser("stats", help="summarise the registry: counts, bundles, coverage and quality")
    stats_cmd.add_argument("--json", action="store_true")

    profiles_cmd = sub.add_parser("profiles", help="list the install profiles in profiles.json")
    profiles_cmd.add_argument("--json", action="store_true")

    providers_cmd = sub.add_parser("providers", help="list the native agents and export targets in providers.json")
    providers_cmd.add_argument("--json", action="store_true")


def _generator_commands(sub) -> None:
    """Exporting, and the release tooling: export, docs-site, release-pack, next-version, bump-version, release-dry-run, verify-release-assets."""
    export_cmd = sub.add_parser("export", help="export a provider-neutral bundle of the registry for one provider")
    export_cmd.add_argument("--provider", default="generic")
    export_cmd.add_argument("--profile")
    export_cmd.add_argument("--bundle", action="append", default=[])
    export_cmd.add_argument("--out-dir", type=Path)

    docs_site = sub.add_parser("docs-site", help="generate the static HTML catalog in site/, or check it is current")
    docs_site.add_argument("--write", action="store_true")
    docs_site.add_argument("--check", action="store_true")

    release_pack = sub.add_parser("release-pack", help="build release artifacts and their checksums")
    release_pack.add_argument("--out-dir", type=Path)
    release_pack.add_argument("--profile")
    release_pack.add_argument("--provider", action="append", default=[])

    next_version = sub.add_parser("next-version", help="print the next allowed release version")
    next_version.add_argument("--tag", action="store_true")
    next_version.add_argument("--json", action="store_true")

    bump_version = sub.add_parser("bump-version", help="move every version carrier to the next allowed version")
    bump_version.add_argument("--version")
    bump_version.add_argument("--date")
    bump_version.add_argument("--check", action="store_true")

    release_dry_run = sub.add_parser("release-dry-run", help="rehearse a release without tagging or publishing")
    release_dry_run.add_argument("--version")
    release_dry_run.add_argument("--skip-check", action="store_true")
    release_dry_run.add_argument("--profile")
    release_dry_run.add_argument("--provider", action="append", default=[])

    verify_release_assets = sub.add_parser("verify-release-assets", help="download a GitHub release and verify its checksums and tarball manifests")
    verify_release_assets.add_argument("--tag", default="v0.0.1")
    verify_release_assets.add_argument("--repo")
    verify_release_assets.add_argument("--out-dir", type=Path)


def _evolution_commands(sub) -> None:
    """Skill evolution and the generated artifacts: evolve, evidence, mcp-resources, plugin-manifests, sbom, provenance, provider-install, bench, diff, release-check."""
    evolve = sub.add_parser("evolve", help="turn corroborated session transcripts into a redacted skill-evolution proposal")
    evolve.add_argument("transcripts", nargs="+", type=Path)
    evolve.add_argument("--skill-name", required=True)
    evolve.add_argument("--reason", default="")

    evidence = sub.add_parser("evidence", help="record a local skill invocation evidence event")
    evidence.add_argument("--skill", required=True)
    evidence.add_argument("--command", dest="evidence_commands", action="append", default=[])
    evidence.add_argument("--file", action="append", default=[])
    evidence.add_argument("--outcome", default="recorded")


    mcp_resources = sub.add_parser("mcp-resources", help="generate the MCP resource descriptors for the skills, or check them")
    mcp_resources.add_argument("--write", action="store_true")
    mcp_resources.add_argument("--check", action="store_true")

    plugin_manifests = sub.add_parser("plugin-manifests", help="generate every runtime's plugin manifest, or check them")
    plugin_manifests.add_argument("--write", action="store_true")
    plugin_manifests.add_argument("--check", action="store_true")

    sbom = sub.add_parser("sbom", help="generate the SPDX 2.3 and CycloneDX 1.7 SBOMs, or check them")
    sbom.add_argument("--write", action="store_true")
    sbom.add_argument("--check", action="store_true")

    packaging = sub.add_parser("packaging", help="generate Homebrew and Nix packaging assets under pkg/, or check them")
    packaging.add_argument("--write", action="store_true")
    packaging.add_argument("--check", action="store_true")

    interop = sub.add_parser("interop", help="generate APM and skills.sh interop manifests, or check them")
    interop.add_argument("--write", action="store_true")
    interop.add_argument("--check", action="store_true")

    provenance = sub.add_parser("provenance", help="generate the in-toto SLSA provenance statement, or check it")
    provenance.add_argument("--write", action="store_true")
    provenance.add_argument("--check", action="store_true")

    provider_install = sub.add_parser("provider-install", help="install a provider's adapter files into a target directory")
    provider_install.add_argument("--provider", required=True)
    provider_install.add_argument("--target", type=Path, required=True)
    provider_install.add_argument("--profile")
    provider_install.add_argument("--check", action="store_true")

    sub.add_parser("bench", help="measure how long AgtMLS takes, and fail when it gets slower")

    diff_cmd = sub.add_parser("diff", help="diff two index files")
    diff_cmd.add_argument("--from", dest="old", required=True)
    diff_cmd.add_argument("--to", dest="new", help="defaults to this registry's index.json")
    diff_cmd.add_argument("--json", action="store_true")

    sub.add_parser("release-check", help="run the release-focused checks")


def _platform_commands(sub) -> None:
    """Workspace governance, fleet, MCP server, and evidence export subcommands."""
    restore_cmd = sub.add_parser("restore", help="list or restore pre-write workspace snapshots")
    restore_cmd.add_argument("snapshot_id", nargs="?")
    restore_cmd.add_argument("--list", action="store_true")
    restore_cmd.add_argument("--target", type=Path, default=Path.cwd())
    restore_cmd.add_argument("--json", action="store_true")

    policy_cmd = sub.add_parser("policy", help="validate and evaluate a local agtmls-policy.json file")
    policy_cmd.add_argument("--policy", type=Path, required=True)
    policy_cmd.add_argument("--audit-json", type=Path)
    policy_cmd.add_argument("--target")
    policy_cmd.add_argument("--signed", action="store_true")
    policy_cmd.add_argument("--signer")
    policy_cmd.add_argument("--publisher")
    policy_cmd.add_argument("--json", action="store_true")

    fleet_cmd = sub.add_parser("fleet", help="run read-only audit, lockfile verify and licence checks across repositories")
    fleet_cmd.add_argument("directory", type=Path)
    fleet_cmd.add_argument("--format", choices=["text", "json", "sarif"], default="text")
    fleet_cmd.add_argument("--strict", action="store_true")

    claims_cmd = sub.add_parser("check-claims", help="verify session transcript claims against recorded tool outputs")
    claims_cmd.add_argument("transcript", type=Path)
    claims_cmd.add_argument("--json", action="store_true")

    usage_cmd = sub.add_parser("usage", help="record or summarize opt-in local skill usage with zero prompt text")
    usage_cmd.add_argument("--target", type=Path, default=Path.cwd())
    usage_cmd.add_argument("--record", action="store_true")
    usage_cmd.add_argument("--skill")
    usage_cmd.add_argument("--outcome", choices=["invoked", "pass", "fail", "skipped"], default="invoked")
    usage_cmd.add_argument("--json", action="store_true")

    serve_mcp = sub.add_parser("serve-mcp", help="run the stdlib MCP server over stdio serving SEP-2640 skill:// resources")
    serve_mcp.add_argument("--root", type=Path)

    ev_export = sub.add_parser("evidence-export", help="export supporting audit and invocation evidence as JSON or CSV")
    ev_export.add_argument("--format", choices=["json", "csv"], default="json")
    ev_export.add_argument("--runs-dir", type=Path)
    ev_export.add_argument("--output", type=Path)

    reg_verify = sub.add_parser("registry-verify", help="verify a private file:// or https:// registry mirror against policy")
    reg_verify.add_argument("--registry", required=True)
    reg_verify.add_argument("--policy", type=Path)
    reg_verify.add_argument("--json", action="store_true")

    oci_export = sub.add_parser("oci-export", help="export or verify an OCI 1.1 image layout of the registry")
    oci_export.add_argument("--out-dir", type=Path, required=True)
    oci_export.add_argument("--verify", action="store_true")


def _audit_commands(sub) -> None:
    """Auditing, importing and indexing: audit, import-skill, index."""
    audit_cmd = sub.add_parser("audit", help="statically audit skills for prompt injection, steganography, and security risks")
    audit_cmd.add_argument("path", nargs="?", type=Path, help="path to skill directory or markdown file")
    audit_cmd.add_argument("--all", action="store_true", help="audit all skills in registry")
    audit_cmd.add_argument("--foreign", metavar="PATH|GIT-URL@SHA", help="audit every skill in a repository that is not this registry")
    audit_cmd.add_argument("--diff", metavar="BASE..HEAD", help="audit a git diff for instruction-file and gate-loosening drift")
    audit_cmd.add_argument("--diff-root", type=Path, help="git repository root for --diff (defaults to cwd)")
    audit_cmd.add_argument("--discovered", metavar="DIR", type=Path, help="audit unmanaged skills discovered in DIR")
    audit_cmd.add_argument("--strict", action="store_true", help="fail on warnings")
    audit_cmd.add_argument("--pedantic", action="store_true", help="also report emoji-presentation selectors at LOW")
    audit_cmd.add_argument("--json", action="store_true", help="output JSON (the same as --format json)")
    audit_cmd.add_argument("--format", choices=["text", "json", "sarif"], default=None, help="output format")
    audit_cmd.add_argument("--baseline", type=Path, help="fingerprints of known findings; only new ones fail")
    audit_cmd.add_argument("--write-baseline", type=Path, help="record this audit's fingerprints")
    audit_cmd.add_argument("--changed-agent-config", metavar="BASE",
                           help="name and audit the agent configuration this branch changes since BASE; exit 1 if any")

    import_cmd = sub.add_parser("import-skill", help="import an external Markdown skill into the draft area")
    import_cmd.add_argument("source", type=Path)
    import_cmd.add_argument("--name")
    import_cmd.add_argument("--bundle")

    index = sub.add_parser("index", help="generate index.json, or check it is current")
    index.add_argument("--write", action="store_true")
    index.add_argument("--check", action="store_true")

    optimize_cmd = sub.add_parser("optimize", help="report filler and volatile lines in an always-loaded markdown file")
    optimize_cmd.add_argument("file", nargs="?", type=Path, help="path to markdown file (default: AGENTS.md)")
    optimize_cmd.add_argument("--check", action="store_true", help="fail if the file has a finding or runs of blank lines")
    optimize_cmd.add_argument("--write", action="store_true", help="collapse runs of blank lines in place; findings are left for you to edit")

    pack_cmd = sub.add_parser("pack", help="pack skills and context into a token-bounded Repomix XML block")
    pack_cmd.add_argument("skills", nargs="*", help="names of skills to pack (default: all)")
    pack_cmd.add_argument("--max-tokens", type=int,
                          help="approximate token budget for the whole rendered pack; "
                               "if a file does not fit, nothing is written and the exit is 1")
    pack_cmd.add_argument("--allow-partial", action="store_true",
                          help="write the pack without the files that do not fit, named in it; "
                               "AGENTS.md is never left out, and the note naming them must fit too")
    pack_cmd.add_argument("--output", type=Path, help="write packed context to file")


def _install_commands(sub, agents: list[str]) -> None:
    """Installing into a target and removing from it: install, verify, uninstall, propose-skill, scaffold-skill."""
    install = sub.add_parser("install", help="install the skills, commands and prompt file for one agent into a repository")
    install.add_argument("language")
    install.add_argument("agent", choices=agents)
    install.add_argument("--target", type=Path, default=Path.cwd())
    install.add_argument("--allow-home", action="store_true", help="install even though the target is the home directory")
    install.add_argument("--skills-only", action="store_true")
    install.add_argument("--copy", action="store_true", help="copy skills instead of symlinking")
    install.add_argument("--bundle", action="append", default=[])
    install.add_argument("--profile")
    install.add_argument("--force", action="store_true", help="back up and overwrite a prompt file AgtMLS did not generate")
    install.add_argument("--dry-run", action="store_true", help="print every planned change and exit without touching disk")
    install.add_argument("--user", action="store_true", help="install skills into the agent's user-level skills directory")
    install.add_argument("--upgrade", action="store_true", help="replace stale published skills while preserving hand edits")
    install.add_argument("--no-verify", action="store_true", help="skip the integrity check against index.json (not recommended)")

    verify = sub.add_parser(
        "verify", help="check an installed tree against its .agtmls/manifest.json lockfile"
    )
    verify.add_argument("agent", choices=agents)
    verify.add_argument("--target", type=Path, default=Path.cwd())
    verify.add_argument("--signatures", action="store_true",
                        help="require index.json and any advisory feed to be signed (spec 9.5)")
    verify.add_argument("--live", action="store_true",
                        help="also ask the agent which skills it loads (Claude Code: one short "
                             "headless session; Codex: its rendered prompt, no model call)")
    verify.add_argument("--json", action="store_true")

    remove = sub.add_parser("uninstall", help="remove what install put into a repository")
    remove.add_argument("agent", choices=agents)
    remove.add_argument("--target", type=Path, default=Path.cwd())
    remove.add_argument("--remove-prompt", action="store_true")

    propose = sub.add_parser("propose-skill", help="turn a session transcript into a redacted skill proposal")
    propose.add_argument("transcript", type=Path)
    propose.add_argument("--skill-name", required=True)

    scaffold = sub.add_parser("scaffold-skill", help="scaffold a new skill from the templates")
    scaffold.add_argument("name")
    scaffold.add_argument("--bundle")
    scaffold.add_argument("--title")


def build_parser() -> argparse.ArgumentParser:
    """Every subcommand agtmls accepts."""
    parser = argparse.ArgumentParser(prog="agtmls")
    # `agtmls --version` used to be a usage error.
    parser.add_argument("--version", action=_Version, nargs=0, help="print the registry version and exit")
    agents = native_agents()
    # dest must not collide with any subparser option dest: `evidence --command`
    # used to overwrite the subcommand name with its own (list) value, which made
    # every dispatch comparison below fail. See CliDispatchTests.
    sub = parser.add_subparsers(dest="subcommand", required=True)

    _inspection_commands(sub, agents)
    _generator_commands(sub)
    _evolution_commands(sub)
    _platform_commands(sub)
    _audit_commands(sub)
    _install_commands(sub, agents)
    return parser
