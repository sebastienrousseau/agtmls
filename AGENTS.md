<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# AGENTS.md

AgtMLS is a content-addressed registry and stdlib-only CLI for verifying,
auditing, and installing agent skills, system prompts, commands, and subagents
across Claude Code, OpenAI Codex, Aider, Google Antigravity, and compatible
runtimes. Read this file in full before changing anything.

## Master Standards and Authoritative Sources of Truth

All contributions to AgtMLS MUST comply with the maintainer's portfolio
standards, published in the
[standards repository](https://github.com/sebastienrousseau/standards)
and installed at `~/Code/` on the maintainer's machines:

- [`AGENTS.md`](https://github.com/sebastienrousseau/standards/blob/main/AGENTS.md):
  Code Repositories Standard
- [`GEMINI.md`](https://github.com/sebastienrousseau/standards/blob/main/GEMINI.md):
  Global Standard and Conventions
- [`IMPLEMENTATION-PLAN-TEMPLATE.md`](https://github.com/sebastienrousseau/standards/blob/main/IMPLEMENTATION-PLAN-TEMPLATE.md):
  Implementation Plan Standard
- [`MCP-SERVER-STANDARD.md`](https://github.com/sebastienrousseau/standards/blob/main/MCP-SERVER-STANDARD.md):
  MCP Server Standard
- [`PR-TEMPLATE.md`](https://github.com/sebastienrousseau/standards/blob/main/PR-TEMPLATE.md):
  Pull Request Specification
- [`README-TEMPLATE.md`](https://github.com/sebastienrousseau/standards/blob/main/README-TEMPLATE.md):
  Canonical README Standard
- [`REPO-STANDARD.md`](https://github.com/sebastienrousseau/standards/blob/main/REPO-STANDARD.md):
  Repository Gold Standard
- [`WEBSITE-STANDARD.md`](https://github.com/sebastienrousseau/standards/blob/main/WEBSITE-STANDARD.md):
  Website Standard

## The core invariants

1. **Strict SemVer sequencing policy**: Public releases stay on the `0.0.x` line
   and increment strictly by `0.0.1`. Never manually edit version numbers; use
   `python3 scripts/bump-version.py`. `v0.1.0` is forbidden until `v0.0.999`
   exists.
2. **Zero external dependencies**: All runtime code and scripts in `scripts/`
   and `src/` must remain stdlib-only so that `uvx agtmls` and standalone
   script invocations resolve nothing. Never add a third-party dependency of
   any kind without explicit human approval (`AGENTS.md` §11); CI requirement
   counts in `dependency-baseline.json` may only shrink.
3. **Never hand-edit generated artifacts**: Artifacts including `index.json`,
   `CATALOG.md`, `site/index.html`, `mcp-resources.json`, `SBOM.spdx.json`,
   `SBOM.cyclonedx.json`, `provenance.json`, `docs/checks.md`,
   `share/man/man1/agtmls.1`, `completions/*`, `GEMINI.md`, and plugin
   manifests are derived. Regenerate them with their respective generator
   scripts (`--write`).
4. **Preserve dual licensing**: The repository is dual-licensed under Apache-2.0
   OR MIT. Every file must declare an SPDX license header or be covered by
   `REUSE.toml`.
5. **Hold every change to the four principles**: Data first, simplicity first,
   surgical changes, show me the code (`AGENTS.md` §12).

## Before you claim to be done

The gate is every check in `checks.json`, plus the unit tests. Before concluding
any task, run:

```console
python3 scripts/run-all-checks.py
```

All unit tests, behavioral evals, routing checks, and doctor inspections must
pass with 0 failures and 0 warnings. State what you ran and what you observed.

Unit-test coverage of `scripts/` and `src/` (lines and branches, measured from
the unit suite alone) MUST stay at or above 98%, and the library core and
committed floors in `coverage-floor.json` at 100%:

```console
python3 scripts/run-coverage.py --scope unit
python3 scripts/run-coverage.py --scope core
python3 scripts/run-coverage.py --scope all
```

Both need `coverage` installed; CI runs them in `conformance.yml`. New code
ships with tests that were seen to fail before the change.

Before any task, run the hygiene check of `~/Code/AGENTS.md` section 0 (open
Dependabot PRs and alerts, code-scanning and secret-scanning alerts, open
issues, red CI on `main`), and fix what it finds first. Every function in
`scripts/`, `src/` and `fuzz/` is held to cyclomatic 10, cognitive 15,
Halstead difficulty 30 and 60 lines, and every file to 500 lines, by
`scripts/check-complexity.py` in the gate. Code you write or touch meets them;
the offenders recorded in `complexity-baseline.json` may only shrink.

## What to leave alone

- Do not hand-edit `scripts/_lib/rules.json`: it is synced from `agtmls-spec`
  and verified in CI by `conformance.yml`.
- Do not modify `LICENSE-APACHE`, `LICENSE-MIT`, `LICENSES/*`, `KEYS.asc`, or
  `ALLOWED_SIGNERS` unless the task explicitly asks for it.
- Handover commands left to the human go into `/tmp/agtmls/<script-name>.sh`
  and are invoked with `zsh /tmp/agtmls/<script-name>.sh`.
