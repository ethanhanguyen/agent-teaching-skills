#!/usr/bin/env bash
# scaffold.sh — bootstrap a training-material project for any topic in minutes.
# Usage: scaffold.sh <target-dir> "<topic name>" [--dest personal|publish] [--approvals interactive|design-gate] [--force]
set -euo pipefail

TARGET="${1:?usage: scaffold.sh <target-dir> \"<topic>\" [--dest personal|publish] [--approvals interactive|design-gate] [--force]}"
TOPIC="${2:?usage: scaffold.sh <target-dir> \"<topic>\" [--dest personal|publish] [--approvals interactive|design-gate] [--force]}"
shift 2

# Destination profile — the BUILD SPEC's Destination/Approvals rows; the
# orchestrator and every sub-skill read them. Defaults keep the standalone,
# self-consumed case zero-config (personal + interactive).
DEST="personal"
APPROVALS="interactive"
FORCE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --dest) DEST="${2:?--dest needs a value}"; shift 2 ;;
    --approvals) APPROVALS="${2:?--approvals needs a value}"; shift 2 ;;
    --force) FORCE=1; shift ;;
    *) echo "unknown argument: $1 (expected --dest/--approvals/--force)" >&2; exit 2 ;;
  esac
done
case "$DEST" in
  personal|publish) ;;
  *) echo "--dest must be personal|publish (got: $DEST)" >&2; exit 2 ;;
esac
case "$APPROVALS" in
  interactive|design-gate) ;;
  *) echo "--approvals must be interactive|design-gate (got: $APPROVALS)" >&2; exit 2 ;;
esac

SRC="$(cd "$(dirname "$0")/.." && pwd)"   # repo root

mkdir -p "$TARGET"
cd "$TARGET"

# Clobber guard: a careless re-run must not destroy a filled-out contract.
if [ -f 00_MASTER_PLAN.md ] && [ "$FORCE" != 1 ]; then
  echo "scaffold: refusing to overwrite the existing project at $TARGET" >&2
  echo "  (00_MASTER_PLAN.md already present — pick a new directory, or pass --force)" >&2
  exit 1
fi

# Layer skeleton (L0-L4); verify/provenance holds src: receipts, verify/runs
# holds measured outputs cited by exec: facts. exercises/ carries the v1.1
# auto-graded code-exercise layer (statement + hidden tests + reference solution)
mkdir -p chapters briefs notebooks/src figures/src slides/public/figs audio/{scripts,models,mp3} drills exercises/{tests,solutions} scripts verify/provenance verify/runs

# Templates
cp "$SRC/templates/master-plan-starter.md" 00_MASTER_PLAN.md
cp "$SRC/templates/syllabus-starter.md" 01_SYLLABUS.md

# Write the destination profile into the contract (placeholder rows → values).
python3 - "00_MASTER_PLAN.md" "$DEST" "$APPROVALS" <<'PYEOF'
import sys
plan, dest, approvals = sys.argv[1], sys.argv[2], sys.argv[3]
pdf_default = ("on (default — the personal consumption format; `make all` "
               "skips it gracefully when Chrome is missing)"
               if dest == "personal" else
               "off — the platform derives PDFs from rendered HTML")
t = open(plan).read()
t = t.replace("| Destination | <destination> |", f"| Destination | {dest} |")
t = t.replace("| Approvals | <approval-mode> |", f"| Approvals | {approvals} |")
t = t.replace("| PDF exports | <pdf-default> |", f"| PDF exports | {pdf_default} |")
missing = [tok for tok in ("<destination>", "<approval-mode>", "<pdf-default>")
           if tok in t]
if missing:
    sys.exit(f"scaffold: profile placeholders missing from the master-plan "
             f"template: {missing}")
open(plan, "w").write(t)
PYEOF

cp "$SRC/skills/writing-teaching-chapters/templates/chapter-skeleton.md" chapters/01_first_ch.md
cp "$SRC/templates/Makefile" Makefile

# Figure factory (creating-training-figures skill): the kit is the single
# implementation of the figure contract; experiments.py + make_figures.py are
# project-owned starters (make data → make figures, data-first split).
# make_illustrations.py is the illustration lane orchestrator (spec v1.3):
# sources under figures/src/illustrations/ join the same QA contact sheet.
cp "$SRC/templates/figure_kit.py" figures/src/figure_kit.py
cp "$SRC/templates/experiments.py" figures/src/experiments.py
cp "$SRC/templates/make_figures.py" figures/src/make_figures.py
cp "$SRC/templates/make_illustrations.py" figures/src/make_illustrations.py
cp "$SRC/templates/figure_config.json" figures/src/figure_config.json
mkdir -p figures/src/illustrations

