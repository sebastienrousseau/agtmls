<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Architecture

AgtMLS is a registry, not a runtime. It holds skills, commands, subagents and
system prompts, and ships the stdlib-only tooling that validates, indexes,
content-addresses, audits, exports and installs them. Nothing here runs inside
an agent session; the runtimes (Claude Code, Codex, Antigravity, Aider and the
export targets) read the files it installs.

## Principles

1. **Flat skill tree.** Every skill is a leaf directory, `skills/<name>/`,
   holding `SKILL.md` and `metadata.json` (ADR 0001). Runtimes scan skill
   directories non-recursively, so nesting would hide skills. A bundle that is
   one project's knowledge rather than a general skill lives in a pack,
   `packs/<bundle>/skills/<name>/`: a flat skills directory of its own, left
   out of the default plugin and installed as a plugin of its own. Every
   script finds skills through `scripts/_lib/skill_roots.py`.
2. **Zero runtime dependencies.** `scripts/` and `src/` use the standard
   library only, so `uvx agtmls` has nothing to resolve. Tools that need a
   package (coverage, SBOM validators, `skills-ref`) run in CI, outside the
   offline gate.
3. **Derived, never hand-edited.** Frontmatter, `index.json`, `CATALOG.md`,
   the docs site, plugin manifests, `mcp-resources.json`, the SBOMs,
   `provenance.json`, the completions, the analyzer's rule snapshot and the
   measured passages of `BENCHMARKS.md` are generated. Each generator has a
   `--check` that the gate runs.
4. **One source per fact.** `providers.json` names the native agents, and the
   CLI, completions and installer paths are derived from it. `checks.json`
   names the gate. The analyzer's rules come from `agtmls-spec`.
5. **Guarded patch-line releases.** Versions move by exactly `0.0.1`
   (`VERSIONING.md`); `bump-version.py` is the only thing that edits them.

## Layered architecture

AgtMLS is structured into five strict layers. Data and trust invariants flow
downward from `agtmls-spec` and authored content into the stdlib-only core,
delivery surfaces, and external runtimes; lower layers never depend on upper
layers.

```mermaid
---
config:
  theme: base
  themeVariables:
    fontSize: "15px"
    fontFamily: "ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif"
    lineColor: "#64748B"
    primaryTextColor: "#F8FAFC"
    edgeLabelBackground: "#1E293B"
---
flowchart TB
    subgraph L1["Layer 1: Specification & Conformance"]
        direction LR
        S1["<b>agtmls-spec</b><br/>57 TOML rules + schemas"]:::spec
        S2["<b>Conformance Corpus</b><br/>L1 to L5 test vectors"]:::spec
    end

    subgraph L2["Layer 2: Authored Registry Content"]
        direction LR
        C1["<b>Skills & Packs</b><br/>33 skills + packs/noyalib"]:::content
        C2["<b>Prompts & Agents</b><br/>10 prompts, 4 cmds, 4 agents"]:::content
    end

    subgraph L3["Layer 3: Verification & Security Core (stdlib)"]
        direction LR
        K1["<b>Integrity & State</b><br/>digest, lockfile, tx, restore"]:::core
        K2["<b>Security & Governance</b><br/>analyzer, drift, policy"]:::security
    end

    subgraph L4["Layer 4: CLI, MCP & Supply-Chain Surfaces"]
        direction LR
        D1["<b>CLI & Fleet</b><br/>agtmls, fleet, doctor, export"]:::surface
        D2["<b>MCP & Supply Chain</b><br/>skill://, CycloneDX, Sigstore"]:::surface
    end

    subgraph L5["Layer 5: Agent Runtimes & Family Engines"]
        direction LR
        R1["<b>Agent Runtimes</b><br/>Claude, Codex, Antigravity, Aider"]:::runtime
        R2["<b>Polyglot Family</b><br/>Rust core, WASM, Action, LSP"]:::runtime
    end

    L1 ==> L2
    L2 ==> L3
    L3 ==> L4
    L4 ==> L5

    style L1 fill:#0F172A,stroke:#38BDF8,stroke-width:2px,color:#F8FAFC
    style L2 fill:#0F172A,stroke:#818CF8,stroke-width:2px,color:#F8FAFC
    style L3 fill:#0F172A,stroke:#2DD4BF,stroke-width:2px,color:#F8FAFC
    style L4 fill:#0F172A,stroke:#C084FC,stroke-width:2px,color:#F8FAFC
    style L5 fill:#0F172A,stroke:#94A3B8,stroke-width:2px,color:#F8FAFC

    classDef spec fill:#0C4A6E,stroke:#38BDF8,stroke-width:2px,color:#FFFFFF
    classDef content fill:#312E81,stroke:#818CF8,stroke-width:2px,color:#FFFFFF
    classDef core fill:#115E59,stroke:#2DD4BF,stroke-width:2px,color:#FFFFFF
    classDef security fill:#9A3412,stroke:#FB923C,stroke-width:2px,color:#FFFFFF
    classDef surface fill:#581C87,stroke:#C084FC,stroke-width:2px,color:#FFFFFF
    classDef runtime fill:#1E293B,stroke:#94A3B8,stroke-width:2px,color:#FFFFFF
```

