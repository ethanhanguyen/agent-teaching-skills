#!/usr/bin/env bash
# install.sh — deploy the skill suite into agent harnesses.
#   Claude Code: ~/.claude/skills     (symlink; created if Claude Code is present or --claude)
#   OpenCode:    ~/.opencode/skills and/or ~/.config/opencode/skills (whichever layout exists)
#   Codex:       no skill system -> regenerates codex/TRAINING-PLAYBOOK.md (+ AGENTS.md snippet)
#
# Respects $HOME: nothing is created for a harness that isn't installed.
# Default auto-detects; force with --claude/--opencode/--codex/--all; --dry-run previews.
#
# Usage: install.sh [--claude] [--opencode] [--codex] [--all] [--dry-run] [--unlink]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

CLAUDE=0 OPENCODE=0 CODEX=0 ALL=0 DRYRUN=0 UNLINK=0
for arg in "$@"; do
  case "$arg" in
    --claude)   CLAUDE=1 ;;
    --opencode) OPENCODE=1 ;;
    --codex)    CODEX=1 ;;
    --all)      ALL=1 ;;
    --dry-run)  DRYRUN=1 ;;
    --unlink)   UNLINK=1 ;;
    -h|--help)  echo "usage: install.sh [--claude] [--opencode] [--codex] [--all] [--dry-run] [--unlink]"; exit 0 ;;
    *) echo "unknown argument: $arg" >&2
       echo "usage: install.sh [--claude] [--opencode] [--codex] [--all] [--dry-run] [--unlink]" >&2
       exit 2 ;;
  esac
done
[ "$ALL" = 1 ] && { CLAUDE=1; OPENCODE=1; CODEX=1; }

SKILLS=(creating-training-materials writing-teaching-chapters building-training-labs
        creating-training-figures building-training-slides producing-training-audio
        running-training-drills packaging-training-package)

link_into() {  # $1 = target skills dir (created unless --dry-run)
  local dir="$1" s src dst
  [ "$DRYRUN" = 1 ] || mkdir -p "$dir"
  for s in "${SKILLS[@]}"; do
    src="$ROOT/skills/$s"
    dst="$dir/$s"
    if [ "$UNLINK" = 1 ]; then
      # Only remove links that point into this repo — never a user's own symlink.
      if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then
        [ "$DRYRUN" = 1 ] || rm "$dst"
        echo "unlinked $dst"
      fi
    elif [ -e "$dst" ] && [ ! -L "$dst" ]; then
      echo "SKIP $dst (real dir exists — not ours to replace)"
    else
      [ "$DRYRUN" = 1 ] || ln -sfn "$src" "$dst"
      echo "linked  $dst -> $src"
    fi
  done
}

prune_empty() {  # remove skills dirs left empty by --unlink (never user content)
  [ "$DRYRUN" = 1 ] && return 0
  local d
  for d in "$HOME/.claude/skills" "$HOME/.opencode/skills" "$HOME/.config/opencode/skills"; do
    if [ -d "$d" ] && [ -z "$(ls -A "$d")" ]; then rmdir "$d"; fi
  done
}

claude_present()   { [ -d "$HOME/.claude" ]; }
opencode_present() { [ -d "$HOME/.opencode" ] || [ -d "$HOME/.config/opencode" ] || command -v opencode >/dev/null 2>&1; }
codex_present()    { [ -d "$HOME/.codex" ] || command -v codex >/dev/null 2>&1; }

if [ "$UNLINK" = 1 ]; then
  link_into "$HOME/.claude/skills"
  link_into "$HOME/.opencode/skills"
  link_into "$HOME/.config/opencode/skills"
  prune_empty
  echo "done — links removed; empty skill dirs pruned."
  exit 0
fi

if [ "$CLAUDE" = 0 ] && [ "$OPENCODE" = 0 ] && [ "$CODEX" = 0 ]; then
  # Auto-detect: install only into harnesses actually on this machine.
  claude_present   && CLAUDE=1
  opencode_present && OPENCODE=1
  codex_present    && CODEX=1
  if [ "$CLAUDE" = 0 ] && [ "$OPENCODE" = 0 ] && [ "$CODEX" = 0 ]; then
    echo "no supported agent harness detected — nothing was created." >&2
    echo "run: ./scripts/install.sh --claude   (or --opencode / --codex / --all)" >&2
    exit 1
  fi
fi

if [ "$CLAUDE" = 1 ]; then
  claude_present || echo "note: ~/.claude not found — installing anyway (--claude)"
  link_into "$HOME/.claude/skills"
fi

if [ "$OPENCODE" = 1 ]; then
  if [ -d "$HOME/.opencode" ]; then link_into "$HOME/.opencode/skills"; fi
  if [ -d "$HOME/.config/opencode" ]; then link_into "$HOME/.config/opencode/skills"; fi
  if [ ! -d "$HOME/.opencode" ] && [ ! -d "$HOME/.config/opencode" ]; then
    link_into "$HOME/.config/opencode/skills"   # binary present, no config yet — XDG layout
  fi
fi

if [ "$CODEX" = 1 ]; then
  if [ "$DRYRUN" = 1 ]; then
    echo "codex: (dry-run) would regenerate $ROOT/codex/TRAINING-PLAYBOOK.md"
  else
    bash "$ROOT/scripts/build-codex.sh"
    echo "codex: generated $ROOT/codex/TRAINING-PLAYBOOK.md — add codex/AGENTS-snippet.md to your AGENTS.md"
  fi
fi

if [ "$DRYRUN" = 1 ]; then
  echo "done (dry-run) — nothing was written."
else
  echo "done — 8 skills installed. Open a NEW agent session so they load."
fi
