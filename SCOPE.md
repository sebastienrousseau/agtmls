<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Scope and Non-Goals

What AgtMLS builds, what it deliberately excludes, and why. Decisions recorded
here match [`docs/IMPLEMENTATION-PLAN.md`](docs/IMPLEMENTATION-PLAN.md) section 9.

## In scope

- Content-addressed skill registry with per-skill SHA-256 digests, signed
  `index.json` (`ALLOWED_SIGNERS`), per-skill in-toto attestations, and a
  signed advisory feed.
- Stdlib-only, offline, deterministic Python CLI (`agtmls`) with zero runtime
  dependencies and zero default telemetry.
- Static security analysis (`AGT-*` rules defined as data in `agtmls-spec`),
  policy honesty checks, capability-escalation checks, and local policy
  enforcement (`agtmls-policy.json`).
- Pre-write workspace snapshots and byte-exact restore (`agtmls restore`),
  lockfile verification (`agtmls verify`), and always-loaded listing budgets.
- Reproducible release artifacts, SPDX 2.3 and CycloneDX 1.6 SBOMs, Sigstore
  build provenance, and PEP 740 PyPI attestations.

## Deliberately out of scope

- **General multi-target installer competing with APM or `gh skill`**:
  interoperate with those installers rather than competing on agent count.
- **Public skill directory or leaderboard**: `skills.sh` owns discovery; AgtMLS
  is a verification and integrity layer.
- **LLM-based malware scanner in the core**: breaks the stdlib, offline, and
  deterministic invariants. Ingest third-party SARIF as attestations instead.
- **Runtime sandboxing or detonation in the core CLI**: declarative files do
  not isolate agent execution; detonation remains a separate paid or external
  control.
- **Orchestrators, swarms, TUIs, vector databases, embedding routers, or
  automatic skill rewriting**: proposals are corroborated, redacted, and always
  require human review.
- **Telemetry on by default, promo feeds, auto-updates, sponsored content, or
  presets disabling user approvals**.
- **Unverified claims**: never claim "AIBOM", "regulatory compliance", or
  unbounded malware detection. Emit supporting evidence and state heuristic
  limits clearly in [`SECURITY.md`](SECURITY.md).
- **Workflow YAML parser for CI rules**: `AGT-CI-001` through `AGT-CI-005`
  remain deterministic data patterns (decision D17).
