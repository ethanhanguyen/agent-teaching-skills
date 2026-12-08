---
name: building-training-slides
description: Use when creating slide decks for training/teaching/rehearsal — or converting material to presentations. Triggers on "make slides/deck/presentation", "turn this into slides", or when slides exist but are text-dumps without reveals, or PDF export fails/produces blank diagrams.
---

# Building Training Slides

## Overview

Training slides are a **rehearsal instrument**, not a summary. Core principle:
**v-click drills** — reveal the question, let the learner commit an answer out
loud, then reveal the strong answer. Active recall built into the medium.

> **Spec v1.1 status: optional/legacy.** Slides carry no learner muscle —
> consumers render drill decks natively from the drill bank (the package spec
> non-goal stands: no slide SPA ships). Destination: publish defaults this
> layer OFF; personal builds keep it as a creator rehearsal artifact. Skip
> this skill entirely unless the BUILD SPEC turns slides ON.

Engine: **Slidev** (MIT, markdown = source of truth, Mermaid built in,
presenter mode, PDF/PNG export). Methodology context:
Full methodology: see the **creating-training-materials** skill (principle 8 — native authoring).

## Source contract

Slides are **derived from the module's chapter** — never generated from memory.
Read the module's **brief** (`briefs/<MODULE>.md`) for CANON/BUILD SPEC (decks
ON? one per module? depth target?) — slides are the one layer that legitimately
re-reads the chapter, because it re-authors the whole mechanism narrative; even
here, the brief carries canon terms/numbers verbatim so the master plan itself
is not reopened. Questions, trap answers, and the numbers-to-remember
slide quote canon terms/numbers verbatim and cite the module ID (`Module: M03`
on the title slide). A number the chapter doesn't state doesn't belong on a
slide — route it through the chapter into CANON first.

## Setup (exact install set — plain `playwright` does NOT satisfy the exporter)

```bash
npm init -y && npm install @slidev/cli @slidev/theme-default
npm install -D playwright-chromium      # required by `slidev export`
# figures the decks reference go in slides/public/figs/
```

## Deck pattern (per module, 8–10 slides)

1. Title — module + which performance moments it serves (chips)
2. **Cold open** — the real question verbatim
3. Keystone mental model — one giant statement slide
4–6. Mechanism slides — figure in a white "card", claim revealed via v-clicks
7. "Where it breaks" — the failure slide
8. **Trap slide** — interviewer/expert follow-up; click reveals the strong answer
9. Numbers-to-remember
10. Drill slide — the spoken spine lives in **presenter notes**

Presenter notes = the spoken script (from the audio layer if it exists):
presenter mode turns rehearsal into a performance run-through.

## Design system that survived a real build

- Dark navy background, light text — evening-study friendly
- **White "figure cards"** (rounded, shadowed) for matplotlib PNGs on dark slides
- Giant statement slides for mental models (one sentence, centered, huge)
- Shared `style.css` per project root: `.fig-card`, `.trap`, `.answer`, `.warn` classes
- Mermaid blocks get `background: #fff; border-radius; padding` styling

## Export + QA (the part that fails silently)

```bash
npx slidev export deck.md --output pdf/deck.pdf \
    --timeout 180000 --wait 3000 --wait-until networkidle
npx slidev export deck.md --format png --range 2,5 --output /tmp/qa   # per-slide QA
```

- `--wait-until networkidle` is **mandatory**: async content (Mermaid) exports
  blank without it — a blank diagram in a PDF is discovered by the learner, not by you
- `--output`, not `-o`; the theme package must be installed or export no-ops
- **Visually inspect every figure-bearing and diagram-bearing slide** as PNG:
  overflow/clipping is the norm, not the exception; fix with `style="max-height: 45vh"`
  inline or mermaid `{scale: 0.5}` and re-export

## Common mistakes

| Mistake | Fix |
|---|---|
| Converting md → bullets verbatim | Slides are drills: question → reveal → trap |
| Blank diagrams in exported PDF | `--wait-until networkidle` + visual QA |
| Mermaid/wide figures clipped | `{scale: 0.5}`, TD layout for many nodes, max-height caps |
| Speaker notes missing | Presenter notes = the spoken script; they're the rehearsal layer |
| Hand-editing exported files | Slides are generated from md — regenerate, never patch |