## Modules

| Layer | Files | Role |
|---|---|---|
| Package shim | `src/agtmls/cli.py` | `uvx`/`pipx` entry point. Finds the registry (`AGTMLS_HOME`, a checkout, or the copy bundled in the wheel) and runs the dispatcher |
| Command surface | `scripts/_lib/cli_parser.py` | Every subcommand and flag, declared once. Read by `validate-cli-surface.py`, the completions generator and the unit tests |
| Dispatcher | `scripts/agtmls.py` | Handles `list`, `search`, `show`, `stats`, `verify` and `uninstall` in-process; every other subcommand runs its script |
| Integrity | `scripts/_lib/digest.py`, `scripts/_lib/lockfile.py` | The per-skill content digest (`agtmls-spec` §3) and the install lockfile with its exit-code taxonomy (§6) |
| Analyzer | `scripts/_lib/analyzer.py`, `scripts/_lib/rules.py`, `scripts/_lib/rules.json`, `scripts/audit-skill.py` | Static checks for hidden Unicode, injection phrasing, unsafe execution, exfiltration, capability escalation and policy honesty. `rules.json` is a snapshot of a pinned `agtmls-spec` commit taken by `sync-spec-rules.py`; `audit-skill.py` is the command line |
| Installer | `scripts/setup-workspace.sh` | Links or copies skills, commands and agents into a runtime's dot-directory and writes its prompt file, refusing to overwrite a prompt it did not generate |
| Generators | `scripts/generate-*.py`, `scripts/sync-*.py` | The derived artifacts in principle 3 |
| Gate | `scripts/run-all-checks.py`, `checks.json` | Every validator, generator check, eval and smoke test, run as independent processes in a pool |

## Data flow

```mermaid
---
config:
  theme: base
  themeVariables:
    fontSize: "15px"
    fontFamily: "ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif"
    lineColor: "#64748B"
    primaryTextColor: "#F8FAFC"
    edgeLabelBackground: "#1E293B"
---
flowchart TB
    A["<b>Authored Sources</b><br/>skills/, packs/, prompts/, commands/, agents/"]:::content

    subgraph GEN["1. Deterministic Generation & Signing"]
        direction LR
        G1["<b>Frontmatter & Index</b><br/>index.json, released-digests"]:::spec
        G2["<b>Artifacts & Evidence</b><br/>site/, manifests, SBOMs, MCP"]:::spec
    end

    subgraph OPS["2. Verification, Install & Governance"]
        direction LR
        O1["<b>Install & Upgrade</b><br/>digest check -> tx -> lockfile"]:::core
        O2["<b>Verify & Restore</b><br/>drift check, pre-write snapshots"]:::core
    end

    subgraph SEC["3. Static Security & Distribution"]
        direction LR
        E1["<b>Audit & Fleet</b><br/>57 rules, drift, policy, SARIF"]:::security
        E2["<b>Export & Packaging</b><br/>13 exports, 7 plugins, OCI, Nix"]:::surface
    end

    A ==> GEN
    GEN ==> OPS
    OPS ==> SEC

    style GEN fill:#0F172A,stroke:#38BDF8,stroke-width:2px,color:#F8FAFC
    style OPS fill:#0F172A,stroke:#2DD4BF,stroke-width:2px,color:#F8FAFC
    style SEC fill:#0F172A,stroke:#C084FC,stroke-width:2px,color:#F8FAFC

    classDef content fill:#312E81,stroke:#818CF8,stroke-width:2px,color:#FFFFFF
    classDef spec fill:#0C4A6E,stroke:#38BDF8,stroke-width:2px,color:#FFFFFF
    classDef core fill:#115E59,stroke:#2DD4BF,stroke-width:2px,color:#FFFFFF
    classDef security fill:#9A3412,stroke:#FB923C,stroke-width:2px,color:#FFFFFF
    classDef surface fill:#581C87,stroke:#C084FC,stroke-width:2px,color:#FFFFFF
```

The digest is a SHA-256 over the sorted list of `(path, sha256(content))`
pairs of a skill's files. The release version is not part of any skill, so a
version bump changes no digest, and `index.json` carries
`last_changed_version` forward while a digest is unchanged.

## Consumption modes

- **Native install** for `aider`, `antigravity`, `claude` and `codex`: skills
  are linked or copied into the runtime's directory and recorded in a
  lockfile that `verify` checks.
- **Plugin manifests** for six plugin ecosystems, generated from
  `.claude-plugin/plugin.json` and the skill tree.
- **Export bundles** for 13 providers, produced by `export-registry.py`.

## Trust model

Which of these protections are structural and which are heuristic is set out
in [`SECURITY.md`](../SECURITY.md#boundaries-and-heuristics). In short: the
digest, install verification and the lockfile establish that installed files
are the ones this registry published; the analyzer and the policy checks are
first-stage triage.

## Related repositories

The normative spec, the Rust core, the WASM build, the GitHub Action, the MCP
server and the LSP server live in their own repositories; their status is in
[`ECOSYSTEM.md`](ECOSYSTEM.md#family-repositories).
