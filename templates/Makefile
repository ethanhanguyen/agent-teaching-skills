# Regeneration pipeline — every artifact rebuildable from source.
# Sources are hand-edited; targets are NEVER hand-edited.

PY ?= uv run --quiet python
UV_PY := uv run --quiet

.PHONY: notebooks figures audio slides-pdf pdf qa coherence provenance package clean help

help:
	@echo "make notebooks   - build .ipynb from notebooks/src/*.py"
	@echo "make figures     - generate all figures from experiment code"
	@echo "make audio       - regenerate all MP3s from audio/scripts/"
	@echo "make slides-pdf  - export all decks to slides/pdf/"
	@echo "make pdf         - export chapters/syllabus/quickref/drills to pdf/ (needs Chrome)"
	@echo "make qa          - compile all notebook cells + stub-run labs"
	@echo "make provenance  - check every CANON fact has typed provenance (truth gate)"
	@echo "make coherence   - check layers against MASTER_PLAN CANON (drift gate; runs provenance first)"
	@echo "make package     - assemble + validate the Course Package (needs manifest.src.json)"
	@echo "make clean       - remove generated artifacts"

notebooks:
	cd notebooks && $(PY) build_notebooks.py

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
