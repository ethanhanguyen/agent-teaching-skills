#!/usr/bin/env bash
# install.sh — deploy the skill suite into agent harnesses.
#   Claude Code: ~/.claude/skills   (symlink; dir created if missing)
#   OpenCode:    ~/.opencode/skills, ~/.config/opencode/skills (symlink; dir created if missing)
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

# Fresh-machine safe: create the skills dir if it doesn't exist yet. The old
# skip-on-missing behavior made a silent no-op the default outcome for new
# users — the single most likely way to follow the README and still fail.
for d in "$HOME/.claude/skills" "$HOME/.opencode/skills" "$HOME/.config/opencode/skills"; do
  link_into "$d"
done

if [ "$UNLINK" = "--unlink" ]; then
  echo "done — links removed."
else
  echo "done — 8 skills installed. Open a NEW agent session so they load."
fi
