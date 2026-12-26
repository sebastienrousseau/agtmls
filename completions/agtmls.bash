# bash completion for agtmls -*- shell-script -*-
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT

_agtmls_completions() {
    local cur prev words cword
    _init_completion || return

    local subcommands="audit bench bump-version check check-claims diff docs-site doctor evidence evidence-export evolve export fleet import-skill index install interop list mcp-resources next-version oci-export optimize pack packaging plugin-manifests policy profiles propose-skill provenance provider-install providers registry-verify release-check release-dry-run release-pack restore sbom scaffold-skill search serve-mcp show stats status uninstall usage verify verify-release-assets"

    if [[ $cword -eq 1 ]]; then
        COMPREPLY=( $(compgen -W "${subcommands}" -- "$cur") )
        return 0
    fi

    case "${words[1]}" in
        install)
            if [[ $cword -eq 2 ]]; then
                COMPREPLY=( $(compgen -W "python rust typescript go ruby generic" -- "$cur") )
            elif [[ $cword -eq 3 ]]; then
                COMPREPLY=( $(compgen -W "aider antigravity claude codex" -- "$cur") )
            fi
            ;;
        uninstall)
            if [[ $cword -eq 2 ]]; then
                COMPREPLY=( $(compgen -W "aider antigravity claude codex" -- "$cur") )
            fi
            ;;
        audit|show)
            _filedir
            ;;
        *)
            ;;
    esac
}

complete -F _agtmls_completions agtmls
