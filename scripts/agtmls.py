#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Small command dispatcher for AgtMLS maintenance tasks."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from _lib import (  # noqa: E402  (needs ROOT on the path first)
    capabilities,
    cli_args,
    context_optimizer,
    installer,
    lockfile,
    uninstall_steps,
    verify_report,
)
from _lib.cli_parser import build_parser  # noqa: E402  (same path insertion above)


def run(argv: list[str], cwd: Path = ROOT) -> int:
    if sys.platform == "win32" and argv and argv[0].endswith("setup-workspace.sh"):
        return installer.run_argv(argv[1:], cwd=cwd, root=ROOT)
    return subprocess.call(argv, cwd=cwd)


def agent_paths(agent: str) -> tuple[str, str]:
    """The dot-directory and prompt file an agent reads, from providers.json."""
    return capabilities.agent_config(agent, ROOT)


def skills_dirs(target: Path) -> dict[str, Path]:
    """Each native agent's skills directory in `target`, from providers.json."""
    return capabilities.skills_dirs(target, ROOT)


unregister_aider_prompt = uninstall_steps.unregister_aider_prompt
remove_prompt_file = uninstall_steps.remove_prompt_file
settle_lockfile = uninstall_steps.settle_lockfile


@lockfile.refusing
def uninstall(target: Path, agent: str, remove_prompt: bool) -> int:
    target = target.resolve()
    dot, prompt = agent_paths(agent)
    base = target / dot
    # Read before anything is removed: an entry from before `agents` was
    # recorded is resolved by which agents hold the skill now.
    lock = lockfile.read(target)
    agent_dirs = skills_dirs(target)
    if lock is not None:
        lockfile.resolve_agents(lock, agent_dirs)
    kept: set[str] = set()
    # The directories something was removed from: once empty, they are
    # removed too, so an uninstall leaves no empty .claude/skills behind.
    # A directory holding anything else is never touched.
    touched: set[str] = set()
    removed = uninstall_steps.remove_registry_links(base, ROOT, touched)

    # A wheel install copies rather than links (the uvx cache is ephemeral),
    # so none of the above is ours there: the previous release removed nothing
    # after `uvx agtmls install`. The lockfile records what was copied. A skill
    # whose digest moved is a local edit, and is left where verify would
    # report it rather than deleted.
    # Copies are this agent's recorded entries, whatever mode the lockfile
    # names: that field is the last install's, and another agent's symlink
    # install used to leave this agent's copies behind.
    if lock is not None:
        removed += uninstall_steps.remove_recorded_copies(lock, agent, base / "skills", kept, touched)
        removed += uninstall_steps.remove_copied_files(base, ROOT, touched)
    if remove_prompt:
        removed += remove_prompt_file(target, agent, prompt)
    if lock is not None:
        removed += settle_lockfile(target, lock, agent, agent_dirs, kept)
    uninstall_steps.prune_empty(base, touched)
    print(f"removed {removed} AgtMLS-managed item(s) from {target}")
    return 0


def load_index() -> dict[str, object]:
    return json.loads((ROOT / "index.json").read_text(encoding="utf-8"))


def print_rows(items: list[dict], json_output: bool, line) -> int:
    """`items` as JSON, or one `line(item)` each."""
    if json_output:
        print(json.dumps(items, indent=2, sort_keys=True))
    else:
        for item in items:
            print(line(item))
    return 0


def list_entries(kind: str, bundle: str | None, json_output: bool) -> int:
    index = load_index()
    if kind == "commands":
        return print_rows(index.get("commands", []), json_output,
                          lambda c: f"command/{c['name']}  {c['description']}")
    skills = [s for s in index["skills"] if not bundle or (s["bundle"] or "_general") == bundle]
    return print_rows(skills, json_output, lambda s: f"{s['bundle'] or 'general'}/{s['name']}  {', '.join(s['tags'])}")


