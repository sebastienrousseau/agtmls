<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# AgtMLS Ecosystem

The AgtMLS family consists of eight repositories that release in lockstep at one
version (decision D18). The single family roadmap and audit scorecard live in
[`docs/IMPLEMENTATION-PLAN.md`](IMPLEMENTATION-PLAN.md); architectural details
live in [`docs/ARCHITECTURE.md`](ARCHITECTURE.md).

## Family repositories

| Repository | Role | Release Model | Language |
| :--- | :--- | :--- | :--- |
| [`agtmls`](https://github.com/sebastienrousseau/agtmls) | Lead repository: content-addressed skill registry, CLI and reference verifier | Lockstep | Python (stdlib only) |
| [`agtmls-action`](https://github.com/sebastienrousseau/agtmls-action) | GitHub Action auditing skills and workflows with SARIF output and sticky PR comments | Lockstep | TypeScript / Composite |
| [`agtmls-core`](https://github.com/sebastienrousseau/agtmls-core) | Rust engine: digests, rule evaluator, index signatures, attestations (spec level L5) | Lockstep | Rust |
| [`agtmls-lsp`](https://github.com/sebastienrousseau/agtmls-lsp) | Language server: live diagnostics, frontmatter completion and capability-narrowing actions | Lockstep | Rust |
| [`agtmls-mcp`](https://github.com/sebastienrousseau/agtmls-mcp) | Model Context Protocol server over stdio: search, inspect, audit and verify | Lockstep | Rust |
| [`agtmls-scorecard`](https://github.com/sebastienrousseau/agtmls-scorecard) | Automated rubric scorer evaluating repositories against [`docs/SCORECARD.md`](SCORECARD.md) | Lockstep | Rust |
| [`agtmls-spec`](https://github.com/sebastienrousseau/agtmls-spec) | Normative specification, rules as data (`AGT-*.toml`), schemas and conformance corpus (L1 to L5) | Lockstep | Specification / TOML |
| [`agtmls-wasm`](https://github.com/sebastienrousseau/agtmls-wasm) | `@sebastienrousseau/agtmls-wasm`: Rust engine compiled to WebAssembly for Node and browsers | Lockstep | Rust / WebAssembly |

## Family architecture

Every engine in the family consumes the normative rules and schemas from
`agtmls-spec`. The Python registry and Rust engine implement the same L1 to L5
conformance vectors, feeding downstream editor, CI, MCP and WebAssembly tools.

<!-- markdownlint-disable-next-line MD013 -->
![AgtMLS Eight-Repository Lockstep Ecosystem](https://cloudcdn.pro/agtmls/v1/images/ecosystem-architecture-v1.svg)

Source vector:
[`docs/diagrams/ecosystem-architecture.svg`](diagrams/ecosystem-architecture.svg).

## Versioning policy

Every member advances by `0.0.1` together on its `feat/v<next>` branch, clears
its hygiene checks (`AGENTS.md` section 0), updates sibling version pins, and
tags `v<next>` in lockstep. The rubric every member targets is defined in
[`docs/SCORECARD.md`](SCORECARD.md).
