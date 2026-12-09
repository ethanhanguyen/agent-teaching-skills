# Regeneration pipeline — every artifact rebuildable from source.
# Sources are hand-edited; targets are NEVER hand-edited.
#
# Cost controls:
# - Every build target appends `target | seconds | date` to verify/timings.log
#   — transcribe the notable durations into verify/build-report.md so the next
#   build budgets wall-clock from data, not guesses.
# - notebooks/figures/audio/quiz-audio are stamp-guarded (notebooks/.built …):
#   they rebuild only when their sources are newer than the stamp. `make clean`
#   removes the stamps.

# Destination profile — stamped by scaffold.sh (--dest), mirrors the BUILD
# SPEC's Destination row in 00_MASTER_PLAN.md. personal (default): `make all`
# exports PDFs — they are the consumption format. publish: pdf stays off (the
# platform derives PDFs from rendered HTML) and the package is the deliverable.
DEST ?= personal

PY ?= uv run --quiet python
UV_PY := uv run --quiet

.PHONY: all data notebooks exercises figures audio quiz-audio slides-pdf pdf qa coherence provenance package clean help

help:
	@echo "make all        - qa + coherence, then pdf for personal builds (skipped gracefully when Chrome is missing; always skipped on publish)"
	@echo "make notebooks   - build .ipynb from notebooks/src/*.py (stamp-guarded)"
	@echo "make exercises   - run hidden test batteries on reference solutions (exercises_qa.py)"
	@echo "make data       - run experiments.py → figures/data/*.csv (figures never invent data)"
	@echo "make figures    - generate all figures + illustrations from cached data (stamp-guarded; emits the QA contact sheet)"
	@echo "make audio       - regenerate all MP3s from audio/scripts/ (stamp-guarded; one shared uv env)"
	@echo "make quiz-audio  - compile the recall quiz from drills/drill_bank.json (tts_quiz.py; stamp-guarded)"
	@echo "make slides-pdf  - export all decks to slides/pdf/ (parallel, up to 3 at a time)"
	@echo "make pdf         - export chapters/syllabus/quickref/drills to pdf/ (needs Chrome)"
	@echo "                   (creator-side convenience only — v1.1 packages do NOT"
	@echo "                    carry text PDFs; the platform derives them from HTML)"
	@echo "make qa          - compile all notebook cells + stub-run labs"
	@echo "make provenance  - check every CANON fact has typed provenance (truth gate)"
	@echo "make coherence   - check layers against MASTER_PLAN CANON (drift gate; runs provenance first)"
	@echo "make package     - assemble + validate the Course Package (needs manifest.src.json)"
	@echo "make clean       - remove generated artifacts + stamps"
	@echo "  (every build target logs its duration to verify/timings.log)"

# --- phony aliases over stamp-guarded file targets ---------------------------
notebooks: notebooks/.built
data: figures/.data_built
figures: figures/.built
audio: audio/.built
quiz-audio: audio/.quiz_built

