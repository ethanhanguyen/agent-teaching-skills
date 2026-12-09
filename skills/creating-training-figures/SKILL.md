---
name: creating-training-figures
description: Use when creating figures, diagrams, charts, or visual anchors for training material — or when material is text-heavy and lacks visual anchors, or when generated figures need quality review. Triggers on "make figures/diagrams/charts for the material", "visualize this concept", "it needs a diagram", "more figures in this chapter".
---

# Creating Training Figures

## Overview

Figures are **memory anchors**: under pressure, the learner recalls the *shape*
faster than the paragraph. Core principle: **generate figures from the same code
that runs the experiments** — figures from real data double as evidence; figures
from imagination are decoration. Density rule: **one mandatory killer
failure-figure per module + one point-of-use figure per mechanism section**
(target 3–6 per chapter) — a text-only stretch longer than ~2 sections is a
defect, and every figure must still be cited from the text at point-of-use.

Full methodology: see the **creating-training-materials** skill

## Source contract

Figures are generated **from real lab data** (never invented) and their
annotations carry CANON facts. Read the module's **brief**
(`briefs/<MODULE>.md`) first — canon numbers, terms, story IDs, this module's
BUILD SPEC rows (figures ON?, killer + slot count); open the master plan only
when the brief is missing. Honor the BUILD SPEC's Destination row: `publish`
builds follow the packaging skill's asset rules (indexed, data-carrying
files); `personal` builds skip the publish gates. Titles and callouts quote
canon numbers verbatim — a figure asserting a number that isn't in CANON gets
the number appended to CANON (with its source) or gets fixed. Honest-
annotation rule and canon are the same rule.

## Figure slots (plan before you write)

Before writing a chapter (or when a written chapter reads text-heavy), scan
the outline and mark a slot per mechanism section:

```
<!-- FIG slot: <the claim the figure must demonstrate> (data: <experiment>) -->
```

Rules:
- §3 (mechanism built from zero), §4 (mechanism in depth), §5 (worked
  example), §6 (failure modes) are slot territory — aim for one figure each
- a slot without a citable claim and a backing dataset is cut, never filled
  with decoration
- the killer failure-figure is mandatory and occupies one slot (usually §6)
- structure (pipelines, loops, decision trees) is **Mermaid inline in the
  .md** — pure text, no dataset needed, does not consume a slot

## The data-first factory pattern

Experiments and figures are **separate build steps** — editing a figure must
never re-run the experiments:

1. `make data` — `figures/src/experiments.py` runs the experiment logic and
   writes `figures/data/<name>.csv` (header row = column names). This is the
   published `figure.data` contract (spec v1.2). Intermediate JSON caches
   live in `verify/runs/` or `figures/src/` — never in `figures/data/`.
2. `make figures` — `figures/src/make_figures.py` reads **only** the cached
   CSVs and renders. One function per figure; the shared kit
   (`figures/src/figure_kit.py`) owns style, save, mechanical QA, logging.

```python
import figure_kit as fk
cfg = fk.init()                                   # settings from figure_config.json
header, rows = fk.read_data("m01_chunk_recall")   # cached data only
fig, ax = fk.new_figure("m01_chunk_recall", figsize=(6.0, 3.2))
ax.plot(...)                                      # real columns, not blobs
fk.save(fig, "m01_chunk_recall")                  # svg+png + QA + log
raise SystemExit(fk.finish())                     # contact sheet + summary + exit code
```

- All settings (dpi, formats, palette, QA thresholds, contact-sheet grid)
  live in `figures/src/figure_config.json` — no magic numbers in code.
- `fk.save()` **fails the build** when no data file backs the figure —
  figures from made-up data are mechanically impossible, not just banned.
- Every save logs one line; warnings print and land on the contact sheet —
  never silent.
- Multi-panel grids (one asset, several panels) are the cheap way to show a
  staged mechanism; a killer + happy-path **pair from the same run** is the
  cheapest strong lesson — one flag flip, and the contrast is the point.

