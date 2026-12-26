#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Single agent capability table derived from providers.json (Plan P1.5).

Both Python (`scripts/_lib/installer.py`, `scripts/agtmls.py`) and shell
(`scripts/setup-workspace.sh`) resolve native agent dot-directories and
prompt filenames through this module so the table cannot drift.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ALIASES: dict[str, str] = {"agy": "antigravity"}


def load_providers(root: Path = ROOT) -> dict:
    """Return parsed providers.json."""
    return json.loads((root / "providers.json").read_text(encoding="utf-8"))


def canonical_agent(agent: str) -> str:
    """Resolve short aliases such as `agy` to their canonical providers.json key."""
    return ALIASES.get(agent, agent)


def native_agent_configs(root: Path = ROOT) -> dict[str, tuple[str, str]]:
    """Map every native agent (and alias) to `(dot_dir, prompt_file)`."""
    agents = load_providers(root).get("native_agents", {})
    configs: dict[str, tuple[str, str]] = {}
    for name, spec in agents.items():
        dot_dir = str(Path(spec["skills_dir"]).parent)
        configs[name] = (dot_dir, str(spec["prompt_file"]))
    for alias, target in ALIASES.items():
        if target in configs:
            configs[alias] = configs[target]
    return configs


def agent_config(agent: str, root: Path = ROOT) -> tuple[str, str]:
    """Return `(dot_dir, prompt_file)` for `agent` or raise ValueError."""
    cfg = native_agent_configs(root).get(agent)
    if cfg is None:
        raise ValueError(f"Unknown agent CLI: '{agent}'")
    return cfg


def skills_dirs(target: Path, root: Path = ROOT) -> dict[str, Path]:
    """Return `{agent: target / skills_dir}` for every native agent."""
    agents = load_providers(root).get("native_agents", {})
    return {name: target / spec["skills_dir"] for name, spec in agents.items()}


def user_skills_dir(agent: str, root: Path = ROOT) -> Path:
    """Return the expanded user-level skills directory for `agent`, or raise ValueError."""
    key = canonical_agent(agent)
    spec = load_providers(root).get("native_agents", {}).get(key)
    if spec is None:
        raise ValueError(f"Unknown agent CLI: '{agent}'")
    dirs = spec.get("user_skills_dirs") or []
    if not dirs:
        raise ValueError(f"Agent '{key}' declares no user-level skills directory in providers.json")
    return Path(str(dirs[0])).expanduser()


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2 or args[0] != "resolve":
        print("usage: capabilities.py resolve <agent>", file=sys.stderr)
        return 2
    try:
        dot_dir, prompt_file = agent_config(args[1])
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"{dot_dir}\t{prompt_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