# Stamp the profile into the Makefile — its `all` target routes by it.
if grep -q "DEST ?= personal" Makefile; then
  if [ "$DEST" != "personal" ]; then
    python3 - "Makefile" "$DEST" <<'PYEOF'
import sys
m = open(sys.argv[1]).read()
open(sys.argv[1], "w").write(m.replace("DEST ?= personal",
                                       f"DEST ?= {sys.argv[2]}"))
PYEOF
  fi
else
  echo "scaffold: DEST stamp missing from the Makefile template" >&2; exit 1
fi
cp "$SRC/skills/building-training-labs/scripts/lab-qa-harness.py" scripts/lab_qa.py
cp "$SRC/scripts/exercises_qa.py" scripts/exercises_qa.py
cp "$SRC/scripts/tts_quiz.py" scripts/tts_quiz.py
cp "$SRC/scripts/coherence_check.sh" scripts/coherence_check.sh
chmod +x scripts/coherence_check.sh
cp "$SRC/scripts/provenance_check.py" scripts/provenance_check.py
chmod +x scripts/provenance_check.py
cp "$SRC/scripts/export_pdf.sh" scripts/export_pdf.sh
chmod +x scripts/export_pdf.sh
cp "$SRC/skills/creating-training-materials/references/PITFALLS.md" PITFALLS.md

# Starter pyproject (labs env)
cat > pyproject.toml <<EOF
[project]
name = "$(basename "$TARGET" | tr ' -' '__')-training"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = ["numpy", "requests", "matplotlib", "ipykernel"]

[tool.uv]
package = false
EOF

# Shared LLM client with stub mode (copy from any installed skill example if present,
# else minimal inline version)
cat > notebooks/_llm.py <<'EOF'
"""Shared client for labs: chat() / embed() with deterministic stub mode.
Set LLM_STUB=1 to force offline mode; set API key env var for real mode.
Adapt BASE_URL/model names to your provider."""
import hashlib, math, os, re
from pathlib import Path

ENV = Path(__file__).resolve().parent.parent / ".env"
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1")
MODEL = os.environ.get("CHAT_MODEL", "gpt-4o-mini")
if ENV.exists():
    for line in ENV.read_text().splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, _, v = line.partition("=")
            os.environ.setdefault(k.strip(), v.strip())

API_KEY = os.environ.get("API_KEY", "")
STUB = os.environ.get("LLM_STUB") == "1" or not API_KEY

def chat(messages, model=None, temperature=0.7, max_tokens=512):
    import requests
    if STUB:
        return "stub answer"
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    r = requests.post(f"{BASE_URL}/chat/completions", timeout=60,
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={"model": model or MODEL, "messages": messages,
              "temperature": temperature, "max_tokens": max_tokens})
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

def embed(texts, model=None):
    import requests
    if STUB:
        return [_hash_embed(t) for t in texts]
    r = requests.post(f"{BASE_URL}/embeddings", timeout=60,
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={"model": model or "text-embedding-3-small", "input": texts})
    r.raise_for_status()
    return [d["embedding"] for d in sorted(r.json()["data"], key=lambda d: d["index"])]

def _hash_embed(text, dim=256):
    vec = [0.0] * dim
    for tok in re.findall(r"[a-z0-9]+", text.lower()):
        h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
        vec[h % dim] += 1.0
    n = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / n for v in vec]
EOF

# Build scripts (notebook converter)
cat > notebooks/build_notebooks.py <<'EOF'
"""Build .ipynb from percent-format .py sources in src/."""
import json
from pathlib import Path

SRC = Path(__file__).parent / "src"
OUT = Path(__file__).parent

def parse(path):
    cells = []
    for block in path.read_text().split("# %%")[1:]:
        lines = block.split("\n")
        first, body = lines[0].strip(), "\n".join(lines[1:]).strip("\n")
        if first == "[markdown]":
            body = "\n".join(__import__("re").sub(r"^#( |$)", "", ln) for ln in body.split("\n"))
            cells.append(("markdown", body))
        else:
            cells.append(("code", body))
    return cells

for src in sorted(SRC.glob("*.py")):
    nb_cells = []
    for kind, body in parse(src):
        c = {"cell_type": kind, "metadata": {}, "source": body.split("\n")}
        if kind == "code":
            c["outputs"], c["execution_count"] = [], None
        nb_cells.append(c)
    nb = {"cells": nb_cells, "metadata": {"kernelspec": {
            "display_name": "Python 3", "language": "python", "name": "python3"}},
          "nbformat": 4, "nbformat_minor": 5}
    (OUT / f"{src.stem}.ipynb").write_text(json.dumps(nb, indent=1))
    print(f"{src.stem}.ipynb: {len(nb_cells)} cells")
