---
name: building-training-labs
description: Use when creating hands-on exercises, notebooks, labs, or runnable experiments for training material — or when labs exist but are "just code without teaching", exercises test recognition instead of retrieval, or runnable claims in material are unverified. Triggers on "build a lab/notebook/exercise for X", "make it hands-on", "FAFO".
---

# Building Training Labs

## Overview

A lab is a **guided experiment, not a demo**. Core principle: **predict → run →
observe the gap → explain.** The prediction gap is the learning moment; code the
learner merely watches teaches nothing.

## Source contract

Labs are the **producers of measured facts** — other layers quote what you
measure. Read the module's **brief** (`briefs/<MODULE>.md` — CANON terms,
numbers, story IDs, BUILD SPEC rows) first; open the master plan only when the
brief is missing or you are sizing the whole build. (How many labs, time cap
per lab, which modules are ON.) Each lab cites the chapter sections it
serves; when an experiment produces a number other layers will repeat, append it
to CANON Numbers with a fact ID + **typed provenance** — that becomes the *only*
version any layer may state. If the BUILD SPEC caps or omits labs, honor it.
Honor the BUILD SPEC's Destination row too: `publish` builds emit the tier
metadata the packaging skill consumes; `personal` builds skip the publish gates.

A lab-measured CANON fact cites `exec:<path>` where `<path>` is the saved
measured output (write it to `verify/runs/<label>.json` from the lab cell, or
point at `verify/lab_qa.json` for an API-behavior fact). The provenance gate
only counts **real** runs: a stub-mode number is a placeholder, not evidence —
re-run against the real system (QA harness SMOKE sets `run_mode: real`) before
canonizing.

## Authoring pattern: percent-format sources + generated notebooks

Never hand-write `.ipynb` JSON. Author `.py` files with markers, generate notebooks:

```python
# %% [markdown]
# # Lab title
# Goal, read time, which chapter sections this lab serves.

# %%
import numpy as np   # real code cell
```

Converter (~30 lines, nbformat): parse markers → cells → write `.ipynb`.
The converter is generated into the project by `scaffold.sh`
(`notebooks/build_notebooks.py`) — never hand-write it per project; notebooks
are build artifacts.

## Non-negotiable lab elements

1. **Predict-first instruction** at the top and at key junctures:
   *"Before running: write down what you expect. The gap between prediction and
   observation is the actual lesson."*
2. **Break-on-purpose sections** — the experiments where the failure happens teach
   more than the happy path. Five deliberate breaks > one demo.
3. **Exercises (3) with hidden solutions** — force retrieval:
   - Exercise 1: *prediction first* (verify an expectation)
   - Exercise 2: a small modification with a named concept as the answer
   - Exercise 3 (stretch): one design-level question
   - Solutions in `<details>` blocks, written as explanations not just code
4. **Chapter cross-references** — each exercise cites the section that teaches it
5. **Diagnose-the-failure exercise** — after a break-on-purpose section: hand the
   learner the *verified* broken output (the real stack trace / wrong figure)
   and demand root cause + fix order BEFORE revealing the fix. Diagnosis-first
   is the skill; reading the fix is entertainment. Ground truth rule: run the
   break yourself and paste what actually happened — never an imagined failure
   (same rule as figures: the artifact must demonstrate the claim).

## Shared client + stub mode (mandatory for any API-touching lab)

One `_llm.py`-style module per project: env loading, `chat()`, `embed()`, and
**deterministic fallbacks** (hashing embedder, canned chat) so every lab runs
offline. Design rule: *every experiment must have a mock mode*, or the material
can't be verified without network and budget.

## Code exercises (spec v1.1 — the graded sibling)

Exercises are the labs family's **machine-graded** layer: statement + hidden
test battery, graded in the learner's browser (Pyodide + pytest, client tier)
or by a consumer-side runner (sandbox tier). They derive FROM chapters + labs
(derived-from rule) — an exercise statement cites the lab section that teaches
it, and its starter/failure case reuses lab code, never a new invention.

    exercises/
      M02_collections.md            # task, starter code, hints, collapsed solution
      tests/M02_collections_tests.py
      solutions/M02_collections_solution.py   # reference — workspace-side, NOT packaged
      requirements.txt

- Tests and solutions are stem-matched (`<stem>_tests.py` imports
  `from <stem>_solution import …`).
- The battery must **pass on the reference solution before packaging** —
  `scripts/exercises_qa.py` writes `verify/exercises.json` (`run_mode: real`).
- The packaged statement still carries a collapsed solution (the labs
  convention); the *tests* are the learner's judge, the collapsed solution is
  the study aid.
- Break-on-purpose applies here too: one test case should encode the classic
  wrong answer and reject it (assert the failure mode, not just the happy path).

## The QA harness (run before any lab ships)

```
1. COMPILE   — exec/compile every code cell of every notebook
2. OFFLINE   — run network-free notebooks end to end
3. STUB      — run network notebooks with stub embed/chat; logic must hold
4. SMOKE     — one real-API run per network notebook (cheap model)
```

Harness reference implementation: [scripts/lab-qa-harness.py](scripts/lab-qa-harness.py)
This catches: dead code, broken imports, claims the code doesn't demonstrate, and
pedagogy bugs (a demo that doesn't demo its own claim — e.g. an attention demo
where the highlighted word *doesn't* win attention).

## Pedagogy QA (human, 5 minutes per lab)

- Does each experiment *visibly demonstrate* the claim its narrative makes?
- Is every output interpretable by a first-time learner (labels, comments, printed takeaways)?
- Are the failure experiments' symptoms explainable in one sentence each?

## Common mistakes

| Mistake | Fix |
|---|---|
| Demo labs the learner just runs | Add predictions, breaks, exercises |
| Cells depend on hidden global state from earlier sessions | Make each cell runnable in order, from fresh kernel |
| API code with no offline path | Stub mode is mandatory |
| Exercises = "run this and see" | Exercises must require a decision or an artifact |
| Polishing notebooks into products | They're lab benches — iterate cheaply |
| Receipts (`verify/runs/…`) or internal jargon inside learner-facing prose | Build debris lives in the brief/build report; learner prose runs the plain-English pass (writing-teaching-chapters) |

## Tier awareness (the platform runs labs differently)

The packaging skill assigns each lab a `tier` from its `deps[]`; the platform
runs `client` labs **in the learner's browser** (Pyodide/JupyterLite) and
`sandbox` labs on a platform runner (later phase). Tier is mechanical, so
author accordingly:

- If a lab should run **client-side**, import only the allowlist: `numpy`,
  `matplotlib`, stdlib. `requests`/network code, `ipykernel`, or any heavy
  wheel silently demotes the lab to `sandbox` — where it shows the learner a
  "runs on the platform runner" lock instead of a runnable experiment.
- Keep experiments pure-compute (numpy/stdlib) and put any data inline or in
  the notebook; client kernels have no filesystem and no network.
