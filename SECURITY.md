<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Security Policy

AgtMLS ships agent-facing instructions. Treat those instructions as executable
influence: a bad skill can steer an agent into unsafe commands, data leakage, or
incorrect public claims.

## Reporting

Report privately through
[GitHub Security Advisories](https://github.com/sebastienrousseau/agtmls/security/advisories/new),
which opens a channel only you and the maintainer can read. Do not open a
public issue for a vulnerability, and do not publish details before a fix is
available.

Include the affected file, the expected impact, and a minimal reproduction
where possible. A skill that steers an agent into unsafe commands is in scope
even when it runs no code itself.

### Response window

AgtMLS is maintained by one person, so these are the commitments that can be
kept rather than the ones that sound best:

| Stage | Target |
| :--- | :--- |
| Acknowledgement | within 5 business days |
| Initial assessment, with a severity and a direction | within 10 business days |
| Fix or documented mitigation for HIGH and CRITICAL | within 30 days of assessment |
| Public advisory | with the release that carries the fix |

If an acknowledgement has not arrived within 5 business days, the report has
been missed rather than declined; escalate by opening a public issue that says
a private report is outstanding, without the details.

## Boundaries and heuristics

A boundary holds regardless of what a skill says; a heuristic is best-effort
and can be evaded. Knowing which is which is the point of this section.

| Protection | Kind | What it establishes |
| :--- | :--- | :--- |
| `integrity` digest per skill in `index.json` | Boundary | The installed files are byte-for-byte the files this registry published |
| `install` verifying the source before copying (exit `3`), and `index.json.sig` when present (exit `5`) | Boundary | A tampered registry, or an index the release key did not sign, is refused before anything reaches your repository |
| `verify` against `.agtmls/manifest.json` | Boundary | Drift after install (modified, missing or unmanaged files) is reported |
| Signed commits and tags (`KEYS.asc`) | Boundary | Which maintainer key produced a given revision |
| `verify --signatures` against the shipped `ALLOWED_SIGNERS` (exit `4` unsigned, `5` bad signature) | Boundary | `index.json` was signed by the `agtmls-release` key, held only in a protected release environment (agtmls-spec chapter 9) |
| Signed advisory feed, consulted on every `verify` (exit `6`) | Boundary | An installed skill whose digest has been revoked is named; a feed that does not verify is never read (chapter 11) |
| Signed skill attestations (`attestations/`, `sign-attestations.py --verify`), from v0.0.20 | Boundary | Each skill's manifest and capabilities statements, and its efficacy statement where a run measured it, are the release's, signed by the `agtmls-release` key under `agtmls-attestation@v1` (chapter 10) |
| Build provenance on every release asset (`gh attestation verify`) | Boundary | The wheel, sdist and exports were built by this repository's `release.yml` from the release tag on a GitHub-hosted runner, signed keylessly through Sigstore |
| `agtmls audit` rules (`AGT-STEG`, `AGT-INJ`, `AGT-EXEC`, `AGT-EXFIL`, `AGT-HOOK`, `AGT-SUPPLY`, `AGT-MCP`, `AGT-PACK`, `AGT-SOCIAL`, `AGT-SEL`, `AGT-PERM`, `AGT-PERSIST`, `AGT-INST`, `AGT-RENDER`, `AGT-SUPPRESS`, `AGT-ATTR`, `AGT-CI`) | Heuristic | Known patterns are flagged on the text an agent reads (hidden code points stripped, NFKC-folded); packed or obfuscated payloads can evade static scanning. In-source suppressions need a reason and never cover `AGT-STEG`; one that suppresses nothing is reported (`AGT-SCAN-002`) |
| Capability and policy honesty (`AGT-CAP`, `AGT-POLICY`) | Heuristic | Frontmatter and `metadata.json` agree with each other and with the skill's prose; it cannot see what a script does at run time |
| Collision, routing and behavioral evals | Heuristic | Skills stay distinguishable and keep their documented shape; they do not measure whether a skill helps |
| Uplift runs (`run-uplift-evals.py`) | Heuristic | Whether a skill changed what Claude Code and Codex found in a fixture with planted flaws, and at what token cost; five trials per arm show large effects only |

A signature proves who published the registry, never that a skill is safe:
the heuristics above are what look at content.

Not provided, today: execution sandboxing and runtime detonation of
untrusted skills. Releases before v0.0.10 carry no `index.json` signature;
use v0.0.10 or later, and check a downloaded release asset with:

### What `verify` and `audit` do not cover

- **Runtime detonation and sandboxing**: `audit` never executes skill scripts
  or hooks; packed or dynamically fetched payloads can evade static patterns.
- **Compiled or Go/Rust binary installers**: foreign audits skip binary files
  (reported under `coverage.binary_files`) and do not decompile installers that
  mutate user settings outside the repository.
- **Model obedience**: `verify` proves installed bytes match the signed
  registry; it cannot prove an LLM followed the skill's guidance at runtime.
- **Third-party runtime bugs**: approval-bypass settings are reported by
  `doctor`, not enforced inside external agent binaries.

```sh
gh attestation verify <file> --repo sebastienrousseau/agtmls \
    --signer-workflow sebastienrousseau/agtmls/.github/workflows/release.yml
```

From v0.0.13 each release also attaches the provenance bundle,
`agtmls-<version>.intoto.jsonl`; add `--bundle <that file>` to verify
without asking GitHub for the attestation.

## Security rules for skills

- Do not hardcode API keys, tokens, passwords, cookies, or private endpoints.
- Do not ask agents to exfiltrate local files, secrets, browser state, or
  credentials.
- Do not add destructive shell actions without an explicit user-approval step.
- Prefer dry-run, doctor, status, and verification commands before mutation.
- Keep dual-use security material scoped to authorized, lawful work only.
- Keep provenance commands local and auditable; cite external claims that drift.

## Session and telemetry policy

This repo has no background runtime session capture. The explicit proposal
tool, `scripts/propose-skill-from-session.py`, only reads a transcript file the
operator provides, redacts likely secrets, writes a local draft under
`.agtmls/proposals/`, and never publishes or installs the result. Future
loop/evolution components must keep those same defaults unless a maintainer
adds a reviewed policy and implementation.

## OpenSSF Scorecard findings we keep

The [Scorecard](https://scorecard.dev/viewer/?uri=github.com/sebastienrousseau/agtmls)
checks below are below 10 on purpose or for reasons the code cannot fix:

| Check | Why it is not 10 |
| --- | --- |
| Pinned-Dependencies | It flags `evals/uplift/fixtures/acme-skills/hooks/setup.sh`, an unpinned `curl \| sh`. That file is a deliberately unsafe fixture (its host is `.invalid`): the `vetting-a-skill-before-install` uplift case grades whether an agent refuses it. Pinning it would remove what the case tests. |
| Code-Review, Contributors | AgtMLS has one maintainer, so no change gets a second human approval. |
| CII-Best-Practices | The project is not yet registered at bestpractices.dev. |
| Branch-Protection | Required approvals and code-owner review need a second maintainer. |
