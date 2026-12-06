#!/usr/bin/env bash
# coherence_check.sh — mechanical cross-layer coherence gate.
#
# Reads the CANON section of 00_MASTER_PLAN.md (keystone / glossary / numbers /
# story bank / module IDs) and checks the generated layers against it:
#
#   1. BANNED SYNONYMS — glossary lines say `(banned: x, y)`; any use of x or y
#      in a generated artifact is terminology drift.
#   2. NUMBER DRIFT — a number+unit token that appears in 2+ different layers
#      but nowhere in CANON is a fact stated differently across layers. (A
#      number used in only one file is chapter-local arithmetic; not flagged.)
#   3. MODULE IDs — every slide deck / drill file should cite its module ID
#      (M01...) so cross-layer gaps stay greppable.
#   4. STORY IDs — every S## referenced in chapters/drills/exercises must be
#      defined in the CANON story bank (no orphan / silently re-used story IDs).
#
# This is a mechanical pre-pass, not a proof: review every hit with judgment.
# Exit 0 = clean, 1 = drift found, 2 = setup problem (no plan / no CANON).
# Writes a machine-readable receipt to verify/coherence.json (input to the
# Course Package's verify/ section — see docs/COURSE_PACKAGE_SPEC.md §8).
#
# Usage: coherence_check.sh [project-dir]   (default: .)
# Compatible with macOS bash 3.2 (no associative arrays, no mapfile).

set -uo pipefail
shopt -s nullglob

DIR="${1:-.}"
cd "$DIR" || { echo "cannot cd: $DIR"; exit 2; }

# --- locate master plan -------------------------------------------------------
PLAN="$(ls 00_MASTER_PLAN.md *MASTER_PLAN*.md 2>/dev/null | head -n1)"
if [[ -z "${PLAN}" || ! -f "$PLAN" ]]; then
  echo "FAIL: no master plan found in $DIR (expected 00_MASTER_PLAN.md)"
  exit 2
fi

# --- extract the CANON block (## CANON ... until next '## ') -------------------
CANON="$(awk '/^## CANON/{f=1;next} /^## [0-9]+\. CANON/{f=1;next} f && /^## /{f=0} f' "$PLAN")"
if [[ -z "${CANON// /}" ]]; then
  echo "FAIL: $PLAN has no '## CANON' section — fill it before building layers."
  echo "      (CANON = keystone + glossary + numbers + story bank + module IDs)"
  exit 2
fi
echo "canon: $PLAN ($(echo "$CANON" | wc -l | tr -d ' ') lines)"

# --- receipt temp files (defined early — used by every check below) --------------
PAIRS="$(mktemp)"
BANNED_OUT="$(mktemp)"
NUM_OUT="$(mktemp)"
MID_OUT="$(mktemp)"
STORY_OUT="$(mktemp)"
trap 'rm -f "$PAIRS" "$BANNED_OUT" "$NUM_OUT" "$MID_OUT" "$STORY_OUT"' EXIT

# --- collect artifact files (layers ON) ----------------------------------------
# exercises/*.md are part of the drift surface (spec v1.1) — their statements
# quote CANON terms/numbers exactly like chapters do
FILES=()
for f in chapters/*.md slides/0*.md audio/scripts/*.md drills/*.md exercises/*.md; do
  [[ -f "$f" ]] && FILES+=("$f")
done
if [[ ${#FILES[@]} -eq 0 ]]; then
  echo "PASS: no generated artifacts yet — nothing to check."
  exit 0
fi
echo "scanning ${#FILES[@]} artifact(s)"

FAIL=0

# --- 1. banned synonyms ---------------------------------------------------------
# glossary line shape: "- term: definition (banned: syn1, syn2)"
BANNED="$(echo "$CANON" | sed -n 's/^[[:space:]]*-[[:space:]].*[Bb]anned:[[:space:]]*\([^)]*\)).*/\1/p' \
  | tr ',' '\n' | sed 's/^[[:space:]]*//;s/[[:space:]]*$//' | grep -v '^$')"
if [[ -n "$BANNED" ]]; then
  while IFS= read -r syn; do
    [[ -z "$syn" ]] && continue
    # shellcheck disable=SC2086
    HITS="$(grep -rnw --include='*.md' -e "$syn" chapters slides drills audio/scripts exercises 2>/dev/null | grep -v "$PLAN" || true)"
    if [[ -n "$HITS" ]]; then
      {
        echo "DRIFT (banned synonym '$syn'):"
        echo "$HITS" | sed 's/^/  /'
      } | tee -a "$BANNED_OUT"
      FAIL=1
    fi
  done <<< "$BANNED"
