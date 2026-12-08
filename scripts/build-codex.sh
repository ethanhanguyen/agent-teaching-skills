#!/usr/bin/env bash
# build-codex.sh — generate codex/TRAINING-PLAYBOOK.md (Codex has no skill system;
# the playbook is a single concatenated markdown file + an AGENTS.md include snippet)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/codex"
mkdir -p "$OUT"

{
  echo "# TRAINING-PLAYBOOK (auto-generated — edit skills/*.md, then rerun build-codex.sh)"
  echo
  for f in "$ROOT"/skills/creating-training-materials/SKILL.md \
           "$ROOT"/skills/writing-teaching-chapters/SKILL.md \
           "$ROOT"/skills/building-training-labs/SKILL.md \
           "$ROOT"/skills/creating-training-figures/SKILL.md \
           "$ROOT"/skills/building-training-slides/SKILL.md \
           "$ROOT"/skills/producing-training-audio/SKILL.md \
           "$ROOT"/skills/producing-training-audio/references/TTS-STACK.md \
           "$ROOT"/skills/running-training-drills/SKILL.md; do
    echo "---"
    echo
    cat "$f"
    echo
  done
  echo "---"
  echo
  cat "$ROOT/skills/creating-training-materials/references/PITFALLS.md"
} > "$OUT/TRAINING-PLAYBOOK.md"

cat > "$OUT/AGENTS-snippet.md" <<'EOF'
<!-- Add to AGENTS.md: -->
## Training material projects

When working in a training-material project (or asked to create training/teaching
material), read `codex/TRAINING-PLAYBOOK.md` in the training-materials repo first
and follow its phase workflow: Diagnose → Design → Build layers → Verify → Drill.
Never generate training artifacts without running the verification steps in
PITFALLS.md.
EOF

echo "generated $OUT/TRAINING-PLAYBOOK.md and $OUT/AGENTS-snippet.md"