def all_entries(index: dict[str, object]) -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    for skill in index.get("skills", []):
        item = dict(skill)
        item["entry_type"] = "skill"
        entries.append(item)
    for command in index.get("commands", []):
        item = dict(command)
        item["entry_type"] = "command"
        entries.append(item)
    return entries


def search_entries(query: str, json_output: bool) -> int:
    terms = [term.lower() for term in query.split() if term.strip()]
    fields = ["name", "description", "bundle", "path", "tags", "entry_type"]
    entries = [
        entry for entry in all_entries(load_index())
        if all(term in " ".join(str(entry.get(key, "")) for key in fields).lower() for term in terms)
    ]

    def line(entry: dict) -> str:
        prefix = (entry.get("bundle") or "general") if entry["entry_type"] == "skill" else entry["entry_type"]
        return f"{prefix}/{entry['name']}  {entry.get('description', '')}"

    return print_rows(entries, json_output, line)


def show_entry(name: str, json_output: bool) -> int:
    matches = [
        entry for entry in all_entries(load_index())
        if entry.get("name") == name or f"{entry.get('bundle')}/{entry.get('name')}" == name
    ]
    if not matches:
        print(f"no registry entry named {name!r}", file=sys.stderr)
        return 1
    entry = matches[0]
    if json_output:
        print(json.dumps(entry, indent=2, sort_keys=True))
        return 0
    print(f"{entry['entry_type']}: {entry['name']}")
    print(f"path: {entry.get('path', '')}")
    if entry.get("bundle"):
        print(f"bundle: {entry['bundle']}")
    if entry.get("tags"):
        print(f"tags: {', '.join(entry['tags'])}")
    if entry.get("description"):
        print()
        print(entry["description"])
    return 0


def stats(json_output: bool) -> int:
    index = load_index()
    payload = {
        "registry_version": index.get("registry_version"),
        "skills": index.get("skill_count", 0),
        "commands": index.get("command_count", 0),
        "bundles": index.get("bundles", {}),
        "coverage": index.get("coverage", {}),
        "quality": index.get("quality", {}),
    }
    if json_output:
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0
    print(f"registry: {payload['registry_version']}")
    print(f"skills: {payload['skills']}")
    print(f"commands: {payload['commands']}")
    for name, count in sorted(payload["bundles"].items()):
        label = "general" if name == "_general" else name
        print(f"bundle/{label}: {count}")
    quality = payload.get("quality", {})
    if quality:
        print(f"quality: {quality.get('average_score', 0)}")
    coverage = payload["coverage"]
    for name in sorted(coverage):
        item = coverage[name]
        print(f"{name} coverage: {item.get('covered', 0)}/{item.get('total', 0)}")
    return 0


def profiles(json_output: bool) -> int:
    data = json.loads((ROOT / "profiles.json").read_text(encoding="utf-8"))["profiles"]
    if json_output:
        print(json.dumps(data, indent=2, sort_keys=True))
        return 0
    for name, item in sorted(data.items()):
        bundles = ",".join(item.get("bundles", [])) or "general"
        print(f"{name}  bundles={bundles}  {item.get('description', '')}")
    return 0


def providers(json_output: bool) -> int:
    data = json.loads((ROOT / "providers.json").read_text(encoding="utf-8"))
    if json_output:
        print(json.dumps(data, indent=2, sort_keys=True))
        return 0
    for name in sorted(data.get("native_agents", {})):
        print(f"native/{name}")
    for name in sorted(data.get("export_targets", {})):
        print(f"export/{name}")
    return 0


def verify_registry() -> list[tuple[str, str, str]]:
    """Skills whose on-disk content no longer matches index.json.

    Checked before an install rather than after: copying a tampered skill into
    a consumer repository and then reporting it is not a control.
    """
    from _lib.digest import skill_digest

    drift: list[tuple[str, str, str]] = []
    for skill in load_index().get("skills", []):
        expected = skill.get("integrity")
        if not expected:
            # Skipping this let anyone who could edit index.json exempt a
            # skill from the check by deleting its digest. Fail closed.
            drift.append((skill["name"], "<no digest>", "<unverifiable>"))
            continue
        source = ROOT / skill["path"]
        if not source.is_dir():
            drift.append((skill["name"], expected, "<missing>"))
            continue
        actual = skill_digest(source)
        if actual != expected:
            drift.append((skill["name"], expected, actual))
    return drift


