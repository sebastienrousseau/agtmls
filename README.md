<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

<p align="center">
  <img src="https://cloudcdn.pro/agtmls/v1/logos/agtmls.svg" alt="AgtMLS logo" width="128" />
</p>

<h1 align="center">AgtMLS</h1>

<p align="center">
  A content-addressed registry of agent skills, system prompts, commands and
  subagents, verified at install for Claude Code, OpenAI Codex, Aider, Google
  Antigravity and compatible runtimes.
</p>

<p align="center">
  <a href="https://github.com/sebastienrousseau/agtmls/actions"><img src="https://img.shields.io/github/actions/workflow/status/sebastienrousseau/agtmls/validate.yml?style=for-the-badge&logo=github" alt="Build" height="28" /></a>
  <a href="https://pypi.org/project/agtmls/"><img src="https://img.shields.io/pypi/v/agtmls.svg?style=for-the-badge&color=fc8d62&logo=python" alt="Registry" height="28" /></a>
  <a href="https://sebastienrousseau.com/agtmls/"><img src="https://img.shields.io/badge/docs-user%20manual-blue.svg?style=for-the-badge&labelColor=555555&logo=markdown" alt="Docs" height="28" /></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/sebastienrousseau/agtmls"><img src="https://img.shields.io/ossf-scorecard/github.com/sebastienrousseau/agtmls?style=for-the-badge&label=OpenSSF%20Scorecard&logo=openssf" alt="OpenSSF Scorecard" height="28" /></a>
  <a href="LICENSE-APACHE"><img src="https://img.shields.io/badge/license-Apache--2.0%20OR%20MIT-blue.svg?style=for-the-badge" alt="License: Apache-2.0 OR MIT" height="28" /></a>
  <a href="https://github.com/sebastienrousseau/agtmls/blob/main/docs/POLICIES.md"><img src="https://img.shields.io/badge/python-3.10%2B-93450a.svg?style=for-the-badge&logo=python" alt="Python 3.10+" height="28" /></a>
</p>

<p align="center">
  <img src="https://cloudcdn.pro/agtmls/v1/images/demo-0.0.36.gif" alt="AgtMLS CLI demo: registry stats, static security analysis across all 33 skills, digest-verified install and verify, and fleet audit" width="100%" />
</p>

---

## Contents

**Getting started**