notebooks/.built: $(wildcard notebooks/src/*.py) notebooks/build_notebooks.py
	@mkdir -p verify; _s=$$(date +%s); (cd notebooks && $(PY) build_notebooks.py); _rc=$$?; _e=$$(date +%s); printf '%s | %ss | %s\n' "$@" "$$((_e-_s))" "$$(date '+%F %T')" >> verify/timings.log; [ $$_rc -eq 0 ] && touch $@ || true; exit $$_rc

# data-first split (creating-training-figures): experiments run once and write
# figures/data/*.csv; `make figures` reads ONLY those CSVs — editing a figure
# never re-runs an experiment. The kit ends the run with the QA contact sheet
# in verify/ (one look covers every figure).
figures/.data_built: $(wildcard figures/src/experiments*.py) figures/src/figure_kit.py
	@mkdir -p verify; _s=$$(date +%s); (cd figures/src && $(UV_PY) --with matplotlib --with numpy --with requests python experiments.py); _rc=$$?; _e=$$(date +%s); printf '%s | %ss | %s\n' "$@" "$$((_e-_s))" "$$(date '+%F %T')" >> verify/timings.log; [ $$_rc -eq 0 ] && touch $@ || true; exit $$_rc

figures/.built: $(wildcard figures/src/*.py) figures/src/figure_config.json figures/.data_built $(wildcard figures/data/*.csv) $(wildcard figures/src/illustrations/*)
	@mkdir -p verify; _s=$$(date +%s); (cd figures/src && $(UV_PY) --with matplotlib --with numpy --with requests python make_figures.py); _rc=$$?; if [ $$_rc -eq 0 ]; then cp figures/*.png slides/public/figs/ 2>/dev/null || true; fi; _e=$$(date +%s); printf '%s | %ss | %s\n' "$@" "$$((_e-_s))" "$$(date '+%F %T')" >> verify/timings.log; [ $$_rc -eq 0 ] && touch $@ || true; exit $$_rc

# One shared venv instead of a per-script `uv run --with` resolution; the
# per-script processes stay (each loads its own model — that parallelism is
# the point), the env resolution happens once.
audio/.built: $(wildcard audio/scripts/*.md audio/tts2.py audio/make_dialogue.py audio/make_txt.py)
	@mkdir -p verify; _s=$$(date +%s); (cd audio && python3 make_txt.py 2>/dev/null || true); (cd audio && { uv venv --quiet .venv 2>/dev/null || true; uv pip install --quiet --python .venv/bin/python kokoro-onnx soundfile espeakng-loader phonemizer-fork; }); (cd audio && for s in scripts/*.md; do .venv/bin/python tts2.py "$$s" & done; wait); (cd audio && .venv/bin/python make_dialogue.py); _rc=$$?; _e=$$(date +%s); printf '%s | %ss | %s\n' "$@" "$$((_e-_s))" "$$(date '+%F %T')" >> verify/timings.log; [ $$_rc -eq 0 ] && touch $@ || true; exit $$_rc

# v1.1: the recall quiz is COMPILED from the drill bank — never hand-authored
# (spec §6). Runs after the bank exists; the exporter transcodes wav → Opus.
audio/.quiz_built: $(wildcard drills/drill_bank.json) scripts/tts_quiz.py
	@mkdir -p verify; _s=$$(date +%s); $(UV_PY) --with kokoro-onnx --with soundfile --with espeakng-loader --with phonemizer-fork python scripts/tts_quiz.py . --voice $${QUIZ_VOICE:-af_heart}; _rc=$$?; _e=$$(date +%s); printf '%s | %ss | %s\n' "$@" "$$((_e-_s))" "$$(date '+%F %T')" >> verify/timings.log; [ $$_rc -eq 0 ] && touch $@ || true; exit $$_rc

# --wait-until networkidle is mandatory (Mermaid exports blank without it);
# decks export in parallel (3 at a time) instead of one serial Chromium per deck.
slides-pdf:
	@mkdir -p verify; _s=$$(date +%s); (cd slides && mkdir -p pdf && decks=$$(ls 0*.md 2>/dev/null); if [ -n "$$decks" ]; then printf '%s\n' "$$decks" | xargs -P 3 -I{} sh -c 'f="{}"; npx slidev export "$$f" --output "pdf/$${f%.md}.pdf" --timeout 180000 --wait 3000 --wait-until networkidle'; fi); _rc=$$?; _e=$$(date +%s); printf '%s | %ss | %s\n' "$@" "$$((_e-_s))" "$$(date '+%F %T')" >> verify/timings.log; exit $$_rc

exercises:
	@mkdir -p verify; _s=$$(date +%s); $(UV_PY) --with pytest python scripts/exercises_qa.py exercises; _rc=$$?; _e=$$(date +%s); printf '%s | %ss | %s\n' "$@" "$$((_e-_s))" "$$(date '+%F %T')" >> verify/timings.log; exit $$_rc

qa:
	@mkdir -p verify; _s=$$(date +%s); $(PY) scripts/lab_qa.py notebooks; _rc=$$?; _e=$$(date +%s); printf '%s | %ss | %s\n' "$@" "$$((_e-_s))" "$$(date '+%F %T')" >> verify/timings.log; exit $$_rc

pdf:
	@files=""; \
	for g in "chapters/*.md" "drills/*.md" "0[1-9]*.md"; do \
	  for f in $$g; do [ -f "$$f" ] && files="$$files $$f"; done; done; \
	[ -n "$$files" ] && ./scripts/export_pdf.sh $$files || \
	  echo "nothing to export (no chapters/drills/root quickref md yet)"

# `all` = the close-out: verify gates first, then the profile's export step.
# Package is NEVER in `all` — it needs an authored manifest.src.json; it is a
# deliberate act under every destination.
all: qa coherence
	@if [ "$(DEST)" = "publish" ]; then \
	  echo "skip: make pdf — Destination: publish (the platform derives PDFs from rendered HTML)"; \
	else \
	  CHROME_BIN="$${CHROME:-}"; \
	  if [ -z "$$CHROME_BIN" ]; then \
	    for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
	             "/Applications/Chromium.app/Contents/MacOS/Chromium" \
	             "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" \
	             "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"; do \
	      [ -x "$$c" ] && CHROME_BIN="$$c" && break; \
	    done; \
	  fi; \
	  [ -n "$$CHROME_BIN" ] || CHROME_BIN="$$(command -v google-chrome || command -v chromium || true)"; \
	  if [ -n "$$CHROME_BIN" ]; then \
	    $(MAKE) --no-print-directory pdf; \
	  else \
	    echo "skip: make pdf — no Chrome/Chromium found (install Chrome or set CHROME=/path); qa + coherence already passed"; \
	  fi; \
	fi

coherence: provenance
	./scripts/coherence_check.sh .

provenance:
	python3 scripts/provenance_check.py .

# Skills repo root (set SKILLS_REPO if the repo lives elsewhere)
SKILLS_REPO ?= $(HOME)/agent-teaching-skills

package:
	@mkdir -p verify; _s=$$(date +%s); python3 $(SKILLS_REPO)/scripts/export_package.py . && python3 $(SKILLS_REPO)/scripts/validate_package.py package; _rc=$$?; _e=$$(date +%s); printf '%s | %ss | %s\n' "$@" "$$((_e-_s))" "$$(date '+%F %T')" >> verify/timings.log; exit $$_rc

clean:
	rm -rf slides/pdf audio/mp3 figures/*.png figures/data/*.csv figures/.data_built figures/.manim_media notebooks/*.ipynb pdf notebooks/.built figures/.built audio/.built audio/.quiz_built verify/qa_figures_contact_sheet.png
