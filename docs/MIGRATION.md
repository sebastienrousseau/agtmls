<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Migration Guide

How to upgrade across AgtMLS `0.0.x` releases without losing local edits or
breaking installed workspaces.

## General upgrade workflow

1. Check installed workspace state before upgrading:

   ```bash
   agtmls verify claude --target /path/to/repo
   ```

2. Re-run `agtmls install` with your target language, agent, and pinned version
   (`uvx agtmls==<version>`). Any hand-authored prompt file (`CLAUDE.md`,
   `AGENTS.md`, `CONVENTIONS.md`) is snapshotted under `.agtmls/snapshots/` and
   backed up before overwrite (`--force` required to replace an unmanaged file).
3. If an upgrade changes a file you want back byte for byte, list and restore
   the pre-write snapshot:

   ```bash
   agtmls restore --list --target /path/to/repo
   agtmls restore <snapshot-id> --target /path/to/repo
   ```

4. Re-verify the lockfile and signatures:

   ```bash
   agtmls verify claude --signatures --target /path/to/repo
   ```

## Notable version transitions

- **Upcoming `v0.0.36`**:
  - `agtmls evolve` now requires at least two independent session transcripts
    and a human-authored `--reason`, and refuses proposals that weaken tests,
    coverage floors, CI steps, or `MUST` requirements.
  - `agtmls audit --foreign --format json` adds `coverage.binary_files`
    (`{"count": N, "paths": [...]}`) and skips text and steganography rules on
    binary files.
  - `agtmls doctor --json` emits per-skill character and approximate token
    inventories by delivery class (`every_session`, `on_use`, `on_demand`).
  - New commands: `agtmls restore` (workspace snapshots) and `agtmls policy`
    (`agtmls-policy.json` local policy evaluation).
- **Lockstep family releases (from `v0.0.34` onwards)**:
  - All eight AgtMLS family repositories release together at one version.
  - Install snippets pin exact versions (`agtmls==<version>`, `#v<version>`).
- **v0.0.15 to v0.0.16**:
  - The `noyalib` skills moved to `packs/noyalib/skills/`. Pass
    `--bundle noyalib` or install the `agtmls-noyalib@agtmls` plugin to keep
    them.
- **v0.0.9 to v0.0.10**:
  - `index.json.sig` release signing began at `v0.0.10`. Use `v0.0.10` or
    newer when enforcing `agtmls verify --signatures`.
