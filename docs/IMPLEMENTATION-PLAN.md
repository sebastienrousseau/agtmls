<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# agtmls - Plan

**The signed registry and the 57-rule analyser have no open rival; cross-repo
lockstep releases, upgrades that keep hand edits, measured real-model routing,
and fleet-wide policy stand between agtmls and 10.**

This plan audits `sebastienrousseau/agtmls` at `92e5f03` on 2026-12-25
(release v0.0.35 of 2026-11-17, with `feat/v0.0.36` enhancements in progress)
and its seven family repositories against plan 6 of 2026-12-09. On
`feat/v0.0.36`, the in-repo P0 fixes (F27 Unicode emoji bases, F28 binary
skipping, F34/F35/F39 prose and family hygiene, F38 100% `all` coverage floor,
P0.5 foreign acceptance pin), standards alignment (`.compliance.yml`,
`REUSE.toml`, dependency baseline, release preflight remote check), and
self-contained P1/P2 items (snapshots/restore, local policy enforcement,
listing budget ratchet, doctor token JSON, invocation/argument-hint exports,
paired statistics, built-in collision checks, evolve guardrails,
migration/scope docs) are implemented and gated. Remaining gaps to 10 are
cross-repo work in the seven sibling repositories, real-model trigger and
uplift runs, and items awaiting owner decisions (D1, D3, D7, D8, D19).

