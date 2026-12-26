<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Support policies

## Minimum toolchain

| | Policy | Enforced by |
| :--- | :--- | :--- |
| **Python floor** | 3.10 (`requires-python = ">=3.10"`) | `pyproject.toml` |
| **Tested versions** | 3.10, 3.11, 3.12, 3.13 and 3.14 on every push to `main`; 3.10 and 3.14 on pull requests | the `checks` matrix in `.github/workflows/validate.yml` |
| **Platforms** | Ubuntu and macOS: the CLI and the repository gate. Windows: the CLI (install, verify, uninstall) and the Python installer it uses; the gate drives bash scripts and needs Linux or macOS | the same matrix, and `.github/workflows/windows.yml` on Python 3.10 and 3.14 |
| **Runtime dependencies** | None; the standard library only | `AGENTS.md` invariant 2, and a wheel with no `Requires-Dist` |

The floor is raised only when the oldest supported version reaches upstream
end of life.

## Release line

Releases stay on `0.0.x` and move by exactly `0.0.1`; see
[`VERSIONING.md`](../VERSIONING.md). Until `1.0`, any release may change the
CLI or the registry format, and `CHANGELOG.md` marks such changes under
**Breaking**.

## Security

How to report a vulnerability, and what the analyzer does and does not
prove, is in [`SECURITY.md`](../SECURITY.md).

## CI dependency inventory

The shipped package has zero runtime dependencies (`dependencies = []` in
`pyproject.toml`). CI workflows install only hash-pinned tooling from
`.github/requirements/*.txt`, gated by `scripts/check-dependencies.py` against
`dependency-baseline.json` (which may only shrink) and audited against PyPI
and OSV in `supply-chain.yml`:

| Requirements file | Purpose |
| :--- | :--- |
| `build.txt` | PEP 517 `build` frontend and `hatchling` for reproducible sdist and wheel builds |
| `coverage.txt` | `coverage.py` to hold the 100% statement and branch coverage floors |
| `fuzz.txt` | `atheris` coverage-guided fuzzer for untrusted-input parsers |
| `griffe.txt` | Public Python API breakage check against the previous release tag |
| `ruff.txt` | Static lint check across `scripts/`, `src/` and `tests/` |
| `sbom-validators.txt` | `spdx-tools` and `cyclonedx-python-lib` schema validators |
| `skills-ref.txt` | Upstream `agentskills.io` reference validator |
| `supply-chain.txt` | `pip-audit`, `actionlint` and `zizmor` for advisory and workflow auditing |
| `twine.txt` | `twine check` during release dry runs |