def live_check(target: Path, agent: str) -> dict:
    """Ask the agent which skills it loads in `target` (verify --live).

    The lockfile proves the bytes; only the agent can say it reads them. A
    skill on disk that the agent does not list is reported, since it will
    never be used. Returns {"loaded": n, "missing": [...]} or {"error": ...}.
    """
    from _lib import context_cost, liveness

    item = json.loads((ROOT / "providers.json").read_text(encoding="utf-8"))["native_agents"][agent]
    lock = lockfile.read(target) or {}
    expected = sorted(entry["name"] for entry in lockfile.entries_for(lock, agent))
    try:
        listed = liveness.listed_skills(item, target)
    except liveness.ProbeError as exc:
        return {"error": str(exc)}
    # A description the agent shortens past its listing budget still loads,
    # but routes worse; it is named, and does not fail the check.
    shown = {name: listed[name] for name in expected if name in listed}
    cut = context_cost.shortened(target / agent_paths(agent)[0] / "skills", shown)
    return {"loaded": len(shown), "expected": len(expected),
            "missing": [name for name in expected if name not in listed],
            "shortened": [list(entry) for entry in cut]}


@lockfile.refusing
def verify_install(target: Path, agent: str, json_output: bool, require_signed: bool = False,
                   live: bool = False) -> int:
    """Check an installed tree against its lockfile, the index signature and
    the advisory feed (agtmls-spec 6, 9 and 11).

    Exit precedence (11.4): 5, then 3, then 6, then 4. Nothing can be
    concluded from a source that does not verify, so a bad signature
    outranks the revocation an unverifiable feed claims.
    """
    from _lib import signatures

    target = target.resolve()
    dot, _ = agent_paths(agent)
    problems = lockfile.verify(target, target / dot / "skills", agent)
    try:
        statuses = verify_report.trust_statuses(ROOT, require_signed)
    except signatures.ToolMissing as exc:
        print(f"error: {exc}", file=sys.stderr)
        return lockfile.EXIT_ERROR
    hits, notes = verify_report.revocations(ROOT, target, statuses[1])
    integrity = [p for p in problems if p[1] != "unmanaged"]
    code = verify_report.verify_code(statuses, integrity, hits, require_signed)

    live_result = live_check(target, agent) if live else None
    code = verify_report.with_live(code, live_result)

    if json_output:
        verify_report.print_verify_json(target, code, problems, statuses, hits, notes, live_result)
    else:
        verify_report.print_verify_text(target, agent, code, problems, statuses, hits, notes, live_result)
    return code


# --- dispatch -------------------------------------------------------------
# One small handler per subcommand, looked up in HANDLERS. Each builds the
# command line of the script it forwards to, or answers in-process. They call
# run() and the other handlers by name at call time, so a test that stubs one
# sees every subcommand go through the stub.


def script(name: str, *argv: str) -> list[str]:
    """`python3 scripts/<name> argv...`."""
    return [sys.executable, str(ROOT / "scripts" / name), *argv]


def write_or_check(name: str):
    """A generator subcommand: `--write`, `--check`, or neither."""
    def handler(args) -> int:
        flags = ["--write"] if args.write else ["--check"] if args.check else []
        return run(script(name, *flags))
    return handler


def doctor_command(args) -> int:
    return run(script("agtmls-doctor.py", *cli_args.doctor_args(args)))


def export_command(args) -> int:
    cmd = script("export-registry.py", "--provider", args.provider)
    cli_args.option(cmd, "--profile", args.profile)
    cli_args.repeated(cmd, "--bundle", args.bundle)
    cli_args.option(cmd, "--out-dir", args.out_dir)
    return run(cmd)


