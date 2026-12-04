---
name: creating-training-materials
description: Use when the user asks to create training material, teaching material, a study plan, course, tutorial, exam prep, interview prep, learning curriculum, or onboarding docs — or when existing training/learning material is criticized as too shallow, too compressed, "just a cheat sheet", or not working as a teaching session. Also use when the user says "teach me X properly" or "build a curriculum for X".
---

# Creating Training Materials

## Overview

A layered production system for building training material that survives contact
with a real learner. Core principle: **define the performance moment first, build
understanding before compression, and make every claim runnable.**

Full methodology: [references/PLAYBOOK.md](references/PLAYBOOK.md)
Tool pitfalls and pre-flight checks: [references/PITFALLS.md](references/PITFALLS.md)

## The five layers (each has ONE job)

```
L4 EVIDENCE   real examples, numbers, war stories, figures → credibility + memory
L3 DRILL      flashcards, mock performance, timers         → recall under pressure
L2 LABS       guided experiments, break-on-purpose         → application
L1 CHAPTERS   long-form teaching sessions                  → understanding from zero
L0 QUICKREF   compressed summaries, cheat sheet            → review after learning
```

**The failure this system prevents:** a cheat-sheet masquerading as a teacher.
Compression (L0) only works *after* expansion (L1). Never start at L0.

## Workflow — run the phases in order

### Phase 1 — Diagnose (ask before writing anything)

Get explicit answers to:
1. **Performance moment:** what will the learner *do*, under pressure, on the day? (e.g. "answer 15 questions in 90s each, with numbers")
2. **Real level vs claimed level:** true beginner, or framing device (explain-from-zero but fast-paced)?
3. **Timeline** (pacing is content) and **daily time budget**
4. **Format preferences** (docs / notebooks / slides / audio?)
5. **Available evidence:** the learner's real projects, numbers, war stories

### Phase 2 — Design

- Map every topic to a **performance behavior**; cut what maps to nothing
- Build the **evidence inventory** (story bank): project → numbers → story per topic
- Write the **measurable mastery definition** (observable behaviors with numbers)
- Pick the **keystone mental model**: one sentence that organizes the whole domain
- Brutal prioritization table per concept: **master / skim / delegate-to-AI / ignore**

### Phase 3 — Build layers in order

| Phase | Skill to load |
|---|---|
| Long-form chapters (L1) | **writing-teaching-chapters** |
| FAFO labs (L2) | **building-training-labs** |
| Figures/diagrams (L4) | **creating-training-figures** |
| Slide decks (L3) | **building-training-slides** |
| Audio + drill loop (L3) | **producing-training-audio** |
| Drill deck + cheat sheet (L3) | **running-training-drills** |

Use **scaffold.sh** (repo root) to bootstrap the project skeleton first:
`scaffold.sh <target-dir> "<topic>"` — folders, Makefile, `_llm.py` with stub mode,
QA harness, templates. Then fill layers with the sub-skills.

### Phase 4 — Verify (non-negotiable)

- Every runnable artifact gets **executed**: compile-all cells, stub-mode run, one real-API smoke test
- Every generated figure/PDF/slide gets **visually inspected** (render → look)
- **Sample gate before batch:** generate ONE sample artifact, get learner sign-off, then batch
- Every claim in the material must be demonstrated by a runnable artifact — or cut

### Phase 5 — Drill & retain

Daily ritual (recall quiz → re-record → check anchors), spaced practice, drill to
the mastery bar, re-measure. The retention layer is a first-class build.

## Common mistakes

| Mistake | Fix |
|---|---|
| Starting from content instead of the performance | Phase 1 is mandatory |
| One doc trying to be all layers | One source of truth per layer |
| Converting md → slides/audio verbatim | Re-author natively per medium |
| Skipping the evidence inventory | Generic material → generic learner |
| Mass-generating before a sample gate | One sample, sign-off, then batch |
