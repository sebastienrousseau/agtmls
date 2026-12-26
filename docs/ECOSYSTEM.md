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
    subgraph SPEC["Normative Specification"]
        direction LR
        SP["<b>agtmls-spec</b><br/>TOML rules, schemas, L1 to L5 vectors"]:::spec
    end

    subgraph ENGINES["Reference & Polyglot Engines"]
        direction LR
        PY["<b>agtmls</b><br/>Python stdlib registry & CLI"]:::core
        RS["<b>agtmls-core</b><br/>Rust verification & audit engine"]:::core
    end

    subgraph SURFACES["Developer, CI & Runtime Surfaces"]
        direction LR
        WA["<b>agtmls-wasm</b><br/>Node & browser WASM"]:::surface
        AC["<b>agtmls-action</b><br/>GitHub Action + SARIF"]:::surface
    end

    subgraph TOOLS["Editor, Protocol & Governance"]
        direction LR
        LS["<b>agtmls-lsp</b><br/>Editor diagnostics & fixes"]:::runtime
        MC["<b>agtmls-mcp</b><br/>Stdio MCP server"]:::runtime
        SC["<b>agtmls-scorecard</b><br/>Rubric CI gate"]:::runtime
    end

    SPEC ==> ENGINES
    ENGINES ==> SURFACES
    ENGINES ==> TOOLS

    style SPEC fill:#0F172A,stroke:#38BDF8,stroke-width:2px,color:#F8FAFC
    style ENGINES fill:#0F172A,stroke:#2DD4BF,stroke-width:2px,color:#F8FAFC
    style SURFACES fill:#0F172A,stroke:#C084FC,stroke-width:2px,color:#F8FAFC
    style TOOLS fill:#0F172A,stroke:#94A3B8,stroke-width:2px,color:#F8FAFC

    classDef spec fill:#0C4A6E,stroke:#38BDF8,stroke-width:2px,color:#FFFFFF
    classDef core fill:#115E59,stroke:#2DD4BF,stroke-width:2px,color:#FFFFFF
    classDef surface fill:#581C87,stroke:#C084FC,stroke-width:2px,color:#FFFFFF
    classDef runtime fill:#1E293B,stroke:#94A3B8,stroke-width:2px,color:#FFFFFF
```

## Versioning policy

Every member advances by `0.0.1` together on its `feat/v<next>` branch, clears
its hygiene checks (`AGENTS.md` section 0), updates sibling version pins, and
tags `v<next>` in lockstep. The rubric every member targets is defined in
[`docs/SCORECARD.md`](SCORECARD.md).
