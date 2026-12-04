#!/usr/bin/env bash
# install.sh — deploy the skill suite into agent harnesses.
#   Claude Code: ~/.claude/skills   (symlink)
#   OpenCode:    ~/.opencode/skills (symlink; detected)
#   Codex:       no skill system -> generates codex/TRAINING-PLAYBOOK.md (+ AGENTS.md snippet)
# Usage: install.sh [--unlink]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
UNLINK="${1:-}"

SKILLS=(creating-training-materials writing-teaching-chapters building-training-labs
        creating-training-figures building-training-slides producing-training-audio
        running-training-drills packaging-training-package)

link_into() {  # $1 = target skills dir
  local dir="$1"
  mkdir -p "$dir"
  for s in "${SKILLS[@]}"; do
    src="$ROOT/skills/$s"
    dst="$dir/$s"
    if [ "$UNLINK" = "--unlink" ]; then
      [ -L "$dst" ] && rm "$dst" && echo "unlinked $dst"
    elif [ -e "$dst" ] && [ ! -L "$dst" ]; then
      echo "SKIP $dst (real dir exists)"
    else
      ln -sfn "$src" "$dst" && echo "linked  $dst -> $src"
    fi
  done
}

if [ "$UNLINK" != "--unlink" ]; then
  bash "$ROOT/scripts/build-codex.sh"
fi

for d in "$HOME/.claude/skills" "$HOME/.opencode/skills" "$HOME/.config/opencode/skills"; do
  if [ -d "$d" ] || [ "${UNLINK:-}" = "--unlink" ]; then
    link_into "$d"
  else
    echo "note: $d does not exist — skipping (create it or run install again after first use)"
  fi
done

echo "done."
