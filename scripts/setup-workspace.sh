#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
# AgtMLS workspace setup script.
#
# Links the AgtMLS system prompt, skills, and slash commands into a
# target repository so a coding agent (Claude Code, Aider, Codex, ...)
# picks them up automatically. Runs from inside the target repo:
#
#   ~/dev/agtmls/scripts/setup-workspace.sh rust aider
#
# Design note — WHERE files must land to be AUTO-LOADED:
#   - The assembled system prompt goes to a REPO-ROOT file the tool
#     reads on its own (CLAUDE.md / AGENTS.md / CONVENTIONS.md). It must
#     NOT live inside the tool's dot-dir — no tool auto-reads
#     `.claude/AGENTS.md` or `.codex/AGENTS.md`.
#   - Skills are linked as LEAF directories (each containing a SKILL.md)
#     directly under `<cli>/skills/<skill>`. Runtimes scan that path
#     non-recursively, so anything two levels deep is undiscoverable — which
#     is why the hub's own skills/ tree is flat too.
set -euo pipefail

AGTMLS_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
TARGET_DIR=$(pwd)
LANGUAGE=${1:-}
AGENT_CLI=${2:-}

# Flags:
#   --skills-only    link skills/commands WITHOUT writing a system prompt
#                    (source the prompt elsewhere, e.g. global ~/.claude/CLAUDE.md);
#                    also cleans up a prompt left by an earlier normal run.
#   --copy           copy skills instead of symlinking, for hubs that do not
#                    persist (an installed wheel under uvx/pipx).
#   --listed-only    link only the general skills named by --skill (a profile's
#                    `skills` list); without it every general skill is linked.
#   --skill <name>   a general skill to link under --listed-only. Repeatable.
#   --bundle <name>  additionally link skills whose metadata.json declares
#                    `"bundle": "<name>"` (e.g. `noyalib`). Repeatable. By
#                    default only GENERAL skills (bundle: null) are linked —
#                    a project's skills never land in an unrelated repo.
SKILLS_ONLY=false
BUNDLES=()
LISTED_ONLY=false
LISTED=()
# The prompt file lives at the target's repo root and may be the user's own
# hand-authored CLAUDE.md / AGENTS.md / CONVENTIONS.md. Overwriting it used to
# be unconditional and silent; it now requires --force, which takes a backup.
FORCE=false
# --dry-run describes every mutation and touches nothing, so a consumer can
# see what lands in their repo before it lands.
DRY_RUN=false
# Symlinks assume the hub stays put. An installed wheel (uvx/pipx) lives in an
# ephemeral cache, so --copy materialises real files instead of dangling links.
COPY=false
UPGRADE=false
_args=("$@")
_i=0
while [[ $_i -lt ${#_args[@]} ]]; do
  case "${_args[$_i]}" in
    --skills-only) SKILLS_ONLY=true ;;
    --copy) COPY=true ;;
    --force) FORCE=true ;;
    --dry-run) DRY_RUN=true ;;
    --upgrade) UPGRADE=true ;;
    --bundle)
      _i=$((_i + 1))
      [[ $_i -lt ${#_args[@]} ]] && BUNDLES+=("${_args[$_i]}")
      ;;
    --listed-only) LISTED_ONLY=true ;;
    --skill)
      _i=$((_i + 1))
      [[ $_i -lt ${#_args[@]} ]] && LISTED+=("${_args[$_i]}")
      ;;
  esac
  _i=$((_i + 1))
done

if [[ -z "$LANGUAGE" || -z "$AGENT_CLI" ]]; then
  echo "Usage: $0 <language> <agent-cli> [--skills-only] [--copy] [--force] [--dry-run] [--bundle <name>]... [--listed-only --skill <name>...]"
  echo "  language:      rust | python | go | cpp | swift | typescript | javascript | ruby | bash"
  echo "  agent-cli:     claude | aider | codex | antigravity (agy)"
  echo "  --skills-only: link skills only; do not write a system prompt"
  echo "  --bundle NAME: also link the NAME project skill bundle (e.g. noyalib); repeatable"
  echo "  --listed-only --skill NAME: link only the named general skills (a profile's list); repeatable"
  echo "  --copy:        copy skills instead of symlinking (for non-persistent hubs)"
  echo "  --force:       back up and overwrite an existing non-AgtMLS prompt file"
  echo "  --dry-run:     print every planned change and exit without touching disk"
  echo
  echo "Example: $0 rust claude"
  echo "Example: $0 python claude --skills-only"
  echo "Example: $0 python agy --skills-only"
  echo "Example: $0 rust claude --skills-only --bundle noyalib"
  exit 1
fi

# In --dry-run every mutation is described instead of performed. Keep all
# writes behind act() so a new one cannot silently escape the dry run.
act() {
  if $DRY_RUN; then
    printf '   [dry-run] %s\n' "$*"
    return 0
  fi
  "$@"
}

mode_note=""
$SKILLS_ONLY && mode_note=" (skills-only)"
$DRY_RUN && mode_note="$mode_note (dry-run)"
echo "🚀 Configuring AgtMLS workspace in $TARGET_DIR for $LANGUAGE using $AGENT_CLI$mode_note"

# 1. Resolve CLI dot-dir and auto-loaded prompt path from providers.json
#    through the single capability helper (Plan P1.5).
if ! _cap=$(python3 "$AGTMLS_DIR/scripts/_lib/capabilities.py" resolve "$AGENT_CLI" 2>/dev/null); then
  echo "❌ Unknown agent CLI: '$AGENT_CLI'" >&2
  echo "   Supported: claude | aider | codex | antigravity (agy)" >&2
  exit 1
fi
IFS=$'\t' read -r CLI_DIR SYS_PATH <<< "$_cap"

# A real directory at a skill's install path that the lockfile does not
# record is someone's own skill of the same name: --copy deleted it with
# `rm -rf` and linking nested the link inside it. Refuse before anything is
# written. The rule lives in _lib/installer.py, shared with Windows installs.
_bundles=$(IFS=,; echo "${BUNDLES[*]:-}")
_listed=$(IFS=,; echo "${LISTED[*]:-}")
if ! $UPGRADE && ! python3 - "$AGTMLS_DIR" "$TARGET_DIR" "$CLI_DIR" "$LISTED_ONLY" "$_bundles" "$_listed" <<'PY'
import sys
from pathlib import Path
root, target, cli_dir, listed_only, bundles, listed = sys.argv[1:7]
sys.path.insert(0, str(Path(root) / "scripts"))
from _lib import installer
names = installer.foreign_skill_dirs(
    Path(root), Path(target), Path(target) / cli_dir / "skills",
    {b for b in bundles.split(",") if b},
    {s for s in listed.split(",") if s} if listed_only == "true" else None,
)
sys.exit(installer.refuse_foreign(names, cli_dir))
PY
then
  exit 1
fi

# A prompt file AgtMLS wrote carries the marker on line 1. Anything else is
# the user's own content: this script used to truncate it unconditionally,
# destroying hand-authored CLAUDE.md files with no warning and no backup.
prompt_is_ours() {
  [[ -f "$TARGET_DIR/$SYS_PATH" ]] || return 1
  head -1 "$TARGET_DIR/$SYS_PATH" | grep -q "Generated by AgtMLS"
}

# Decide about the prompt file BEFORE creating anything: a refusal that has
# already made directories is not a refusal.
if ! $SKILLS_ONLY && [[ -f "$TARGET_DIR/$SYS_PATH" ]] && ! prompt_is_ours; then
  if ! $FORCE; then
    echo "❌ $SYS_PATH exists in $TARGET_DIR and was not generated by AgtMLS." >&2
    echo "   Refusing to overwrite your file. Choose one:" >&2
    echo "     --skills-only  install skills, leave $SYS_PATH untouched" >&2
    echo "     --force        back it up, then overwrite" >&2
    echo "     --dry-run      show every change this command would make" >&2
    exit 1
  fi
  BACKUP="$SYS_PATH.agtmls-backup.$(date -u +%Y%m%dT%H%M%SZ)"
  if $DRY_RUN; then
    echo "   [dry-run] would back up $SYS_PATH → $BACKUP"
  else
    cp -p "$TARGET_DIR/$SYS_PATH" "$TARGET_DIR/$BACKUP"
    echo "💾 Backed up your existing $SYS_PATH → $BACKUP"
  fi
fi

act mkdir -p "$TARGET_DIR/$CLI_DIR/skills"
act mkdir -p "$TARGET_DIR/$CLI_DIR/commands"
act mkdir -p "$TARGET_DIR/$CLI_DIR/agents"

# 2. Assemble the system prompt (base + language profile) at repo root —
#    unless --skills-only, in which case only clean up a prompt a previous
#    run generated (a hand-authored prompt with no marker is left untouched).
if $SKILLS_ONLY; then
  if prompt_is_ours; then
    act rm -f "$TARGET_DIR/$SYS_PATH"
    echo "🧹 Removed the AgtMLS-generated $SYS_PATH (skills-only)"
  fi
else
  echo "📝 Assembling system prompt → $SYS_PATH (repo root, auto-loaded)"
  if [[ -f "$AGTMLS_DIR/system-prompts/$LANGUAGE.md" ]]; then
    profile_note="_base.md + $LANGUAGE.md"
  else
    profile_note="_base.md only"
    echo "⚠️  Language profile '$LANGUAGE.md' not found in system-prompts/. Using base only."
  fi

  if $DRY_RUN; then
    printf '   [dry-run] write %s (%s)\n' "$SYS_PATH" "$profile_note"
  else
    {
      echo "<!-- Generated by AgtMLS setup-workspace.sh — do not edit here."
      echo "     Edit the hub (system-prompts/_base.md + $LANGUAGE.md) and re-run. -->"
      echo
      # $(cat) drops trailing newlines, so the parts join with exactly one
      # blank line: optimize --check refuses a run of them.
      printf '%s\n' "$(cat "$AGTMLS_DIR/system-prompts/_base.md")"
      if [[ -f "$AGTMLS_DIR/system-prompts/$LANGUAGE.md" ]]; then
        printf '\n%s\n' "$(cat "$AGTMLS_DIR/system-prompts/$LANGUAGE.md")"
      fi
    } > "$TARGET_DIR/$SYS_PATH"
  fi

  # 2a. Aider does not auto-read CONVENTIONS.md — register it so it loads.
  #     Added to an existing `read:` list rather than appending a second
  #     `read:` key, which is invalid YAML or replaces the user's list.
  if [[ "$AGENT_CLI" == "aider" ]]; then
    CONF="$TARGET_DIR/.aider.conf.yml"
    if $DRY_RUN; then
      printf '   [dry-run] register CONVENTIONS.md under read: in .aider.conf.yml\n'
    else
      echo "🔧 .aider.conf.yml: $(python3 "$AGTMLS_DIR/scripts/_lib/aider_conf.py" register "$CONF" CONVENTIONS.md)"
    fi
  fi
fi

# 2b. Keep the generated prompt + CLI dir LOCAL and private. The assembled
#     prompt is a per-machine artifact of the hub, not repo content — commit
#     it and it drifts from the hub and leaks your personal config. Add it to
#     the target's .git/info/exclude (a personal, UN-committed ignore) so it
#     stays local and re-running never dirties the working tree. This does not
#     touch the committed .gitignore; skips gracefully outside a git repo.
GIT_DIR_PATH="$(git -C "$TARGET_DIR" rev-parse --absolute-git-dir 2>/dev/null || true)"
if [[ -n "$GIT_DIR_PATH" ]]; then
  EXCLUDE="$GIT_DIR_PATH/info/exclude"
  act mkdir -p "$(dirname "$EXCLUDE")"
  ignore_local() {
    grep -qxF "$1" "$EXCLUDE" 2>/dev/null && return 0
    if $DRY_RUN; then printf '   [dry-run] add %s to .git/info/exclude\n' "$1"; return 0; fi
    printf '%s\n' "$1" >> "$EXCLUDE"
  }
  unignore_local() {
    [[ -f "$EXCLUDE" ]] || return 0
    if grep -qxF "$1" "$EXCLUDE"; then
      if $DRY_RUN; then printf '   [dry-run] drop %s from .git/info/exclude\n' "$1"; return 0; fi
      grep -vxF "$1" "$EXCLUDE" > "$EXCLUDE.tmp" && mv "$EXCLUDE.tmp" "$EXCLUDE"
    fi
    return 0
  }
  ignore_local "$CLI_DIR/"
  # The lockfile records what was installed and what it hashed to. Like the
  # generated prompt it is a per-machine artifact by default, so re-running
  # never dirties the working tree. A team that wants shared verification can
  # remove this line and commit .agtmls/manifest.json deliberately.
  ignore_local ".agtmls/"
  if $SKILLS_ONLY; then
    # No prompt written — drop any stale prompt-ignore entries.
    unignore_local "$SYS_PATH"
    unignore_local ".aider.conf.yml"
    echo "🙈 Kept $CLI_DIR/ local (.git/info/exclude) — skills-only, no prompt"
  else
    ignore_local "$SYS_PATH"
    [[ "$AGENT_CLI" == "aider" ]] && ignore_local ".aider.conf.yml"
    echo "🙈 Kept $SYS_PATH + $CLI_DIR/ local (.git/info/exclude) — private, not committed"
  fi
fi

# 3. Symlink skills and commands so hub updates propagate instantly.
#    The skill tree is FLAT — every skill is skills/<name>/SKILL.md — because
#    each agent runtime scans its skills path non-recursively. Bundle
#    membership is the `bundle` field in each skill's metadata.json, not a
#    parent directory.
#    A GENERAL skill (bundle: null) is always linked; it applies anywhere.
#    A PROJECT skill is linked only when its bundle is named via --bundle, so
#    a project's skills never land in an unrelated repo.
link_or_copy() {
  local src=$1 dst=$2
  if $DRY_RUN; then
    if $COPY; then printf '   [dry-run] copy %s → %s\n' "$src" "$dst"
    else printf '   [dry-run] link %s → %s\n' "$dst" "$src"; fi
    return 0
  fi
  if $COPY; then
    rm -rf "$dst"
    # A directory carries only the files its digest covers: no __pycache__,
    # node_modules or symlink targets that nothing vouches for.
    if [[ -d "$src" ]]; then python3 "$AGTMLS_DIR/scripts/_lib/digest.py" copy "$src" "$dst"
    else cp "$src" "$dst"; fi
  else
    ln -sfn "$src" "$dst"
  fi
}

if $COPY; then
  echo "📦 Copying skills and commands"
else
  echo "🔗 Linking skills and commands"
fi
if $UPGRADE; then
  # Upgrade mode delegates skill replacement to the Python installer so
  # released-digests.json preserves hand edits and renames.json converges.
  _up_args=(python3 - "$AGTMLS_DIR" "$TARGET_DIR" "$CLI_DIR" "$COPY" "$DRY_RUN" "$FORCE" "$LISTED_ONLY" "$_bundles" "$_listed")
  linked=$("${_up_args[@]}" <<'PY'
import sys
from pathlib import Path
root, target, cli_dir, copy_s, dry_s, force_s, listed_s, bundles, listed = sys.argv[1:10]
sys.path.insert(0, str(Path(root) / "scripts"))
from _lib import installer
count = installer.install_skills(
    Path(root), Path(target) / cli_dir / "skills",
    copy_s == "true", dry_s == "true",
    {b for b in bundles.split(",") if b},
    {s for s in listed.split(",") if s} if listed_s == "true" else None,
    upgrade_mode=True, force=force_s == "true",
)
print(count)
PY
)
  linked="${linked##*$'\n'}"
else
  linked=0
  # python3 is already required by the rest of the toolchain (doctor, index,
  # every check); reading one JSON field is not a new dependency.
  while IFS=$'\t' read -r name rel bundle; do
    [[ -n "$name" ]] || continue
    entry="$AGTMLS_DIR/$rel"
    # The rule of scripts/_lib/selection.py: a named bundle's skills, then
    # every general skill, or with --listed-only only the skills --skill names.
    want=false
    if [[ -n "$bundle" ]]; then
      for b in "${BUNDLES[@]:-}"; do [[ "$b" == "$bundle" ]] && want=true; done
    fi
    if ! $want && $LISTED_ONLY; then
      for s in "${LISTED[@]:-}"; do [[ "$s" == "$name" ]] && want=true; done
    elif ! $want && [[ -z "$bundle" ]]; then
      want=true
    fi
    if $want; then
      link_or_copy "$entry" "$TARGET_DIR/$CLI_DIR/skills/$name"
      linked=$((linked + 1))
    fi
  done < <(python3 - "$AGTMLS_DIR" <<'PY'
import json, pathlib, sys
root = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(root / "scripts"))
from _lib import skill_roots  # skills/ and every packs/<bundle>/skills/
for skill in skill_roots.skill_dirs(root):
    meta_path = skill / "metadata.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    # The bundle goes last: it may be empty, and `read` collapses adjacent tabs.
    print(f"{skill.name}\t{skill.relative_to(root).as_posix()}\t{meta.get('bundle') or ''}")
PY
  )
fi
for b in "${BUNDLES[@]:-}"; do [[ -n "$b" ]] && echo "   + bundle: $b"; done
if $COPY; then echo "   copied $linked skill(s)"; else echo "   linked $linked skill(s)"; fi

# Agents are subagent definitions; every native layout takes them beside
# skills and commands. They are general-purpose, so all of them link.
if compgen -G "$AGTMLS_DIR/agents/*.md" > /dev/null; then
  for entry in "$AGTMLS_DIR/agents/"*.md; do
    link_or_copy "$entry" "$TARGET_DIR/$CLI_DIR/agents/$(basename "$entry")"
  done
  echo "   + $(ls "$AGTMLS_DIR"/agents/*.md | wc -l | tr -d ' ') agent(s)"
fi

if compgen -G "$AGTMLS_DIR/commands/*" > /dev/null; then
  for entry in "$AGTMLS_DIR/commands/"*; do
    [[ -e "$entry" ]] || continue
    case "$(basename "$entry")" in
      README.md|.*) continue ;;
    esac
    link_or_copy "$entry" "$TARGET_DIR/$CLI_DIR/commands/$(basename "$entry")"
  done
else
  echo "   (no commands to link yet)"
fi

if $SKILLS_ONLY; then
  echo "✅ AgtMLS setup complete (skills-only): skills → $CLI_DIR/skills/. No system prompt written."
else
  echo "✅ AgtMLS setup complete: system prompt → $SYS_PATH, skills → $CLI_DIR/skills/."
fi
