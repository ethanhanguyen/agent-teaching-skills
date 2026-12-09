#!/usr/bin/env bash
# smoke_install.sh — prove the README's fresh-dev path actually works.
#   1. install.sh links all 8 skills into an EMPTY fake HOME (the fresh-machine
#      case: no skill dirs exist yet) and regenerates the Codex playbook
#   2. scaffold.sh bootstraps a valid project (templates copied, BUILD SPEC
#      profile substituted, skills.lock parses)
#   3. scaffold.sh refuses to clobber an existing project without --force,
#      and succeeds with it
# Hermetic: runs against a temp copy of the repo — never mutates this checkout.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fail() { echo "smoke: FAIL — $1" >&2; exit 1; }

# Hermetic repo copy (install.sh regenerates codex/TRAINING-PLAYBOOK.md in its
# own tree, so point it at the copy, not the checkout).
REPO="$TMP/repo"
mkdir -p "$REPO"
cp -R "$ROOT/." "$REPO/"

# --- 1. install into an empty fake HOME --------------------------------------
HOME="$TMP/home" bash "$REPO/scripts/install.sh" >"$TMP/install.log" 2>&1 \
  || fail "install.sh exited non-zero: $(cat "$TMP/install.log")"
for d in ".claude/skills" ".opencode/skills" ".config/opencode/skills"; do
  [ -L "$TMP/home/$d/creating-training-materials" ] \
    || fail "install.sh did not link skills into ~/$d (fresh-machine no-op regression?)"
done
COUNT="$(ls "$TMP/home/.claude/skills" | wc -l | tr -d ' ')"
[ "8" = "$COUNT" ] || fail "expected 8 skills linked, got $COUNT"
grep -q "TRAINING-PLAYBOOK" "$REPO/codex/TRAINING-PLAYBOOK.md" \
  || fail "build-codex.sh did not produce the playbook"
grep -q "Open a NEW agent session" "$TMP/install.log" \
  || fail "install.sh output no longer reminds the dev to open a fresh session"

# --- 2. scaffold a project and validate the contract --------------------------
PROJ="$TMP/my-topic-training"
bash "$REPO/scripts/scaffold.sh" "$PROJ" "Smoke Test Topic" >"$TMP/scaffold.log" 2>&1 \
  || fail "scaffold.sh exited non-zero: $(cat "$TMP/scaffold.log")"
for f in 00_MASTER_PLAN.md 01_SYLLABUS.md Makefile skills.lock \
         notebooks/_llm.py notebooks/build_notebooks.py \
         figures/src/figure_kit.py scripts/exercises_qa.py scripts/lab_qa.py \
         chapters/01_first_ch.md PITFALLS.md pyproject.toml .env; do
  [ -f "$PROJ/$f" ] || fail "scaffolded project missing $f"
done
grep -q "| Destination | personal |" "$PROJ/00_MASTER_PLAN.md" \
  || fail "BUILD SPEC Destination row not substituted in the master plan"
grep -q "| Approvals | interactive |" "$PROJ/00_MASTER_PLAN.md" \
  || fail "BUILD SPEC Approvals row not substituted in the master plan"
python3 -c "import json; json.load(open('$PROJ/skills.lock'))" \
  || fail "skills.lock is not valid JSON"

# --- 3. clobber guard ----------------------------------------------------------
CLOBBER="$TMP/clobber.log"
if bash "$REPO/scripts/scaffold.sh" "$PROJ" "Smoke Test Topic" >"$CLOBBER" 2>&1; then
  fail "re-running scaffold without --force must refuse, but it succeeded"
fi
grep -q "refusing" "$CLOBBER" || fail "clobber guard did not explain itself"
bash "$REPO/scripts/scaffold.sh" "$PROJ" "Smoke Test Topic" --force >"$TMP/force.log" 2>&1 \
  || fail "--force rerun failed: $(cat "$TMP/force.log")"

echo "smoke: OK — fresh-HOME install links 8 skills; scaffold produces a valid"
echo "       project contract; clobber guard + --force behave."