EOF

# .env template + gitignore
printf 'API_KEY=\nCHAT_MODEL=gpt-4o-mini\nLLM_BASE_URL=https://api.openai.com/v1\n' > .env
cat > .gitignore <<'EOF'
.env
.venv/
__pycache__/
node_modules/
*.ipynb_checkpoints/
audio/models/
audio/mp3/
slides/pdf/
pdf/
figures/*.png
verify/qa_figures_contact_sheet.png
slides/public/figs/
baselines.json
*.log
.DS_Store
EOF

# Placeholder README
cat > README.md <<EOF
# $TOPIC — Training Material

Built with the [training-materials](https://github.com/ethanhanguyen/agent-teaching-skills) system.

## Layers
- \`01_SYLLABUS.md\` — the day-by-day routing table (read → listen → do → drill)
- \`chapters/\` — long-form teaching sessions (read first)
- \`notebooks/\` — FAFO labs (run after reading; \`make notebooks\` to build)
- \`exercises/\` — auto-graded code exercises (\`make exercises\`; statement + hidden tests + reference solution)
- \`figures/\` — visual anchors (\`make data && make figures\`; kit enforces real-data provenance + QA contact sheet)
- \`slides/\` — Slidev rehearsal decks (optional — publish builds default OFF)
- \`audio/\` — narrated lessons + recall quiz (compiled from the drill bank) + drill loop
- \`drills/\` — drill deck + cheat sheet
- \`briefs/\` — per-module derivation packs (build inputs; downstream layers read these, not the full chapter)

## Quick start
\`\`\`bash
uv sync && uv run --with jupyterlab jupyter lab   # labs
make notebooks figures exercises                  # per-layer rebuilds
make all                                          # close-out: qa + coherence + pdf (pdf auto-skipped on publish / no Chrome)
\`\`\`
Profile: Destination=$DEST / Approvals=$APPROVALS in the BUILD SPEC
(personal/interactive is the default; publish makes packaging + pre-flight
validation part of done).
Fill \`00_MASTER_PLAN.md\` first — it is the contract. The syllabus routes you
through everything else, day by day.
EOF

# skills.lock — conventions baseline; doctor.sh uses it to refresh safely later
GIT_SHA="$(git -C "$SRC" rev-parse --short HEAD 2>/dev/null || echo unknown)"
sha() { (shasum -a 256 "$1" 2>/dev/null || sha256sum "$1" 2>/dev/null) | cut -d' ' -f1; }
python3 - "$TARGET/skills.lock" "$GIT_SHA" \
  "scripts/coherence_check.sh:$(sha "$SRC/scripts/coherence_check.sh")" \
  "scripts/provenance_check.py:$(sha "$SRC/scripts/provenance_check.py")" \
  "scripts/export_pdf.sh:$(sha "$SRC/scripts/export_pdf.sh")" \
  "scripts/lab_qa.py:$(sha "$SRC/skills/building-training-labs/scripts/lab-qa-harness.py")" \
  "scripts/exercises_qa.py:$(sha "$SRC/scripts/exercises_qa.py")" \
  "scripts/tts_quiz.py:$(sha "$SRC/scripts/tts_quiz.py")" \
  "PITFALLS.md:$(sha "$SRC/skills/creating-training-materials/references/PITFALLS.md")" \
  "Makefile:$(sha "$SRC/templates/Makefile")" \
  "figures/src/figure_kit.py:$(sha "$SRC/templates/figure_kit.py")" \
  "figures/src/experiments.py:$(sha "$SRC/templates/experiments.py")" \
  "figures/src/make_figures.py:$(sha "$SRC/templates/make_figures.py")" \
  "figures/src/figure_config.json:$(sha "$SRC/templates/figure_config.json")" <<'PYEOF'
import json, sys, datetime
lock_path, git_sha = sys.argv[1], sys.argv[2]
files = dict(p.split(":", 1) for p in sys.argv[3:])
lock = {"conventions": 1, "skills_git_sha": git_sha,
        "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "files": files}
with open(lock_path, "w") as f:
    f.write(json.dumps(lock, indent=2, sort_keys=True) + "\n")
PYEOF

echo "Scaffolded $TOPIC at $TARGET"
echo "Next: fill 00_MASTER_PLAN.md (the contract), then build layers L1 → L0."
