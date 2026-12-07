# Regeneration pipeline — every artifact rebuildable from source.
# Sources are hand-edited; targets are NEVER hand-edited.

# Destination profile — stamped by scaffold.sh (--dest), mirrors the BUILD
# SPEC's Destination row in 00_MASTER_PLAN.md. personal (default): `make all`
# exports PDFs — they are the consumption format. publish: pdf stays off (the
# platform derives PDFs from rendered HTML) and the package is the deliverable.
DEST ?= personal

PY ?= uv run --quiet python
UV_PY := uv run --quiet

.PHONY: all notebooks exercises figures audio quiz-audio slides-pdf pdf qa coherence provenance package clean help

help:
	@echo "make all        - qa + coherence, then pdf for personal builds (skipped gracefully when Chrome is missing; always skipped on publish)"
	@echo "make notebooks   - build .ipynb from notebooks/src/*.py"
	@echo "make exercises   - run hidden test batteries on reference solutions (exercises_qa.py)"
	@echo "make figures     - generate all figures from experiment code"
	@echo "make audio       - regenerate all MP3s from audio/scripts/"
	@echo "make quiz-audio  - compile the recall quiz from drills/drill_bank.json (tts_quiz.py)"
	@echo "make slides-pdf  - export all decks to slides/pdf/"
	@echo "make pdf         - export chapters/syllabus/quickref/drills to pdf/ (needs Chrome)"
	@echo "                   (creator-side convenience only — v1.1 packages do NOT"
	@echo "                    carry text PDFs; the platform derives them from HTML)"
	@echo "make qa          - compile all notebook cells + stub-run labs"
	@echo "make provenance  - check every CANON fact has typed provenance (truth gate)"
	@echo "make coherence   - check layers against MASTER_PLAN CANON (drift gate; runs provenance first)"
	@echo "make package     - assemble + validate the Course Package (needs manifest.src.json)"
	@echo "make clean       - remove generated artifacts"

notebooks:
	cd notebooks && $(PY) build_notebooks.py

exercises:
	$(UV_PY) --with pytest python scripts/exercises_qa.py exercises

figures:
	cd figures/src && $(UV_PY) --with matplotlib --with numpy --with requests python make_figures.py
	cp figures/*.png slides/public/figs/ 2>/dev/null || true

audio:
	cd audio && python3 make_txt.py 2>/dev/null || true
	cd audio && for s in scripts/*.md; do \
	  uv run --quiet --with kokoro-onnx --with soundfile --with espeakng-loader \
	    --with phonemizer-fork python tts2.py "$$s" & \
	done; wait
	cd audio && uv run --quiet --with kokoro-onnx --with soundfile --with espeakng-loader \
	  --with phonemizer-fork python make_dialogue.py

# v1.1: the recall quiz is COMPILED from the drill bank — never hand-authored
# (spec §6). Runs after the bank exists; the exporter transcodes wav → Opus.
quiz-audio:
	$(UV_PY) --with kokoro-onnx --with soundfile --with espeakng-loader \
	  --with phonemizer-fork python scripts/tts_quiz.py . \
	  --voice $${QUIZ_VOICE:-af_heart}

slides-pdf:
	cd slides && for f in 0*.md; do \
	  npx slidev export "$$f" --output "pdf/$${f%.md}.pdf" \
	    --timeout 180000 --wait 3000 --wait-until networkidle; \
	done

qa:
	$(PY) scripts/lab_qa.py notebooks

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
	python3 $(SKILLS_REPO)/scripts/export_package.py .
	python3 $(SKILLS_REPO)/scripts/validate_package.py package

clean:
	rm -rf slides/pdf audio/mp3 figures/*.png notebooks/*.ipynb pdf