def release_pack_command(args) -> int:
    cmd = script("release-pack.py")
    cli_args.option(cmd, "--out-dir", args.out_dir)
    cli_args.option(cmd, "--profile", args.profile)
    cli_args.repeated(cmd, "--provider", args.provider)
    return run(cmd)


def next_version_command(args) -> int:
    cmd = script("next-version.py")
    cli_args.switch(cmd, "--tag", args.tag)
    cli_args.switch(cmd, "--json", args.json)
    return run(cmd)


def bump_version_command(args) -> int:
    cmd = script("bump-version.py")
    cli_args.option(cmd, "--version", args.version)
    cli_args.option(cmd, "--date", args.date)
    cli_args.switch(cmd, "--check", args.check)
    return run(cmd)


def release_dry_run_command(args) -> int:
    cmd = script("release-dry-run.py")
    cli_args.option(cmd, "--version", args.version)
    cli_args.switch(cmd, "--skip-check", args.skip_check)
    cli_args.option(cmd, "--profile", args.profile)
    cli_args.repeated(cmd, "--provider", args.provider)
    return run(cmd)


def verify_release_assets_command(args) -> int:
    cmd = script("verify-release-assets.py", "--tag", args.tag)
    cli_args.option(cmd, "--repo", args.repo)
    cli_args.option(cmd, "--out-dir", args.out_dir)
    return run(cmd)


def evidence_command(args) -> int:
    cmd = script("record-evidence.py", "--skill", args.skill, "--outcome", args.outcome)
    cli_args.repeated(cmd, "--command", args.evidence_commands)
    cli_args.repeated(cmd, "--file", args.file)
    return run(cmd)


def provider_install_command(args) -> int:
    cmd = script("provider-install.py", "--provider", args.provider, "--target", str(args.target))
    cli_args.option(cmd, "--profile", args.profile)
    cli_args.switch(cmd, "--check", args.check)
    return run(cmd)


def diff_command(args) -> int:
    # registry-diff runs from the checkout, so a relative path the caller
    # typed would be looked up there. Revision specs pass through as-is.
    cmd = script("registry-diff.py", "--from", cli_args.callers_path(args.old))
    cli_args.option(cmd, "--to", args.new and cli_args.callers_path(args.new))
    cli_args.switch(cmd, "--json", args.json)
    return run(cmd)


def audit_command(args) -> int:
    if args.changed_agent_config:
        return run(cli_args.changed_config(script("audit-changed-config.py"), args))
    cmd = script("audit-skill.py")
    if args.path:
        cmd.append(str(args.path))
    cli_args.switch(cmd, "--all", args.all)
    cli_args.option(cmd, "--foreign", args.foreign and cli_args.foreign_target(args.foreign))
    cli_args.option(cmd, "--diff", args.diff)
    if args.diff:
        cli_args.option(cmd, "--diff-root", (args.diff_root or Path.cwd()).resolve())
    cli_args.option(cmd, "--discovered", args.discovered and args.discovered.resolve())
    cli_args.switch(cmd, "--strict", args.strict)
    cli_args.switch(cmd, "--pedantic", args.pedantic)
    cli_args.option(cmd, "--format", cli_args.audit_format(args))
    cli_args.option(cmd, "--baseline", args.baseline and args.baseline.resolve())
    cli_args.option(cmd, "--write-baseline", args.write_baseline and args.write_baseline.resolve())
    return run(cmd)


def import_skill_command(args) -> int:
    cmd = script("import-skill.py", str(args.source))
    cli_args.option(cmd, "--name", args.name)
    cli_args.option(cmd, "--bundle", args.bundle)
    return run(cmd)


