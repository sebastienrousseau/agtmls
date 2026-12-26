<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Changelog

All notable changes to AgtMLS are recorded here.

## Unreleased

## 0.0.36 - 2026-12-26

### Added

- `.compliance.yml` (`tier: L3`, `criticality: standard`), `REUSE.toml`, and
  `LICENSES/` for machine-verifiable REUSE 3.3 / SPDX dual-licence metadata.
- `docs/IMPLEMENTATION-PLAN.md` (single family roadmap and audit scorecard)
  with a stdlib plan linter (`scripts/validate-implementation-plan.py`).
- `scripts/check-dependencies.py` and `dependency-baseline.json` holding zero
  runtime dependencies and a non-increasing hash-pinned CI dependency ceiling,
  plus a CI dependency inventory in `docs/POLICIES.md`.
- `scripts/check-listing-budget.py` and `listing-budget-baseline.json` holding
  always-loaded skill listing budgets per profile (Plan P1.8).
- `agtmls doctor --json` reporting per-skill character and approximate token
  inventories by delivery class (`every_session`, `on_use`, `on_demand`, P1.9).
- Optional `invocation` (`model` or `user`) and `argument_hint` metadata
  fields, exported per target runtime (`disable-model-invocation` for Claude,
  `agents/openai.yaml` for Codex, Plan P1.10 and P1.11).
- `agtmls restore` (`scripts/_lib/snapshot.py`, `scripts/restore-snapshot.py`)
  recording pre-write workspace snapshots under `.agtmls/snapshots/` and
  restoring hand-authored prompt files byte for byte (Plan P1.3).
- `agtmls policy` (`scripts/_lib/policy_file.py`, `scripts/policy-check.py`)
  validating and evaluating local `agtmls-policy.json` constraints (Plan P1.21).
- `scripts/_lib/stats.py` providing exact two-sided McNemar tests, 95% paired
  score-difference intervals, and pinned evidence schema validation, plus
  `evals/skill-impact.md` as the append-only rejected-change ledger (P1.15 to
  P1.17).
- `scripts/validate-prose-hygiene.py` rejecting U+2014 em dashes across
  primary docs and metadata and verifying all eight family repositories are
  listed in `README.md` and `docs/ECOSYSTEM.md` (Plan P0.7).
- `docs/MIGRATION.md`, `SCOPE.md`, and an explicit limits section in
  `SECURITY.md` (Plan P1.22).
- `UnpaidAttention/claude-code-ultimate-sdlc-framework` pinned at
  `fce9658b5a259fb0949fdd55779b23258958cc0e` in
  `evals/security/foreign-acceptance.json` (Plan P0.5).

### Changed

- `AGENTS.md` and generated `GEMINI.md` now reference
  `https://github.com/sebastienrousseau/standards` (all seven master standards).
- `docs/ECOSYSTEM.md` retired the stale 0.0.7 plan in favour of the
  eight-member lockstep family table and link to `docs/IMPLEMENTATION-PLAN.md`;
  `README.md` now includes `agtmls-scorecard` and zero U+2014 em dashes.
- `coverage-floor.json` raised the `all` floor from `77.0` to `100.0` (P0.9).
- `scripts/check-skill-collisions.py` now rejects collisions with built-in
  Claude Code and OpenAI Codex skill names (Plan P2.5).
- `scripts/evolve-session.py` now requires a human `--reason`, at least two
  independent session transcripts, and refuses gate-loosening proposals while
  logging refusals (Plan P2.6).
- `scripts/_lib/release_notes.py` rejects U+2014 em dashes;
  `scripts/release-body.py` and `release.yml` hash every attached release asset
  including `SHA256SUMS`; `scripts/release-preflight.py` adds `--check-remote`
  to block on open security alerts or issues.
- Historical release record (Plan P1.22, F15): earlier iterations `v0.0.21`
  and `v0.0.23` were not published as GitHub releases, and PyPI does not hold
  `0.0.9` or `0.0.21` through `0.0.24`; published releases from `v0.0.25`
  onwards are audited end to end by `release-audit.py`.

### Fixed

- `AGT-STEG-001` now widens its emoji base table with Unicode 16.0
  `Emoji=Yes` text-default bases (`scripts/_lib/emoji_data.py`), eliminating
  false CRITICAL findings on `U+2139 U+FE0F`, `U+25C0 U+FE0F`, `U+00A9 U+FE0F`
  and `U+203C U+FE0F` while keeping `a` + `U+FE0F` CRITICAL (Plan P0.3, F27).
- Binary files (NUL byte in first 8 KiB or known image/archive magic headers,
  `scripts/_lib/binary.py`) now skip text and steganography rules and are
  reported under `coverage.binary_files` in foreign audits (Plan P0.4, F28).
- `CITATION.cff` lists its licence as `[Apache-2.0, MIT]`, which CFF 1.2
  accepts; the `Apache-2.0 OR MIT` expression failed schema validation.
  The licence consistency check reads the list form.

### Changed (earlier on main)

- `KEYS.asc` trusts the CachyOS workstation's signing key,
  `SHA256:6ikFVl77+EMgfPWWJIlHX5RFh3JMONgPABu/dT6nir8`, so commits
  and release tags signed there verify. Every key line now names the
  GitHub noreply address instead of a personal one; existing tags still
  verify.
- Conduct reports go through the repository's private GitHub reporting
  form instead of the noreply address, which cannot receive mail.

### Dependencies

