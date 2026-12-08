---
name: creating-training-figures
description: Use when creating figures, diagrams, charts, or visual anchors for training material — or when material is text-heavy and lacks visual anchors, or when generated figures need quality review. Triggers on "make figures/diagrams/charts for the material", "visualize this concept", "it needs a diagram".
---

# Creating Training Figures

## Overview

Figures are **memory anchors**: under pressure, the learner recalls the *shape*
faster than the paragraph. Core principle: **generate figures from the same code
that runs the experiments** — figures from real data double as evidence; figures
from imagination are decoration.

Full methodology: see the **creating-training-materials** skill

## Source contract

Figures are generated **from real lab data** (never invented) and their
annotations carry CANON facts. Read the module's **brief**
(`briefs/<MODULE>.md`) first — canon numbers, terms, story IDs, this module's
BUILD SPEC rows (figures ON?, one killer failure-figure per module); open the
master plan only when the brief is missing. Honor the BUILD SPEC's
Destination row: `publish` builds follow the packaging skill's asset rules
(indexed, data-carrying files); `personal` builds skip the publish gates.
Titles and callouts quote canon numbers verbatim — a figure asserting a number
that isn't in CANON gets the number appended to CANON (with its source) or gets
fixed. Honest-annotation rule and canon are the same rule.

## The factory pattern

One script (`make_figures.py`) generates ALL figures:
- Shared rcParams style block at top (palette, spines off, title weight) → coherent set
- One function per figure; `save(fig, name)` helper with `bbox_inches="tight"`
- Import or re-implement experiment logic so numbers come from real runs
- **Cache intermediate data to JSON** (`loop_trace.json`) so figures regenerate offline
- Matplotlib `Agg` backend for headless runs; `dpi≈130`, `bbox_inches="tight"`

## Figure types that earn their place in training material

| Type | Use for | Rule |
|---|---|---|
| Mechanism heatmap/matrix | attention, confusion, weights | highlight the row the text claims about |
| Space/geometry scatter (PCA) | embeddings, clusters | label points; real data, not blobs |
| Tradeoff curve | cost/latency/quality vs knob | annotate the knee/inflection point |
| "Ribbon" layout diagram | chunking, windows, boundaries | show the failure *visibly* |
| Mock dashboard | metric sets | each panel = one incident it catches |
| Flowchart/state diagram (Mermaid) | pipelines, loops, decision trees | inline in md; `{scale: 0.5}` default |

## Interactive knobs (optional — spec v1.1 `figure.params`)

A figure whose mechanism rewards exploration MAY ship a `<name>.params.json`
next to it (same stem as the SVG): the consumer's data explorer re-renders the
chart from the figure's `data/` columns when the learner drags a knob — the
brilliant-lesson effect, with zero new asset generation.

```json
{ "params": [
    { "name": "chunk size", "column": "chunk_size", "min": 64, "max": 2048,
      "step": 64, "default": 512, "label": "tokens per chunk" }
  ],
  "note": "drag to watch recall degrade as windows cut the answer sentence" }
```

Rules: `column` values MUST exist in the figure's `data/` file (the validator
won't check semantics — the data explorer will fail loudly, so check by hand);
params are a **derivative of the same data** — never new data, never a second
experiment; the canonical static SVG stays the drill anchor and the killer
figure. One or two knobs per figure — a dashboard is not a teaching figure.

## The killer-figure rule

Each module gets **one figure that shows the failure** — not the happy path.
Example: a chunking "ribbon" where the answer sentence is visibly cut in half by
chunk windows. Learners recall the *shape of the failure* under pressure. Decide
per module: "what does the core failure *look like*?" — then draw exactly that.

## Visual QA (mandatory, non-negotiable)

Render → **look at every figure** (open the PNG). Check:
- Labels legible at slide/doc size? (shrink test: does it survive 50% zoom?)
- Does the highlighted element actually show the claimed pattern?
- No clipped axes/labels/legends; annotations don't overlap data
- White background for embedding on dark slides → mount in a white "figure card"
- Honest annotation: if the chart's callout says "drops 11 points", the data must
  actually drop 11 points (charts that lie in training material are poison)

## Mermaid conventions (for inline diagrams)

- `{scale: 0.5}` default in slides; 0.6+ clips inside cards
- Wide `flowchart LR` overflows: prefer TD for >5 nodes, or split
- Keep diagrams in the .md source (GitHub/VS Code render natively)

## Common mistakes

| Mistake | Fix |
|---|---|
| Figures from made-up data | Generate from the experiment's actual run |
| All figures, no anchors | One killer failure-figure per module |
| Skipping visual inspection | Render → look → fix → re-render, every time |
| Inconsistent style across figures | Shared rcParams block, one factory script |
| Decorative diagrams | Every figure cited from the text at point-of-use |