def install_selection(args, cmd: list[str]) -> bool:
    """Add the profile's skill list and the bundles to the installer's argv;
    False for an unknown profile."""
    from _lib import selection

    try:
        skills, bundles = selection.resolve(ROOT, args.profile, list(args.bundle))
    except selection.UnknownProfile:
        print(f"unknown profile: {args.profile}", file=sys.stderr)
        return False
    if skills is not None:
        cmd.append("--listed-only")
        cli_args.repeated(cmd, "--skill", sorted(skills))
    cli_args.repeated(cmd, "--bundle", sorted(bundles))
    return True


def refuse_drift() -> int | None:
    """Exit 3 before copying anything when the registry no longer matches
    index.json, 5 when index.json.sig is there and fails; None otherwise."""
    drift = verify_registry()
    if not drift:
        return verify_report.index_signature_refusal(ROOT)
    print(f"refusing to install: {len(drift)} skill(s) do not match index.json", file=sys.stderr)
    for name, expected, actual in drift:
        print(f"  {name}\n    index    {expected}\n    on disk  {actual}", file=sys.stderr)
    print(
        "\nThe registry has been modified since index.json was generated. Run "
        "`agtmls index --write` if the change is yours, or re-clone if it is not.",
        file=sys.stderr,
    )
    return lockfile.EXIT_INTEGRITY_FAILURE


@lockfile.refusing
def record_install(args, target: Path) -> int:
    """Record what landed, so `agtmls verify` has something to check against."""
    skills_dir = target / agent_paths(args.agent)[0] / "skills"
    installed = lockfile.installed_names(skills_dir)
    payload = lockfile.record(
        target, ROOT, installed,
        lockfile.installed_mode(skills_dir, installed, args.copy),
        str(load_index().get("registry_version", "")),
        args.agent, skills_dirs(target),
    )
    path = lockfile.write(target, payload)
    print(f"recorded {len(lockfile.entries_for(payload, args.agent))} skill(s) in {path.relative_to(target)}")
    return 0


def _maybe_refuse_drift(args) -> int | None:
    return None if args.no_verify or args.dry_run else refuse_drift()


def install_command(args) -> int:
    if args.user:
        refused = _maybe_refuse_drift(args)
        return refused if refused is not None else run(script("install-user-skills.py", *cli_args.user_install_args(args)))
    cmd = [str(ROOT / "scripts" / "setup-workspace.sh"), args.language, args.agent]
    cli_args.install_flags(args, cmd)
    if not install_selection(args, cmd):
        return 1
    target = args.target.resolve()
    if not args.allow_home and installer.refuse_home(target):
        return 2
    refused = _maybe_refuse_drift(args)
    if refused is not None:
        return refused
    rc = run(cmd, cwd=target)
    return rc if rc != 0 or args.dry_run else record_install(args, target)


def scaffold_skill_command(args) -> int:
    cmd = script("scaffold-skill.py", args.name)
    cli_args.option(cmd, "--bundle", args.bundle)
    cli_args.option(cmd, "--title", args.title)
    return run(cmd)


def optimize_command(args) -> int:
    target = (args.file or (ROOT / "AGENTS.md")).resolve()
    if not target.is_file():
        print(f"FAIL: {target} not found")
        return 1
    mode = "check" if args.check else "write" if args.write else "report"
    code, lines, rewrite = context_optimizer.optimize(target.name, target.read_text(encoding="utf-8"), mode)
    if rewrite is not None:
        target.write_text(rewrite, encoding="utf-8")
    print("\n".join(lines))
    return code


def pack_items(names: list[str]) -> list[tuple[str, str]] | None:
    """(path, text) for AGENTS.md and the named skills (all when none), or None
    for an unknown name."""
    from _lib import skill_roots

    files = {path.parent.name: path for path in skill_roots.skill_files(ROOT)}
    unknown = sorted(set(names) - files.keys())
    if unknown:
        print(f"FAIL: unknown skill(s): {', '.join(unknown)}", file=sys.stderr)
        return None
    chosen = [files[name] for name in sorted(names or files)]
    paths = ([ROOT / "AGENTS.md"] if (ROOT / "AGENTS.md").exists() else []) + chosen
    return [(path.relative_to(ROOT).as_posix(), path.read_text(encoding="utf-8")) for path in paths]