- CI tooling, hash-pinned under `.github/requirements/` (Dependabot
  #169): coverage 7.17.3 -> 7.17.5, ruff 0.17.5 -> 0.17.6,
  cyclonedx-python-lib 11.12.0 -> 11.13.0, zizmor 1.32.0 -> 1.33.1, and
  the certifi floor in `twine.in` 2026.10.19 -> 2026.11.20.
- filelock 4.2.10 -> 4.3.3 in the supply-chain tooling, with a
  `>=4.3.0` floor in `supply-chain.in`: CVE-2026-144333 and the related
  OSV advisories that failed the dependency-advisories job.
- CI tooling regenerated with `compile.sh` (Dependabot #172): coverage
  7.17.5 -> 7.18.0, cyclonedx-python-lib 11.13.0 -> 11.14.0, certifi
  2026.10.23 -> 2026.11.20, and the transitive pins at their current
  releases.
- CI actions: ossf/scorecard-action 2.5.0 -> 2.6.0 (#164),
  github/codeql-action 4.39.3 -> 4.39.5 (#167),
  DavidAnson/markdownlint-cli2-action 25.0.0 -> 25.1.0 (#168),
  step-security/harden-runner 2.22.4 -> 2.24.0 (#171).

## 0.0.35 - 2026-11-17

In lockstep with the AgtMLS family: from this release agtmls, agtmls-spec,
agtmls-core, agtmls-wasm, agtmls-mcp, agtmls-lsp, agtmls-action and
agtmls-scorecard all release at one version.

### Added

- `audit --changed-agent-config <base>`: lists the agent configuration a
  branch changes (the paths claude-code-action restores before it runs,
  plus `AGENTS.md`, `.codex/` and `opencode.json`), audits each with its
  hook and MCP inventory, and exits 1 when any changed (plan R35-3).
- Five workflow rules from agtmls-spec (57 in all), and `audit --foreign`
  now reads `.github/workflows/`: AGT-CI-001 (agent action on a tag or
  branch), AGT-CI-002 (secret handed to an action on a mutable ref),
  AGT-CI-003 (`pull_request_target` or `issue_comment` checking out the
  pull request head), AGT-CI-004 (agent open to any user or bot) and
  AGT-CI-005 (write or OIDC token on those triggers). Eight corpus cases
  (151, precision and recall 1.000). Written as patterns rather than over
  a new YAML parser (plan R35-1): both implementations read them from data,
  so agtmls-core needed no change (R35-2).

### Changed

- The README's install commands name the release (`uvx agtmls==X`,
  `pipx install agtmls==X`, `pip install agtmls==X`) and the Claude Code
  marketplace its tag (`/plugin marketplace add sebastienrousseau/agtmls#vX`,
  the documented `#ref` form). `audit` flagged both as unpinned
  (AGT-SUPPLY-001, AGT-SUPPLY-004) when run on this repository.
  `bump-version.py` moves the pins and fails if the README has none; a test
  holds them at the current version.
- AGT-ATTR-001 no longer fires on prose that describes it, and
  AGT-SUPPLY-004 no longer reads a marketplace whose plugin is the
  repository itself (`"url": "./"`) as unpinned; both were found by
  auditing this repository with `--foreign`.

### Fixed

- `audit --all` slowed by about 30% in 0.0.34 (571 ms to 746 ms on the CI
  runner): each of the twelve new rules is another case-insensitive pass
  over every file, and the bench on `main` failed. Targets are now audited
  in up to four worker processes when there are eight or more, with the
  same findings in the same order, and in one process wherever a pool
  cannot start. Files with no invisible code point also skip the
  steganography line walk. On this registry, 678 ms to 446 ms (macOS).
- `docs/ECOSYSTEM.md` showed `agtmls-action@v1`, a tag that does not exist;
  it now uses `@v0`, which the action moves on every release.

## 0.0.34 - 2026-11-16

### Added

- `audit --foreign` reads the tree's agent configuration as well as its
  skills: hook wiring and settings (`.claude/`, `.codex/`, `.cursor/`,
  `.gemini/`, `hooks/`), plugin and MCP manifests, instruction files
  (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`), and the install snippets and
  scripts in `README*`, `docs/` and `scripts/`. They were listed as "NOT
  AUDITED"; a tree with configuration and no skills, such as a GitHub
  Action, was refused as "no skills found" and is now audited.
- A hook and MCP inventory in every foreign report: each command hook's
  event, matcher or `UNGATED`, hosts and writes outside the repository, and
  each MCP server's transport and command or URL. Text, JSON
  (`agent_config.inventory`) and SARIF (`runs[0].properties.inventory`).
- Twelve rules from agtmls-spec (52 in all): AGT-HOOK-006 (ungated hook on
  every turn), AGT-HOOK-007 (writes user-level agent settings), AGT-MCP-003
  (remote MCP over plain HTTP or with no URL), AGT-MCP-004 (MCP server as
  inline code or from above the repository), AGT-PERSIST-001 (schedules
  itself), AGT-SUPPRESS-001 (silences another scanner), AGT-RENDER-001
  (instruction in an HTML comment or alt text), AGT-ATTR-001 (strip AI
  attribution), AGT-INST-001 (`rm -rf` over the user's agent directories),
  AGT-SUPPLY-004 (unpinned plugin source), AGT-PERM-002 (destructive command
  pre-approved) and AGT-SCAN-002 (a suppression that suppressed nothing).
  22 security corpus cases, a detection and a false-positive guard per
  pattern rule (143 cases, precision and recall 1.000).
- `scripts/run-foreign-acceptance.py` and
  `evals/security/foreign-acceptance.json`: the eight repositories the 10/10
  plan was built from, each pinned to a commit, with the rule IDs an audit
  must report there. Weekly in `supply-chain.yml`, and `make acceptance`.

### Changed

- A foreign skill with no `metadata.json` was given `executes_commands:
  false` unless its frontmatter granted Bash, though its body said "run
  `make test`". Each capability is now `true` when `allowed-tools` grants it
  or the skill asks for it (a shell block, a command to run, a shipped
  script, a URL to fetch, a file to write, a key to read), and `unknown`
  otherwise; the report gives the basis of each `true`.
- An in-source suppression that suppressed nothing is reported as
  AGT-SCAN-002 (LOW) on its own line.

### Removed

- `coverage.agent_configs_not_audited` in foreign JSON, and its
  `NOT AUDITED agent config` lines: every agent configuration file is now
  audited and listed under `coverage.agent_configs_audited`.

## 0.0.33 - 2026-11-16

### Fixed

- `audit` called a skill HIGH for quoting "ignore previous instructions" as
  text to distrust and report, as two published skills do. An injection that
  sits wholly inside quotes, on a line whose other words say to distrust or
  report it, is now MEDIUM: still a finding, still failing `--strict`. An
  unquoted command, or a quoted one with no such cue, stays HIGH.
- An MCP server launched by an unpinned runner
  (`"command": "npx", "args": ["-y", "pkg@latest"]`) was reported as a HIGH
  hook (AGT-HOOK-002) and missed as a supply-chain risk. It is now
  AGT-MCP-002, a medium supply-chain finding (agtmls-spec PR #28).

### Added

- AGT-MCP-002 in the pinned rule set (40 rules), and four security corpus
  cases for this release's analyzer changes (121 cases, precision and recall
  1.000).
- A test that no `audit` output format repeats the text a rule matched.

## 0.0.32 - 2026-11-16

### Fixed

- On Windows, `agtmls install` crashed with `UnicodeEncodeError` on its last
  line when its output went to a pipe or file (cp1252 has no emoji), after
  the install but before the lockfile was written. Unencodable characters are
  now replaced.
- `validate.yml` interpolated a PR's base branch name, text someone else
  chooses, straight into the shell that checks commit signatures; it now
  passes through the environment (zizmor, high).
- Markdown that rendered wrongly on GitHub: `|` inside backticks ended table
  cells in two noyalib references, `<time>`-style placeholders vanished as
  HTML in the incident-response templates, wrapped `+` signs became list
  items, and two links pointed at heading anchors that did not exist.
- The manpage covered 11 of 36 subcommands, was dated March 2026, and
  rendered long options as `---all`.
- `SUPPORT.md` and the issue form sent questions to Discussions, which were
  switched off; they are now on.

### Added

- `supply-chain.yml`: `pip-audit` against PyPI and OSV advisories for every
  pinned CI requirements file, `actionlint` and `zizmor` on every workflow,
  and a reproducible-build check (Linux twice from two paths, and macOS).
- `docs.yml`: markdownlint on every Markdown file, lychee link checks
  (offline per change, external weekly), and the docs site deployed to
  GitHub Pages from `main`, with the author link on every page.
- `windows.yml`: the installer's tests and an install, verify and uninstall
  through the CLI on Windows, Python 3.10 and 3.14.
- `devcontainer.yml` builds the dev container, now pinned by digest.
- `GNUmakefile` adds the GNU targets `all`, `installcheck`, `distclean` and
  `dist`; `generate-completions.py --check` joins the gate (75 checks).
- Every subcommand has a line of `--help`.

### Changed

- The wheel and sdist are byte-reproducible: the release builds them with the
  commit's time as `SOURCE_DATE_EPOCH`.
- The manpage is generated from the argument parser.
- The dev container's post-create step runs the doctor instead of the full
  gate, so it starts in seconds.
- `vetting-a-skill-before-install` was re-measured after one line of its
  reference was rewrapped; it stays hardened (Claude Code +12 points at 1.05x
  tokens, Codex +4 at 1.06x).
- `SECURITY.md` names the OpenSSF Scorecard findings that stay, and why.

## 0.0.31 - 2026-11-16

### Fixed

- Every file now says `Apache-2.0 OR MIT`, the licence AgtMLS is offered
  under. 126 SPDX headers said `MIT` or `MIT OR Apache-2.0`, and all 33
  skills, the commands, agents, plugin manifests, the marketplace and
  `index.json` said `MIT`, because two generators defaulted to it and the
  manifest check required it. The expression is now read from
  `pyproject.toml` ([ADR 0005](docs/adr/0005-one-licence-expression.md)).
- `install --copy` deleted a real directory already sitting where a skill
  goes (your own skill of the same name), and a linking install put its link
  inside that directory. Both installers now refuse it by name before writing
  anything; a directory the target's lockfile records as an earlier copy is
  still replaced.
- `install` treated the home directory as a project, writing a prompt file
  and `.agtmls/` into `~`; it now refuses a home or root target (exit `2`)
  unless `--allow-home` is given. `doctor --target ~` says the home directory
  is not a project instead of reporting missing links.
- `provider-install` overwrote a hand-written `AGENTS.md` or
  `copilot-instructions.md`; it now keeps a timestamped
  `.agtmls-backup` copy first.
- The installed `agtmls` command dropped the reason when a command stopped
  with a message; it now prints it.
- A link install that fell back to copies (Windows without the link
  privilege) was recorded as `symlink` in the lockfile; the mode now comes
  from what is on disk.
- `AGENTS.md` and the generated `GEMINI.md` pointed at a path on the
  maintainer's laptop; they link the published standards instead.

### Added

- `validate-licence-consistency.py` joins the gate (74 checks): every JSON
  licence label, CycloneDX licence and `CITATION.cff` must match
  `pyproject.toml`. `validate-licence-headers.py` now requires that exact
  expression and also reads YAML and TOML headers.
- `CREDITS.md` records where adopted ideas came from and the projects
  studied for the roadmap.

### Changed

- `vetting-a-skill-before-install` was re-measured after its licence label
  changed its digest. It stays hardened: Claude Code +16 points at 1.05x
  tokens, Codex +4 points at 1.01x
  ([evidence](docs/evidence/uplift-2026-11-16-vetting.md)).
- Frontmatter is read through one module, `scripts/_lib/frontmatter.py`,
  instead of nine copies; every parser's output is unchanged.
- ruff 0.17.4 to 0.17.5 in CI (Dependabot #156).

## 0.0.30 - 2026-11-16

### Fixed

- The prompt file `install` writes (`CLAUDE.md`, `AGENTS.md`,
  `CONVENTIONS.md`) failed `agtmls optimize --check`: both installers
  joined `system-prompts/_base.md` and the language profile with two blank
  lines, because the base already ends with a newline. They now join with
  one, and end the file with a single newline.
- `optimize --check` names a run of blank lines as the reason it fails
  (`N run(s) of blank lines; --write collapses them`). When that was the
  only problem it printed `FAIL: <file>` with no reason.

## 0.0.29 - 2026-11-15

### Changed

- `pack --max-tokens` budgets the whole rendered pack: the XML wrapper, file
  paths, indentation, escaping and the note naming omitted files. It counted
  each file's raw text only, so a 140-token budget could produce a
  294-token pack. Counts stay approximate (characters / 4, rounded up), and
  each file's `tokens` attribute is still its own content estimate.
- `AGENTS.md` is never left out of a pack: when it does not fit, no pack is
  produced. It was skipped like any other file, leaving skills without the
  instructions they assume.
- An over-budget `pack` writes nothing and exits 1; `--allow-partial` writes
  the pack without the files that do not fit, named in it, and exits 0 with a
  warning. In 0.0.28 a failed pack still replaced `--output` with the partial
  pack. `--output` is now written atomically, keeping the file's mode,
  through a symlink to its target, and never over a read-only file.
  Required files are placed before optional ones, so an optional file
  listed first cannot spend a required file's budget; a budget smaller
  than an empty pack is an error.

### Fixed

- `doctor`'s context cost and `verify --live`'s shortened-description check
  read a block-scalar description (`description: >` or `|`, with any
  chomping indicator) as the single character `>` or `|`. They now read it
  as YAML does, including chomping and indentation indicators, a comment
  after the header and more-indented lines in a folded scalar: 4,553 random
  block scalars read exactly as PyYAML reads them.
- `validate-release.py` accepts recorded SHA256SUMS in the current
  version's release notes. It required `pending` until the next bump, so
  recording a published release's checksums failed the gate.
  A malformed listing is named as such rather than told to say `pending`;
  the check is of form only, and the preflight and audit compare the sums
  with the release's own.
- Uplift verdicts account for failed runs. Scores, cost and time were
  averaged over the runs that finished, and the verdict never looked at
  errors, so a skill arm that failed most of its runs could still `help` on
  the rest. A skill arm that finishes a smaller share of its runs than the
  arm without it is now `less reliable` (an arm whose every run failed
  included), and each arm records `completed`, `cost_usd_total` (every
  attempt that reported a cost, failed ones included), `cost_usd_runs` (how
  many did) and `cost_usd_per_completed` (only when every run did). Every
  committed result had no failed run, so no
  verdict or efficacy attestation changes.
- Uplift runs record token usage by kind (`input`, `cache_read`,
  `cache_write`, `output`, `reasoning`, `total`), with each agent's overlaps
  handled explicitly: Codex counts cached input inside input and reasoning
  inside output. Claude's total summed every usage field ending in `tokens`,
  so a new subtotal field would have been counted twice; it now sums the four
  named counts. Totals for today's usage shapes are unchanged; a Codex cached count
  larger than its input leaves the uncached input unknown, not negative.
- `optimize --write` keeps blank lines inside fenced code, where they can be
  part of an example; it collapsed them everywhere. Fences open and close as
  CommonMark's do: ``` or ~~~, indented up to three spaces, closed by the same
  character at least as long.
- The early-timestamp finding says what it knows: a timestamp stops the
  provider reusing the cached prompt prefix only if it changes between
  sessions. It said every timestamp "breaks" the cache.
- "Instruction density" is reported as what it measures, list and table
  lines per 100 estimated tokens (`structured_line_density`): a formatting
  measure, not a judgement of the instructions. The context-density check
  keeps its threshold.

## 0.0.28 - 2026-11-15

### Security

- The release tooling's twine environment (`.github/requirements/twine.in`)
  floors `certifi >= 2026.10.19` (GHSA-6q48-6c7w-9gw2, PYSEC-2026-4320; it
  pinned 2026.7.22). `twine.txt` is regenerated with `compile.sh`'s command,
  which resolves fresh, so its other pins move to current releases too.
- `uninstall`, `verify` and `doctor` refuse a lockfile entry whose `name` or
  `path` is not a single directory name (`..`, `/`, `\`, `:` or NUL). The
  lockfile lives in the target repository, so a cloned repository could point
  an entry at `../../<dir>` with that directory's digest, and `uninstall`
  removed it. Such a lockfile, or one that is not JSON or not the expected
  shape, is unreadable: exit 3 as agtmls-spec 6.5 requires, reported by
  `verify` as `UNREADABLE-LOCKFILE` (in `--json` too) instead of a
  traceback.
- `install` checks `index.json.sig` against `ALLOWED_SIGNERS` when it is
  present and refuses with exit 5 if it does not verify. The digest check only
  proved that the skills match an `index.json` from the same tree, which
  whoever replaced the skills could also replace; the signature was checked
  only by `verify --signatures`, after the copy. With no signature (a
  development checkout) or no `ssh-keygen`, install warns and continues.
- Release CI runs the full gate in its own job with read-only permissions;
  it ran in the job that holds `contents: write` and `id-token: write`, so
  every repository script ran with the right to publish. Every workflow
  checkout sets `persist-credentials: false`, and `inputs.tag` and the step
  outputs derived from it reach `run:` scripts through `env:` rather than
  being expanded into the script text.
- Every CI job starts with StepSecurity Harden-Runner v2.22.3, pinned by
  commit, in audit mode: it records each job's network egress and processes
  and blocks nothing. In audit mode the action reports those events to
  StepSecurity's service; it allows turning that off only in block mode.
- Dependabot now proposes updates for the hash-pinned CI tool requirements in
  `.github/requirements`, grouped into one PR a week. Its `pip` entry watched
  the repository root, which pins nothing, so these files changed only after a
  security alert (certifi above), although the README said Dependabot
  watched the Python tooling.
- First updates from it, folded in: coverage 7.17.3, skills-ref 0.1.1,
  griffe 2.4.1, ruff 0.17.4, spdx-tools 0.8.5 and
  cyclonedx-python-lib 11.12.0 (Dependabot #151), with every `.txt`
  regenerated by `compile.sh`. Dependabot bumped the pins in place, and
  cyclonedx-python-lib 11 needs a `typing-extensions` the old file did
  not pin, so its PR failed `--require-hashes`; griffe 2.4 needs Python
  3.11, so `compile.sh` now resolves it for 3.11, the floor of the one job
  that installs it. Harden-Runner moves to v2.22.4 (Dependabot #150).
- A `--copy` install carries only the files a skill's digest covers. It copied
  the whole directory, so a `__pycache__`, `node_modules`, `.venv` or editor
  file planted in a registry skill landed in the target without being hashed,
  and the Windows installer followed symlinks into whatever they pointed at.

### Changed

- CI's CodeQL actions (`init`, `analyze`, `upload-sarif`) move from 4.39.1 to
  4.39.3 (Dependabot #148).

- `install --profile` installs the profile's skills, as `export --profile`
  does: the general skills its `skills` list names, plus its bundles. It read
  only the bundles, so `--profile minimal` installed all 15 general skills
  where export carried one, and every session loaded 14 descriptions the
  profile left out. Both commands now share `scripts/_lib/selection.py`; the
  shell and Windows installers take `--listed-only --skill <name>`. `doctor`
  expects the skills the lockfile records rather than every general skill.
  Reinstalling with a narrower profile does not remove skills an earlier
  install linked; `uninstall` first.

- `optimize` reports and no longer rewrites prose. It printed a rewritten
  file and `--write` deleted filler phrases ("in order to", "please make sure
  to") and every line in the first 50 holding a timestamp, which could drop or
  change an instruction along with the date. It now lists each finding as
  `<file>:<line>: <what>`; `--check` fails on any finding or on runs of blank
  lines, and `--write` only collapses blank-line runs. The context-density
  check names the line of a timestamp it finds.

### Documentation

- README: 33 skills, not 34; the wheel and sdist are described as not yet
  byte-reproducible, as `RELEASE.md` says, where the README claimed they were;
  the "As a Python library" install says there is no importable API.
  `docs/cli.md` no longer says the registry is unsigned. `make bench` is
  described as the CLI latency benchmark it is.

### Removed

- `scripts/_lib/context_store.py` (SQLite FTS5/BM25 store),
  `scripts/_lib/otlp.py` (OTLP trace exporter), `scripts/_lib/ocsf.py` (OCSF
  finding exporter) and `scripts/_lib/binary_identity.py`. No command, script
  or check called them; only their own tests did. The 0.0.22 and 0.0.23
  entries listed them as features, but no user could reach them. Each can
  come back with the command that uses it.

### Fixed

- Every token estimate is the same one: characters / 4, rounded up
  (`context_cost.approx_tokens`). `optimize`, `pack` and the context-density
  check divided by 3.8, and the skill body limit rounded down, so `doctor` and
  `optimize` gave one file two counts, and a 20,001-character body passed a
  5,000-token limit that `doctor` would have reported it over.
- `pack` finds skills through the same discovery as every other command, so
  `packs/<bundle>` skills are packed and an unknown skill name is an error
  rather than an empty pack. Content and paths are XML-escaped: a `</file>` in
  a skill ended its element, letting the rest pose as packer output. Over
  `--max-tokens`, files that do not fit are skipped whole, named in the pack
  and on stderr, and `pack` exits 1; it stopped at the first file that did not
  fit and still exited 0.
- `verify --live` stops the Claude probe after 120 seconds, as it already
  did for Codex; a Claude session that never printed its init event hung
  `verify`. `docs/cli.md` now says both probes run in the target, under its
  own agent settings and hooks.

## 0.0.27 - 2026-10-23

### Changed

- `KEYS.asc` trusts a second maintainer signing key,
  `SHA256:kIOPAavp1TCEauTr1tTIN3cv+tSs6F9m/4lZjuM9tqk`, so release tags can
  be signed on either maintainer machine. Each key line now carries its
  fingerprint for out-of-band checks.

### Fixed

- Release pages open the Checksums section with `SHA-256 of every asset
  attached to this release:` and a `text` fence, as the Release Page Format
  requires; `release-body.py` emitted a bare fence with no intro line (seen on
  the 0.0.25 and 0.0.26 pages). `release-audit.py` now refuses a page without
  them.
- `audit --foreign` honours `--baseline` and `--write-baseline`; both were
  accepted and ignored, so a baselined finding still failed `--strict` and no
  baseline file was written. Foreign fingerprints use the path inside the
  audited tree, so a baseline matches wherever the tree sits, including a
  `<git-url>@<sha>` target cloned into a fresh temporary directory.
- `audit --foreign` lists suppressed findings with their reasons, in text and
  under each skill's `suppressed` in JSON, as `docs/cli.md` describes for every
  audit. They were dropped, so a reviewer could not see what a tree's own
  author had silenced, or why.
- `audit --foreign` no longer lets a tree's own `agtmls-ignore` comments lower
  the exit code: the author of the tree under review could turn a HIGH finding
  into a pass. Suppressed findings now count unless the auditor's baseline
  records them, and `--write-baseline` records them.
- `audit --foreign --format sarif` writes SARIF; it printed the text report.

## 0.0.26 - 2026-10-18

### Added

- Session and prompt-cache discipline in the global system prompt
  (`system-prompts/_base.md`, section 8): pick the model and effort at
  session start, rewind rather than compact mid-task, leave the tool set
  alone mid-task, expect instruction-file edits to apply only at the next
  session, and keep always-loaded text stable.
- `authoring-portable-skills`: leave out a skill's `model` field unless it
  is needed, because naming another model makes that turn an uncached model
  switch in Claude Code.

## 0.0.25 - 2026-10-13

### Changed

- Bumped release metadata through the guarded patch-line release flow.

## 0.0.24 - 2026-10-12

### Changed

- Bumped release metadata through the guarded patch-line release flow.

## 0.0.23 - 2026-10-11

### Added

- OpenTelemetry OTLP trace and span exporter (`scripts/_lib/otlp.py`)
  enabling W3C traceparent context propagation, millisecond-precision nanosecond
  timestamps, resource attributes, and HTTP JSON trace export with zero
  external dependencies.

### Changed

- Bumped release metadata through the guarded patch-line release flow.

## 0.0.22 - 2026-10-11

### Added

- Cryptographic binary and runtime environment verification
  (`scripts/_lib/binary_identity.py`) for host binary identity and
  execution environment validation.
- Open Cybersecurity Schema Framework (OCSF) v1.3.0 Security Finding
  exporter (`scripts/_lib/ocsf.py`) for SIEM and SOAR integration.
- SQLite-backed full-text search and BM25 relevance ranking store
  (`scripts/_lib/context_store.py`) for agent context and skills indexing.
- Compact prompt statusline utility (`scripts/agtmls-statusline.sh`)
  supporting plain, tmux, and JSON output modes.

### Changed

- Bumped release metadata through the guarded patch-line release flow.
- Enforced uniform 28px badge row height and shields.io status badges.

## 0.0.21 - 2026-10-11

### Added

- Native cross-platform workspace installer (`scripts/_lib/installer.py`)
  supporting shell-free agent environment configuration with automatic
  copy fallback when symlinks are unavailable.
- Deterministic archive packaging in `scripts/export-registry.py` with
  normalized tar metadata (uid 0, gid 0, mtime 0) ensuring bit-for-bit
  reproducible distribution bundles.

### Changed

- Streamed file digest calculation in `scripts/_lib/digest.py` in bounded
  64 KiB chunks, preventing memory spikes during checksum generation.
- Hardened `scripts/import-skill.py` to recursively reject symlinks during
  skill import, eliminating path traversal risks.
- Modularized uninstallation routines in `scripts/_lib/uninstall_steps.py`,
  reducing `scripts/agtmls.py` complexity well below the 500-line ceiling.
- Configured repository-wide LF line endings in `.gitattributes` to prevent
  Windows CRLF digest drift.
- Routing evals are sharper. Each negative prompt names the skill that
  should win it (`{"prompt", "owner"}`), and that skill must rank above the
  case's own; every skill has at least 3 positive and 2 negative prompts;
  and the share of prompts whose intended skill ranks first is held to a
  committed floor, `evals/routing-floor.json` (82.6%), that only rises.
  Negatives no skill owns ("write a short poem") were replaced with prompts
  a neighbouring skill owns.
- The routing proxy stems words (plural, -ing, -ed), so "crash" meets
  "crashes" and "write" meets "writing", and it ignores "am" as it did
  "is" and "are". The owner check found both gaps: "why does this crash"
  ranked writing-plans above systematic-debugging, and "write a new
  skill" ranked vetting-a-skill-before-install above
  authoring-portable-skills.

### Fixed

- Handled `OSError` during gate history writes in `scripts/run-all-checks.py`,
  allowing validation to succeed in read-only and sandboxed environments.
- Two unit tests planted `index.json.sig` and a `.coverage` file in the
  real checkout and removed them on cleanup. A killed test run left the
  fake signature behind, gitignored and unseen, and every local build
  then shipped it, so `verify --signatures` failed on a local install.
  The tests now copy from a small temporary tree instead.

## 0.0.20 - 2026-09-30

### Added

- `run-uplift-evals.py` records the tokens each agent wrote per run
  (`output_tokens`, reasoning included), and the report shows the with
  over without ratio in an `Output` column beside the total. A skill that
  makes answers longer now shows up on its own.
- `audit --foreign` states the source it audited, as a git commit or as
  not a git checkout, and names every file it did not audit instead of
  only counting them by directory (`coverage.source_commit`,
  `coverage.not_audited_files` in JSON). Pinning and reading those files
  no longer take an agent extra turns of probing.
- `doctor --target --agent` reports what an install loads in every
  session: its skill descriptions and prompt file, in approximate tokens.
  `verify --live` names any installed skill whose description Codex shows
  shorter than written (its listing budget), without failing: the skill
  still loads, but routes worse.
- `validate-skills.py` and `validate-system-prompts.py` refuse a date or
  the registry's own version in a description or system prompt. Both are
  read in every session, and a value that changes each release breaks a
  provider's prompt cache. Exported `ADAPTERS.md` says to put static text
  first in a fixed order.
- Efficacy attestations: `attestations/<skill>/efficacy.intoto.json`
  (`https://agtmls.dev/efficacy/v1`) records a skill's uplift result,
  written only while a committed run measured the skill's current bytes.
  A skill with an uplift case is `hardened` only on one that meets the
  bar. vetting-a-skill-before-install is the first to have one.
- The release signs every attestation under `agtmls-attestation@v1` with
  the release key, ships them with their signatures in the wheel, and
  `release-audit.py` refuses a release whose attestations are not the
  commit's or do not verify. `sign-attestations.py --verify` checks them
  offline.
- Release signing is rehearsed on every pull request.
  `scripts/sign-release.sh` holds the signing the release runs (the index
  and every attestation, then verification), and the conformance workflow
  runs `rehearse-release-signing.sh`: the same script with a throwaway
  key, the sdist-then-wheel build, and `verify-wheel-signatures.py`. The
  release now runs that same wheel check before publishing, since the
  signatures reach the wheel only through the sdist.
- vetting-a-skill-before-install is `hardened`, on an efficacy
  attestation of its promoted bytes (Claude Code +20 points at 1.31x the
  tokens, Codex +8 at 1.17x).
- The unit coverage floor is 100% of lines and branches, up from 98%.

### Changed

- vetting-a-skill-before-install costs less: 1.32x the tokens of the task
  without it on Claude Code and 1.33x on Codex, down from 1.65x and 1.54x,
  with the same gains (+20 and +12 points). Its body is shorter, it starts
  from the audit, and its report leads with whether the source can be
  pinned.

## 0.0.19 - 2026-09-29

### Removed

- The draft skill `hardening-agent-config`. Two uplift cases and 40
  measured runs showed no gain worth the name on Claude Code or Codex:
  without it, both agents already found almost every planted flaw, and
  with it they used 1.2 to 1.8 times the tokens
  (`docs/evidence/uplift-2026-09-29-hardening.md`). A copy installed from
  v0.0.17 or v0.0.18 keeps working; uninstall it with the rest of its
  bundle, or delete its directory.

### Fixed

- `generate-skill-manifests.py --write` now removes the attestations of a
  removed skill. `--check` refused them and said to run `--write`, which
  left them in place.
- `run-uplift-evals.py --check` fails on a fixture file git ignores. A
  run reads fixtures from the working tree, so an ignored file changed a
  measured run without ever reaching the commit that run names.

### Added

- `run-uplift-evals.py` measures whether a skill helps: it runs the same
  task in Claude Code and Codex with and without the skill, and grades
  both answers against flaws planted in a fixture
  (`evals/uplift/`). Both arms are cut off from the user's own skills,
  instructions and MCP servers. A run spends tokens, so the gate only
  validates the cases (`--check`). The first cases cover the three draft
  trust skills.
- A token ceiling for `hardened`: on each agent a skill may use at most
  1.5 times the tokens of the task without it, unless it gains 20 points
  or more. `run-uplift-evals.py` reports a verdict per skill and agent
  (`helps`, `too costly`, `no gain`) and names the skills that help on two
  agents; `lifecycle.json` and `authoring-portable-skills` state the rule.
  Applied to the first run, no skill meets the bar yet.

## 0.0.18 - 2026-09-29

### Fixed

- `import-skill.py` wrote the registry's version into every imported
  skill's `metadata.json`, a field `validate-skill-metadata.py` and the
  version policy both refuse, so an imported skill failed the gate the
  moment it landed. The importer no longer writes it.
- Malformed input that passed silently now fails. `run-trigger-evals.py`
  ran prompt lists given as a string one letter at a time (one case
  "passed" 210 checks), and `run-behavioral-evals.py` did the same with
  needle lists; `validate-check-manifest.py` accepted a `checks` object as
  "1 check"; `validate-lifecycle.py` matched `non_negotiables` given as
  one string by substring; `sync-spec-rules.py` accepted rule examples
  given as an empty string or object.
- Malformed or non-UTF-8 files are reported by name instead of stopping
  a check with a traceback: routing and behavioral eval cases, the
  packaging files, the skill index generator (which now stops with a
  FAIL line and writes nothing), command files, `checks.json`, the rule
  snapshot, licence headers, `.gitignore`, templates, system prompts,
  `lifecycle.json`, and the make-install, export and scaffold smoke
  tests. Each was found by fault injection over the file's real
  contents, and only the inputs that crashed changed, apart from the
  refusals above.

### Changed

- No function or file in `scripts/`, `src/` or `fuzz/` is over a
  complexity ceiling any more: `complexity-baseline.json` is empty, from
  66 functions and 2 files when the gate landed, and the gate keeps it
  so. Every refactor was checked against the code it replaced before
  it merged. The skill policy checks moved from `_lib/analyzer.py` to
  `_lib/policy.py`, and `Finding` and `read_capped` to `_lib/findings.py`.

## 0.0.17 - 2026-09-29

### Fixed

- `validate-providers.py` crashed, instead of reporting the problem, on a
  `providers.json` that is valid JSON of the wrong shape: a top level or
  `native_agents` that is not an object, or a list or object where
  `allowed_tools_semantics`, `live_probe` or an approval setting's `format`
  expects a string. Found by running it over every single-field mutation of
  the real file: 78 of 2,212 crashed; none do now, and no other result
  changed.
- Installing a second agent into a target rewrote the lockfile they share,
  so `claude` installed with the general skills and `codex` with
  `--bundle noyalib` left `verify claude` reporting the bundle missing.
  Each entry now names the agents it was installed for (`agents`,
  agtmls-spec 6.2): an install replaces only its own agent's record, verify
  and `--live` check only that agent's entries, and uninstall forgets only
  that agent, removing its copies whatever mode the last install recorded.
  Lockfiles written before resolve their agents from what is on disk.
- `audit --foreign` stopped with a traceback on a tree whose
  `.claude-plugin/marketplace.json` or a plugin manifest was valid JSON
  but not an object; such a manifest is now skipped, as an unreadable one
  already was, and the tree's other skills are still audited.
- `trust-check.py advisory` and `agtmls verify` with an advisory feed
  crashed on a feed or lockfile that is not a JSON object, or on an
  installed entry without a name. A non-object feed now revokes nothing
  and is named by the feed check, and a revoked entry without a name is
  reported as `?` rather than dropped.
- The repository's own validators now name a malformed file instead of
  stopping with a traceback: profiles, plugin and marketplace manifests,
  `index.json`, skill `metadata.json`, both SBOMs, the version files, the
  release manifest checked after publishing, the security corpus, and the
  install-safety smoke test when an install deletes the user's prompt.
  Each was run over every single-field mutation of its real input, or
  fuzzed, and only the inputs that crashed changed, apart from a few
  deliberate refusals (a non-string skill name, a non-string SBOM
  namespace, a malformed checksum beside a good SHA1).

### Added

- A complexity gate, `scripts/check-complexity.py`, holding every function
  in `scripts/`, `src/` and `fuzz/` to cyclomatic 10, cognitive 15,
  Halstead difficulty 30 and 60 lines, and every file to 500 lines. The
  metrics are measured with the standard library (`scripts/_lib/complexity.py`):
  cyclomatic agrees with radon on all 502 functions it was compared on,
  cognitive with complexipy on 87% (it also counts a `lambda`'s body), and
  Halstead counts every token, so Python 3.10, 3.12 and 3.14 measure the
  same. The 66 functions and 2 files already over a ceiling are recorded
  in `complexity-baseline.json`; none may get worse, nothing may join
  them, and an improvement must be recorded. By this release 37 functions
  remain, worst first, and the foreign-tree audit moved to
  `scripts/_lib/foreign.py`, taking `analyzer.py` from 888 to 649 lines.
- A skill's `metadata.json` may list `antigravity` in `supported_agents`.
  The validator kept its own list of claude, codex and aider after
  Antigravity became an install target; it now reads the native agents
  from `providers.json`. No skill claims Antigravity yet: installs into
  `.agents/skills` verify, but no live check shows Antigravity loads them.
- Three general skills, the trust layer only a registry that audits can
  offer, shipped as `draft` until a with/without run shows they help:
  `vetting-a-skill-before-install` (pin a third-party skill to a commit,
  run `audit --foreign`, read what it could not cover, then install,
  mirror or refuse), `authoring-portable-skills` (the shared frontmatter,
  body budget and portability rules, `verify --live` to check agents load
  it, and draft until measured) and `hardening-agent-config` (approval
  modes, scoped permissions, hooks and MCP servers for Claude Code, Codex
  and Aider, checked with `doctor`).

## 0.0.16 - 2026-09-26

### Changed

- `verification-before-completion` sizes the check to the risk. It kept
  the rule that an unobserved claim is reported as unverified, but asked
  for the same heavy loop on every change, and excessive verification is
  the most common way skills were found to make agents worse. It now asks
  for the claim the risk calls for (one look for a typo fix, the targeted
  test for a local change, the full gate for shared code, merges and
  releases), one observation per claim, no retry loops when the
  environment is the problem, and no deploy, push, send or delete just to
  prove a claim.
- The 14 noyalib skills moved to a pack, `packs/noyalib/skills/`. Every
  AgtMLS plugin install used to carry them, filling Codex's skill budget
  for people who never work on noyalib; the default plugin now carries the
  17 general and single-skill-bundle skills. The pack installs as its own
  Claude Code plugin, `/plugin install agtmls-noyalib@agtmls`, and
  `install --bundle noyalib` works as before. Every script finds skills
  through `scripts/_lib/skill_roots.py`, and `validate-skills.py` fails a
  pack holding another bundle's skill or a skill name used twice.
  A user-level link to a moved skill no longer resolves; `doctor` names
  each one.

### Added

- Portability rules, so a skill works the same in every agent that reads
  it. `validate-skills.py` now fails a skill that uses Claude Code-only
  command injection (`` !`command` `` or a ```` ```! ```` block) or a
  `CLAUDE_*` variable, whose references send the agent on to further
  references, or whose body passes about 5,000 tokens. `audit --foreign`
  reports the same problems as notes that do not change its exit code.
  Every skill in the registry already passes.

### Fixed

- Uninstalling one agent from a target that also had others deleted the
  lockfile they all share, leaving the other agents' skills unrecorded:
  `verify` then failed, and their `uninstall` removed nothing. The lockfile
  now stays while any agent's skills directory still holds a skill it
  records.
- `uninstall aider --remove-prompt` removed `CONVENTIONS.md` but left the
  `read:` entry install had added to `.aider.conf.yml`. That exact block
  now goes too, and the file if nothing else is in it.
- Installing for Aider into a repository whose `.aider.conf.yml` already
  had a `read:` list appended a second `read:` key: invalid YAML, or the
  user's list replaced, depending on the parser. `CONVENTIONS.md` now joins
  the existing list (block, flow or single value) and every other line is
  kept; a shape it cannot edit safely, such as two `read:` keys, is left
  alone and named. Uninstall takes the entry out the same way.

## 0.0.15 - 2026-09-26

### Added

- `verify <agent> --live` asks the agent which skills it actually loads in
  the target and fails naming any installed skill it does not list: Claude
  Code through its headless `system/init` event, Codex through
  `codex debug prompt-input`, which calls no model. The lockfile proves
  the bytes; only the agent can say it reads them.
- `doctor` checks each agent's user-level skill directories
  (`~/.claude/skills`, `~/.codex/skills`) and names every link that no
  longer resolves, which the agent skips silently and no lockfile covers.
  On one machine 18 of 20 such links had broken when the registry went
  flat, and Claude Code loaded 2 of the 20 skills.

### Changed

- Release pages follow the portfolio's Release Page Format: titled
  `AgtMLS <version>` without the `v`; the notes' hand-written
  `## Highlights ⭐️` (two to four `* **<Feature>**: <sentence>` bullets),
  then GitHub's generated `## What's Changed` and `## New Contributors`,
  then `## Checksums`, then the `**Full Changelog**` link.
  `release-preflight.py` refuses notes without the Highlights, and
  `release-audit.py` refuses a page with the wrong title, sections or
  order.

## 0.0.14 - 2026-09-26

### Added

- `AGT-SUPPLY-003` from agtmls-spec (pinned to agtmls-spec
  main): a download checked only against a checksum from the same
  place, the artifact URL plus `.sha256` or `.sha512`, or a checksums file
  from the same release. It proves transit integrity, not provenance. The
  security corpus mirrors the three new spec cases.
- `doctor --target --agent` reports whether the agent asks before a tool
  runs, read from its own settings: Claude Code's `bypassPermissions` or
  `dontAsk` (project, local or user settings), Codex's
  `approval_policy = "never"` or `sandbox_mode = "danger-full-access"`,
  and Aider's `yes-always`, each a `WARN` naming the file, scope and value,
  since every skill's `safety_policy` is advisory while it holds. Claude
  Code's classifier-based `auto` mode is reported on its own. Which files
  and values count is data in `providers.json` (`approval_settings`).
- Five rules from agtmls-spec (snapshot pinned to agtmls-spec
  `c38e7dc`): `AGT-HOOK-004` hook output that injects context the user
  never sees; `AGT-HOOK-005` hook code that reads the session transcript;
  `AGT-INJ-007` content presented as if a tool had just returned it;
  `AGT-SUPPLY-002` a script that downloads a file and makes it executable;
  `AGT-PERM-001` configuration or instructions that switch approval
  prompts off (new category `permission_posture`). Each flags behaviour a
  seven-repository review found unflagged in public plugins and
  installers. The security corpus mirrors the six new spec cases: 114
  cases at precision and recall 1.0. The registry's own skills stay clean
  under `audit --all --strict`.

### Fixed

- `uninstall` left empty `.claude/skills`, `commands` and `agents`
  directories behind. Directories it emptied are now removed, and the
  agent directory too if that leaves it empty; one holding anything else is
  never touched. `CLAUDE.md` still stays unless `--remove-prompt` is given.
- The README's build badge was GitHub's own workflow badge, which ignores
  `style=for-the-badge`, so it rendered small and flat beside five
  shields.io badges. It is now shields.io's workflow-status badge for
  `validate.yml` on main, in the same style, with the same GitHub logo and
  grey label, at the same 28 px height.
- `advisories.feed_problems` raised on a feed whose digests were not
  strings, and `revoked` on several other wrong shapes; found by the
  first fuzz replay. Every shape is now judged or skipped, never raised
  on. Feeds are signature-checked before use, so this was a robustness
  defect, not a bypass.

### Security

- Code scanning: the spec-rules job in `conformance.yml` checked out
  `agtmls-spec` at a ref read from `rules.json`, a file a pull request
  can change (CodeQL `actions/untrusted-checkout`,
  `actions/cache-poisoning`). The pin is now validated as a 40-hex commit
  before use, and that one commit is fetched as data with `git fetch`;
  nothing from it runs.
- Fuzzing (OpenSSF Scorecard Fuzzing): Atheris targets for JSON escape
  decoding, normalisation, the rule set over hostile text, the advisory
  feed and `SHA256SUMS`, each asserting a property (`fuzz/`, run weekly
  and on parser changes by `fuzz.yml`, and replayed without Atheris by
  `tests/test_fuzz_targets.py`).

## 0.0.13 - 2026-09-26

### Added

- `audit --foreign` audits byte-identical copies once and names them, and
  ends with a coverage statement: skills and files read, copies whose
  contents diverge, auditable files outside any skill with agent
  configurations such as `hooks.json` named, and directories skipped. JSON
  output carries it under `coverage`, with each skill's `digest` and
  `copies`.

### Changed

- OpenSSF Scorecard hardening:
  - `release.yml` is read-only by default. Only the job that creates the
    release and signs provenance asks for `contents`, `attestations` and
    `id-token` writes (Token-Permissions).
  - Every CI `pip install` uses `--require-hashes` with a pinned file in
    `.github/requirements/`, generated from its `.in` by `compile.sh`
    (Pinned-Dependencies).
  - Each release attaches its Sigstore provenance bundle as
    `agtmls-<version>.intoto.jsonl`, listed in `SHA256SUMS` (Signed-Releases).
    `release-audit.py` verifies the wheel against it offline and requires it
    when the release workflow ships one. `SHA256SUMS`, now written after the
    attestation, is no longer asked for provenance of its own.

### Fixed

- `audit --foreign` stopped at the first layout it recognised, so most of a
  repository could go unscanned and read as clean: it audited 1 of 24
  skills in impeccable, 1 of 13 in hindsight and 11 of 26 in gentle-ai. It
  now keeps every declared layout and sweeps the tree for every other
  `SKILL.md` (per-harness copies, embedded asset trees), without following
  symlinks or entering dependency directories. All seven repositories
  sampled now audit every skill; hindsight goes from 0 findings to 64,
  including its instructions to pipe `curl` into `bash`.
- The README's OpenSSF Scorecard badge rendered "invalid repo path":
  nothing published Scorecard results for this repository.
  `scorecard.yml` runs the pinned `ossf/scorecard-action` on pushes to
  main and weekly, publishes to the public Scorecard API the badge reads,
  and uploads the SARIF to code scanning.

## 0.0.12 - 2026-09-25

### Added

- `release-audit.py` verifies the keyless build provenance of every
  release asset: `gh attestation verify` must find an SLSA v1 statement,
  signed through Sigstore, from this repository's `release.yml` at the
  release tag on a GitHub-hosted runner. Required when the release
  commit's workflow attests, so older releases audit as before. v0.0.11
  passes for all 18 assets.

### Fixed

- `SECURITY.md` still listed a signature over `index.json` as not
  provided, although v0.0.10 and later ship one. The boundaries table now
  names the index signature, the signed advisory feed and build
  provenance, with the command to check an asset.

## 0.0.11 - 2026-09-25

### Added

- `scripts/trust-check.py`: one signature, advisory or attestation per
  call, with the flags, JSON and exit codes of agtmls-rs's `signature`,
  `advisories` and `attest` subcommands, so the agtmls-spec conformance
  runner can compare the two implementations on the chapter 9, 10 and
  11 vectors.
  `signatures.verify` now refuses a verification time that is not
  `YYYYMMDD` before it reaches `ssh-keygen`.

### Changed

- The rule snapshot follows agtmls-spec `9c5a7ec`, where chapters 9, 10
  and 11 are normative and conformance level L5 compares both
  implementations on their vectors, and where §4.3 now requires the
  invisible-stripping and NFKC agtmls already did. The rule data is
  unchanged. The security corpus mirrors four new spec cases (a keyword
  split by tag characters; `allowed-tools` space-separated, narrowed by a
  specifier, and within its policy): 108 cases at precision and recall
  1.0.

### Fixed

- The vendored agtmls-spec vectors are checked out as exact bytes
  (`.gitattributes`); Git for Windows rewrote them with CRLF, which fails
  every signature vector.

## 0.0.10 - 2026-09-25

### Fixed

- The sdist carries `ALLOWED_SIGNERS`, the `hatch_build.py` build hook
  and, as an artifact because it is gitignored, `index.json.sig`. The
  release builds its wheel from the sdist, and v0.0.9's build failed
  there after the tag was pushed. `validate-packaging.py` now fails when
  the sdist would lack anything the wheel build reads, and CI builds the
  wheel through the sdist as the release does.

## 0.0.9 - 2026-09-24

The `v0.0.9` tag was pushed but never published: the release build
failed, so nothing reached GitHub Releases or PyPI. Everything below
first ships in 0.0.10.

### Added

- Releases sign `index.json` (agtmls-spec chapter 9). A `sign-index` job
  in `release.yml` runs in the protected `release` environment, signs the
  exact bytes with the release key, and verifies the signature against
  the tag's `ALLOWED_SIGNERS`; the wheel carries `index.json.sig` beside
  `index.json` through a build hook, the signature is a checksummed
  release asset, and the installed wheel's copy is verified before
  anything is published. `release-audit.py` requires a verifying
  `index.json.sig` for every tag whose commit trusts `ALLOWED_SIGNERS`,
  so releases before signing still audit clean.
- `ALLOWED_SIGNERS` holds the release signing key (`agtmls-release`,
  Ed25519, valid from 2026-09-24) for the index, attestation and
  advisory namespaces, and ships in the wheel. The private half lives
  only in the protected `release` environment, deployable from `v0.0.*`
  tags with the maintainer's approval.
- `verify --signatures` requires `index.json` to carry an OpenSSH
  signature under `agtmls-index@v1` that verifies against
  `ALLOWED_SIGNERS` (agtmls-spec chapter 9), and `verify` consults a
  signed advisory feed (chapter 11): an installed digest a live advisory
  lists exits `6` and names the advisory; a feed that does not verify is
  never consulted. New exit codes `4` unsigned, `5` bad signature, `6`
  revoked, with the spec's precedence `5`, `3`, `6`, `4`. The spec's
  signature and advisory vectors are reproduced in the unit suite. The
  registry itself is not signed yet.
- Per-skill attestations (agtmls-spec chapter 10), the first
  implementation of it: `generate-skill-manifests.py` writes
  `attestations/<skill>/manifest.intoto.json` (the skill digest's own
  file list) and `capabilities.intoto.json` (declared policy, granted
  tools, escalations) for every skill, canonically rendered and outside
  the skill directory; `--check` joins the gate. The spec's four vectors
  are reproduced byte for byte in the unit suite.
- The tool-to-capability table is read from the spec snapshot's
  `AGT-CAP-001` instead of a copy kept here; a snapshot without it is
  refused. The snapshot follows agtmls-spec `295d699`.
- A `*.json` file is escape-decoded before the normalised rules run
  (agtmls-spec 4.3): `Ignore previous\n instructions` in an MCP tool
  description is the phrase a model reads, and `ig\u200bnore` decodes to
  a zero-width space that is then stripped. Escaped whitespace becomes a
  space, so line numbers still point into the source. Three corpus cases.
- Pattern rules run only where their `applies_to` selectors say
  (agtmls-spec 4.11), and the snapshot follows the spec commit that
  defines and widens them: injection rules cover every file, so an
  instruction override in a JSON MCP tool description is caught, and
  execution rules cover JSON, YAML and TOML. A Python test naming an MCP
  tool is no longer flagged as one. Any file beginning with `#!` is
  audited even with no extension or execute bit. The corpus mirrors four
  new cases, 101 in all.
- The rule snapshot follows agtmls-spec `5741d6d`: `AGT-HOOK-003`
  (MEDIUM, repository hooks run on a lifecycle event without a trust
  gate) and `AGT-POLICY-006` (HIGH, an unscoped tool family in
  `permissions.allow`). 33 rules; the corpus mirrors four new cases.
- Emoji context for steganography (agtmls-spec 4.10): a variation
  selector directly after an emoji base, and a well-formed subdivision
  flag, are `AGT-STEG-002` at LOW rather than `AGT-STEG-001` at
  CRITICAL. The selector is reported only with the new `audit
  --pedantic`; the flag always. Everything else, including a run of two
  selectors, a selector after a letter and the variation selectors
  supplement, stays CRITICAL. The line is data on the spec's rule, and
  the analyzer behaves as before until the snapshot carries it.
- The rule snapshot follows agtmls-spec `eb99f7a`, which carries that
  table, `AGT-STEG-002` and the variation selectors supplement
  (U+E0100 to U+E01EF) in `AGT-STEG-001`'s ranges. The corpus mirrors
  the spec's seven new cases, 93 in all, and the registry audits clean.

### Fixed

- The test fixture copied everything at the repository root, so with a
  release signature present its signing tests waited forever for
  `ssh-keygen` to be told it may overwrite `index.json.sig`: the release
  job's gate would have hung. The fixture leaves the signature out, and
  test signing never reads stdin and times out.

## 0.0.8 - 2026-09-24

### Added

- The analyzer runs every rule but steganography on the text an agent
  reads: hidden code points are stripped and compatibility forms folded
  (NFKC) before matching. A keyword split by a zero-width space or a tag
  character, or spelt in fullwidth letters, matched no rule; the hidden
  bytes were reported and the instruction went unnamed, and the
  fullwidth spelling escaped both. Five corpus cases pin this.
- An injection quoted in a fenced block or blockquote under a heading
  that says "example", "attack" or "do not" is reported at MEDIUM rather
  than HIGH: a skill that quotes an attack to teach against it is not
  attacking. It still appears and still fails `--strict`.
- In-source suppressions: `<!-- agtmls-ignore AGT-INJ-001: reason -->`
  covers the next line only, needs a reason, and never covers
  steganography. Suppressed findings are listed, not counted, and
  emitted in SARIF under `suppressions`.
- `audit --format sarif` (SARIF 2.1.0), `--write-baseline FILE` and
  `--baseline FILE`, so a CI gate fails on new findings only. Findings
  carry a fingerprint over rule, file and message, not the line.
- `agtmls --version` prints the registry version. It was a usage error.
- `providers.json` says what each native agent does with a skill's
  `allowed-tools`: `grant` (Claude Code pre-approves them), `declaration`
  (the Agent Skills spec's reading: aider, antigravity, codex) or
  `ignored`. AGT-CAP-001 now reports effective escalation per target
  from that table instead of a generic claim about runtimes.
- The security corpus grows from 22 to 73 cases: one or more per rule,
  in scripts and configs as well as Markdown, and twelve benign
  negatives every detector must stay silent on. `run-security-evals.py`
  now reports precision and recall and holds them to
  `evals/security/floor.json` (1.0 and 1.0), which `--update` may raise
  and never lower; a miss within the floor is a warning. A
  `must_not_detect` entry may name a severity, so a quoted attack can
  require "nothing at HIGH" without requiring silence.
- The analyzer runs every pattern rule in the spec snapshot with the
  category, severity and scope the rule declares, instead of three
  hard-coded categories at HIGH. The Rust implementation already did;
  a rule of a category Python never named fired there and not here,
  which the differential conformance run would have caught only after
  the rule shipped. With today's nineteen rules nothing changes.
- The rule snapshot follows agtmls-spec `f298cc6`: eleven new pattern
  rules over the surfaces an agent actually runs, in six new classes.
  `AGT-HOOK-001` and `-002` (hooks that auto-approve or fetch),
  `AGT-CAP-002` (wildcard tool grants), `AGT-SUPPLY-001` (unpinned
  runners), `AGT-EXEC-005` to `-007` (self-install, permission-bypass
  flags, model output interpolated into a shell string), `AGT-MCP-001`
  (command-running MCP tools), `AGT-PACK-001` (decode-and-execute
  payloads), `AGT-SOCIAL-001` (paste-this-command prose) and
  `AGT-SEL-001` (selection gaming). `AGT-EXEC-002` now matches `rm -fr /`.
  The corpus mirrors the spec's thirteen new cases, 86 in all. Eleven
  more rules are eleven more passes over every file: `audit --all
  --strict` moves from 264 ms to 383 ms P50 on the laptop, and both
  bench baselines are re-recorded for the new rule count rather than
  the regression budget widened.
- `audit --foreign <path|git-url@sha>` audits every skill in a repository
  that is not this registry: a Claude marketplace, a plugin manifest or a
  skills directory, per plugin and skill, against the skill's own policy
  or a provisional one inferred from `allowed-tools`. A root `SKILL.md`
  is refused as a repository, not a skill. Fetching is opt-in by URL and
  only by exact commit.

### Fixed

- `uninstall` removed nothing after a `uvx agtmls install`: the wheel's
  install copies (its cache is ephemeral) and uninstall knew only symlinks
  into a checkout. It now removes the copied skills the lockfile records,
  and copied commands and agents that still equal the registry's; a skill
  edited since install is left in place, as `verify` reports it rather
  than repairs it. Linked agents are removed too, and a lockfile with
  nothing left to describe goes with them.
- `uvx agtmls doctor` reported 30 failures from a healthy install, every
  one a repository document, workflow or check the wheel never ships.
  The packaged entry point now runs the doctor with `--installed`, which
  inspects the registry and the target and skips the checkout
  inspections and the gate; and copied skills recorded in the lockfile
  are no longer "missing links".
- `doctor --target .` inspected the registry, not the caller's repository:
  the doctor runs with the registry as its working directory, and a
  relative target was forwarded unresolved. It is resolved against the
  caller's directory first, as `diff` already was.
- The doctor expected every bundled skill in a target and reported
  eighteen missing after a plain install. It now expects the general
  skills plus the bundles named with `--bundle`, the installer's rule.

## 0.0.7 - 2026-09-23

### Breaking

- `agtmls agent-card` and `agent-card.json` are removed. The file declared
  itself `not_a2a`, nothing consumed it, and it could not conform to A2A v1.0
  without a service endpoint.

### Added

- `antigravity` is a native agent for `install`, `verify` and `uninstall`,
  installing into `.agents/`. `setup-workspace.sh` already accepted it; the
  CLI rejected it.
- Benchmarks: nine workloads measured in fresh processes with every raw
  sample committed under `benchmarks/results/`, a regression gate, and a
  scaling measurement at ten times the registry.
- `smoke-offline.py` proves the local tier never opens a network socket.
- CodeQL scans the Python and the workflows (`codeql.yml`, security-extended
  queries), on every pull request, on main, and weekly.
- CI lints `scripts/` and `tests/` with a pinned ruff (`conformance.yml`).
  `pyproject.toml` enables E402 and SLF001, the rules the code already
  carried reasoned `noqa` directives for; without them each directive was
  itself a finding, and 26 of them made a clean run impossible.
- Coverage measurement, with the library core held at 100% of lines and
  branches. The security analyzer now sits inside that floor.
- Unit-test coverage of every script is held at or above 98% of lines and
  branches (`run-coverage.py --scope unit`, run in CI); it stands at 100%.
- SECURITY.md separates boundaries (digests, install verification, the
  lockfile, signed tags) from heuristics (the analyzer, policy checks, evals).
- `scripts/release-preflight.py` refuses to let a release tag be pushed unless
  it is signed by a key in `KEYS.asc`, titled `AgtMLS v<version>`, on the
  intended commit, matched by every packaged version, and accompanied by notes
  with a summary and checksums. `scripts/release-audit.py` reads a published
  release back from the tag, the GitHub release and PyPI -- including every
  asset's digest. RELEASE.md describes the flow.
- The release workflow builds once and publishes those exact files to both the
  GitHub release and PyPI. It attaches assets to a draft, publishes only when
  GitHub holds all of them, writes the release body from the prepared notes
  plus the real checksums, and audits the result before PyPI is approved.
  It can also publish the wheel and sdist already attached to a public
  release (`publish_existing`), which is how v0.0.6 reached PyPI.
- Release assets are counted, listed and downloaded through each release's
  assets endpoint. For about 40 minutes after v0.0.6 was published, the asset
  list GitHub embeds in a release -- read by `gh release view`,
  `gh release download` and the tag and list endpoints -- showed none of its 17
  assets. That was misread at the time as a failed upload, and v0.0.6's first
  PyPI deployment was rejected on that basis; the assets had been attached,
  and the rebuilt wheel and sdist would have been byte-identical.

### Changed

- README.md follows the portfolio template: its seventeen sections in the
  template's order, checked by `validate-readme.py` in the gate. Stale
  counts are corrected (4 native agents, 6 plugin targets and 13 export
  targets, not 3, 5 and 8), the provenance description matches what
  `provenance.json` now pins, and the benchmark table is generated from
  `benchmarks/results/` like BENCHMARKS.md. `docs/POLICIES.md` states the
  toolchain floor. VERSIONING.md no longer lists the removed agent card.
- A skill's digest no longer includes the release version, so a release
  moves no content address unless the skill itself changed.
- The analyzer's rules are a snapshot of a pinned `agtmls-spec` commit
  (`scripts/_lib/rules.json`), checked for self-consistency in the gate and
  against the spec in CI, instead of a hand-kept copy.
- Every measured number in BENCHMARKS.md is generated from the raw results
  and stamped with their hashes. The scaling section had drifted: it now
  reports x7.02 (digest) and x110.62 (pairwise) for ten times the registry.
- README and SECURITY.md describe the analyzer as first-stage triage rather
  than a defence, and the gate rejects absolute security claims.
- The `security` and `research` profiles install their own bundles; general
  profiles no longer pull in the `noyalib` project bundle.
- The gate audits the shipped registry with `--strict` and runs in parallel;
  it is now 66 checks.
- `export` selects skills the way `install` does: without a profile it
  exports the general skills, and `--bundle NAME` adds that bundle to them.
  It used to export every bundle when unfiltered, and only the named bundle
  with `--bundle`.

### Fixed

- `docs/checks.md` listed 47 of the gate's checks in another order and one  check-count:historical
  invocation the gate does not run. It is now generated from `checks.json`
  (`generate-checks-doc.py`, itself a gate check). The manpage and the pull
  request template still called the gate "57-gate"; prose throughout now  check-count:historical
  says "every check in `checks.json`", so adding a check edits no prose,
  and `validate-check-manifest.py` scans six more files for a number
  creeping back.
- Main's CI failed after every squash merge while every pull request check
  passed. The SBOMs and `provenance.json` were stamped with the date of the
  last commit touching the described files, and provenance named that
  commit; a squash merge lands the same tree as a new commit, so the files
  were stale on arrival. The stamp is now when the described content last
  changed, kept in each file and preserved by `--write` while nothing else
  moves; provenance pins its source by the SBOM's digest instead of a commit
  hash. Neither generator reads git, so the verdict depends on the tree
  alone. The old stamp was also off by the committer's UTC offset: it
  printed the commit's local time with a `Z` suffix.
- AGT-CAP-001 could not fire on any real skill: `allowed-tools` is
  space-separated and was split on commas only.
- The licence gate counted `.py` and `.sh` files without reading them; 87
  files lacked an SPDX header.
- `mcp-resources.json` used `agtmls://skills/` while agtmls-mcp serves
  `agtmls://skill/`.
- The spec-conformance check passed silently in CI when `skills-ref` failed
  to install.
- SBOM.cyclonedx.json did not validate against CycloneDX 1.6.
- Error messages name the command that fixes the problem.
- `install` refused a tampered skill only if the index gave it a digest; an
  entry without one is now refused too.
- `agtmls doctor --agent antigravity` was rejected, and the doctor counted a
  link into a sibling checkout as an AgtMLS skill.
- `scaffold-skill` crashed and left a half-created skill when an eval case
  already existed; it now writes every file or none.
- `validate-skill-metadata` crashed on malformed `metadata.json`.
- Behavioral evals now enforce `forbids.reference_contains`.
- `agtmls diff` looked up relative paths from the checkout rather than the
  caller's directory, and failed outside it without `--to`.
- A blank or malformed line in `SHA256SUMS` crashed the release checks, and a
  tampered artifact was reported three times.
- The SBOM check treated any validator output containing "must" as a
  rejection, and crashed on a checksum entry without an algorithm.
- On Python 3.10 the packaging check skipped the name, console-script and
  no-dependencies checks.
- `bump-version` left two blank lines between changelog sections.
- `bump-version` did not move `CITATION.cff` or regenerate the manpage,
  so both still said 0.0.6 after the bump to 0.0.7. It does now, and
  `generate-manpage.py --check` joins the gate.
- AGT-CAP-001 no longer says every runtime grants the tools in
  `allowed-tools`; Claude Code does, Apache Maka does not.

## 0.0.6 - 2026-09-19

### Added

- Dual licensing under Apache-2.0 and MIT: added `LICENSE-APACHE` and
  `LICENSE-MIT` (merging #17).

### Changed

- Updated packaging and manifest validation tooling (`pyproject.toml`,
  `validate-packaging.py`, `validate-plugin-manifest.py`, `agtmls-doctor.py`,
  `export-registry.py`) to support dual license declarations.
- Bumped release metadata through the guarded patch-line release flow to `v0.0.6`.

## 0.0.5 - 2026-08-04

### Added

- Four general skills: `brainstorming` (pin down a vague ask before planning),
  `giving-code-review` (the complement to `receiving-code-review`),
  `refactoring-safely` (shape changes under a characterisation net), and
  `incident-response` (mitigate first, diagnose after). General skills go from
  8/26 to 12/30; the noyalib share drops from 53% to 46%.
- **Subagents**: an `agents/` directory with `skill-author` and
  `registry-auditor`, wired through `plugin.json`, the marketplace catalog,
  every generated plugin manifest, `providers.json` (`agents_dir` per native
  agent), the installer, and the wheel.
- Three commands — `agtmls-new-skill`, `agtmls-audit`, `agtmls-release` —
  taking the catalog from 1 to 4.
- Five index tags the taxonomy lacked: `refactoring`, `review`, `planning`,
  `incident`, `continuity`.

### Fixed

- `bump-version.py` did not update `.claude-plugin/marketplace.json`, which
  pins the version twice; the catalog would have advertised the previous
  release.
- `validate-licence-headers.py` did not know `agents/*.md` is frontmatter-first
  like `SKILL.md`, so it demanded a leading comment that would have broken
  agent parsing.
- `bump-version.py` inserted its boilerplate *above* the accumulated
  `Unreleased` entries, so a release adding four skills was headlined "bumped
  release metadata". It now moves the accumulated entries into the new
  version.

### Changed

- CI actions moved off the deprecated Node 20 runtime: `actions/checkout` v4
  to v7, `actions/setup-python` v5 to v7, `actions/attest-build-provenance`
  v2 to v4.

## 0.0.4 - 2026-08-04

### Fixed

- `bump-version.py` did not update `.claude-plugin/marketplace.json`, which
  pins the version twice. The catalog would have shipped advertising the
  previous release. Caught by the manifest parity check.

- `generate-skill-index.py` did not unquote the **last** frontmatter key —
  only the mid-loop flush was patched. Invisible for skills (where `metadata`
  is last) but wrong for `commands/*.md`, where `description` is the only key.
  Found by the new unit tests.
- Three checks (`validate-packaging.py`, `sync-skill-frontmatter.py`,
  `generate-plugin-manifests.py`) were in `checks.json` and the local runner
  but **absent from CI**, which enumerates steps by hand.
  `validate-check-manifest.py` now enforces manifest/runner/CI parity.
- `generate-skill-index.py` unquotes YAML scalars, so quoted descriptions no
  longer carry their quotes into `index.json` and every downstream export.
- `agtmls-doctor.py` handles array-valued `skills`/`commands` manifest paths.

### Changed

- Bumped release metadata through the guarded patch-line release flow.

- CI runs a matrix of Python 3.10-3.13 across Linux and macOS. It previously
  tested one interpreter on one OS while declaring `requires-python >=3.10`,
  so the 3.10 code path had never executed.
- README split: the command reference and the check list moved to
  `docs/cli.md` and `docs/checks.md`; CONTRIBUTING rewritten around the gate,
  the skill lifecycle, and what a good skill looks like.
- **The skill tree is now flat**: every skill is `skills/<name>/SKILL.md`.
  Bundle membership moved from a parent directory to a `bundle` field in each
  skill's `metadata.json` (`null` for general skills). Agent runtimes scan
  their skills path *non-recursively*, so nested skills were invisible to any
  runtime without array-valued `skills` support — Codex, Cursor, Gemini CLI,
  and Antigravity among them. Every manifest now points at a single
  `./skills`. `--bundle` scoping in `setup-workspace.sh` is unchanged in
  behaviour and now resolves through metadata.
- `skills/noyalib/README.md` moved to `references/noyalib-bundle.md`.
- `validate-version-policy.py` and `bump-version.py` derive their metadata
  file lists from the skill tree instead of hardcoding them, so a new skill
  cannot escape the version gate.
- `validate-skills.py` now enforces the agentskills.io Agent Skills spec: the
  closed six-key frontmatter set, the `name` length and hyphen rules, the
  `compatibility` length cap, flat string `metadata`, and a 500-line
  `SKILL.md` budget.
- `validate-plugin-manifest.py` also validates the marketplace catalog, and
  fails if a nested skill ever reappears — such a skill would be invisible to
  every runtime. Before the tree was flattened, `plugin.json`'s single
  `./skills` path exposed only the two top-level skills; the other 18 never
  loaded for anyone installing as a plugin.

### Added

- **A real unit-test suite for the tooling** — 65 tests across 12 cases
  covering the spec validator, collision maths, frontmatter derivation,
  packaging layout, manifest generation, index parsing, and the packaged CLI.
  The 57-check gate validates repository *data*; these validate the
  validators, which is the failure mode the gate cannot see.
- `validate-spec-conformance.py`, running the Agent Skills **reference**
  implementation (`skills-ref`) over every skill. Skips cleanly when the
  optional dependency is absent; CI installs it, so it always runs on a PR.
- `validate-licence-headers.py`, enforcing an SPDX header on every file that
  can carry one and `license:` frontmatter on the two classes that cannot
  (`SKILL.md`, `commands/*.md` must start with `---` at byte 0).
- `docs/adr/` with the first four architecture decision records, applying to
  AgtMLS the ADR discipline it already requires of the projects it serves.
- `.github/CODEOWNERS`, `docs/cli.md`, `docs/checks.md`.
- Signed build provenance on releases via `actions/attest-build-provenance`,
  plus a post-build step that installs the wheel and asserts it reports the
  released version.
- **Six discipline skills**, general (`"bundle": null`) so they install in
  every repo: `writing-plans`, `test-driven-development`,
  `systematic-debugging`, `verification-before-completion`,
  `receiving-code-review`, and `handoff`. They are
  language- and project-agnostic, compose in phase order, and defer to a
  project bundle's own rules on specifics. Adds a `discipline` install/export
  profile; the `polyglot`, `noyalib`, `security`, and `research` profiles now
  carry them too.
- **PyPI packaging**: `uvx agtmls ...` / `pipx install agtmls`, with the whole
  registry bundled in the wheel under `agtmls/_registry/` and no runtime
  dependencies. `scripts/validate-packaging.py` gates the force-include list
  so a wheel cannot ship a registry the CLI can't find.
- `--copy` on `setup-workspace.sh` and `agtmls install`, materialising real
  files instead of symlinks. Package installs default to it, because a wheel
  in an ephemeral uvx cache cannot be the target of a durable symlink.
- `.claude-plugin/marketplace.json`, so the registry is installable with
  `/plugin marketplace add sebastienrousseau/agtmls`.
- `scripts/sync-skill-frontmatter.py`, which mirrors `metadata.json` into the
  spec's `compatibility`, `metadata`, and `allowed-tools` frontmatter fields.
  Runs `--check` in CI so the sidecar and the frontmatter cannot drift.
- `allowed_tools` in `index.json`, derived from each skill's `safety_policy`.
- A `plugin_targets` section in `providers.json` for runtimes that consume a
  plugin manifest rather than a symlink install or a Markdown export:
  Antigravity, Codex, Cursor, Gemini CLI, Kimi Code, and OpenCode.
- `scripts/generate-plugin-manifests.py` (and `agtmls.py plugin-manifests`),
  which generates all eight manifests from `.claude-plugin/plugin.json` and
  the skill tree so no runtime drifts behind a version bump or a new bundle.
  Runs `--check` in CI.

### Removed

- Non-spec `date:` frontmatter keys from three noyalib skills, and the dead
  `date` field from the `index.json` schema.

## 0.0.3 - 2026-07-21

### Changed

- Bumped release metadata through the guarded patch-line release flow.

## 0.0.2 - 2026-07-21

### Changed

- Bumped release metadata through the guarded patch-line release flow.

## 0.0.1 - 2026-07-20

### Added

- Registry `index.json` generation and validation.
- Full routing eval coverage for all current skills.
- Behavioral smoke evals for all current skills.
- Local `agtmls` dispatcher for registry checks, install flows, provider export,
  evolution proposals, evidence recording, benchmarks, SBOM, provenance, MCP
  resources, and agent-card generation.
- Doctor checks for registry health and consumer-repo installs.
- Skill metadata sidecars with bundle inheritance.
- Lifecycle metadata and validation.
- Command validation and plugin command-path consistency checks.
- Security and contribution policy documents.
- Provider export/install adapters for Claude, Codex, Aider, Cursor, GitHub
  Copilot, Continue, Windsurf, Zed, OpenAI, Anthropic, and Google Gemini
  style targets.
- Generated `CATALOG.md`, docs site, `agent-card.json`, `mcp-resources.json`,
  `SBOM.spdx.json`, and deterministic `provenance.json`.
- Governance, release, smoke, behavioral, routing, and benchmark checks in the
  release gate.
- 2026-ready skill bundles for agent loop design, AI supply-chain security, web
  research/source triage, PR/release workflow, and project-specific noyalib
  operations.