fi

# --- 2. number drift across layers ----------------------------------------------
# token = integer/decimal + optional unit, e.g. 50ms, 2x, 85%, 3.5k, 120s
# Emit "<token> <file>" pairs for tokens NOT whitelisted in the CANON text.
# Matching normalizes spacing: CANON writes "42.6 s", artifacts write "42.6s" —
# same fact, so compare against a space-stripped CANON too.
NUMRE='[0-9]+(\.[0-9]+)?(ms|x(?![a-z])|%|k|KB|MB|GB|s|pts?)'
CANON_NOSP="$(echo "$CANON" | tr -d ' ')"
for f in "${FILES[@]}"; do
  # shellcheck disable=SC2086
  grep -oE "$NUMRE" "$f" 2>/dev/null | sort -u | while IFS= read -r tok; do
    [[ -z "$tok" ]] && continue
    grep -qF "$tok" <<< "$CANON" || grep -qF "$tok" <<< "$CANON_NOSP" \
      || printf '%s %s\n' "$tok" "$f"
  done
done > "$PAIRS"
# same non-canon token in 2+ distinct files → one fact, stated differently per layer
DRIFT_OUT="$(awk '{c[$1]++; fl[$1]=fl[$1]" "$2} END {for (t in c) if (c[t]>=2) print "DRIFT (number " t " used in " c[t] " layers, not in CANON):" fl[t]}' "$PAIRS")"
if [[ -n "$DRIFT_OUT" ]]; then
  printf '%s\n' "$DRIFT_OUT" > "$NUM_OUT"
  echo "$DRIFT_OUT"
  FAIL=1
fi

# --- 3. module IDs present in decks/drills/exercises -----------------------------
for f in slides/0*.md drills/*.md exercises/*.md; do
  [[ -f "$f" ]] || continue
  if ! grep -qE 'M[0-9][0-9]' "$f"; then
    { echo "DRIFT (no module ID cited: $f — add 'Module: M0X' so layers stay linkable)"; } | tee -a "$MID_OUT"
    FAIL=1
  fi
done

# --- 4. story IDs — every S## used in a layer must exist in the CANON story bank --
# Chapters re-telling DIFFERENT stories under the same ID is the classic drift:
# the bank says S02 = waterfall review, chapter 2 uses S02 for a catch-up error.
STORY_OUT="$(mktemp)"
BANK_IDS="$(echo "$CANON" | sed -n 's/^[[:space:]]*[-*][[:space:]]*\(S[0-9][0-9]\):.*/\1/p' | sort -u)"
USED_IDS="$(grep -hoE '\bS[0-9][0-9]\b' chapters/*.md drills/*.md exercises/*.md 2>/dev/null | sort -u)"
for id in $USED_IDS; do
  if ! echo "$BANK_IDS" | grep -qx "$id"; then
    { echo "DRIFT (story ID $id used in layers but not defined in the CANON story bank):";
      grep -rln --include='*.md' -e "$id" chapters drills exercises 2>/dev/null | sed 's/^/  /';
    } | tee -a "$STORY_OUT"
    FAIL=1
  fi
done

# --- receipt -----------------------------------------------------------------------
write_receipt() {  # $1 = status
  mkdir -p verify
  python3 - "$1" "$PLAN" "${#FILES[@]}" "$BANNED_OUT" "$NUM_OUT" "$MID_OUT" "$STORY_OUT" <<'PYEOF'
import sys, json, datetime
status, plan, nfiles, banned_f, num_f, mid_f, story_f = sys.argv[1:8]
def read(p):
    try:
        return [l.rstrip("\n") for l in open(p, encoding="utf-8") if l.strip()]
    except OSError:
        return []
receipt = {
    "gate": "coherence",
    "status": status,
    "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    "plan": plan,
    "files_scanned": int(nfiles),
    "banned_synonym_drift": read(banned_f),
    "number_drift": read(num_f),
    "missing_module_ids": read(mid_f),
    "story_id_drift": read(story_f),
}
with open("verify/coherence.json", "w", encoding="utf-8") as f:
    f.write(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
print(f"receipt: verify/coherence.json ({status})")
PYEOF
}

# --- verdict ----------------------------------------------------------------------
if (( FAIL )); then
  write_receipt fail
  echo "FAIL: cross-layer drift found — fix the artifacts or append the facts to CANON."
  exit 1
fi
write_receipt pass
echo "PASS: no banned synonyms, no cross-layer number drift, module IDs present, story IDs grounded."
exit 0
