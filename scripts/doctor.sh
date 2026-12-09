#!/usr/bin/env bash
# doctor.sh — keep a training project fresh against this repo's conventions.
#
# Repo-owned files inside a project (scripts/coherence_check.sh, lab_qa.py,
# export_pdf.sh, PITFALLS.md, Makefile) are COPIES frozen at scaffold time —
# they drift as the repo moves. doctor.sh:
#   1. records what it installed in <project>/skills.lock
#   2. refreshes copies that are still unmodified since install
#   3. never clobbers user-modified files — writes <file>.new instead
#   4. backfills missing scaffold pieces (pre-scaffold projects)
#   5. prints the REGENERATION checklist: derived layers a script cannot fix
#      (transcripts, drill bank, receipts, syllabus)
#
# Usage:  doctor.sh <project-dir> [--fix]     (default: dry-run report)
# Exit:   0 = fresh, 1 = fixes applied, 2 = manual regeneration pending,
#         3 = usage/setup error
#
# Convention changes are logged in docs/UPGRADING.md.
set -uo pipefail

SELF="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$SELF/.." && pwd)"
PROJ="${1:-}"
FIX="${2:-}"
[[ -z "$PROJ" || "$FIX" != "" && "$FIX" != "--fix" ]] && { echo "usage: doctor.sh <project-dir> [--fix]"; exit 3; }
PROJ="$(cd "$PROJ" 2>/dev/null && pwd)" || { echo "error: project dir not found"; exit 3; }
FIXMODE=0; [[ "$FIX" == "--fix" ]] && FIXMODE=1

LOCK="$PROJ/skills.lock"
GIT_SHA="$(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo unknown)"
ACTIONS=0
MANUAL=()

act() {  # $1 verb, $2 detail — prints, counts when applying
  if (( FIXMODE )); then echo "  $1: $2"; else echo "  would $1: $2"; fi
  ACTIONS=$((ACTIONS+1))
}

sha() { shasum -a 256 "$1" 2>/dev/null | cut -d' ' -f1; }

