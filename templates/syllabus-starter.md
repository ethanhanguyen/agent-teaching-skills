# 01 — SYLLABUS: <Topic>

> Generated FROM `00_MASTER_PLAN.md` (CANON + BUILD SPEC) — never authored
> freehand. If a layer is OFF in BUILD SPEC, the cell says **OFF** — never
> silently omitted. This file is the learner's routing table: update it as
> layers land, export it to PDF for reading, keep the MD as the tracker.

**Performance moment:** <verbatim from the master plan>
**Mastery bar:** <the measurable definition, one line>
**Days:** <N> · **Daily budget:** <X min> · **Drill deck:** <size> cards

## Module dependency map

```
M01 ──→ M03 ──→ M05
M02 ──→ M04 ──↗
```

<One line: what requires what — so skipping M02 is a conscious decision, not an accident.>

## Day-by-day

| Day | Read (L1) | Listen (audio) | Do (L2) | Drill (L3) | Output by end of day |
|---|---|---|---|---|---|
| 1 | `chapters/01_*.md` (~X min) | `audio/mp3/m01.mp3` (commute) | `notebooks/n01.ipynb` (predict-first, ~X min) or `exercises/M01_*.md` (auto-graded) | deck cards M01 (~10 min) | <observable artifact> |
| ... | | | | | |
| N-1 | — no new chapters | mixed quiz mp3 | — | full deck, recorded + scored | every performance answer recorded |
| N | — | cheat-sheet audio only | — | mock + patch | weak spots re-drilled; night-before one-pager |

**Cell rules:** cite exact file paths + module IDs (`M03`). The learner should
never have to ask "which file do I use now?" — the answer is always this row.
An exercises-ON module cites its statement (`exercises/M03_*.md`) in the Do
cell; a paper-first module cites its practice sheet instead of the deck. PDF
copies are a creator-side print convenience (`make pdf`) — v1.1 packages do
NOT carry text PDFs (the platform derives them from rendered HTML).

## Checkpoints (fail → re-drill loop, don't advance)

| After day | Gate | Pass bar |
|---|---|---|
| <e.g. 3> | Mock-examiner on M01–M0X | <mastery-bar slice, e.g. ≥7/10, every answer carries a number> |

## Spaced review slots

- Day <k>, <k+3>, …: interleaved mixed quiz, **weakest-first** — the order comes
  from the drill CSV log, not from the deck's natural order.
- The daily ritual (10 min, master plan) runs every day regardless.

## Embedded rules (restated here — this is the file the learner actually opens)

- Behind schedule? Cut depth, never cut drilling.
- No re-reading chapters once the drill phase starts.
- Performance morning: cheat-sheet audio/page only — no new material.

## Progress

- [ ] Day 1
- [ ] Day 2
- [ ] …

Fumble log: `drills/fumbles.csv` — feeds tomorrow's first item and the mixed
quiz order.