## Figure types that earn their place in training material

| Type | Use for | Rule |
|---|---|---|
| Mechanism heatmap/matrix | attention, confusion, weights | highlight the row the text claims about |
| Space/geometry scatter (PCA) | embeddings, clusters | label points; real data, not blobs |
| Tradeoff curve | cost/latency/quality vs knob | annotate the knee/inflection point |
| "Ribbon" layout diagram | chunking, windows, boundaries | show the failure *visibly* |
| Killer + happy-path pair | the same run, fix on/off | one flag flip — the contrast teaches |
| Mock dashboard | metric sets | each panel = one incident it catches |
| Flowchart/state diagram (Mermaid) | pipelines, loops, decision trees | inline in md; `{scale: 0.5}` default; not a data figure |

## Interactive knobs (optional — spec v1.2 `figure.params`)

A figure whose mechanism rewards exploration MAY ship a `<name>.params.json`
next to it (same stem as the SVG): the consumer's data explorer re-renders
the chart from the figure's `data/` columns when the learner drags a knob —
the brilliant-lesson effect, with zero new asset generation.

```json
{ "params": [
    { "name": "chunk size", "column": "chunk_size", "min": 64, "max": 2048,
      "step": 64, "default": 512, "label": "tokens per chunk" }
  ],
  "note": "drag to watch recall degrade as windows cut the answer sentence" }
```

Rules: `column` values MUST exist in `figures/data/<name>.csv`'s header —
**the package validator enforces this mechanically** (spec v1.2: columns,
`min < max`, `step > 0`, `default` in range), so a dangling knob fails
`make package` instead of the learner's explorer; params are a **derivative
of the same data** — never new data, never a second experiment; the
canonical static SVG stays the drill anchor and the killer figure. One or
two knobs per figure — a dashboard is not a teaching figure.

## The killer-figure rule

Each module's mandatory anchor: **one figure that shows the failure** — not
the happy path. Example: a chunking "ribbon" where the answer sentence is
visibly cut in half by chunk windows. Learners recall the *shape of the
failure* under pressure. Decide per module: "what does the core failure
*look like*?" — then draw exactly that. The slots around it add the
positive-space views (mechanism build-up, worked example, tradeoff curve)
that the killer alone cannot carry.

## Visual QA (mandatory, non-negotiable)

The kit ends every run with a **contact sheet**
(`verify/qa_figures_contact_sheet.png` — every figure in one grid, warnings
badged in red). Look at the sheet first; then open any figure individually
that is warn-flagged or that the text makes a load-bearing claim about. Check:
- Labels legible at slide/doc size? (shrink test: does it survive 50% zoom?)
- Does the highlighted element actually show the claimed pattern?
- No clipped axes/labels/legends; annotations don't overlap data
- Honest annotation: if the chart's callout says "drops 11 points", the data
  must actually drop 11 points (charts that lie in training material are
  poison)

White backgrounds are enforced by the kit; dark slides mount figures in
white "figure cards" (see the slides skill).

## Mermaid conventions (for inline diagrams)

- `{scale: 0.5}` default in slides; 0.6+ clips inside cards
- Wide `flowchart LR` overflows: prefer TD for >5 nodes, or split
- Keep diagrams in the .md source (GitHub/VS Code render natively)

## Common mistakes

| Mistake | Fix |
|---|---|
| Figures from made-up data | `make data` first; `fk.save` refuses a figure with no data file |
| One figure per module, then walls of text | killer + slots: ~1 figure per mechanism section (target 3–6/chapter) |
| All figures, no anchors | the killer failure-figure is mandatory — slots never replace it |
| Figure edits re-running experiments | data-first: `make data` (once) → `make figures` (often) |
| Skipping visual inspection | contact sheet → look → fix → re-render, every time |
| Inconsistent style across figures | the kit's shared style, one `figure_config.json` |
| Decorative diagrams | every figure cited from the text at point-of-use |
