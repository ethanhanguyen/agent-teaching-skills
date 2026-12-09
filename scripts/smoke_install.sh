#!/usr/bin/env bash
# smoke_install.sh — prove the README's fresh-dev path actually works.
#   1a. install.sh with NO harness on the machine creates nothing and says what to run
#   1b. install.sh --claude on an empty HOME links all 8 skills — and touches
#       nothing for harnesses the dev didn't ask for
#   1c. --dry-run prints actions, writes nothing
#   1d. --codex regenerates the playbook + prints the AGENTS.md wiring step
#   1e. --unlink removes our links and prunes the dirs it emptied
#   2.  scaffold.sh bootstraps a valid project (profile substituted, skills.lock parses)
#   3.  scaffold.sh refuses to clobber without --force, succeeds with it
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

# env -i: a stripped environment (PATH=/usr/bin:/bin) makes detection honest —
# no harness binary, no config dir, the true fresh-machine case.
RUN=(env -i PATH="/usr/bin:/bin")

# --- 1a. empty HOME, no flags: create nothing, exit 1 with guidance -----------
if env -i PATH="/usr/bin:/bin" HOME="$TMP/home" \
    bash "$REPO/scripts/install.sh" >"$TMP/noharness.log" 2>&1; then
  fail "install.sh with no harness detected should exit 1"
fi
[ -z "$(ls -A "$TMP/home" 2>/dev/null)" ] \
  || fail "no-harness run polluted \$HOME: $(ls -A "$TMP/home" 2>/dev/null)"
grep -q "no supported agent harness detected" "$TMP/noharness.log" \
  || fail "missing guidance in no-harness output"

# --- 1b. --claude on a fresh machine: exactly one dir, 8 links ----------------
env -i PATH="/usr/bin:/bin" HOME="$TMP/home" \
  bash "$REPO/scripts/install.sh" --claude >"$TMP/install.log" 2>&1 \
  || fail "install.sh --claude exited non-zero: $(cat "$TMP/install.log")"
[ -L "$TMP/home/.claude/skills/creating-training-materials" ] \
  || fail "install.sh --claude did not link skills into ~/.claude/skills"
COUNT="$(ls "$TMP/home/.claude/skills" | wc -l | tr -d ' ')"
[ "8" = "$COUNT" ] || fail "expected 8 skills linked, got $COUNT"
[ ! -e "$TMP/home/.opencode" ] && [ ! -e "$TMP/home/.config" ] \
  || fail "created dirs for harnesses the dev didn't ask for"
grep -q "Open a NEW agent session" "$TMP/install.log" \
  || fail "install.sh output no fresh-session reminder"

# --- 1c. --dry-run prints actions, writes nothing ------------------------------
mkdir -p "$TMP/home2"
env -i PATH="/usr/bin:/bin" HOME="$TMP/home2" \
  bash "$REPO/scripts/install.sh" --all --dry-run >"$TMP/dryrun.log" 2>&1 \
  || fail "--dry-run failed: $(cat "$TMP/dryrun.log")"
[ -z "$(ls -A "$TMP/home2")" ] || fail "--dry-run wrote to \$HOME"
grep -q "linked" "$TMP/dryrun.log" || fail "--dry-run printed no actions"

# --- 1d. --codex regenerates the playbook + prints the wiring step -------------
env -i PATH="/usr/bin:/bin" HOME="$TMP/home" \
  bash "$REPO/scripts/install.sh" --codex >"$TMP/codex.log" 2>&1 \
  || fail "--codex failed: $(cat "$TMP/codex.log")"
grep -q "AGENTS-snippet" "$TMP/codex.log" \
  || fail "--codex output missing the AGENTS.md wiring instruction"
grep -q "TRAINING-PLAYBOOK" "$REPO/codex/TRAINING-PLAYBOOK.md" \
  || fail "--codex did not regenerate the playbook"

# --- 1e. --unlink removes our links and prunes empty dirs ----------------------
env -i PATH="/usr/bin:/bin" HOME="$TMP/home" \
  bash "$REPO/scripts/install.sh" --unlink >"$TMP/unlink.log" 2>&1 \
  || fail "--unlink failed: $(cat "$TMP/unlink.log")"
grep -q "unlinked" "$TMP/unlink.log" || fail "--unlink removed nothing"
[ ! -d "$TMP/home/.claude/skills" ] \
  || fail "--unlink left an empty skills dir behind"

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

echo "smoke: OK — no-harness run creates nothing; --claude links 8 skills only;"
echo "       --dry-run writes nothing; --codex prints wiring; --unlink prunes;"
echo "       scaffold produces a valid contract; clobber guard + --force behave."