def pack_command(args) -> int:
    items = pack_items(args.skills)
    if items is None:
        return 1
    # The repository's instructions are what the skills assume: never optional.
    required = frozenset({"AGENTS.md"}) & {name for name, _ in items}
    pack = context_optimizer.build_pack(items, args.max_tokens, required)
    code, notes = context_optimizer.pack_verdict(pack, args.max_tokens, args.allow_partial)
    for note in notes:
        print(note, file=sys.stderr)
    if code:
        return code
    if args.output:
        context_optimizer.write_text_atomic(args.output, pack.xml)
        print(f"OK: wrote context pack to {args.output} (about {pack.tokens} tokens)")
    else:
        print(pack.xml)
    return 0


HANDLERS = {
    "doctor": doctor_command,
    "status": doctor_command,
    "check": lambda args: run(script("run-all-checks.py")),
    "list": lambda args: list_entries(args.kind, args.bundle, args.json),
    "search": lambda args: search_entries(args.query, args.json),
    "show": lambda args: show_entry(args.name, args.json),
    "stats": lambda args: stats(args.json),
    "profiles": lambda args: profiles(args.json),
    "providers": lambda args: providers(args.json),
    "export": export_command,
    "docs-site": write_or_check("generate-docs-site.py"),
    "release-pack": release_pack_command,
    "next-version": next_version_command,
    "bump-version": bump_version_command,
    "release-dry-run": release_dry_run_command,
    "verify-release-assets": verify_release_assets_command,
    "evolve": lambda args: run(script("evolve-session.py", *cli_args.evolve_args(args))),
    "evidence": evidence_command,
    "mcp-resources": write_or_check("generate-mcp-resources.py"),
    "plugin-manifests": write_or_check("generate-plugin-manifests.py"),
    "sbom": write_or_check("generate-sbom.py"),
    "packaging": write_or_check("generate-packaging.py"),
    "interop": write_or_check("generate-interop.py"),
    "provenance": write_or_check("generate-provenance.py"),
    "provider-install": provider_install_command,
    "bench": lambda args: run(script("bench.py")),
    "diff": diff_command,
    "restore": lambda args: run(script("restore-snapshot.py", *cli_args.restore_args(args))),
    "policy": lambda args: run(script("policy-check.py", *cli_args.policy_args(args))),
    "fleet": lambda args: run(script("fleet-audit.py", *cli_args.fleet_args(args))),
    "check-claims": lambda args: run(script("check-claims.py", *cli_args.claims_args(args))),
    "usage": lambda args: run(script("session-usage.py", *cli_args.usage_args(args))),
    "serve-mcp": lambda args: run(script("serve-mcp.py", *cli_args.serve_mcp_args(args))),
    "evidence-export": lambda args: run(script("export-evidence.py", *cli_args.evidence_export_args(args))),
    "registry-verify": lambda args: run(script("verify-registry.py", *cli_args.registry_verify_args(args))),
    "oci-export": lambda args: run(script("export-oci.py", *cli_args.oci_export_args(args))),
    "release-check": lambda args: run(script("release-check.py")),
    "audit": audit_command,
    "import-skill": import_skill_command,
    "index": write_or_check("generate-skill-index.py"),
    "install": install_command,
    "verify": lambda args: verify_install(args.target, args.agent, args.json, args.signatures, args.live),
    "uninstall": lambda args: uninstall(args.target, args.agent, args.remove_prompt),
    "propose-skill": lambda args: run(script("propose-skill-from-session.py", str(args.transcript), "--skill-name", args.skill_name)),
    "scaffold-skill": scaffold_skill_command,
    "optimize": optimize_command,
    "pack": pack_command,
}


def main() -> int:
    args = build_parser().parse_args()
    handler = HANDLERS.get(args.subcommand)
    return handler(args) if handler else 2


if __name__ == "__main__":
    sys.exit(main())
