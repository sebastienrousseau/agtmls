<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Packaging and Distribution

AgtMLS ships as a zero-dependency Python package and generated distribution
manifests derived from `.claude-plugin/plugin.json` (Decision D1 B).

## Supported distribution channels

| Channel | Source | Command |
| :--- | :--- | :--- |
| PyPI (`uvx`) | `pyproject.toml` | `uvx agtmls==<version> --version` |
| PyPI (`pipx` / `pip`) | `pyproject.toml` | `pipx install agtmls==<version>` |
| Homebrew | [`pkg/homebrew/agtmls.rb`](../pkg/homebrew/agtmls.rb) | `brew install --formula pkg/homebrew/agtmls.rb` |
| Nix flake | [`pkg/nix/flake.nix`](../pkg/nix/flake.nix) | `nix run ./pkg/nix -- --version` |
| Agent plugins | `providers.json` (7 runtimes) | See [`README.md`](../README.md) |

## Regenerating packaging assets

Homebrew and Nix manifests are derived from `.claude-plugin/plugin.json` and
gated in CI by `scripts/generate-packaging.py --check`:

```sh
python3 scripts/generate-packaging.py --write
python3 scripts/generate-packaging.py --check
```

## Container images

Container images are deliberately **not applicable** for AgtMLS (Decision
D1 B; see [`docs/PUBLISHING.md`](PUBLISHING.md#container-images-decision-d1-b)).
CI consumers already have pinned `uvx agtmls==<version>` and `agtmls-action`
without carrying an OS base image that requires continuous CVE patching.

## Post-install verification

After installing from any channel, verify the binary and bundled registry:

```sh
agtmls --version
agtmls doctor --installed
```
