# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Building the command lines scripts/agtmls.py forwards to its scripts.

A subcommand passes its flags on to the script that does the work; these
turn the parsed arguments into that script's argv, and resolve a path the
caller typed against the caller's directory, since the scripts run from the
registry.
"""

from __future__ import annotations

from pathlib import Path


def option(cmd: list[str], flag: str, value: object) -> None:
    """Forward `flag value` when a value was given."""
    if value:
        cmd.extend([flag, str(value)])


def repeated(cmd: list[str], flag: str, values: list) -> None:
    """Forward `flag value` once per value."""
    for value in values:
        cmd.extend([flag, str(value)])


def switch(cmd: list[str], flag: str, on: bool) -> None:
    """Forward a flag that takes no value."""
    if on:
        cmd.append(flag)


def callers_path(spec: str) -> str:
    """A path the caller typed, made absolute; anything else as given."""
    return str(Path(spec).resolve()) if Path(spec).exists() else spec


def foreign_target(target: str) -> str:
    """A path is the caller's; a URL@sha is passed through as given."""
    if "@" not in target or Path(target).exists():
        return str(Path(target).resolve())
    return target


def audit_format(args) -> str | None:
    """`--format`, or json for the older `--json`, or None for the default."""
    return (args.format or args.json) and (args.format or "json")


def changed_config(cmd: list[str], args) -> list[str]:
    """`audit --changed-agent-config BASE`, run in the caller's repository."""
    cmd += [args.changed_agent_config, "--root", str(Path.cwd())]
    option(cmd, "--format", audit_format(args))
    return cmd


def evolve_args(args) -> list[str]:
    """Arguments forwarded to evolve-session.py."""
    cmd = [str(p) for p in args.transcripts] + ["--skill-name", args.skill_name]
    option(cmd, "--reason", args.reason)
    return cmd


def restore_args(args) -> list[str]:
    """Arguments forwarded to restore-snapshot.py."""
    cmd = [args.snapshot_id] if args.snapshot_id else []
    switch(cmd, "--list", args.list)
    option(cmd, "--target", args.target and args.target.resolve())
    switch(cmd, "--json", args.json)
    return cmd


def policy_args(args) -> list[str]:
    """Arguments forwarded to policy-check.py."""
    cmd = ["--policy", str(args.policy.resolve())]
    option(cmd, "--audit-json", args.audit_json and args.audit_json.resolve())
    option(cmd, "--target", args.target)
    switch(cmd, "--signed", args.signed)
    option(cmd, "--signer", args.signer)
    option(cmd, "--publisher", args.publisher)
    switch(cmd, "--json", args.json)
    return cmd


def fleet_args(args) -> list[str]:
    """Arguments forwarded to fleet-audit.py."""
    cmd = [str(args.directory.resolve()), "--format", args.format]
    switch(cmd, "--strict", args.strict)
    return cmd


def claims_args(args) -> list[str]:
    """Arguments forwarded to check-claims.py."""
    cmd = [str(args.transcript.resolve())]
    switch(cmd, "--json", args.json)
    return cmd


def usage_args(args) -> list[str]:
    """Arguments forwarded to session-usage.py."""
    cmd = ["--target", str(args.target.resolve())]
    switch(cmd, "--record", args.record)
    option(cmd, "--skill", args.skill)
    option(cmd, "--outcome", args.outcome)
    switch(cmd, "--json", args.json)
    return cmd


def serve_mcp_args(args) -> list[str]:
    """Arguments forwarded to serve-mcp.py."""
    cmd: list[str] = []
    option(cmd, "--root", args.root and args.root.resolve())
    return cmd


def evidence_export_args(args) -> list[str]:
    """Arguments forwarded to export-evidence.py."""
    cmd = ["--format", args.format]
    option(cmd, "--runs-dir", args.runs_dir and args.runs_dir.resolve())
    option(cmd, "--output", args.output and args.output.resolve())
    return cmd


def registry_verify_args(args) -> list[str]:
    """Arguments forwarded to verify-registry.py."""
    cmd = ["--registry", args.registry]
    option(cmd, "--policy", args.policy and args.policy.resolve())
    switch(cmd, "--json", args.json)
    return cmd


def oci_export_args(args) -> list[str]:
    """Arguments forwarded to export-oci.py."""
    cmd = ["--out-dir", str(args.out_dir.resolve())]
    switch(cmd, "--verify", args.verify)
    return cmd


def install_flags(args, cmd: list[str]) -> None:
    """Append boolean workspace-install flags onto `cmd`."""
    for flag, on in (("--skills-only", args.skills_only), ("--copy", args.copy),
                     ("--force", args.force), ("--dry-run", args.dry_run), ("--upgrade", args.upgrade)):
        switch(cmd, flag, on)


def user_install_args(args) -> list[str]:
    """Arguments forwarded to install-user-skills.py."""
    cmd = [args.agent]
    option(cmd, "--profile", args.profile)
    repeated(cmd, "--bundle", args.bundle)
    for flag, on in (("--copy", args.copy), ("--dry-run", args.dry_run),
                     ("--upgrade", args.upgrade), ("--force", args.force)):
        switch(cmd, flag, on)
    return cmd


def doctor_args(args) -> list[str]:
    """Arguments forwarded to agtmls-doctor.py."""
    cmd: list[str] = []
    option(cmd, "--target", args.target and args.target.resolve())
    option(cmd, "--agent", args.agent)
    switch(cmd, "--skills-only", args.skills_only)
    switch(cmd, "--installed", args.installed)
    switch(cmd, "--json", args.json)
    repeated(cmd, "--bundle", args.bundle)
    return cmd