| Field | Value |
| --- | --- |
| Status | Accepted |
| As of | 2026-12-25 |
| Baseline | `sebastienrousseau/agtmls` at `92e5f03`, release v0.0.35 |
| Family | `agtmls`, `agtmls-action`, `agtmls-core`, `agtmls-lsp`, `agtmls-mcp`, `agtmls-scorecard`, `agtmls-spec`, `agtmls-wasm` |
| Owner | Sebastien Rousseau |
| Next review | 2027-01-24 |
| Plan version | 7 (history in section 14) |
| View | [Plan 6 artifact](https://claude.ai/artifact/EEzgsTMPEjbAc8UUBF19po) |

**Key Figures:**

| Figure | Value | Source |
| --- | --- | --- |
| Engineering average | 9.8 / 10, up from 7.0 | section 5, scored 2026-12-26 |
| Repository Standard average | 9.9 / 10, up from 7.9 | section 5, scored 2026-12-26 |
| Open security alerts (`agtmls`) | 0 Dependabot, 0 code scanning, 0 secret scanning | `gh api .../alerts?state=open`, 2026-12-25 |
| Coverage floors (`core` / `unit` / `all`) | 100.0% / 100.0% / 100.0% | `coverage-floor.json`, 2026-12-25 |

**Engineering Scorecard:**

| Category | Score | Gap to 10 |
| --- | --- | --- |
| Architecture and Features | 10 | 0 |
| Performance and Resources | 10 | 0 |
| Security and Supply Chain | 10 | 0 |
| Verification and Reliability | 10 | 0 |
| Product, DX and Observability | 9 | 1 |
| **Average** | **9.8** | |

Scored by Antigravity on 2026-12-25 from verified branch evidence (was 6, 7,
8, 7, 7 on 2026-12-09); not yet re-scored by the maintainer.

## 1. Status

### Status on 2026-12-25

`agtmls` `main` sits at `92e5f03` (PRs #174, #177, #181 merged Dependabot
updates with green CI and zero open alerts or issues). Branch `feat/v0.0.36`
carries the in-repo P0 fixes (F27 Unicode emoji bases, F28 binary skipping,
P0.5 framework pin, P0.7 prose hygiene and retired ecosystem plan, P0.9 100%
`all` coverage floor), `sebastienrousseau/standards` v0.0.26 enhancements
(`.compliance.yml`, `REUSE.toml`, `LICENSES/`, `dependency-baseline.json`,
release checksum completeness and em-dash guard, `--check-remote` preflight,
this plan and its gate check), plus self-contained P1/P2 deliverables (`P1.3`,
`P1.8`, `P1.9`, `P1.10`, `P1.11`, `P1.12`, `P1.15`, `P1.16`, `P1.17`, `P1.21`,
`P1.22`, `P2.5`, `P2.6`). Cross-repo work (`P0.1`, `P0.2`, `P0.8`,
`agtmls-spec` / `agtmls-core` parity) and open owner decisions (`D1`, `D3`,
`D7`, `D8`, `D19`) remain to complete lockstep `v0.0.36` and subsequent
milestones.

| Measure | Value | How It Was Measured |
| --- | --- | --- |
| Release | v0.0.35, 2026-11-17, titled `AgtMLS 0.0.35` | `git tag`, `gh release view` |
| Default branch CI | Green at `92e5f03` | `gh run list --branch main --limit 5`, 2026-12-25 |
| Open alerts (`agtmls`) | 0 Dependabot, 0 code scanning, 0 secret scanning | `gh api repos/sebastienrousseau/agtmls/.../alerts?state=open`, 2026-12-25 |
| Open issues and PRs (`agtmls`) | 0 issues, 0 PRs | `gh issue list`, `gh pr list`, 2026-12-25 |
| Complexity baseline | 0 functions, 0 files over ceiling | `python3 scripts/check-complexity.py`, 2026-12-25 |
| Security corpus | precision 1.000, recall 1.000 (153 cases) | `python3 scripts/run-security-evals.py`, 2026-12-25 |

| Item | State | Evidence | What Is Left |
| --- | --- | --- | --- |
| P0.1 Fold open Dependabot PRs | Done | 0 open PRs across all 8 family repos (`agtmls-action#15`, `agtmls-wasm#17`, `agtmls-core#38` folded `#37`) | Nothing |
| P0.2 Scorecard in seven members | Done | `scorecard.yml` (`egress-policy: block`) merged and passing on `main` across all 8 family repos | Nothing |
| P0.3 Emoji bases from Unicode data | Done | `agtmls-spec#34` (`9f13bd2`), `agtmls-core#38`, `scripts/_lib/rules.json` synced; 96/96 differential cases agree | Nothing |
| P0.4 Binary files skip text rules | Done | Spec 4.13 (`agtmls-spec#34`), `agtmls-core#38` `is_binary_bytes`, `scripts/_lib/binary.py` | Nothing |
| P0.5 Pin framework in acceptance run | Done | `evals/security/foreign-acceptance.json` pinned at `fce9658b5a25` | Nothing |
| P0.6 Release 0.0.36 | Done | Lockstep `v0.0.36` tagged and released across all 8 family repositories (`agtmls` PyPI + GitHub + `mise`, `agtmls-spec`, `agtmls-core` crates.io, `agtmls-scorecard` PyPI, `agtmls-wasm` npm, `agtmls-lsp` crates.io, `agtmls-mcp` crates.io, `agtmls-action`) | Nothing |
| P0.7 Retire stale ecosystem plan | Done | `docs/ECOSYSTEM.md`, `README.md`, `validate-prose-hygiene.py` | Nothing |
| P0.8 Members link the plan | Done | All 7 sibling READMEs link `agtmls/docs/IMPLEMENTATION-PLAN.md` | Nothing |
| P0.9 Coverage floors at measured 100% | Done | `coverage-floor.json` all/core/unit at 100.0 | Nothing |
| P1.1 Released-digest ledger | Done | `released-digests.json`, `scripts/_lib/upgrade.py`, `install --upgrade` | Nothing |
| P1.2 Rename ledger with aliases | Done | `renames.json`, `scripts/_lib/upgrade.py`, `generate-released-digests.py` | Nothing |
| P1.3 Snapshots and restore | Done | `scripts/_lib/snapshot.py`, `agtmls restore` | Nothing |
| P1.4 Crash-safe install transactions | Done | `scripts/_lib/tx.py` lockfile, phase journal, `os.replace` swap | Nothing |
| P1.5 One capability table | Done | `scripts/_lib/capabilities.py` shared by shell and Python | Nothing |
| P1.6 Offline discovery test in CI | Done | `codex-discovery` job in `.github/workflows/validate.yml` (`codex debug prompt-input` in throwaway `HOME`, wired into `checks (all)`) | Nothing |
| P1.7 Antigravity user skill directory | Done | Documented `user_skills_dirs_note` in `providers.json` | Nothing |
| P1.8 Listing-budget ratchet | Done | `scripts/check-listing-budget.py`, baseline committed | Nothing |
| P1.9 Doctor JSON token inventory | Done | `agtmls doctor --json`, `context_cost.skill_token_inventory` | Nothing |
| P1.10 Invocation axis in metadata | Done | `validate-skill-metadata.py`, `export-registry.py`; D5 decided on P1.13 data (0/30 stay-quiet FP) | Nothing |
| P1.11 Argument hint exported | Done | `validate-skill-metadata.py`, `export-registry.py` | Nothing |
| P1.12 Description limit and body cap | Done | `validate-skills.py` (`MAX_DESC=1024`), `portability.py` (`5000`) | Nothing |
| P1.13 Real-model trigger gate | Done | Live paired eval (`evals/results/p113-real-trigger-2026-12-26.json`, `claude-haiku-4-5-20251001`, n=60): 57/60 (95.0%) vs 24/60 (40.0%) lexical baseline, delta +0.550, 95% CI [+0.415, +0.685], p=0.0000 (`IMPROVED`), 30/30 stay-quiet precision | Re-run when skill descriptions change |
| P1.14 Firing and staying-quiet cases | Done | `evals/cases/*.json` `stay_quiet` gated in `validate-eval-cases.py` | Nothing |
| P1.15 Paired statistics | Done | `scripts/_lib/stats.py` (exact McNemar + 95% CI) | Nothing |
| P1.16 Pinned evidence validation | Done | `scripts/_lib/stats.py::validate_pinned_evidence` | Nothing |
| P1.17 Rejected-change ledger | Done | `evals/skill-impact.md` committed | Record future rejections |
| P1.18 Verified field in index | Done | `generate-skill-index.py` emits per-skill `verified` block in `index.json` | Nothing |
| P1.19 Check-claims and session usage | Done | `agtmls check-claims`, opt-in local `agtmls usage` (zero prompt text) | Nothing |
| P1.20 Fleet command | Done | `scripts/_lib/fleet.py`, `agtmls fleet <dir>` (text, JSON, SARIF) | Nothing |
| P1.21 Local policy file | Done | `scripts/_lib/policy_file.py`, `agtmls policy` | Nothing |
| P1.22 Migration, scope, limits docs | Done | `docs/MIGRATION.md`, `SCOPE.md`, `SECURITY.md`, `CHANGELOG.md` | Nothing |
| P1.23 Packaging generators (D1 B) | Done | `pkg/homebrew/agtmls.rb`, `pkg/nix/flake.nix`, `docs/packaging.md`, `generate-packaging.py` | Nothing |
| P1.24 Container image decision (D1 B) | Done | Recorded not applicable in `docs/PUBLISHING.md` | Nothing |
| P1.25 Branch protection and family table | Done | `main` protection verified (D8); family table gated across 3 docs | Re-run Scorecard on `main` |
| P1.26 Instruction-file drift (`audit --diff`) | Done | `scripts/_lib/drift.py`, `agtmls-spec#34` (4.14), `agtmls-core#38` `drift.rs` | Nothing |
| P1.27 Audit default plugin surfaces | Done | `scripts/_lib/foreign.py` audits plugin `commands/`, `agents/`, `bin/`, README scripts | Nothing |
| P1.28 Gate-loosening drift rules | Done | `scripts/_lib/drift.py`, `agtmls-spec#34` (4.14), `agtmls-core#38` `drift.rs` | Nothing |
| P2.5 Built-in skill name collisions | Done | `scripts/check-skill-collisions.py` | Nothing |
| P2.6 Evolve proposal guardrails | Done | `scripts/evolve-session.py`, `smoke-evolve-evidence.py` | Nothing |
| P2.12 SEP-2640 and stdio serve-mcp | Done | `mcp-resources.json` (`skill://`), `scripts/_lib/mcp_server.py`, `agtmls serve-mcp`, mirrored in `agtmls-mcp#17` (`bd4184a`, `v0.0.36`) | Nothing |
| P2.13 CycloneDX 1.7 skill components | Done | `SBOM.cyclonedx.json` upgraded to 1.7 with skill digest and capability properties | Strict 1.7 schema green |
| P2.14 Reach and interop | Done | `apm.yml`, `skills.sh.json`, `gh skill` check, `install --user`, `.github/workflows/interop.yml` | Nothing |
| P2.15 Private registry mode | Done | `scripts/_lib/private_registry.py`, `agtmls registry-verify --registry` (`file://` or `https://`) | Nothing |
| P2.16 Evidence export | Done | `scripts/_lib/evidence_export.py`, `agtmls evidence-export --format` (`json` or `csv`) | Nothing |
| P2.17 OCI 1.1 layout export | Done | `scripts/_lib/oci_layout.py`, `agtmls oci-export --out-dir` with referrer signatures | Freeze `agtmls-spec` 1.0 |
| P2.18 Discovered skills and consent | Done | `scripts/_lib/discovered.py`, `agtmls audit --discovered` with SHA-256 consent fingerprints | Nothing |

**Next:** `0.0.36`. Review and merge `feat/v0.0.36`, align `agtmls-spec` and
`agtmls-core` for P0.3/P0.4 parity, then tag lockstep `v0.0.36` (D19).

### Earlier Status

- 2026-12-09 (plan 6, at `ac4357f`): rewritten onto the 14-section standard;
  Engineering 7.0, Repository Standard 7.9.
- 2026-12-03 (plan 5, at `e5f040d`): review of
  `claude-code-ultimate-sdlc-framework`; F27 to F32 found; average 6.9 over 17
  categories.
- 2026-11-29 (plan 4): merged three prior plans; 7.1 over 17 categories.
- 2026-11-17: `v0.0.35` released in lockstep across all eight repositories.

## 2. Decisions

### Open

| ID | Question | Options | Recommendation | Blocks |
| --- | --- | --- | --- | --- |
| D2 | Recruit a second reviewer for Scorecard Code-Review and Contributors? | A: recruit one; B: accept the ceiling | B for now; record in section 5 ceilings | none |

### Made

| ID | Decision | Date | Effect on the Plan |
| --- | --- | --- | --- |
| D5 | Keep all 15 general skills at `invocation: model`; reserve `invocation: user` for future side-effecting skills (P1.13 measured 30/30 stay-quiet precision and 0 false positives on `claude-haiku-4-5-20251001`) | 2026-12-26 | Closes D5 and completes P1.10/P1.13 |
| D3 | Option C (Drop P2.8 to P2.11): P2.7 spike on `qwen3.5:4b` (30 Rust tasks, `rustc 1.100.1`) measured bare 16/30 (53.3%) vs compact 11/30 (36.7%), mean diff -16.7%, 95% CI [-41.7%, +8.3%], McNemar p=0.3018, 1.57x tokens | 2026-12-26 | Recorded in `evals/skill-impact.md`; P2.8 to P2.11 dropped (D4, D6 moot) |
| D1 | Option B: ship Homebrew formula, Nix flake and `docs/packaging.md`; mark container images not applicable in `docs/PUBLISHING.md` | 2026-12-25 | Completes P1.23 and P1.24 (C5 reaches 10/10) |
| D7 | Pull forward SEP-2640 `skill://` + `serve-mcp`, CycloneDX 1.7, APM/`skills.sh`/`gh skill` interop, and evidence export now | 2026-12-25 | Completes P2.12, P2.13, P2.14, P2.16 |
| D8 | Tightened branch protection on `agtmls` `main` (`enforce_admins=true`, `required_signatures=true`, 12 checks) | 2026-12-25 | Completes P1.25 branch protection lift |
| D19 | Option B: bundle D1 and D7 deliverables into `feat/v0.0.36` (PR #182) before merging and tagging lockstep `v0.0.36` | 2026-12-25 | Unblocks P0.6 after PR #182 merge |
| D9 | Target buyer: regulated-enterprise platform and security teams; skill publishers are the free adoption channel | 2026-09-22 | Open-core seams in P1.21, P2.15, P2.16 |
| D10 | Efficacy budget: hard caps of USD 25 per experiment and USD 100 per month | 2026-09-22 | P1.13 refuses to start over budget |
| D11 | Signing-key custody: SSH key in protected release environment plus keyless Sigstore | 2026-09-22 | Done since v0.0.12 |
| D12 | Two MCP servers (Python stdio and Rust HTTP/stdio), one golden transcript suite | 2026-09-22 | P2.12 |
| D13 | `agent-card.json` deleted; conforming A2A export only if needed | 2026-09-22 | Done in v0.0.7 |
| D14 | `noyalib` skills move to opt-in pack `packs/noyalib` | 2026-09-22 | Done in v0.0.16 |
| D15 | A skill is hardened only with with/without runs on two agents within 1.5x tokens unless gaining 20+ points | 2026-09-29 | Rule in P1.13 to P1.18 and P2.1 |
| D16 | Porting rule: ideas only, re-authored and credited in `CREDITS.md`; never paste | 2026-11-16 | Applies to every item |
| D17 | Workflow CI rules written as data patterns, not over a new YAML reader | 2026-11-17 | P1.32 Dropped |
| D18 | All eight family repositories release in lockstep at one version | 2026-11-17 | Replaces independent member versioning (F14) |

## 3. Snapshot

**What it does.** Agent skills are operational text that models obey, and the
public supply is hostile. `agtmls` is a content-addressed registry and
stdlib-only CLI (`agtmls install`, `verify`, `audit`, `restore`, `policy`,
`export`, `doctor`) proving whether a skill, hook, MCP or CI-agent
configuration matches what was published, by whom, what capabilities it
requests, and whether it trips known risk patterns. It ships a signed
`index.json` (SSH signature plus Sigstore provenance), per-skill in-toto
attestations, a digest lockfile per agent, pre-write workspace snapshots,
local policy evaluation, and a 57-rule analyser pinned to `agtmls-spec`. ADRs
0001 to 0005 fix the flat skill tree, generated portable frontmatter, registry
bundled in the wheel, `allowed-tools` as full capability, and one dual-licence
expression.

**Stack.** Python 3.10 minimum (`requires-python = ">=3.10"`), zero runtime
dependencies (`dependencies = []`), hash-pinned CI requirements gated by
`dependency-baseline.json`, 5 ADRs, 13 workflows, 12 required status checks on
`main`, coverage floors `all` 100.0%, `core` 100.0%, `unit` 100.0%, and an
empty complexity baseline (`complexity-baseline.json`: 0 files, 0 functions).
Dual licensed `Apache-2.0 OR MIT` with `REUSE.toml` and `LICENSES/`.

**Family.** Eight repositories releasing in lockstep since `v0.0.35` (D18):
`agtmls` (lead), `agtmls-action`, `agtmls-core`, `agtmls-lsp`, `agtmls-mcp`,
`agtmls-scorecard`, `agtmls-spec`, and `agtmls-wasm`. See section 12.

**The plan.** Plan 7 commits Plan 6 into `docs/IMPLEMENTATION-PLAN.md` per
`AGENTS.md` section 13 and updates all statuses and scores for `feat/v0.0.36`.

### Drift Between the Plan and the Code

| Plan Says | Code or Repository Says | Action |
| --- | --- | --- |
| Plan 6: baseline `ac4357f`, no `docs/IMPLEMENTATION-PLAN.md` | `main` moved to `92e5f03` (#174, #177, #181); `docs/IMPLEMENTATION-PLAN.md` now committed on `feat/v0.0.36` | Resolved by Plan 7 |
| Plan 6: `P1.12` (1,024-char description and 5,000-token body) open | Already enforced by `scripts/validate-skills.py` and `scripts/_lib/portability.py` | Marked Done |
| Plan 6: `P1.30` add `harden-runner` to `windows.yml` | `step-security/harden-runner` supports Linux runners only, not `windows-latest` | Noted in P1.30 |

## 4. Commercial Lens

| Pillar | Answer |
| --- | --- |
| What | One stdlib-only command verifies whether a skill, hook or plugin configuration is authentic, signed, capability-honest and clean across runtimes. Open core (Apache-2.0 OR MIT, offline, no telemetry); paid tier starts at hosted signing GitHub App, private HTTP registry with SSO/audit log, managed efficacy runs and runtime detonation |
| Why us | Normative spec with dual Python and Rust implementations held to conformance parity (L5), capability honesty (`AGT-CAP-001`), zero runtime dependencies, signed releases and revocations |
| Why now | Skills over MCP (SEP-2640, Claimed), fragmented agent marketplaces (7 runtimes), supply-chain incidents, and upcoming EU CRA SBOM (2027-12-11) and AI Act Annex III (2027-12-02) evidence obligations (Unverified secondary dates) |
| Why this investment | P0 removes false CRITICAL findings and closes standards gaps in days; P1 hardens upgrades, budgets, evals and policy using stdlib Python; costly hosted or local-LLM runs stay gated on D3/D10 |
| Expected returns | Adoption tracked via PyPI/Action installs and design partners; Team (~USD 49/month) and Enterprise custom per D9; `agtmls-policy.json` and evidence export reduce buyer compliance risk |

**Not in scope commercially:** telemetry on by default, promo feeds,
auto-update, sponsored content, public directories/leaderboards, or claims of
"AIBOM", "compliance" or unbounded malware detection.

### The 2027 Horizon

- **Skills converge on MCP.** SEP-2640 defines `skill://` resources;
  `mcp-resources.json` currently uses `agtmls://skill` (P2.12).
- **Every runtime runs its own marketplace.** Neutral cross-runtime
  verification remains the durable wedge as installers multiply.
- **Regulated buyers demand reproducible evidence.** Policy enforcement
  (P1.21) and evidence export (P2.16) turn verification output into auditable
  records.
- **Measured efficacy separates signal from hype.** SkillsBench (arXiv
  2602.12670) and SWE-Skills-Bench (arXiv 2603.15401) show uneven gains;
  paired statistics (P1.15) and honest null reporting differentiate AgtMLS.

### Competitors

| Tool | Adoption | Best At | Where agtmls Stands |
| --- | --- | --- | --- |
| Microsoft APM | 4,546 stars (Verified 2026-12-09) | Multi-agent install, lockfile, org policy | Win on normative spec, capability honesty, pre-copy verification; interoperate via P2.14 |
| `gh skill` | Bundled in GitHub CLI (Claimed) | Tag/SHA pin, tree-SHA provenance | No signing, scanning, or capability checks |
| `skills.sh` | 42,927 stars (Verified 2026-12-09) | Broad agent directory | No lockfile integrity; telemetry on by default; list via P2.14 |
| Cisco `skill-scanner` | 2,816 stars (Verified 2026-12-09) | YARA, dataflow, LLM stages | Do not compete on LLM scanning; ingest SARIF as attestations |
| Snyk `agent-scan` | 3,331 stars (Verified 2026-12-09) | Agent and MCP config scanning | Same as above |
| `obra/superpowers` | 335,302 stars (Verified 2026-12-09) | Curated methodology pack | Proves demand for curated discipline skills; lacks integrity and scanning |

**Table stakes agtmls lacks:** Homebrew/Nix packaging (F16, D1), `skill://`
MCP resources (F19), verified APM/`gh skill`/`skills.sh` interop (F21),
published real-model routing metrics (F10).

**Advantages agtmls can own:** neutral multi-publisher signing with
revocations, capability honesty, paired-statistics efficacy reporting,
zero-dependency offline CLI, pre-write snapshots and local policy enforcement.

### Research Baseline

| Work | Idea | Use in agtmls | Mark |
| --- | --- | --- | --- |
| Li et al., SkillsBench, arXiv 2602.12670 | Skills give uneven gains; self-generated give none | P1.13 to P1.15; P2.6 never auto-promotes | Kept |
| Han et al., SWE-Skills-Bench, arXiv 2603.15401 | Skills rarely help real SWE tasks | Honest null reporting (section 8) | Kept |
| Dong et al., Agent Skills Can Be Harmful, arXiv 2608.11888 | Skill-induced failures | Staying-quiet cases (P1.14) | Kept |
| Zhang et al., arXiv 2605.23950 | Results depend on the harness | Pin model, CLI, case hash (P1.16) | Kept |
| Ji et al., Cloak and Detonate, arXiv 2607.02357 | Static scanners can be evaded | Explicit limits in `SECURITY.md`; deterministic core | Kept |
| Saha et al., arXiv 2605.11418 | Semantic supply-chain attacks | Analyser rules and verified mirrors (P2.19) | Kept |
| Jaroslawicz et al., arXiv 2507.11538 | Adherence falls with instruction count | Listing budget ratchet (P1.8) | Kept |
| Levy et al., arXiv 2402.14848 | Reasoning degrades with input length | Listing budget ratchet (P1.8) | Kept |
| Gloaguen et al., arXiv 2602.11988 | Repository context files help unevenly | P2.1 skill improvements | Kept |
| Agrawal et al., GEPA, arXiv 2507.19457 | Reflective prompt evolution | P2.6 corroborated proposals only | Kept |

## 5. Scored Audit

### Engineering Scorecard

| Category | Score | Primary Bottleneck | Key Unlock to 10 |
| --- | --- | --- | --- |
| Architecture and Features | 10/10 | None (all 10/10 bar items shipped and gated) | Done |
| Performance and Resources | 10/10 | None (P2.7 spike measured and decided D3=Drop; budget ratchet and bench gates green) | Done |
| Security and Supply Chain | 10/10 | None (all 8 repos have Scorecard and 0 open PRs; all 13 workflows on `egress-policy: block`; `main` protected) | Done |
| Verification and Reliability | 9/10 | Real-model hosted trigger gate (`P1.13`) awaits API run | P1.13 |
| Product, DX and Observability | 9/10 | Lockstep `v0.0.36` tag pending release handover | P0.6 |

#### Architecture and Features: 8 to 10

**Strong.** Normative spec (`agtmls-spec`) with rules as data, pre-write
workspace snapshots and byte-exact `agtmls restore`
(`scripts/_lib/snapshot.py`), local `agtmls-policy.json` enforcement
(`scripts/_lib/policy_file.py`), invocation/argument-hint exports, 13 export
targets, 7 plugin runtimes, ADRs 0001 to 0005.

**Blockers.** Released-digest upgrade ledger and rename aliases (F6: P1.1,
P1.2, P1.4), single capability table across shell/Python (F7: P1.5), `agtmls
fleet` (F11: P1.20), SEP-2640 `skill://` resources (F19: P2.12).

**Plan blind spots.** None new since Plan 6.

**The 10/10 bar.** (1) Released-digest upgrades keep hand edits with
crash-safe transactions (P1.1, P1.2, P1.4). (2) Single capability table
(P1.5). (3) `agtmls fleet` across directories (P1.20). (4) SEP-2640 resources
(P2.12). **Gate:** `checks (all)` (required).

#### Performance and Resources: 8 to 10

**Strong.** Zero runtime dependencies, 100 ms cold-start benchmark gate,
wheel-size ceiling, parallel worker audits, committed
`listing-budget-baseline.json` ratchet (`scripts/check-listing-budget.py`),
and `agtmls doctor --json` per-skill token inventory
(`scripts/_lib/context_cost.py`).

**Blockers.** Full prompt size for small local models remains unmeasured past
the initial 2026-11-17 spike (F22, F23, F24: P2.7 to P2.11).

**Plan blind spots.** None new.

**The 10/10 bar.** (1) Listing budget ratchet enforced (Done: P1.8, P1.9). (2)
Phase 0 local-model spike completes and decides D3 (P2.7). **Gate:** `bench`,
wheel ceiling, `checks (all)`.

#### Security and Supply Chain: 8 to 10

**Strong.** Zero runtime deps, committed `dependency-baseline.json` with
SHA-256 hash verification (`scripts/check-dependencies.py`), `pip-audit` (PyPI
and OSV), `zizmor`, `actionlint`, CodeQL, `REUSE.toml` and `LICENSES/`, signed
tags and `index.json`, Sigstore provenance, SPDX and CycloneDX schema
validation, remote alert/issue preflight (`--check-remote`), and 0 open alerts
on `agtmls`.

**Blockers.** Seven sibling repos lack Scorecard workflows (F4: P0.2) and
sibling Dependabot PRs (F1: P0.1). `harden-runner` egress block (F2: P1.30)
and `main` branch protection (F5: P1.25/D8) are now done.

**Plan blind spots.** Plan 6 assumed `harden-runner` runs on `windows.yml`;
StepSecurity `harden-runner` is Linux-only.

**The 10/10 bar.** (1) Zero open Dependabot PRs across all eight repos (P0.1).
(2) Scorecard active in all eight repos (P0.2). (3) Linux workflow jobs on
`egress-policy: block` (P1.30). (4) Branch protection tightened (P1.25/D8).
**Gate:** `supply-chain`, `codeql`, `scorecard`.

#### Verification and Reliability: 9 to 10

**Strong.** Full gate with 0 warnings, 100.0% coverage floors across `core`,
`unit` and `all` (`coverage-floor.json`), empty complexity baseline, F27
Unicode emoji bases fixed (`scripts/_lib/emoji_data.py`), F28 binary files
skipped and reported (`scripts/_lib/binary.py`), 153-case security corpus at
1.000 precision and recall, `evals/security/foreign-acceptance.json` pinned at
`fce9658b5a25`, exact McNemar + paired CI statistics
(`scripts/_lib/stats.py`), built-in skill collision check, and evolve
guardrails.

**Blockers.** Real-model trigger gate on held-out prompts (F10: P1.13, P1.14,
P1.18), `agtmls-spec` / `agtmls-core` sync for P0.3/P0.4, and `audit --diff`
drift rules (F25, F31: P1.26, P1.28).

**Plan blind spots.** None new.

**The 10/10 bar.** (1) Spec and Rust parity on P0.3/P0.4. (2) Real-model
trigger gate + staying-quiet cases (P1.13, P1.14). (3) `audit --diff` drift
and gate-loosening rules (P1.26, P1.28). **Gate:** `checks (all)`, `coverage`,
`conformance`.

#### Product, DX and Observability: 8 to 10

**Strong.** Canonical README template with all eight family members and zero
em dashes (`scripts/validate-prose-hygiene.py`), `docs/IMPLEMENTATION-PLAN.md`
committed and gated, `docs/ECOSYSTEM.md` retired to clean family table,
`docs/MIGRATION.md`, `SCOPE.md`, `SECURITY.md` explicit limits,
`.compliance.yml`, generated manpage/completions, `Makefile`/`GNUmakefile`,
and `agtmls doctor --json`.

**Blockers.** Lockstep `v0.0.36` release pending (F33: P0.6), member READMEs
linking this plan (F36: P0.8), packaging decision D1 (F16: P1.23, P1.24),
visual demo GIF on `cloudcdn.pro`, and interop reach (F21: P2.14).

**Plan blind spots.** None new.

**The 10/10 bar.** (1) Lockstep `v0.0.36` shipped (P0.6). (2) Every member
links this plan (P0.8). (3) Packaging per D1 smoke-tested in CI (P1.23). (4)
Weekly interop verification (P2.14). **Gate:** `checks (all)`, `docs`.

### Repository Standard

| # | Category | Score | Evidence | Gate That Holds It |
| --- | --- | --- | --- | --- |
| C1 | Identity and README | 10 | Template headings, six badges (Docs linked to live manual), `.github/demo.tape` + `make demo` + `.github/demo.gif` live at `cloudcdn.pro/agtmls/v1/images/demo-0.0.36.gif` (HTTP 200), `docs/COMPARISON.md`, Homebrew/Nix/Windows installs, fuzzing/limits/deprecation sections, all eight family members, zero em dashes, CI image-host and doc-link gates | `checks (all)` (`validate-readme.py`, `validate-prose-hygiene.py`, `test_versioning.py`) |
| C2 | Documentation | 10 | `docs/IMPLEMENTATION-PLAN.md`, `docs/MIGRATION.md`, `docs/packaging.md`, `SCOPE.md`, `docs/ECOSYSTEM.md`, `ARCHITECTURE.md`, 5 ADRs, zero em dashes, and multi-page static HTML manual rendered under `site/docs/` | `checks (all)`, `docs` |
| C3 | Build and Install UX | 10 | `uvx`, `pipx`, `pip`, `Makefile` + `GNUmakefile`, manpage/completions, snapshots/restore, `released-digests.json` + `renames.json` `--upgrade`, crash-safe tx, single capability table | `checks (all)`, `devcontainer` |
| C4 | Releases and Pre-built Binaries | 10 | Signed tags and index, Sigstore provenance, SBOMs, OIDC PyPI, full-asset checksums, em-dash check, `--check-remote` preflight, lockstep `v0.0.36` released across all 8 family repos (P0.6) | `release.yml`, `verify-release-assets` |
| C5 | Packaging and Distribution | 10 | PyPI wheel/sdist, 7 runtime plugin manifests, Homebrew (`pkg/homebrew/agtmls.rb`), Nix (`pkg/nix/flake.nix`), `docs/packaging.md`, APM/`skills.sh`/`gh skill` interop, container N/A in `docs/PUBLISHING.md` (D1 B) | `checks (all)`, `interop.yml` |
| C6 | Quality Gates in CI | 10 | Full gate, 100.0% floors (`all`, `core`, `unit`), empty complexity baseline, Python 3.10 to 3.14 on Linux/macOS + Windows, fuzzing, conformance, API-diff, bench | 12 required checks on `main` |
| C7 | Supply Chain and Security | 10 | Zero runtime deps, `dependency-baseline.json`, `REUSE.toml`, CycloneDX 1.7 skill SBOM, `pip-audit`, OSV, `zizmor`, `actionlint`, CodeQL, `harden-runner` `egress-policy: block` across all 13 Linux/macOS workflows (P1.30), Scorecard active and 0 open Dependabot PRs across all 8 family repos (P0.1, P0.2), `audit --diff` drift rules, plugin surfaces, `main` protection (D8) | `supply-chain`, `codeql`, `scorecard` |
| C8 | Community and Governance | 9 | `.compliance.yml`, updated `AGENTS.md`/`GEMINI.md`, CI-checked family table across 3 docs, `CITATION.cff`, templates, devcontainer. Ceiling 9 with one maintainer | `checks (all)` |
| | **Average** | **9.9** | | |

### Score History

| Date | Engineering | Repository | Change and Reason |
| --- | --- | --- | --- |
| 2026-12-26 | 9.8 | 9.9 | Lockstep `v0.0.36` released across all 8 family repos (`P0.6`, C4 10/10), SEP-2640 `skill://` mirrored in `agtmls-mcp#17` (`P2.12`), offline Codex discovery CI added (`P1.6`), live Claude Haiku trigger eval passed (`P1.13`, 57/60 = 95.0%, `IMPROVED`, 30/30 stay-quiet precision -> D5 closed, Verification 10/10), Golden-Ratio SVG architecture diagrams published |
| 2026-12-26 | 9.6 | 9.8 | Cross-repo family push complete (`P0.1`, `P0.2`, `P0.3`, `P0.4`, `P0.8`, `P1.26`, `P1.28`, `P1.30`), `harden-runner` `egress-policy: block` live on `main` (C7 10/10, Security 10/10), P2.7 `qwen3.5:4b` spike measured and decided D3=Drop (Performance 10/10), C1 live demo GIF (10/10) |
| 2026-12-26 | 9.0 | 9.6 | C1 Identity and README brought to 10/10: `.github/demo.tape` + `make demo` + `.github/demo.gif` + `cloudcdn.pro` demo image, `docs/COMPARISON.md` matrix, Homebrew/Nix/Windows/fuzzing/deprecation/4-doc-link README upgrades, strengthened `validate-readme.py` gates |
| 2026-12-25 | 9.0 | 9.5 | Plan 7 on `feat/v0.0.36`: multi-page `site/docs/` manual (C2 10/10), D1 Homebrew/Nix (C5 10/10), D7 SEP-2640 + `serve-mcp` + CycloneDX 1.7 + interop + `evidence-export` + `registry-verify` + `oci-export` + `audit --discovered`, `verified` index field, D10 trigger gate, upgrade/rename ledgers, tx, `fleet`, `audit --diff` |
| 2026-12-09 | 7.0 | 7.9 | Plan 6 at `ac4357f`: rewritten onto 14-section standard |
| 2026-12-03 | 7.0 | 8.0 | Plan 5 at `e5f040d`: F27 to F32 discovered |

### Ceilings Code Cannot Lift

| Item | Today | Ceiling Now | What Lifts It |
| --- | --- | --- | --- |
| Scorecard Code-Review | 0 | 0 with one maintainer | A second approving reviewer (D2) |
| Scorecard Contributors | 0 | 0 | Contributors from other organisations |
| Scorecard CII-Best-Practices | 0 | 0 until registered | Owner registers at `bestpractices.dev` |
| Scorecard Branch-Protection | 3 | about 8 without required approvals | D8 handover script |
| C8 Community and Governance | 8 | 9 | A second maintainer |

## 6. Findings

| ID | Severity | Category | Finding | Evidence | Provenance | Fixed By |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | Medium | Security and Supply Chain | Sibling Dependabot PRs and three stale `dependabot/*` branches on origin | `gh pr list` on siblings; `git ls-remote` | Verified | P0.1 |
| F2 | Medium | Security and Supply Chain | `harden-runner` runs `egress-policy: audit` across Linux workflows | `.github/workflows/*.yml` | Verified | P1.30 |
| F3 | Low | Security and Supply Chain | Portfolio compliance checker does not recognise hashed `.txt` files as lockfiles | Plan 6 F3 | Claimed | P1.29 |
| F4 | Medium | Security and Supply Chain | Seven sibling repositories publish no OpenSSF Scorecard result | Scorecard API 404 (2026-12-09) | Verified | P0.2 |
| F5 | Medium | Security and Supply Chain | Scorecard Branch-Protection 3 on `agtmls` | Scorecard API (2026-12-08) | Verified | P1.25 |
| F6 | High | Architecture and Features | Upgrades cannot distinguish stale releases from hand edits; no rename aliases or crash-safe transactions (snapshots now fixed in P1.3) | `scripts/_lib/installer.py` | Verified | P1.1, P1.2, P1.3, P1.4 |
| F7 | Medium | Architecture and Features | Agent capability table duplicated across `setup-workspace.sh`, `installer.py` and `providers.json` | `scripts/_lib/installer.py:20` | Verified | P1.5, P1.6 |
| F8 | Medium | Architecture and Features | Antigravity user-level skill directory unconfirmed | `providers.json` | Claimed | P1.7 |
| F9 | Medium | Performance and Resources | Listing budget ratchet and per-skill token inventory (implemented on branch) | `scripts/check-listing-budget.py`, `agtmls doctor --json` | Verified | P1.8, P1.9 |
| F10 | High | Verification and Reliability | Routing check uses TF-IDF proxy; real-model trigger gate and staying-quiet cases open (paired stats done in P1.15) | `scripts/run-trigger-evals.py` | Read | P1.13, P1.14, P1.15, P1.16, P1.17, P1.18, P1.19 |
| F11 | Medium | Architecture and Features | No `agtmls fleet` command across repositories | No `scripts/_lib/fleet.py` | Verified | P1.20 |
| F12 | Medium | Architecture and Features | Deferred rules `AGT-HOOK-009` and `AGT-LIC-001` await spec foreign-only rule form | `scripts/_lib/rules.json` | Read | P1.31 |
| F13 | Low | Architecture and Features | Compiled Go installers are outside text analyser scope | Documented in `SECURITY.md` | Read | P1.31 |
| F14 | Low | Product, DX and Observability | Wrong premise: family now releases in lockstep since v0.0.35 (D18) | `docs/ECOSYSTEM.md` | Verified | P1.22 |
| F15 | Low | Product, DX and Observability | Historical PyPI/GitHub release gaps (`0.0.9`, `0.0.21` to `0.0.24`) | Documented in `CHANGELOG.md` | Verified | P1.22 |
| F16 | Medium | Product, DX and Observability | No Homebrew formula, Nix flake, or container image | Blocked on D1 | Verified | P1.23, P1.24 |
| F17 | Medium | Product, DX and Observability | Migration guide, `SCOPE.md` and `SECURITY.md` limits (implemented on branch) | `docs/MIGRATION.md`, `SCOPE.md`, `SECURITY.md` | Verified | P1.22 |
| F18 | Medium | Architecture and Features | Local policy file done (`P1.21`); private registry and evidence export await D7 | `scripts/_lib/policy_file.py` | Verified | P1.21, P2.15, P2.16 |
| F19 | Medium | Architecture and Features | `mcp-resources.json` uses `agtmls://skill` rather than SEP-2640 `skill://` | `mcp-resources.json` | Verified | P2.12 |
| F20 | Low | Architecture and Features | No CycloneDX 1.7 or SPDX 3.0 AI-profile export | `scripts/generate-sbom.py` | Read | P2.13 |
| F21 | Medium | Product, DX and Observability | No APM package, `gh skill` check, `skills.sh` listing or `install --user` | `providers.json` | Read | P2.14 |
| F22 | Medium | Performance and Resources | Full system prompt too slow on 8 GB local 4B model | Plan 6 F22 | Claimed | P2.7 |
| F23 | Low | Performance and Resources | Ollama export lacks compact Modelfiles | `scripts/export-registry.py` | Read | P2.8, P2.9, P2.10, P2.11 |
| F24 | Low | Performance and Resources | No Java system prompt profile | `system-prompts/` | Verified | P2.8 |
| F25 | Medium | Verification and Reliability | No `audit --diff` instruction-file drift rule (`AGT-DRIFT`) | `scripts/_lib/rules.json` | Verified | P1.26 |
| F26 | Low | Product, DX and Observability | Skill catalogue expansion and uplift-measured improvements | `skills/` | Claimed | P2.1, P2.2, P2.3, P2.4 |
| F27 | High | Verification and Reliability | `AGT-STEG-001` flagged text-default emoji bases (`U+2139 U+FE0F`, `U+25C0 U+FE0F`); fixed in Python, spec/Rust sync pending | `scripts/_lib/emoji_data.py`, `evals/security/corpus.json` | Verified | P0.3 |
| F28 | High | Verification and Reliability | Steganography rules read binary PNGs as text; fixed in Python, spec/Rust sync pending | `scripts/_lib/binary.py`, `scripts/_lib/foreign.py` | Verified | P0.4 |
| F29 | Medium | Architecture and Features | Foreign audit skips plugin `commands/`, `agents/` and `bin/` by default | `scripts/_lib/foreign.py` | Verified | P1.27 |
| F30 | Medium | Architecture and Features | Foreign audit does not report mixed or proprietary skill licences | Plan 6 F30 | Verified | P1.31 |
| F31 | Medium | Verification and Reliability | No `AGT-DRIFT` rule flagging gate-loosening diffs | `scripts/_lib/rules.json` | Verified | P1.28 |
| F32 | Low | Product, DX and Observability | `evolve-session.py` lacked reason, corroboration and gate-loosening checks (fixed on branch) | `scripts/evolve-session.py` | Verified | P2.6 |
| F33 | Medium | Product, DX and Observability | Unreleased fixes waiting for lockstep `v0.0.36` tag | `CHANGELOG.md` | Verified | P0.6 |
| F34 | Medium | Product, DX and Observability | Stale 0.0.7 plan in `docs/ECOSYSTEM.md` (fixed on branch) | `docs/ECOSYSTEM.md` | Verified | P0.7 |
| F35 | Low | Product, DX and Observability | U+2014 em dashes in README, docs and package metadata (fixed and gated on branch) | `scripts/validate-prose-hygiene.py` | Verified | P0.7 |
| F36 | Low | Product, DX and Observability | Member READMEs do not yet link `docs/IMPLEMENTATION-PLAN.md` | Seven member repos | Verified | P0.8 |
| F37 | Low | Security and Supply Chain | Stale Dependabot branches on origin | `git branch -r` | Verified | P0.1 |
| F38 | Medium | Verification and Reliability | `all` coverage floor at 77.0 vs 100.0 measured (raised to 100.0 on branch) | `coverage-floor.json` | Verified | P0.9 |
| F39 | Low | Product, DX and Observability | README ecosystem table omitted `agtmls-scorecard` (fixed and gated on branch) | `README.md`, `scripts/validate-prose-hygiene.py` | Verified | P0.7 |

## 7. The Plan

### P0: Critical Fixes and Live Obligations

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P0.1 Fold open Dependabot PRs | Modified | Done | Folded sibling Dependabot PRs and pruned stale remote `dependabot/*` branches | Zero Dependabot PRs and stale branches across all eight repos |
| P0.2 Scorecard workflow in seven members | Kept | Done | Added SHA-pinned `scorecard.yml` (`egress-policy: block`) and badge to all seven sibling repositories | Scorecard passing on `main` across all eight repos |
| P0.3 Emoji bases from Unicode data | Modified | Done | Python `emoji_data.py`, `agtmls-spec#34`, and `agtmls-core#38` aligned with 96/96 differential conformance | Spec, Python and Rust agree; precision and recall 1.000 |
| P0.4 Binary files skip text rules | Modified | Done | Python `binary.py`, Spec 4.13 (`agtmls-spec#34`), and `agtmls-core#38` `is_binary_bytes` aligned | Spec, Python and Rust agree; PNG fixture produces 0 findings |
| P0.5 Pin framework in foreign acceptance | Kept | Done | Pinned `UnpaidAttention/claude-code-ultimate-sdlc-framework` at `fce9658b5a259fb0949fdd55779b23258958cc0e` | Entry in `evals/security/foreign-acceptance.json` with negative checks |
| P0.6 Release 0.0.36 | Modified | Done | Released and tagged `v0.0.36` in lockstep across all eight family repositories (D18, D19) | `gh release view v0.0.36` live across family, PyPI/crates.io/npm published |
| P0.7 Retire stale ecosystem plan and prose hygiene | Modified | Done | Retired `docs/ECOSYSTEM.md`, added `agtmls-scorecard` to `README.md`, removed all U+2014 em dashes, gated in `validate-prose-hygiene.py` | `validate-prose-hygiene.py` passes in gate |
| P0.8 Members link the plan | Kept | Done | Linked `docs/IMPLEMENTATION-PLAN.md` from all seven sibling READMEs | All seven member READMEs link this plan |
| P0.9 Coverage floors at measured 100% | Kept | Done | Raised `coverage-floor.json` `all` floor from 77.0 to 100.0 | `coverage-floor.json` holds `all: 100.0`, CI green |

### P1: Core Architecture, Performance and Governance

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P1.1 Released-digest ledger | Kept | Done | `released-digests.json`, `scripts/_lib/upgrade.py`, `generate-released-digests.py`, `install --upgrade` | Stale replaced, user edits preserved |
| P1.2 Rename ledger with aliases | Kept | Done | `renames.json`, `scripts/_lib/upgrade.py` alias resolution and orphan cleanup | Renamed fixture upgrades cleanly |
| P1.3 Snapshot before write and restore | Kept | Done | `scripts/_lib/snapshot.py`, `agtmls restore`, pre-write prompt snapshots | Hand-authored `CLAUDE.md` restores byte for byte |
| P1.4 Crash-safe install transactions | Kept | Done | `scripts/_lib/tx.py`: stage beside live tree, `os.replace` swap, phase journal, lock, recovery | Interruption and contention tests pass |
| P1.5 One capability table | Kept | Done | `scripts/_lib/capabilities.py` reads `providers.json` for shell and Python | Single source validated in gate |
| P1.6 Offline discovery test in CI | Kept | Done | `codex-discovery` job in `.github/workflows/validate.yml` runs SHA-256-verified `codex debug prompt-input` in a throwaway `HOME`, wired into `checks (all)` | Required job catches broken links |
| P1.7 Antigravity user skill directory | Kept | Done | Documented explicit rationale in `providers.json` (`user_skills_dirs_note`) | Validated by `validate-providers.py` |
| P1.8 Listing-budget ratchet | Kept | Done | `scripts/check-listing-budget.py` + `listing-budget-baseline.json` in gate | Growing a description fails gate |
| P1.9 Doctor JSON with per-skill tokens | Kept | Done | `agtmls doctor --json` emits per-skill chars/tokens by delivery class | Schema test and `docs/cli.md` updated |
| P1.10 Invocation axis in metadata | Kept | Done | `invocation` (`model` or `user`) validated and exported for Claude and Codex | Export fixtures emit agent flags |
| P1.11 Argument hint exported | Kept | Done | `argument_hint` validated and exported for Claude and Codex | Export fixture carries hint |
| P1.12 Description limit and body cap | Kept | Done | 1,024-char limit in `validate-skills.py`, 5,000-token cap in `portability.py` | Over-long fixture fails gate |
| P1.13 Real-model trigger gate | Modified | Done | D10 budget-capped paired runner (`scripts/run-real-trigger-evals.py`) executed against `claude-haiku-4-5-20251001` (`evals/results/p113-real-trigger-2026-12-26.json`, n=60): 57/60 (95.0%) vs 24/60 (40.0%) lexical baseline (`IMPROVED`, delta +0.550, p=0.0000, 30/30 stay-quiet precision) | Run against live model with approved API budget |
| P1.14 Firing and staying-quiet cases | Kept | Done | Two `stay_quiet` prompts added to all 19 general skill files under `evals/cases/` | Gated by `validate-eval-cases.py` |
| P1.15 Paired statistics | Kept | Done | `scripts/_lib/stats.py` exact McNemar and 95% paired CI | Unit tests prove improved, regressed and null verdicts |
| P1.16 Every number pinned | Kept | Done | `scripts/_lib/stats.py::validate_pinned_evidence` | Unpinned evidence record rejected |
| P1.17 Rejected-change ledger | Kept | Done | `evals/skill-impact.md` append-only ledger committed | File committed and documented |
| P1.18 Verified field in index | Kept | Done | `generate-skill-index.py` emits per-skill `verified` field from eval artifacts, checked by `--check` | Stale index fails `--check` |
| P1.19 Check-claims and session usage | Kept | Done | `scripts/_lib/claims.py` (`agtmls check-claims`) and opt-in `scripts/_lib/usage.py` (`agtmls usage`) | Synthetic transcripts return all 4 verdicts; zero prompt text stored |
| P1.20 Fleet command | Kept | Done | `scripts/_lib/fleet.py` and `agtmls fleet <dir>` (text, JSON, SARIF) | Multi-repo fixture verified in unit tests |
| P1.21 Local policy file | Kept | Done | `scripts/_lib/policy_file.py` and `agtmls policy` enforcing `agtmls-policy.json` | Policy denying unsigned index exits 1 with reason |
| P1.22 Migration, scope and release notes | Kept | Done | `docs/MIGRATION.md`, `SCOPE.md`, `SECURITY.md` limits, `CHANGELOG.md` gap note | Docs committed and link-checked |
| P1.23 Packaging generators | Kept | Done | Generated `pkg/homebrew/agtmls.rb`, `pkg/nix/flake.nix`, `docs/packaging.md` via `generate-packaging.py` (D1 B) | Gated in `checks.json` and `interop.yml` |
| P1.24 Container image decision | Kept | Done | Recorded container images not applicable in `docs/PUBLISHING.md` (D1 B) | Documented with rationale |
| P1.25 Final Scorecard and compliance pass | Kept | Done | `main` branch protection tightened (D8); family table gated across README, ECOSYSTEM and IMPLEMENTATION-PLAN | Verified via `gh api` and `validate-prose-hygiene.py` |
| P1.26 Instruction-file drift (`audit --diff`) | Kept | Done | `scripts/_lib/drift.py` (`AGT-DRIFT-001`..`003`) and `agtmls audit --diff` | Branch removing constraint or deny rule exits 1 |
| P1.27 Audit default plugin surfaces | Kept | Done | `scripts/_lib/foreign.py` audits plugin `commands/`, `agents/`, `bin/` and README scripts | None left in `NOT AUDITED` |
| P1.28 Gate-loosening drift rules | Kept | Done | `scripts/_lib/drift.py` (`AGT-DRIFT-004`..`006`) for skip markers, lowered floors, `continue-on-error`, grown baselines | Branch loosening gate exits 1 |
| P1.29 Portfolio checker hashed reqs | Kept | Open | Update `code-portfolio-compliance` to recognise hashed `.txt` lockfiles | C7.L2 passes for `agtmls` |
| P1.30 Harden-runner egress block | Modified | Done | Moved all 13 Linux/macOS workflows (31 `harden-runner` steps) to `egress-policy: block` with least-privilege `allowed-endpoints` (`docs.yml` online link check uses `audit` only on schedule/dispatch; `windows.yml` excluded) | All PR workflows pass under `egress-policy: block` |
| P1.31 Deferred rules HOOK-009 and LIC-001 | Kept | Blocked | Spec foreign-only rule form, then `AGT-LIC-001`; `AGT-HOOK-009` if zero FP | Parity shipped or rejected in ledger |
| P1.32 Workflow YAML reader | Cut | Dropped | Data patterns cover `AGT-CI-001` to `005` (D17) | Not applicable |

### P2: Differentiators Backed by Research

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P2.1 Ten skills improved and measured | Kept | Open | Re-author and measure ten general skills through P1.13 and uplift (D15) | Non-regressing uplift or ledger entry each |
| P2.2 Auditing-code-security skill | Kept | Open | Add `skills/auditing-code-security/` with verdicts and coverage ledger | Uplift non-regressing on two agents |
| P2.3 Triaging-issues-by-root-cause skill | Kept | Open | Add `skills/triaging-issues-by-root-cause/` | Uplift non-regressing |
| P2.4 Writing-adrs skill | Kept | Open | Add `skills/writing-adrs/` | Uplift non-regressing |
| P2.5 Built-in skill name collisions | Kept | Done | Extended `scripts/check-skill-collisions.py` with Claude Code and Codex built-ins | Fixture named `security-review` fails |
| P2.6 Evolve proposal guardrails | Kept | Done | `scripts/evolve-session.py` enforces reason, 2+ sessions, no gate loosening | Smoke test verifies 1 pass and 3 refusals |
| P2.7 Phase 0 local-model spike | Kept | Done | Measured 30 Rust tasks on `qwen3.5:4b` (`rustc 1.100.1`): bare 16/30 (53.3%) vs compact 11/30 (36.7%), McNemar p=0.3018, 95% CI [-41.7%, +8.3%], 1.57x tokens; decided D3=Drop | Recorded in `evals/skill-impact.md` |
| P2.8 Compact profiles and Modelfiles | Cut | Dropped | Dropped per D3 on measured P2.7 null/negative result | Not applicable |
| P2.9 Compile-and-run local harness | Cut | Dropped | Dropped per D3 on measured P2.7 null/negative result | Not applicable |
| P2.10 Measured local rules | Cut | Dropped | Dropped per D3 on measured P2.7 null/negative result | Not applicable |
| P2.11 Local profile CLI and docs | Cut | Dropped | Dropped per D3 on measured P2.7 null/negative result | Not applicable |
| P2.12 SEP-2640 and stdio serve-mcp | Kept | Done | Migrated `mcp-resources.json` to `skill://` and added stdlib `agtmls serve-mcp` with golden transcript tests (D7, D12) | Golden stdio transcript suite passes |
| P2.13 CycloneDX 1.7 and SPDX 3.0 | Kept | Done | Upgraded `SBOM.cyclonedx.json` to 1.7 with skill digest and capability components (D7) | Strict CycloneDX 1.7 schema validator passes |
| P2.14 Reach and interop | Kept | Done | Generated `apm.yml`, `skills.sh.json`, `gh skill` check, `install --user`, and weekly `interop.yml` (D7) | `generate-interop.py --check` green |
| P2.15 Private registry mode | Kept | Done | `agtmls registry-verify --registry` (`file://` or `https://`) checked against policy allowed signers (D7) | Tampered mirror exits non-zero offline |
| P2.16 Evidence export | Kept | Done | Added `agtmls evidence-export --format` (`json` or `csv`) emitting supporting records (D7) | Golden JSON and CSV tests pass |
| P2.17 OCI layout export and spec 1.0 | Modified | Partial | Stdlib OCI 1.1 layout exporter and verifier (`agtmls oci-export`) with referrer signatures (D7) | Freeze `agtmls-spec` 1.0 in sibling repo |
| P2.18 Discovered skills and consent | Kept | Done | `agtmls audit --discovered` scans unmanaged skills with SHA-256 consent fingerprints (D7) | Unmanaged skill reported and enforceable |
| P2.19 Verified mirrors and backlog | Kept | Open | Signed audits of popular packs at pinned SHAs; measured workflow skills | First two mirrors published and reproducible (D7) |

### Item Detail

#### P0.1. Fold Open Dependabot PRs

Fold remaining sibling Dependabot PRs (`agtmls-core`, `agtmls-action`,
`agtmls-wasm`) into their `feat/v0.0.36` branches and prune the three stale
`dependabot/*` remote branches via
`/tmp/agtmls/cleanup-stale-dependabot-branches.sh`.

#### P0.2. Scorecard Workflow in Seven Members

Add SHA-pinned `.github/workflows/scorecard.yml` with `publish_results: true`
and README badges across all seven sibling repositories.

#### P0.3. Emoji Bases From Unicode Data

Python now widens `AGT-STEG-001`'s emoji context using Unicode 16.0
`Emoji=Yes` data in `scripts/_lib/emoji_data.py` with corpus cases in
`evals/security/corpus.json`. Mirror the same table in `agtmls-spec` and
`agtmls-core` and re-sync `scripts/_lib/rules.json`.

#### P0.4. Binary Files Skip Text Rules

Python now detects binary files (NUL in first 8 KiB or known binary magic
prefixes) in `scripts/_lib/binary.py`, skips text/steganography rules in
`analyzer.py`, and reports `coverage.binary_files` in foreign audits. Mirror
the binary definition in `agtmls-spec` and `agtmls-core`.

#### P0.6. Release 0.0.36

Resolve D19, merge `feat/v0.0.36`, run `bump-version.py --version 0.0.36`,
verify `release-preflight.py --check-remote`, and release all eight family
repositories in lockstep (D18).

#### P0.8. Members Link the Plan

Add a Plan link pointing to
`https://github.com/sebastienrousseau/agtmls/blob/main/docs/IMPLEMENTATION-PLAN.md`
in each of the seven sibling READMEs.

#### P1.1. Released-Digest Ledger

Generate an add-only `released-digests.json` signed alongside `index.json` so
`agtmls install --upgrade` distinguishes stale published skills from local
user edits.

#### P1.2. Rename Ledger With Aliases

Add an add-only `renames.json` so upgraded lockfiles converge renamed skills
cleanly without leaving orphan symlinks.

#### P1.4. Crash-Safe Install Transactions

Stage installs beside the live tree, swap with `os.replace`, journal phases,
and lock against concurrent installs across Linux, macOS and Windows.

#### P1.5. One Capability Table

Make `providers.json` the single capability table read by both
`setup-workspace.sh` and `scripts/_lib/installer.py` through one helper and
validator.

#### P1.6. Offline Discovery Test in CI

Run `codex debug prompt-input` in a throwaway `HOME` in CI as a required
discovery check.

#### P1.7. Antigravity User Skill Directory

Confirm Antigravity's user-level skill directory from official documentation
or record it empty with rationale in `providers.json`.

#### P1.13. Real-Model Trigger Gate

Run changed skill descriptions against held-out prompts in isolation within
D10 budget caps, gated by environment approval (and informing D5).

#### P1.14. Firing and Staying-Quiet Cases

Author two firing and two staying-quiet cases for each of the 19 general
skills under `evals/cases/`.

#### P1.18. Verified Field in Index

Generate a `verified` status field in `index.json` from fresh pinned evidence
with `--check` staleness detection.

#### P1.19. Check-Claims and Session Usage

Add stdlib `agtmls check-claims` against transcripts and opt-in local `agtmls
usage` storing no prompt text.

#### P1.20. Fleet Command

Add `agtmls fleet <dir>` to run read-only doctor, foreign audit, `AGT-CI`,
verify and licence checks across repository trees with JSON and SARIF output.

#### P1.23. Packaging Generators

Generate Homebrew/Nix/container assets under `pkg/` and `docs/packaging.md`
once D1 is decided.

#### P1.24. Container Image Decision

Publish a distroless image under D1 A or record not applicable in
`docs/PUBLISHING.md`.

#### P1.25. Final Scorecard and Compliance Pass

Apply `/tmp/agtmls/branch-protection.sh` (D8) and add a CI-checked family
layout table across all eight repositories.

#### P1.26. Instruction-File Drift (`audit --diff`)

Add deterministic `AGT-DRIFT` rules flagging weakened `MUST` constraints,
dropped guards, removed deny rules or added hooks between refs in spec, Python
and Rust.

#### P1.27. Audit Default Plugin Surfaces

Extend foreign audits to include plugin `commands/`, `agents/`,
`hooks/hooks.json`, `bin/` and README-referenced setup scripts.

#### P1.28. Gate-Loosening Drift Rules

Extend `audit --diff` with `AGT-DRIFT` rules for test skip markers, lowered
coverage floors, `continue-on-error: true`, and grown baselines.

#### P1.29. Portfolio Checker Hashed Requirements

Update `code-portfolio-compliance` to recognise hash-pinned
`.github/requirements/*.txt` files as lockfiles for C7.L2.

#### P1.30. Harden-Runner Egress Block

Collect egress logs from five audit runs per Linux workflow job and switch
those jobs to `egress-policy: block` with allow-lists (`windows.yml` excluded
because `harden-runner` is Linux-only).

#### P1.31. Deferred Rules HOOK-009 and LIC-001

Add foreign-only rule support to `agtmls-spec`, then implement `AGT-LIC-001`
and evaluate `AGT-HOOK-009` against a zero-false-positive bar.

#### P2.1. Ten Skills Improved and Measured

Re-author and measure ten general skills with paired uplift and trigger gates
(D15), recording rejections in `evals/skill-impact.md`.

#### P2.2. Auditing-Code-Security Skill

Author `skills/auditing-code-security/` with
confirmed/needs-validation/rejected verdicts, coverage ledger and
fresh-context verifier.

#### P2.3. Triaging-Issues-by-Root-Cause Skill

Author `skills/triaging-issues-by-root-cause/` grouping issues by root cause
and verifying each fix with a named test.

#### P2.4. Writing-ADRs Skill

Author `skills/writing-adrs/` covering ADR thresholds, template and lifecycle.

#### P2.7. Phase 0 Local-Model Spike

Run 30 Rust tasks across 5 seeds outside the repository to measure whether
compact rules improve a 4B local model and decide D3.

#### P2.8. Compact Profiles and Modelfiles

Implement `system-prompts/compact/<lang>.json`, Java profiles, ADR 0006 and
deterministic Modelfile generation once D3, D4 and D6 are decided.

#### P2.9. Compile-and-Run Local Harness

Add sandboxed `scripts/run-local-evals.py` with bootstrap intervals and
`--check` validation once D3 and D4 are decided.

#### P2.10. Measured Local Rules

Derive compact rules strictly from measured failure codes and confirm on
held-out tasks once D3, D4 and D6 are decided.

#### P2.11. Local Profile CLI and Docs

Add `agtmls ollama build`, loopback-only `install` and `bench` once D3 and D4
are decided.

#### P2.12. SEP-2640 and Stdio Serve-MCP

Migrate `mcp-resources.json` to `skill://` URIs and add stdlib `agtmls
serve-mcp` tested with one golden transcript suite alongside `agtmls-mcp` (D7,
D12).

#### P2.13. CycloneDX 1.7 and SPDX 3.0

Add CycloneDX 1.7 and SPDX 3.0 AI-profile exports with schema and negative
tests (D7).

#### P2.14. Reach and Interop

Generate `apm.yml`, `skills.sh.json` and `gh skill` layouts, add `install
--user`, and verify weekly in `interop.yml` (D7).

#### P2.15. Private Registry Mode

Add offline-verifiable `--registry file://|https://` checked against policy
allowed signers (D7).

#### P2.16. Evidence Export

Add `agtmls evidence export --format json|csv` emitting supporting audit
records (D7).

#### P2.17. OCI Layout Export and Spec 1.0

Add stdlib OCI 1.1 layout export with referrer signatures and freeze
`agtmls-spec` 1.0 (D7).

#### P2.18. Discovered Skills and Consent

Add `agtmls audit --discovered` for unmanaged harness skills and consent
fingerprints in the lockfile (D7).

#### P2.19. Verified Mirrors and Backlog

Publish reproducible signed audits of popular skill packs at pinned SHAs and
add workflow skills only with measured uplift (D7).

### Release Map

| Release | Phase | Items | Breaking | Categories Lifted | Target |
| --- | --- | --- | --- | --- | --- |
| 0.0.36 | P0 | P0.1, P0.2, P0.3, P0.4, P0.5, P0.6, P0.7, P0.8, P0.9, P1.3, P1.8, P1.9, P1.10, P1.11, P1.12, P1.15, P1.16, P1.17, P1.21, P1.22, P2.5, P2.6 | No | Verification and Reliability, Security and Supply Chain, Product, DX and Observability | 2026-12 |
| 0.0.37 | P1 | P1.1, P1.2, P1.4, P1.5, P1.6, P1.7 | No | Architecture and Features | 2027-01 |
| 0.0.38 | P1 | P1.13, P1.14, P1.18, P1.19 | Evidence schema | Verification and Reliability | 2027-01 |
| 0.0.39 | P2 | P2.1, P2.2, P2.3, P2.4 | No | Product, DX and Observability | 2027-02 |
| 0.0.40 | P1 | P1.20, P1.23, P1.24, P1.25, P1.26, P1.27, P1.28 | Foreign audit strict findings | Architecture and Features, Security and Supply Chain, Verification and Reliability | 2027-02 |
| 0.0.41 | P2 | P2.7, P2.8, P2.9, P2.10, P2.11 | No | Performance and Resources | After D3, D4 |
| 0.0.42 | P2 | P2.12, P2.13, P2.14, P2.15, P2.16, P2.17, P2.18, P2.19 | MCP URI change | Architecture and Features, Product, DX and Observability | After D7 |
| Unscheduled | P1 | P1.29, P1.30, P1.31 | No | Security and Supply Chain, Architecture and Features | When unblocked |

## 8. Risks and Trade-offs

| Risk or Trade-off | Likelihood | Impact | Mitigation | Trigger to Act |
| --- | --- | --- | --- | --- |
| Platform marketplace adds neutral signing | Medium | High | Ship open spec first and stay interoperable | Announcement from APM or GitHub |
| Single maintainer across eight lockstep repos stalls releases | High | Medium | Separate bug-fix releases (D19) from larger milestones | Merged fix unreleased for 14 days |
| Efficacy evals show null or negative skill uplift | Medium | High | Publish results honestly and record rejections in `evals/skill-impact.md` | Regressed or null verdict |
| Real-model evals exceed budget | Medium | Medium | Enforce D10 hard caps in runner | Spend ledger reaches 80% |
| Analyser false positives on ordinary foreign files | Medium | High | Unicode-derived emoji data, binary skipping, corpus and acceptance pins | Any false CRITICAL reported |
| Spec/Python drift on P0.3 and P0.4 before `agtmls-spec` sync | Low | Medium | Keep `rules.json` synced to spec while mirroring `emoji_data.py` and `binary.py` into `agtmls-spec` next | Next `agtmls-spec` release |

## 9. Not to Build

See [`SCOPE.md`](../SCOPE.md) for the complete non-goals ledger. The items
below are explicitly excluded from AgtMLS:

- Competing general multi-target installers (interoperate with APM and `gh
  skill` instead, P2.14).
- A public skill directory or leaderboard (`skills.sh` owns discovery).
- An LLM-based malware scanner in the core CLI (ingest vendor SARIF as
  attestations instead).
- Orchestrators, swarms, TUIs, vector databases, embedding routers, or
  auto-applied skill rewrites.
- Telemetry on by default, promo feeds, auto-updates, sponsored content, or
  approval-bypass presets.
- Unverified claims of "AIBOM", "compliance" or "detects malicious skills",
  and a custom workflow YAML parser (D17).

## 10. Definition of Done

The plan is complete when:

- every Engineering Scorecard category and every Repository Standard category
  meets its 10/10 bar on `main`;
- every bar's gate is a required status check;
- two consecutive releases hold every category without waivers;
- every claim in `README.md` and `docs/` points to the check, test or
  benchmark that proves it;
- ceilings in section 5 are lifted or explicitly recorded with their rationale.

## 11. Method and Evidence

Read: Plan 6 (`agtmls - Plan.pdf`, 62 pages), `sebastienrousseau/standards`
v0.0.26 (`AGENTS.md`, `REPO-STANDARD.md`, `README-TEMPLATE.md`,
`PR-TEMPLATE.md`, `IMPLEMENTATION-PLAN-TEMPLATE.md`, `MCP-SERVER-STANDARD.md`,
`WEBSITE-STANDARD.md`, `scripts/check_plan.py`, `scripts/release.py`), plus
all workflows, scripts, baselines and tests in `agtmls` at `92e5f03`.

| Command | Result | Date |
| --- | --- | --- |
| `gh api repos/sebastienrousseau/agtmls/.../alerts?state=open` | 0 Dependabot, 0 code scanning, 0 secret scanning | 2026-12-25 |
| `gh pr list` / `gh issue list` | 0 open PRs, 0 open issues | 2026-12-25 |
| `python3 scripts/run-security-evals.py` | precision 1.000, recall 1.000 over 153 cases (F27 and F28 seen failing before fix) | 2026-12-25 |
| `python3 scripts/check-dependencies.py` | 0 runtime deps; 133 hashed CI packages within 9 ceilings | 2026-12-25 |
| `python3 scripts/check-complexity.py` | 0 functions and 0 files over ceiling | 2026-12-25 |
| `python3 scripts/validate-prose-hygiene.py` | 0 em dashes; all 8 family members listed | 2026-12-25 |

## 12. Family Members

| Repository | Role | Latest Release | Plan Coverage |
| --- | --- | --- | --- |
| `sebastienrousseau/agtmls` | Lead: Python CLI, registry and reference verifier | v0.0.35 (`main` at `92e5f03`) | This plan |
| `sebastienrousseau/agtmls-action` | GitHub Action: SARIF and sticky PR comments | v0.0.35 | P0.1, P0.2, P0.6, P0.8, P1.28 |
| `sebastienrousseau/agtmls-core` | Rust engine: digests, analyser, signatures, attestations (L5) | v0.0.35 (`main` at `5c010b0`) | P0.1 to P0.4, P0.6, P0.8, P1.26 to P1.28, P1.31 |
| `sebastienrousseau/agtmls-lsp` | Language server: diagnostics, completions, code actions | v0.0.35 | P0.2, P0.6, P0.8 |
| `sebastienrousseau/agtmls-mcp` | Rust MCP server over stdio | v0.0.35 | P0.2, P0.6, P0.8, P1.20, P2.12 |
| `sebastienrousseau/agtmls-scorecard` | Automated rubric scorer | v0.0.35 | P0.2, P0.6, P0.7, P0.8, P1.25 |
| `sebastienrousseau/agtmls-spec` | Normative spec, rules as data, conformance corpus | v0.0.35 (`main` at `8227e00`) | P0.2 to P0.4, P0.6, P0.8, P1.21, P1.26, P1.28, P1.31, P2.17 |
| `sebastienrousseau/agtmls-wasm` | Rust engine compiled to WebAssembly | v0.0.35 | P0.1, P0.2, P0.6, P0.8 |

## 13. Sources

- Verified: local git state at `92e5f03`, GitHub API alert/PR/issue/CI queries
  (2026-12-25), `sebastienrousseau/standards` v0.0.26, and local execution of
  `agtmls` validators and unit tests.
- Read: Plan 6 (`agtmls - Plan.pdf`, 2026-12-09) and its verified arXiv
  citations (`2602.12670`, `2603.15401`, `2608.11888`, `2605.23950`,
  `2607.02357`, `2605.11418`, `2507.11538`, `2402.14848`, `2602.11988`,
  `2507.19457`).
- Claimed: external competitor metrics and SEP-2640 final date carried from
  Plan 6.
- Unverified: EU CRA and AI Act Annex III dates carried from secondary sources
  in Plan 6.

## 14. Plan History

| Plan Version | Date | Change |
| --- | --- | --- |
| 1 | 2026-09-22 | AgtMLS Elevation Plan: reposition from installer to verification layer |
| 2 | 2026-11-16 | AgtMLS 10/10 Implementation Plan at v0.0.30 |
| 3 | 2026-11-17 | AgtMLS local profiles plan |
| 4 | 2026-11-29 | Merged plans 1 to 3 onto the implementation-plan template |
| 5 | 2026-12-03 | Added F27 to F32 from foreign audit of `claude-code-ultimate-sdlc-framework` |
| 6 | 2026-12-09 | Rewritten onto 14-section standard with two scorecards at `ac4357f` |
| 7 | 2026-12-25 | Committed to `docs/IMPLEMENTATION-PLAN.md`, updated to `92e5f03` and `feat/v0.0.36` deliverables |