- [Install](#install): Python package, `uvx` / `pipx`, `mise`, Homebrew / Nix,
  agent plugins, workspace symlinks, source
- [Requirements](#requirements): minimum-toolchain policy, platforms
- [Quick Start](#quick-start): list, inspect, audit, install, verify and fleet
  in one session

**The AgtMLS ecosystem**

- [The AgtMLS ecosystem](#the-agtmls-ecosystem): `agtmls-spec`, `agtmls-core`,
  `agtmls-wasm`, `agtmls-action`, `agtmls-mcp`, `agtmls-lsp`,
  `agtmls-scorecard`

**Library reference**

- [Capabilities at a glance](#capabilities-at-a-glance): the current surface by
  theme
- [Ecosystem comparison](#ecosystem-comparison): short matrix; full table at
  [`docs/COMPARISON.md`](docs/COMPARISON.md)
- [Benchmarks](#benchmarks): headline numbers; full tables in [`BENCHMARKS.md`](BENCHMARKS.md)
- [Features](#features): layered architecture, discipline pipeline, editorial
  doctrine, skill contract, CLI
- [Configuration](#configuration): bundles, providers, profiles, environment
- [Examples](#examples): runnable example index

**Operational**

- [When not to use AgtMLS](#when-not-to-use-agtmls): limitations
- [Development](#development): make targets, fuzzing, the check gate, CI
- [Security](#security): reporting, boundaries, fuzzing, the analyzer, install
  verification, release evidence
- [Documentation](#documentation): user manual, CLI reference, developer docs,
  troubleshooting, FAQ and all reference docs
- [Stability guarantees](#stability-guarantees): SemVer axis, output stability,
  deprecation window, minimum-toolchain policy
- [License](#license)

---

## Install

### As a Python library

```toml
[project]
dependencies = ["agtmls"]
```

Declaring the dependency pins the `agtmls` command for a project; the package
has no importable Python API, only the CLI. The wheel has no dependencies: every
script, validator, generator and CLI command uses the Python standard library
only.

### As a CLI tool

```bash
# One-shot execution (ephemeral cache)
uvx agtmls==0.0.36 install rust claude --skills-only --bundle noyalib

# Persistent installation
pipx install agtmls==0.0.36
agtmls install rust claude
agtmls install rust claude --user       # install into user-level runtime directory
agtmls install rust claude --upgrade    # upgrade using released-digests ledger, keeping hand edits

# Or into the current environment
pip install agtmls==0.0.36
```

Each command names a release, so what runs is what was audited and signed;
`agtmls audit` flags an unpinned runner (`AGT-SUPPLY-001`) in other
repositories' instructions, and this one follows the same rule. Every
release moves these pins.

### mise, Homebrew and Nix

Install globally with [`mise`](https://mise.jdx.dev/) or use the generated
in-repo Homebrew formula and Nix flake (smoke-checked in CI):

```bash
# mise (macOS and Linux)
mise use -g pipx:agtmls@0.0.36

# Homebrew formula (macOS and Linuxbrew)
brew install --formula pkg/homebrew/agtmls.rb

# Nix flake (run or install from a checkout)
nix run ./pkg/nix -- --version
```

See [`docs/packaging.md`](docs/packaging.md) for package-manager details and
APM (`apm.yml`), `skills.sh` (`skills.sh.json`), and `gh skill` interop.

### As an agent plugin

| Runtime | Installation command / action | Manifest location |
| :--- | :--- | :--- |
| **Claude Code** | `/plugin marketplace add sebastienrousseau/agtmls#v0.0.36`<br/>`/plugin install agtmls@agtmls`<br/>noyalib pack: `/plugin install agtmls-noyalib@agtmls` | `.claude-plugin/plugin.json`<br/>`.claude-plugin/marketplace.json` |
| **Google Antigravity** | `agy plugin install https://github.com/sebastienrousseau/agtmls` | `plugin.json` |
| **OpenAI Codex** | `/plugins` → Search `agtmls` → **Install Plugin** | `.agents/plugins/marketplace.json`<br/>`.codex-plugin/plugin.json` |
| **Gemini CLI** | `gemini extensions install https://github.com/sebastienrousseau/agtmls` | `gemini-extension.json`<br/>`GEMINI.md` |
| **Cursor** | `/add-plugin agtmls` | `.cursor-plugin/plugin.json` |
| **Kimi Code** | `/plugins install https://github.com/sebastienrousseau/agtmls` | `.kimi-plugin/plugin.json` |
| **OpenCode** | Follow instructions in `.opencode/INSTALL.md` | `.opencode/INSTALL.md` |

Every plugin manifest is derived from `.claude-plugin/plugin.json` and the skill
tree by `python3 scripts/generate-plugin-manifests.py`.

### As a workspace symlink (hub-and-spoke)

Skills and prompts are symlinked from a local clone, so edits take effect immediately:

```bash
git clone https://github.com/sebastienrousseau/agtmls.git ~/dev/agtmls
cd ~/dev/my-service
~/dev/agtmls/scripts/setup-workspace.sh rust claude
```

`setup-workspace.sh` writes the native prompt convention (`CLAUDE.md`,
`AGENTS.md` or `CONVENTIONS.md`) and links active skills into `.claude/skills/`,
`.codex/skills/`, `.aider/skills/` or `.agents/skills/`. Every link and
generated file is added to `.git/info/exclude`, so the working tree stays clean.

### From source (Unix Makefile)

The Makefile honours `PREFIX` (default `/usr/local`) and `DESTDIR`:

```bash
git clone https://github.com/sebastienrousseau/agtmls.git
cd agtmls
make test
make doctor

# CLI, manpage and shell completions
sudo make install

# Or into a staging directory
make DESTDIR=/tmp/stage install
```

---

## Requirements

- **Python 3.10 or newer.** CI tests Python 3.10 to 3.14 on Ubuntu and macOS
  for every push to `main`, and the floor and ceiling (3.10, 3.14) on pull
  requests and on Windows. The floor rises only when the oldest supported
  Python version reaches upstream end of life; the policy and CI inventory are
  recorded in [`docs/POLICIES.md`](docs/POLICIES.md).
- **No runtime dependencies.** Standard library only (`dependencies = []` in
  `pyproject.toml`).
- **Platforms.** Linux, macOS and Windows are all tested in CI (Linux and macOS
  run the full check gate; `.github/workflows/windows.yml` runs the CLI
  install, verify and uninstall suite on Windows).
- **Git**, for workspace and source installs. Maintainer commits and tags are
  signed with the OpenSSH keys in [`KEYS.asc`](KEYS.asc).

---

## Quick Start

```bash
agtmls list                              # the 33 registered skills
agtmls list commands                     # slash commands
agtmls search debugging                  # search by topic or tag
agtmls show anti-slop-pr-and-writing     # metadata, risk level and instructions
agtmls audit --all --strict              # static security analysis of every skill
agtmls install rust claude               # verify the registry, install, write a lockfile
agtmls verify claude                     # re-check the installed tree against it
agtmls fleet .                           # audit every workspace under a directory
agtmls doctor                            # local health and listing-budget checks
```

`install` refuses with exit `3` if the registry does not match its own
`index.json`, and `verify` reports any installed skill that changed since.
[Security](#security) explains what each check does and does not prove.

---

## The AgtMLS ecosystem

Agent skills are instructions a model will follow. Copied between repositories
by hand, no two checkouts agree, nobody can say whether an installed skill is
the one that was published, and a hidden instruction stays invisible until a
model acts on it. AgtMLS is the registry, and the repositories below implement
the same specification for other surfaces.
[`docs/ECOSYSTEM.md`](docs/ECOSYSTEM.md) records each one's state.

| Component | Purpose | Use case |
| :--- | :--- | :--- |
| [`agtmls`](https://github.com/sebastienrousseau/agtmls) | The registry, CLI and reference implementation (Python) | Install, verify and audit skills |
| [`agtmls-spec`](https://github.com/sebastienrousseau/agtmls-spec) | Normative documents, rules as data, schemas, conformance corpus | Implement a conforming tool |
| [`agtmls-core`](https://github.com/sebastienrousseau/agtmls-core) | Rust engine: digest, rules, analyzers, lockfile | Embed verification in a Rust tool |
| [`agtmls-wasm`](https://github.com/sebastienrousseau/agtmls-wasm) | `@sebastienrousseau/agtmls-wasm`, the engine compiled to WebAssembly | Run the analyzer in Node or a browser |
| [`agtmls-action`](https://github.com/sebastienrousseau/agtmls-action) | GitHub Action emitting SARIF to code scanning | Audit skills in pull requests |
| [`agtmls-mcp`](https://github.com/sebastienrousseau/agtmls-mcp) | Model Context Protocol server over stdio | Give an agent registry tools and resources |
| [`agtmls-lsp`](https://github.com/sebastienrousseau/agtmls-lsp) | Language server: diagnostics, frontmatter completion, code actions | Author skills in an editor |
| [`agtmls-scorecard`](https://github.com/sebastienrousseau/agtmls-scorecard) | Automated rubric scorer against [`docs/SCORECARD.md`](docs/SCORECARD.md) | Gate repository quality in CI |

---

## Capabilities at a glance

| Area | Capability | Status |
| :--- | :--- | :--- |
| Registry | 33 skills conforming to the [Agent Skills specification](https://agentskills.io), in [`skills/`](skills/) and the noyalib pack in [`packs/`](packs/) | Shipped |
| Registry | 10 system prompts: `_base.md` plus Rust, Python, Go, C++, Swift, TypeScript, JavaScript, Ruby, Bash, in [`system-prompts/`](system-prompts/) | Shipped |
| Registry | 4 slash commands (`agtmls`, `agtmls-audit`, `agtmls-new-skill`, `agtmls-release`), in [`commands/`](commands/) | Shipped |
| Registry | 4 subagents (`anti-slop-editor`, `security-sentinel`, `skill-author`, `registry-auditor`), in [`agents/`](agents/) | Shipped |
| Integrity | Per-skill SHA-256 `integrity` digest, verified before install and recorded in a lockfile | Shipped |
| Integrity | `agtmls verify`: modified, missing and unmanaged skills, exit `3` on drift | Shipped |
| Upgrades | `install --upgrade` (released-digests and rename ledgers), pre-write snapshots (`agtmls restore`), crash-safe transactions | Shipped |
| Analysis | Static analyzer with stable rule IDs (`AGT-STEG-*`, `AGT-INJ-*`, `AGT-EXEC-*`, `AGT-EXFIL-*`, `AGT-CAP-*`, `AGT-POLICY-*`, `AGT-DRIFT-*`), gated against an adversarial corpus | Shipped; heuristic, see [Security](#security) |
| Fleet & policy | `agtmls fleet` (text, JSON, SARIF), `agtmls policy` (`agtmls-policy.json`), `audit --diff`, `audit --discovered` consent fingerprints | Shipped |
| Providers | 4 native agents, 7 plugin targets, 13 export targets, in [`providers.json`](providers.json), plus `install --user` | Shipped |
| MCP & interop | SEP-2640 `skill://` resources (`agtmls serve-mcp`), Homebrew (`pkg/homebrew/agtmls.rb`), Nix (`pkg/nix/flake.nix`), `apm.yml`, `skills.sh.json`, `gh skill` | Shipped |
| Profiles | 6 named profiles (`minimal`, `polyglot`, `noyalib`, `security`, `research`, `discipline`), in [`profiles.json`](profiles.json) | Shipped |
| Supply chain | SPDX 2.3 and CycloneDX 1.7 skill SBOMs, in-toto provenance, OCI 1.1 layout export (`oci-export`), compliance evidence export (`evidence-export`), signed tags, one-build releases | Shipped |

---

## Ecosystem comparison

Every cell is dated to our 2026-12-09 inspection of each upstream repository.
AgtMLS focuses on deterministic, offline verification and interoperates with
adjacent installers via generated manifests rather than replacing them.

| Project | Content-addressed lockfile | Signed registry & provenance | Static security & capability honesty | Zero runtime deps |
| :--- | :---: | :---: | :---: | :---: |
| **AgtMLS** | Yes (`sha256` + `verify`) | Yes (SSH + Sigstore + PEP 740) | Yes (57 rules + `AGT-CAP-*`) | Yes (stdlib only) |
| **Microsoft APM** | Yes (lockfile) | Partial (Git refs) | Org policy only | No |
| **`gh skill`** | Tree-SHA provenance | Tag / SHA pin | No | Bundled in `gh` |
| **`skills.sh`** | No | No | No | No |
| **Cisco `skill-scanner`** | No (scanner only) | No (scanner only) | Yes (YARA, dataflow, LLM) | No |
| **Snyk `agent-scan`** | No (scanner only) | No (scanner only) | Yes (agent & MCP config) | No |
| **`obra/superpowers`** | No | No | No | Markdown pack |

See [`docs/COMPARISON.md`](docs/COMPARISON.md) for the dated evidence,
adoption snapshots and interoperability details.

---

## Benchmarks

Cold-start latency of the commands a reader runs first, and of the two
operations over the whole registry, measured in fresh processes. Every number
below is rendered from [`benchmarks/results/`](benchmarks/results/) by
`generate-benchmarks-doc.py`, and the gate fails if the table and the results
diverge.

<!-- generated:headline sources="benchmarks/results/latency.json:d6496a9c70f0b6b13f428503b5f593d55768f6bc940c285e2de7b85e40f7e9c2" -->
| Scenario | Result | Environment |
| :--- | ---: | :--- |
| `agtmls list`, cold start | 47 ms P50 | macOS 26.7, arm64, Python 3.12.14 |
| `agtmls search`, cold start | 47 ms P50 | macOS 26.7, arm64, Python 3.12.14 |
| Digest every skill | 71 ms P50 | macOS 26.7, arm64, Python 3.12.14 |
| `agtmls audit --all --strict` | 431 ms P50 | macOS 26.7, arm64, Python 3.12.14 |
<!-- /generated:headline -->

See [`BENCHMARKS.md`](BENCHMARKS.md) for the methodology, every workload, the
regression thresholds and the scaling measurement.

---

## Features

### Layered architecture

AgtMLS separates normative specifications, authored registry content,
verification/security core logic, delivery surfaces, and runtime consumers into
five explicit layers. Lower layers never import higher ones, and every derived
artifact flows strictly downward from authored sources and `agtmls-spec`.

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

| Layer | Responsibility | Key paths |
| :--- | :--- | :--- |
| **1. Specification** | Single normative source for digests, rules, lockfiles, signatures and drift | `agtmls-spec`, `scripts/_lib/rules.json` |
| **2. Registry content** | Flat authored skills, opt-in packs, system prompts, slash commands and subagents | `skills/`, `packs/`, `system-prompts/`, `commands/`, `agents/` |
| **3. Verification & security core** | Content addressing, atomic installs, snapshots/restore, 57-rule static triage, drift detection and local policy | `scripts/_lib/digest.py`, `lockfile.py`, `tx.py`, `snapshot.py`, `analyzer.py`, `drift.py`, `policy_file.py` |
| **4. Delivery & supply chain** | Stdlib CLI, fleet audits, SEP-2640 MCP server, SPDX/CycloneDX 1.7 SBOMs, Sigstore provenance, OCI 1.1, Homebrew/Nix | `src/agtmls/`, `scripts/agtmls.py`, `pkg/`, `SBOM.*.json`, `provenance.json` |
| **5. Runtimes & family** | Native agent workspaces, 7 plugin manifests, 13 export bundles, plus Rust/WASM/Action/LSP/MCP surfaces | `providers.json`, `profiles.json`, `agtmls-core`, `agtmls-wasm`, `agtmls-action`, `agtmls-lsp`, `agtmls-mcp` |

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the module map,
verification flow and trust boundaries.

### The discipline skills pipeline

Seven general skills (`bundle: null`) govern day-to-day engineering in any
language, in order:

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
    subgraph P1["Stage 1: Plan & Build"]
        direction LR
        A["<b>1. Decompose</b><br/>writing-plans"]:::plan --> B["<b>2. Build</b><br/>test-driven-development"]:::build
    end

    subgraph P2["Stage 2: Diagnose & Verify"]
        direction LR
        C["<b>3. Diagnose</b><br/>systematic-debugging"]:::diag --> D["<b>4. Verify</b><br/>verification-before-completion"]:::verify
    end

    subgraph P3["Stage 3: Polish & Review"]
        direction LR
        E["<b>5. Polish</b><br/>anti-slop-pr-and-writing"]:::polish --> F["<b>6. Review</b><br/>receiving-code-review"]:::review
    end

    subgraph P4["Stage 4: Handoff"]
        direction LR
        G["<b>7. Handoff</b><br/>handoff"]:::handoff
    end

    P1 ==> P2
    P2 ==> P3
    P3 ==> P4

    style P1 fill:#0F172A,stroke:#38BDF8,stroke-width:2px,color:#F8FAFC
    style P2 fill:#0F172A,stroke:#4ADE80,stroke-width:2px,color:#F8FAFC
    style P3 fill:#0F172A,stroke:#C084FC,stroke-width:2px,color:#F8FAFC
    style P4 fill:#0F172A,stroke:#94A3B8,stroke-width:2px,color:#F8FAFC

    classDef plan fill:#0C4A6E,stroke:#38BDF8,stroke-width:2px,color:#FFFFFF
    classDef build fill:#115E59,stroke:#2DD4BF,stroke-width:2px,color:#FFFFFF
    classDef diag fill:#9A3412,stroke:#FB923C,stroke-width:2px,color:#FFFFFF
    classDef verify fill:#166534,stroke:#4ADE80,stroke-width:2px,color:#FFFFFF
    classDef polish fill:#581C87,stroke:#C084FC,stroke-width:2px,color:#FFFFFF
    classDef review fill:#312E81,stroke:#818CF8,stroke-width:2px,color:#FFFFFF
    classDef handoff fill:#1E293B,stroke:#94A3B8,stroke-width:2px,color:#FFFFFF
```

| Phase | Skill | Invariant enforced |
| :--- | :--- | :--- |
| **Decompose** | [`writing-plans`](skills/writing-plans/) | A step is done only when something observable changes. Decompose multi-step tasks before modifying code. |
| **Build** | [`test-driven-development`](skills/test-driven-development/) | A test you have not seen fail proves nothing. Write minimal failing tests before implementation. |
| **Diagnose** | [`systematic-debugging`](skills/systematic-debugging/) | No edit before an explanation. Formulate hypotheses and identify root causes with minimal reproductions. |
| **Verify** | [`verification-before-completion`](skills/verification-before-completion/) | A claim you have not observed is a guess. Fresh test logs and commands are required before marking complete. |
| **Polish** | [`anti-slop-pr-and-writing`](skills/anti-slop-pr-and-writing/) | Engineers read diffs to understand intent and mechanics. Eliminate conversational filler and robotic clichés. |
| **Review** | [`receiving-code-review`](skills/receiving-code-review/) | Every review comment gets an explicit technical decision, code adjustment, or empirical reply. |
| **Handoff** | [`handoff`](skills/handoff/) | Document exact branch state, test commands, and open questions so readers act without asking questions. |

### Editorial doctrine

The [`anti-slop-pr-and-writing`](skills/anti-slop-pr-and-writing/) skill and the
[`anti-slop-editor`](agents/anti-slop-editor.md) subagent keep pull requests,
commits, comments and documentation dense and in a human voice. They strip five
patterns:

1. **Sycophancy and robotic apologies** (`"Certainly!"`, `"Sorry for the
   oversight."`), in favour of direct statements of action and findings.
2. **Throat-clearing openers** (`"Here's the thing..."`, `"Let's dive in..."`),
   in favour of the problem stated in sentence one.
3. **Binary contrasts and fake profundity** (`"It's not X. It's Y."`), in favour
   of concrete trade-offs and measurements.
4. **Fluffy summaries and emoji theatre**, in favour of the root cause, the
   change, and the test proof.
5. **Comments that paraphrase syntax** (`// increment counter`), in favour of
   comments explaining invariants and constraints.

The full before-and-after catalogue is in [`skills/anti-slop-pr-and-writing/reference.md`](skills/anti-slop-pr-and-writing/reference.md).

### The skill contract

Every skill follows the [Agent Skills
specification](https://agentskills.io/specification.md) and passes
[`scripts/validate-skills.py`](scripts/validate-skills.py):

```yaml
---
name: anti-slop-pr-and-writing
description: "Eliminate AI slop, clichés, sycophancy, and robotic filler from PR descriptions, commit messages, code comments, and technical documentation. Load when reviewing or authoring PRs, drafting release notes, or stripping conversational apologies and binary contrasts while preserving human voice and technical facts."
license: Apache-2.0 OR MIT
compatibility: "Tested with Claude Code, Codex, Antigravity, and Aider skill layouts"
allowed-tools: "Read Glob Grep Write Edit"
metadata:
  agtmls-owner: "Sebastien Rousseau"
  agtmls-maturity: "hardened"
  agtmls-risk-level: "low"
  agtmls-network-access: "none"
  agtmls-writes-files: "true"
  agtmls-executes-commands: "false"
  agtmls-handles-secrets: "false"
  agtmls-requires-human-review: "true"
---
```

1. **Closed key set**: only `name`, `description`, `license`, `compatibility`,
   `allowed-tools` and `metadata`.
2. **Name**: kebab-case, at most 64 characters, equal to the directory name.
3. **Trigger cue**: a description of at most 1024 characters that says when to
   load the skill (`"load when"`, `"use for"`, `"trigger"`).
4. **Progressive disclosure**: `SKILL.md` is capped at 500 lines; catalogues and
   references live in `reference.md`, loaded on demand.
5. **Portability**: the body stays under about 5,000 tokens, references are one
   level deep from `SKILL.md`, and no Claude Code-only construct (`` !`command`
   `` injection, `${CLAUDE_SKILL_DIR}`) appears, since every other agent reads
   the same file.
6. **Evaluations**: positive and negative trigger cases in
   [`evals/cases/`](evals/cases/) and behavioural assertions in
   [`evals/behavioral/cases/`](evals/behavioral/cases/).

### Command line

`agtmls` (or `python3 scripts/agtmls.py` in a clone) dispatches every registry operation:

```bash
agtmls doctor                     # local health and token-budget inventory
agtmls status
agtmls check                      # every check in checks.json
agtmls audit --all --strict       # static security analysis
agtmls audit --diff main..HEAD    # instruction-file and gate-loosening drift
agtmls audit --discovered .       # discovered skills and consent fingerprints
agtmls verify claude              # verify installed digests against lockfile
agtmls restore --list             # inspect or restore pre-write snapshots
agtmls fleet .                    # audit workspaces across a directory tree
agtmls policy                     # evaluate local agtmls-policy.json rules
agtmls serve-mcp                  # stdio MCP server exposing skill:// resources
agtmls evidence-export --format json
agtmls registry-verify --registry file:///path/to/mirror
agtmls oci-export --out-dir dist/oci
agtmls list                       # registry discovery
agtmls search yaml
agtmls show anti-slop-pr-and-writing
agtmls stats
agtmls check-claims               # verify README/doc counts against index
agtmls usage --summary            # opt-in local session usage summary
agtmls bench                      # evaluations and benchmarks
agtmls scaffold-skill candidate-skill
agtmls import-skill /path/to/external/skill --name candidate-skill
agtmls index --write              # derived artifacts
agtmls plugin-manifests --write
agtmls mcp-resources --write
agtmls sbom --write
agtmls provenance --write
agtmls docs-site --write
```

Shell completions (Bash, Zsh, Fish) and the `agtmls(1)` manpage are generated
from the CLI definition (`make completions`, `make man`) and installed by `make
install`. The full reference is [`docs/cli.md`](docs/cli.md).

---

## Configuration

### General skills and project bundles

The skill tree is flat, `skills/<name>/SKILL.md`, because agent runtimes scan
their skills directories non-recursively and silently ignore nested skills.
Scope comes from `metadata.json` instead:

- **General skills** (`"bundle": null`), such as `writing-plans` and
  `systematic-debugging`, are linked into every consumer repository.
- **Project bundles** (`"bundle": "noyalib"`) are linked only when requested
  with `--bundle <name>`.
- **Packs**: a bundle that is one project's knowledge lives in
  `packs/<bundle>/skills/`, outside the default plugin. The noyalib pack
  installs as its own plugin, `/plugin install agtmls-noyalib@agtmls`, so a
  plain plugin install carries only the general skills.

```bash
agtmls install python claude --skills-only                    # general skills only
agtmls install rust claude --skills-only --bundle noyalib     # plus the noyalib bundle
```

### Providers and profiles

[`providers.json`](providers.json) defines three delivery modes:

| Mode | Targets | Mechanism |
| :--- | :--- | :--- |
| **Native agents** | Aider, Antigravity, Claude Code, Codex | Direct installation into the runtime's skills directory |
| **Plugin targets** | Antigravity, Codex, Cursor, Gemini CLI, Kimi Code, OpenCode | The runtime's own plugin manifest |
| **Export targets** | Anthropic, Continue, Cursor, DeepSeek, generic, GitHub Copilot, Google Gemini, Mistral, Ollama, OpenAI, Qwen, Windsurf, Zed | Provider-adapted Markdown bundles |

[`profiles.json`](profiles.json) names curated subsets. `install` and
`export` select the same skills from a profile: the general skills its list
names, plus its bundles. Fewer installed skills means fewer descriptions loaded
in every session.

```bash
agtmls install rust claude --target /path/to/repo --profile minimal
agtmls export --provider openai --profile polyglot --out-dir dist
agtmls export --provider anthropic --profile noyalib --out-dir dist
```

### Environment

| Variable | Effect |
| :--- | :--- |
| `AGTMLS_HOME` | Run the installed `agtmls` against this checkout instead of the registry bundled in the wheel |
| `SOURCE_DATE_EPOCH` | Pin the timestamp the SBOM and provenance generators give changed content, for reproducible builds |

---

## Examples

There is no `examples/` directory; the runnable examples are:

- [Quick Start](#quick-start): the everyday commands, in order.
- [`docs/cli.md`](docs/cli.md): the command-line reference.
- [`templates/`](templates/): what `agtmls scaffold-skill` renders a new skill
  from.
- [`evals/cases/`](evals/cases/) and
  [`evals/behavioral/cases/`](evals/behavioral/cases/): trigger and behavioural
  cases for every skill.
- [`evals/security/corpus.json`](evals/security/corpus.json): malicious and
  benign skills the analyzer is gated against.

---

## When not to use AgtMLS

AgtMLS is a deterministic, versioned registry of engineering skills. Do not use
it:

- **As malware detection for third-party skills.** `agtmls audit` is a static,
  pattern-based first pass. It does not execute or detonate a skill, and packed
  or obfuscated payloads can evade it. Pair it with a sandboxed runtime and a
  human review for anything you did not write.
- **As a runtime sandbox.** AgtMLS ships declarative skills, prompts and tool
  configuration; it does not isolate what an agent does with them.
- **For uncurated prompt collections.** Every skill must pass semantic collision
  checks (similarity below 0.75), behavioural eval assertions and frontmatter
  validation.
- **Without reproducible release versioning.** Releases follow the strict patch
  line in [`VERSIONING.md`](VERSIONING.md).

---

## Development

```bash
make check      # every check in checks.json
make test       # unit tests
make bench      # routing and behavioural evaluations, benchmarks
make doctor     # registry diagnostics
make demo       # render .github/demo.gif from .github/demo.tape via VHS
make clean      # caches and bytecode
```

Local development needs Python 3.10+ and `make`.
[`DEVELOPMENT.md`](DEVELOPMENT.md) reproduces every CI gate locally;
[`docs/checks.md`](docs/checks.md) lists the checks, generated from
`checks.json`. CI adds 100% unit/core/all coverage floors (`coverage-floor.json`),
per-push replay of the five fuzz targets in `fuzz/`, ruff, CodeQL, SPDX and
CycloneDX 1.7 SBOM schema validation, an API-breakage check and a wheel-size
ceiling.

```text
agtmls/
├── .claude-plugin/        # Claude Code plugin and marketplace manifests
├── .github/               # Workflows, Dependabot, demo tape, issue and PR templates
├── agents/                # Subagents
├── commands/              # Slash commands
├── completions/           # Generated shell completions
├── docs/                  # Architecture, CLI, comparison, checks, ecosystem, packaging, policies
├── evals/                 # Trigger, behavioural and security suites
├── fuzz/                  # Atheris harness, five parser targets and regression seeds
├── pkg/                   # Generated Homebrew formula and Nix flake
├── references/            # Registry schema and bundle specifications
├── scripts/               # CLI, generators and validators (stdlib only)
├── share/man/man1/        # Generated manpage
├── packs/                 # Project packs: packs/<bundle>/skills/<name>, installed on request
├── skills/                # One flat directory per skill
├── system-prompts/        # _base.md and language profiles
├── src/                   # The installable package
├── CATALOG.md             # Human-readable catalogue (generated)
├── checks.json            # The check gate: the one list CI and `agtmls check` run
├── index.json             # Machine-readable registry index (generated)
├── mcp-resources.json     # MCP resource catalogue (generated)
├── profiles.json          # Named profiles
├── providers.json         # Native agents, plugin and export targets
├── SBOM.spdx.json         # SPDX 2.3 SBOM (generated; CycloneDX 1.7 alongside)
├── provenance.json        # Unsigned in-toto statement of registry state (generated)
└── site/                  # Static catalogue and multi-page User Manual (generated)
```

---

## Security

**Vulnerability reporting:** report security issues privately according to
[`SECURITY.md`](SECURITY.md); do not open public issues for undisclosed
vulnerabilities.

Two kinds of protection, and they are not equally strong. **Content addressing
and install verification** are structural: a skill that differs from what the
registry published is refused, whatever it contains. **The static analyzer** is
first-stage triage: it flags known patterns of prompt injection, hidden Unicode,
unsafe execution and capability escalation, and a determined author can evade it
(packed or obfuscated payloads bypass static skill scanners over 90% of the
time, [arXiv 2607.02357](https://arxiv.org/abs/2607.02357)).
[`SECURITY.md`](SECURITY.md#boundaries-and-heuristics) lists which is which.

### Content addressing and install verification

Every skill in [`index.json`](index.json) carries an `integrity` digest, a
SHA-256 over a manifest of its files, defined normatively in
[`agtmls-spec`](https://github.com/sebastienrousseau/agtmls-spec) and stable
across a git clone, a `--copy` install, an extracted wheel and a release
tarball. `install` verifies the **source** registry before copying anything and
refuses with exit `3` on a mismatch, then writes `.agtmls/manifest.json`
recording what each skill hashed to. `verify` recomputes those digests:

| Status | Meaning | Exit |
| :--- | :--- | ---: |
| *(clean)* | Every recorded skill is byte-identical to what was installed | `0` |
| `MODIFIED` | Content changed since install (a local edit, or tampering) | `3` |
| `MISSING` | Recorded in the lockfile but no longer present | `3` |
| `UNMANAGED` | Present but not installed by AgtMLS. Reported, never deleted | `0` |

Verification reports rather than repairs: silently rewriting a skill whose
digest moved would destroy a local edit and hide tampering behind the same
behaviour.

### The static analyzer

[`scripts/audit-skill.py`](scripts/audit-skill.py) inspects every file in a
skill (markdown, shell, Python, JSON and anything executable) without running
it. Each finding has a stable rule ID, so it can be suppressed, exported or
tracked:

- **Invisible Unicode** (`AGT-STEG-*`): zero-width characters, bidirectional
  overrides, variation selectors, soft hyphens, invisible operators, Hangul
  fillers and tag characters used to hide instructions from a reviewer.
- **Prompt injection** (`AGT-INJ-*`): instruction overrides, developer-mode
  exploits, guardrail bypasses.
- **Dangerous shell** (`AGT-EXEC-*`): pipe-to-shell, root wipes, credential
  access, reverse shells.
- **Exfiltration** (`AGT-EXFIL-*`): markdown image pingbacks that leak session context.
- **Agent configuration** (`AGT-HOOK-*`, `AGT-MCP-*`, `AGT-PERM-*`,
  `AGT-SUPPLY-*`): hooks that fetch, inject context, run on every turn
  ungated or write user-level settings; MCP servers that are unpinned, over
  plain HTTP, or loaded from outside the repository; pre-approved
  destructive commands; unpinned plugin sources.
- **Workflows** (`AGT-CI-*`): agent actions or secrets on unpinned refs,
  untrusted triggers that check out pull request code or hold write
  tokens, and agent actions open to any user.
- **Persistence and installers** (`AGT-PERSIST-*`, `AGT-INST-*`): content
  that schedules itself, and `rm -rf` over the user's own agent directories.
- **Hidden channels** (`AGT-RENDER-*`, `AGT-SUPPRESS-*`, `AGT-ATTR-*`):
  instructions in HTML comments or alt text, markers that silence other
  scanners, and instructions to strip AI attribution.
- **Capability escalation** (`AGT-CAP-*`): frontmatter granting `Bash`, `Write`
  or `WebFetch` while `metadata.json` denies them. Runtimes that pre-approve
  `allowed-tools`, such as Claude Code, grant what the frontmatter says;
  runtimes that treat it as informational, such as Apache Maka, do not.
- **Policy honesty** (`AGT-POLICY-*`): skills declaring `executes_commands:
  false` or `network_access: none` that tell the model to run commands or fetch
  URLs. A missing or unparseable `metadata.json` is itself a finding.

The analyzer is gated against an adversarial corpus
([`evals/security/corpus.json`](evals/security/corpus.json), run by
[`scripts/run-security-evals.py`](scripts/run-security-evals.py)): payloads
split across lines, alternate invisible channels, malicious non-markdown files,
and skills that omit their policy, with benign fixtures gating false positives.
[`scripts/run-foreign-acceptance.py`](scripts/run-foreign-acceptance.py) runs
weekly against the eight public repositories the rules were built from, each
pinned to a commit, and fails if a rule stops firing where it was seen; only
the expected rule IDs are committed
([`evals/security/foreign-acceptance.json`](evals/security/foreign-acceptance.json)).
`agtmls import-skill` audits before copying, refuses on any CRITICAL or HIGH
finding, and records the import as unattested (`maturity: draft`, `risk_level:
high`, `requires_human_review: true`).

### Fuzzing and resource limits

- **Parser fuzzing**: [`fuzz/targets.py`](fuzz/targets.py) defines five targets
  covering every untrusted-input parser (`json_escapes`, `normalize`,
  `audit_content`, `advisory_feed`, `checksums`). Atheris drives them on Linux
  in CI (`.github/workflows/fuzz.yml`), and `tests/test_fuzz_targets.py` replays
  committed seeds and seeded random inputs on every push across all platforms.
  AgtMLS is not enrolled in Google OSS-Fuzz.
- **Resource-exhaustion bounds**: binary files are detected and skipped by text
  rules (`scripts/_lib/binary.py`), skill descriptions are capped at 1,024
  characters, skill bodies at 500 lines and 5,000 tokens, and the aggregate
  listing budget is ratcheted in CI (`scripts/check-listing-budget.py`).

### Release evidence

- **SBOMs**: [`SBOM.spdx.json`](SBOM.spdx.json) (SPDX 2.3) and
  `SBOM.cyclonedx.json` (CycloneDX 1.7, including per-skill digest and
  capability properties) hash every shipped file; CI validates both against
  their schemas.
- **Provenance**: [`provenance.json`](provenance.json) is an unsigned in-toto
  statement of registry state, pinned to the SBOM's digest. The signed
  provenance of a release is the build attestation `release.yml` emits through
  Sigstore, and PyPI carries PEP 740 attestations for the uploaded files.
- **Signed tags and commits**: maintainer keys are in [`KEYS.asc`](KEYS.asc). A
  release is built once, checksummed, and read back from the tag, the GitHub
  release and PyPI before it counts as published ([`RELEASE.md`](RELEASE.md)).
- **Scanning**: CodeQL analyses the Python and the workflows; Dependabot watches
  the pinned actions and Python tooling.

Report vulnerabilities according to [`SECURITY.md`](SECURITY.md).

---

## Documentation

Primary entry points:

- **User Manual**: [sebastienrousseau.com/agtmls](https://sebastienrousseau.com/agtmls/)
  (rendered into `site/docs/` from in-repo Markdown on every release)
- **CLI & Schema Reference**: [`docs/cli.md`](docs/cli.md)
- **Developer Docs**: [`DEVELOPMENT.md`](DEVELOPMENT.md)
- **Ecosystem & Family Map**: [`docs/ECOSYSTEM.md`](docs/ECOSYSTEM.md)

| Document | Purpose |
| :--- | :--- |
| [`CATALOG.md`](CATALOG.md) | Every skill, subagent and command in the registry. |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Layout, generator pipelines and adapter compilation. |
| [`docs/cli.md`](docs/cli.md) | The command-line reference, with examples. |
| [`docs/COMPARISON.md`](docs/COMPARISON.md) | Dated comparison against adjacent skill tools and scanners. |
| [`docs/checks.md`](docs/checks.md) | Every check the gate runs, generated from `checks.json`. |
| [`docs/ECOSYSTEM.md`](docs/ECOSYSTEM.md) | The AgtMLS repositories and their lockstep release state. |
| [`docs/IMPLEMENTATION-PLAN.md`](docs/IMPLEMENTATION-PLAN.md) | Family roadmap, scored audit and findings tracker. |
| [`docs/MIGRATION.md`](docs/MIGRATION.md) | Upgrade and snapshot-restore guide across `0.0.x` releases. |
| [`docs/packaging.md`](docs/packaging.md) | Homebrew, Nix, APM, `skills.sh` and `gh skill` packaging guide. |
| [`docs/POLICIES.md`](docs/POLICIES.md) | Toolchain floor, CI dependency inventory and support policy. |
| [`SCOPE.md`](SCOPE.md) | In-scope deliverables and explicit non-goals. |
| [`DEVELOPMENT.md`](DEVELOPMENT.md) | Developer workflow and local reproduction of CI. |
| [`RELEASE.md`](RELEASE.md) | How a release is built, published and audited. |
| [`AGENTS.md`](AGENTS.md) | Invariants for AI-assisted contributors. |
| [`SECURITY.md`](SECURITY.md) | Disclosure policy, boundaries and heuristics. |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Pull request guidelines, conventional commits and signing. |
| [`BENCHMARKS.md`](BENCHMARKS.md) | Measured timings, the regression method and its limits. |
| [`CHANGELOG.md`](CHANGELOG.md) | Per-release record of additions, fixes and changes. |
| [`CREDITS.md`](CREDITS.md) | Where adopted ideas came from, and the projects studied. |

### Troubleshooting

| Symptom | Cause | Resolution |
| :--- | :--- | :--- |
| `agtmls install` exits `3` | A source skill does not match its SHA-256 digest in `index.json` | Inspect local edits with `git status` or regenerate derived metadata via `agtmls index --write` |
| `agtmls verify` reports `MODIFIED` | An installed skill changed after lockfile creation | Run `agtmls restore --list` to roll back, or `agtmls install --upgrade` if the change is intentional |
| `agtmls audit` flags `AGT-POLICY-*` or `AGT-CAP-*` | Skill frontmatter or body contradicts `metadata.json` capabilities | Align `allowed-tools` and `metadata.json` flags (`executes_commands`, `network_access`, `writes_files`) |
| Installed CLI reads wheel bundle instead of local clone | `AGTMLS_HOME` is unset | Export `AGTMLS_HOME=/path/to/agtmls` before running `agtmls` |

### Frequently Asked Questions

- **Why does AgtMLS have zero runtime dependencies?**
  Every script, validator, generator and CLI command uses only the Python
  standard library so `uvx agtmls`, `pipx` and `mise` resolve zero transitive
  packages and never break offline.
- **Why are skills stored in a flat `skills/<name>/` directory?**
  Agent runtimes scan skill folders non-recursively. Nesting skills would hide
  them; project-specific suites live in opt-in `packs/<bundle>/skills/`.
- **Does `agtmls audit` replace a runtime sandbox?**
  No. Static analysis is deterministic first-stage triage over 57 rules. Pair
  it with `agtmls verify` lockfiles, a sandboxed runtime and human review for
  third-party skills.
- **How does AgtMLS relate to `sebastienrousseau/standards`?**
  The portfolio standards define the repository invariants, README contract,
  licensing and dependency discipline; AgtMLS implements and enforces those
  rules for agent skills across its eight-repository family.

---

## Stability guarantees

- **SemVer axis**: public releases stay on the `0.0.x` line and move by exactly
  `0.0.1` (`v0.0.1` → `v0.0.999` → `v0.1.0`), per
  [`VERSIONING.md`](VERSIONING.md). Until `1.0`, any release may change the CLI
  or the registry format; [`CHANGELOG.md`](CHANGELOG.md) marks breaking changes
  under **Breaking**, and CI checks the public Python API against the last
  release.
- **Output stability**: every generated artifact is deterministic and checked in
  CI with `--check`. A behaviour change to emitted digests, lockfiles, SARIF or
  JSON schemas counts as breaking even when no CLI flag moves. The wheel and
  sdist are byte-reproducible: built with the commit's time as
  `SOURCE_DATE_EPOCH`, they come out identical on Linux and macOS and from any
  checkout path, which CI checks on every change. Build provenance and
  `SHA256SUMS` tie each release asset to the commit that built it.
- **Deprecation window**: removed or renamed skills keep alias entries in
  `renames.json` and historical digests in `released-digests.json` so
  `agtmls install --upgrade` migrates existing workspaces cleanly; CLI flags
  and rule IDs are deprecated in [`CHANGELOG.md`](CHANGELOG.md) for at least
  one release before removal.
- **Minimum toolchain policy**: Python 3.10 is the floor (`requires-python =
  ">=3.10"`). It rises only when 3.10 reaches upstream end of life, with the
  rationale and CI matrix recorded in [`docs/POLICIES.md`](docs/POLICIES.md).

---

## License

Dual-licensed under the **Apache License, Version 2.0** and the **MIT License**,
at your option:

- [Apache License, Version 2.0](LICENSE-APACHE)
- [MIT License](LICENSE-MIT)

<p align="right"><a href="#contents">Back to Top</a></p>