# lock_files: populate parallel arrays from skills.lock (bash 3.2: no assoc arrays)
LOCK_PATHS=(); LOCK_SHAS=()
if [[ -f "$LOCK" ]]; then
  while IFS=$'\t' read -r p s; do
    [[ -n "$p" ]] && LOCK_PATHS+=("$p") && LOCK_SHAS+=("$s")
  done < <(python3 - "$LOCK" <<'PYEOF'
import json, sys
lock = json.load(open(sys.argv[1]))
for p, s in sorted((lock.get("files") or {}).items()):
    print(f"{p}\t{s}")
PYEOF
) 2>/dev/null || true
fi
lock_sha_for() {  # $1 = project-relative path
  local n=${#LOCK_PATHS[@]} i
  for ((i = 0; i < n; i++)); do
    [[ "${LOCK_PATHS[$i]}" == "$1" ]] && { echo "${LOCK_SHAS[$i]}"; return; }
  done
  echo ""
}
lock_put() {  # $1 path, $2 sha — update arrays in place
  local n=${#LOCK_PATHS[@]} i found=0
  for ((i = 0; i < n; i++)); do
    if [[ "${LOCK_PATHS[$i]}" == "$1" ]]; then LOCK_SHAS[$i]="$2"; found=1; fi
  done
  (( found )) || { LOCK_PATHS+=("$1"); LOCK_SHAS+=("$2"); }
}
write_lock() {
  (( FIXMODE )) || return 0
  python3 - "$LOCK" "$GIT_SHA" "${#LOCK_PATHS[@]}" ${LOCK_PATHS[@]+"${LOCK_PATHS[@]}"} ${LOCK_SHAS[@]+"${LOCK_SHAS[@]}"} <<'PYEOF'
import json, sys, datetime
lock_path, git_sha, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
rest = sys.argv[4:]
files = {rest[i]: rest[n + i] for i in range(n)}
try:
    prev = json.load(open(lock_path))
except OSError:
    prev = {}
files = {**prev.get("files", {}), **files}
lock = {
    "conventions": max(int(prev.get("conventions", 0)), 1),
    "skills_git_sha": git_sha,
    "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    "files": files,
}
with open(lock_path, "w") as f:
    f.write(json.dumps(lock, indent=2, sort_keys=True) + "\n")
PYEOF
}

# repo-owned file:  project_path|repo_source_path
MANAGED=(
  "scripts/coherence_check.sh|scripts/coherence_check.sh"
  "scripts/provenance_check.py|scripts/provenance_check.py"
  "scripts/export_pdf.sh|scripts/export_pdf.sh"
  "scripts/lab_qa.py|skills/building-training-labs/scripts/lab-qa-harness.py"
  "scripts/exercises_qa.py|scripts/exercises_qa.py"
  "scripts/tts_quiz.py|scripts/tts_quiz.py"
  "PITFALLS.md|skills/creating-training-materials/references/PITFALLS.md"
  "Makefile|templates/Makefile"
  "figures/src/figure_kit.py|templates/figure_kit.py"
  "figures/src/experiments.py|templates/experiments.py"
  "figures/src/make_figures.py|templates/make_figures.py"
  "figures/src/make_illustrations.py|templates/make_illustrations.py"
  "figures/src/figure_config.json|templates/figure_config.json"
)

echo "doctor: $PROJ  (skills $GIT_SHA, fix=$FIXMODE)"

# --- 1. scaffold directories ------------------------------------------------------
for d in chapters drills exercises/tests exercises/solutions verify/provenance verify/runs audio/scripts audio/mp3 figures figures/src notebooks/src slides/public/figs scripts; do
  if [[ ! -d "$PROJ/$d" ]]; then
    act "create dir" "$d/"
    (( FIXMODE )) && mkdir -p "$PROJ/$d"
  fi
done

# --- 2. managed files --------------------------------------------------------------
for pair in "${MANAGED[@]}"; do
  pp="${pair%%|*}"; rp="${pair##*|}"
  src="$ROOT/$rp"; dst="$PROJ/$pp"
  [[ -f "$src" ]] || { echo "  warn: no repo source for $pp (skipped)"; continue; }
  rsha="$(sha "$src")"
  if [[ ! -f "$dst" ]]; then
    act "backfill" "$pp"
    (( FIXMODE )) && { mkdir -p "$(dirname "$dst")"; cp "$src" "$dst"; lock_put "$pp" "$rsha"; }
  else
    psha="$(sha "$dst")"
    lsha="$(lock_sha_for "$pp")"
    if [[ "$psha" == "$rsha" ]]; then
      lock_put "$pp" "$rsha"   # already current — just record baseline
    elif [[ -n "$lsha" && "$psha" == "$lsha" ]]; then
      act "refresh" "$pp (unmodified since install)"
      (( FIXMODE )) && { cp "$src" "$dst"; lock_put "$pp" "$rsha"; }
    else
      act "write" "$pp.new (user-modified copy — review and merge, original untouched)"
      (( FIXMODE )) && cp "$src" "$dst.new"
      MANUAL+=("merge $pp.new into $pp (or accept the repo version)")
    fi
  fi
done

# --- 3. regeneration checklist (derived layers — cannot be auto-fixed) -------------
has() { [[ -e "$PROJ/$1" ]] && return 0 || return 1; }
mp3s="$(find "$PROJ/audio" -name '*.mp3' -not -path '*/models/*' 2>/dev/null | wc -l | tr -d ' ')"
transcripts="$(find "$PROJ/audio" -name '*.transcript.json' 2>/dev/null | wc -l | tr -d ' ')"
if (( mp3s > 0 && transcripts == 0 )); then
  MANUAL+=("transcribe existing mp3s -> audio/<stem>.transcript.json (+ .chapters.json) [producing-training-audio; whisper pass, no re-synthesis needed]")
fi
if has "drills/deck.md" || has "drills/cheat_sheet.md" || has "07_DRILL_DECK.md" || has "drills/pattern_drills.md"; then
  if ! has "drills/drill_bank.json"; then
    MANUAL+=("author drills/drill_bank.json from the deck cards [packaging-training-package skill]")
  fi
fi
if ! has "01_SYLLABUS.md"; then
  MANUAL+=("generate 01_SYLLABUS.md from MASTER_PLAN [templates/syllabus-starter.md; creating-training-materials Phase 3]")
fi
# typed CANON provenance (v1.1): facts must cite exec:/src:/user:, never memory
if [[ -f "$PROJ/00_MASTER_PLAN.md" ]] && grep -qE '^[[:space:]]*-[[:space:]]*F[0-9]+:' "$PROJ/00_MASTER_PLAN.md" 2>/dev/null; then
  if ! grep -qE '^[[:space:]]*-[[:space:]]*F[0-9]+:.*source:[[:space:]]*(exec|src|user):' "$PROJ/00_MASTER_PLAN.md" 2>/dev/null; then
    MANUAL+=("re-provenance CANON facts: typed exec:/src:/user: sources + verify/provenance/ receipts, then make coherence [creating-training-materials Phase 2]")
  fi
fi
if ! has "verify/coherence.json"; then
  MANUAL+=("run: make coherence && make qa  (writes verify/ receipts)")
elif [[ "$PROJ/verify/coherence.json" -ot "$PROJ/00_MASTER_PLAN.md" ]]; then
  MANUAL+=("run: make coherence && make qa  (receipts older than MASTER_PLAN)")
fi

# --- 4. verdict ---------------------------------------------------------------------
write_lock
echo ""
if (( ${#MANUAL[@]} > 0 )); then
  echo "regeneration checklist (manual, per project):"
  seen=""
  for m in "${MANUAL[@]}"; do
    case "$seen" in *"|$m|"*) continue ;; esac
    echo "  - $m"; seen="$seen|$m|"
  done
fi
if (( ACTIONS == 0 )); then
  echo "result: FRESH (nothing to do)"
  if (( ${#MANUAL[@]} > 0 )); then echo "note: when exporting — author manifest.src.json at the project root, then: make package"; fi
  (( ${#MANUAL[@]} > 0 )) && exit 2
  exit 0
fi
if (( FIXMODE )); then RW="applied"; else RW="dry-run (re-run with --fix to apply)"; fi
echo "result: $RW — $ACTIONS action(s)"
if (( ${#MANUAL[@]} > 0 )); then echo "note: when exporting — author manifest.src.json at the project root, then: make package"; fi
(( ${#MANUAL[@]} > 0 )) && exit 2
exit 1
