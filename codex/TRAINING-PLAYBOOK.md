# TRAINING-PLAYBOOK (auto-generated — edit skills/*.md, then rerun build-codex.sh)

---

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
- **Derive the BUILD SPEC from the diagnosis** (write it into the master plan —
  sub-skills read it instead of guessing): days → module count + depth mix
  (≤2 days: drill-first, chapters skim-only; 3–7: Framework depth, 1 chapter/day;
  >14: Master depth + recorded artifacts) · daily minutes → chapter word caps
  (≈ reading minutes × 200 wpm) and lab count (labs ≈ 30% of budget) ·
  format preferences → layers ON/OFF (an OFF layer means its skill is skipped) ·
  level → explain-from-zero density · evidence inventory → story→module map
- Build the **evidence inventory** (story bank): project → numbers → story per topic
- Write the **measurable mastery definition** (observable behaviors with numbers)
- Pick the **keystone mental model**: one sentence that organizes the whole domain
- Brutal prioritization table per concept: **master / skim / delegate-to-AI / ignore**
- Fill the **CANON section** of the master plan: keystone sentence, glossary
  (canonical terms + banned synonyms), numbered facts with sources, story bank,
  module IDs (M01…). This is the coherence contract for every downstream layer.

### Phase 3 — Build layers in order

**First: generate `01_SYLLABUS.md`** from the master plan (template:
`templates/syllabus-starter.md`) — dependency-ordered modules, per-day rows
(read → listen → do → drill → output, exact file paths + module IDs), checkpoint
gates vs the mastery bar, spaced-review slots. It is the learner's routing table
into every layer; update it as layers land. An OFF layer shows as **OFF** in its
row — never silently missing.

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

**Derived-from rule (how layers stay coherent):** every downstream layer is
generated *FROM* the upstream artifact plus the master plan's CANON/BUILD SPEC —
never from the model's memory. Slides ← that module's chapter. Audio script ←
chapter. Drill cards ← the chapter's retrieval-practice section. Figures ← real
lab data. Chapters ← master plan. Downstream layers compress and re-author
natively; they never invent facts, terms, or numbers. New facts get appended to
CANON (append-only) before anything builds on them.

### Phase 4 — Verify (non-negotiable)

- Every runnable artifact gets **executed**: compile-all cells, stub-mode run, one real-API smoke test
- Every generated figure/PDF/slide gets **visually inspected** (render → look)
- **Sample gate before batch:** generate ONE sample artifact, get learner sign-off, then batch
- Every claim in the material must be demonstrated by a runnable artifact — or cut
- **Coherence gate:** every number in slides/audio/drills exists in CANON; terms
  match the glossary (no banned synonyms); artifacts cite module IDs (`M03`);
  every module has its chapter + figure + drill (where layers are ON). Run
  `make coherence` (or `scripts/coherence_check.sh .`) for the mechanical part

### Phase 5 — Drill & retain

Daily ritual (recall quiz → re-record → check anchors), spaced practice, drill to
the mastery bar, re-measure. The retention layer is a first-class build.
**`01_SYLLABUS.md` is the drill-phase checklist** — its checkpoint gates decide
advancement; its spaced-review rows are ordered weakest-first from the drill log.

### Phase 6 — Package (optional — export a portable Course Package)

Only after Phase 4's gates pass. Load **packaging-training-package**: author
`manifest.src.json` (concepts, modules, labs tiers, license) at the project
root, emit `drills/drill_bank.json`, then run `make package` (exporter +
validator; spec: `docs/COURSE_PACKAGE_SPEC.md`). A package that fails
validation does not ship.

## Common mistakes

| Mistake | Fix |
|---|---|
| Starting from content instead of the performance | Phase 1 is mandatory |
| One doc trying to be all layers | One source of truth per layer |
| Converting md → slides/audio verbatim | Re-author natively per medium |
| Skipping the evidence inventory | Generic material → generic learner |
| Mass-generating before a sample gate | One sample, sign-off, then batch |
| Layers drift apart (numbers/terms contradict across chapters vs slides vs drills) | CANON section + derived-from rule + `make coherence` gate |
| Preferences collected but ignored (days/budget/formats don't change the build) | Derive the BUILD SPEC in Phase 2; sub-skills read it, layers OFF = skill skipped |

---

---
name: writing-teaching-chapters
description: Use when writing long-form teaching content — a chapter, lesson, tutorial document, or explainer meant to build understanding from zero. Triggers include "write a chapter/document/lesson on X", "explain X properly end to end", or when training material is criticized as too compressed, too shallow, "just conclusions", or unreadable as a first-time learner.
---

# Writing Teaching Chapters

## Overview

A chapter is a **teaching session, not a reference page**. Core principle:
*compression only works after expansion* — build the mechanism from zero, earn
every conclusion, then let the reader compress it themselves.

**Before writing — confirm the learner profile exists** (performance moment,
real level, evidence inventory). Missing it? Route to
**creating-training-materials** Phase 1 first — a chapter written without a
learner diagnosis is written for nobody.

Skeleton template: [templates/chapter-skeleton.md](templates/chapter-skeleton.md)
Full methodology: see the **creating-training-materials** skill

## Source contract

Chapters are the **upstream for every drill layer** — slides, audio, drills, and
figures derive from what you write here. Before writing: read the master plan's
**CANON** section (keystone, glossary, canonical numbers, story bank, module IDs)
and **BUILD SPEC** (this chapter's depth target and word cap). Use canon terms
verbatim (banned synonyms are drift), cite the module ID (`Module: M03`) in the
header, and append any new load-bearing number/term to CANON (append-only) as
you write. If the BUILD SPEC says chapters are skim-only or off, write to that
spec — don't default to full depth.

## The spine (11 parts, in order — this file is authoritative)

1. **Cold open** — the real question/task verbatim + *why it's asked* (what signal it probes)
2. **The problem before the solution** — what the world looked like before; why the
   technology had to exist. Teach the *need* before the *mechanism*
3. **Build the mechanism from zero** — step-by-step construction; each step earns the
   next; micro-examples throughout; analogies made precise (test where they break)
4. **The mechanism in depth** — embed figures *at point-of-use*, not in a gallery
5. **Worked example with real numbers** — arithmetic done by hand, end to end;
   numbers make knowledge transferable
6. **Failure modes as stories** — real incidents: symptom → diagnosis → layered fix
7. **Tradeoff reasoning** — not just "what" but *why the alternative loses*
8. **Misconception clinic** — each wrong belief dismantled: why it's tempting, what's
   true, how to notice you're doing it. This is where seniority lives
9. **Spiral bridge** — explicit connections to the previous and next topic
10. **Retrieval practice** — recall questions (answers collapsed), trap questions with
    model answers, go-deeper pointers
11. **Go-deeper appendix** — skim-tier terms with one-line definitions + exact
    AI-expansion prompts ("teach me X with a worked example — then quiz me")

**Extended sections** (production-grade deep dives: full traces, capacity math,
protocol walkthroughs) are **optional add-ins** between parts 9 and 10 — they add
mechanism or arithmetic, never length for its own sake. If the linked skeleton
shows them, they're optional; this file wins on any conflict.

## Rules that make it teach

- **Explain from zero on purpose** — the reader must be able to *re-transmit* it.
  If a sentence assumes the conclusion, expand it.
- **One idea per paragraph; signpost** ("here's the part everyone gets wrong…")
- **Predict-first prompts** at key junctures: "Before reading on: what do you think
  happens if…?" — the prediction gap is the learning moment
- **Every recommendation carries its boundary.** A chapter should volunteer at
  least three limitations (one per major recommendation section, §3–§7).
- **Numbers over adjectives** — every claim that can carry a number, carries one.
  Label each number `[measured]` (from the lab/artifact) or `[order-of-magnitude]`
  (from documented rates) — a worked example should be reproducible in the lab
  where feasible; if environment-specific, state the environment.
- **Word budget:** 3,500–6,000 words core. Rough allocation: cold open + problem
  ≈ 20%, mechanism (+depth) ≈ 35%, worked example ≈ 15%, failures/tradeoffs/
  clinic/spiral ≈ 25%, retrieval + go-deeper ≈ 5%. Extended sections sit outside
  the core band.
- **Misconception selection:** pick the 3–6 that (a) change a real decision or
  (b) actually surfaced in conversations/incidents. Not the ten you can name.
- **Standalone chapters:** if no curriculum context exists, the spiral bridge
  connects to adjacent knowledge the learner already has ("what they knew before,
  what they'll likely meet next") — or omit it and say why.
- **No orphan content:** every section maps to a performance behavior (else cut it)
- **Lab optional:** a chapter may ship without a lab — say so explicitly in the
  header instead of referencing a notebook that doesn't exist.

## Voice and honesty

- Conclusions are *earned*, never asserted: show the naive approach failing first
- The misconception clinic is written with respect, not mockery — the misconception
  is tempting *because* it's almost right

## Common mistakes

| Mistake | Fix |
|---|---|
| Reference-page tone ("X is Y. X does Z.") | Rewrite as narrative: problem → attempt → mechanism |
| Figures in a pile at the end | Embed at point-of-use, referenced from the text |
| Quiz tests recognition | Quiz tests *reconstruction* (say it out loud, from memory) |
| Skipping the "problem before solution" | The reader can't value a solution to a problem they don't feel |
| Writing without a learner profile | Route to the orchestrator's Phase 1 first |
| Unlabeled numbers / unreproducible worked examples | Label `[measured]` vs `[order-of-magnitude]`; state the environment |

---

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
measure. Read the master plan's **CANON** + **BUILD SPEC** first (how many labs,
time cap per lab, which modules are ON). Each lab cites the chapter sections it
serves; when an experiment produces a number other layers will repeat, append it
to CANON Numbers with a fact ID + source — that becomes the *only* version any
layer may state. If the BUILD SPEC caps or omits labs, honor it.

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
Keep the converter in the repo (`build_notebooks.py`); notebooks are build artifacts.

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

---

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
annotations carry CANON facts. Read the master plan's **CANON** + **BUILD SPEC**
first (figures ON?, which modules, one killer failure-figure per module). Titles
and callouts quote canon numbers verbatim — a figure asserting a number that
isn't in CANON gets the number appended to CANON (with its source) or gets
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

## The killer-figure rule

Each module gets **one figure that shows the failure** — not the happy path.
Example: a chunking "ribbon" where the answer sentence is visibly cut in half by
chunk windows. Learners recall the *shape of the failure* under pressure. Ask per
module: "what does the core failure *look like*?" — then draw exactly that.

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

---

---
name: building-training-slides
description: Use when creating slide decks for training/teaching/rehearsal — or converting material to presentations. Triggers on "make slides/deck/presentation", "turn this into slides", or when slides exist but are text-dumps without reveals, or PDF export fails/produces blank diagrams.
---

# Building Training Slides

## Overview

Training slides are a **rehearsal instrument**, not a summary. Core principle:
**v-click drills** — reveal the question, let the learner commit an answer out
loud, then reveal the strong answer. Active recall built into the medium.

Engine: **Slidev** (MIT, markdown = source of truth, Mermaid built in,
presenter mode, PDF/PNG export). Methodology context:
Full methodology: see the **creating-training-materials** skill (principle 8 — native authoring).

## Source contract

Slides are **derived from the module's chapter** — never generated from memory.
Read the master plan's **CANON** + **BUILD SPEC** first (decks ON? one per
module? depth target?). Questions, trap answers, and the numbers-to-remember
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

---

---
name: producing-training-audio
description: Use when creating audio versions of training material, narrated lessons, podcasts, or a practice/drill loop with transcription and scoring. Triggers on "make audio/narration/MP3/podcast", "read this to me", "I want to listen on my commute", or when generated audio sounds robotic, mangles symbols, or reads like text instead of speech.
---

# Producing Training Audio

## Overview

Audio trains a different muscle than reading — usually the *performance* muscle
(speaking under pressure) or the passive-review muscle (commute listening). Core
principle: **audio must be authored as speech, not converted from text.**

## Source contract

Audio scripts are **derived from the module's chapter**, re-authored as speech —
never from memory, never TTS'd prose. Read the master plan's **CANON** +
**BUILD SPEC** first (audio ON? one file per module? target duration?). Spoken
numbers are canon numbers verbatim — the normalization layer converts *symbols*
to spoken words, never *facts* to new numbers. Cite the module ID in the script
header. Layer OFF means no narrated lessons, no recall quiz, no drill loop.

## The three audio products

1. **Narrated lessons** — commute review. One file per module (~4–6 min).
2. **The recall quiz** — active retrieval, commute-compatible. Questions verbatim
   from the drill deck → timed silence → compressed answer. One file per module
   + a shuffled daily mix ordered weakest-first from the drill CSV log.
3. **The drill loop** — record → transcribe → score → critique → re-record.
   Highest value-per-line in the whole system: it trains the actual performance.

## Speech-native scripting (the content rule)

Do NOT TTS your markdown. Write a script per module (~700 words) that is *heard*.
The episode skeleton is stolen from the craft that keeps the biggest podcasts
sticky (Rogan's authenticity, The Daily's two voices, Serial's open loops, Ira
Glass's anecdote→reflection, the peak-end rule):

1. **Cold open with stakes** — the real scenario/question verbatim + what failure
   costs. Never open with a definition. ("Question eight: traffic goes ten-x.
   Miss this and everything behind it stalls…")
2. **Open loop** — plant the module's core question and explicitly promise the
   payoff ("hold this question — by the end you'll know why X fails"). An
   unanswered question is what pulls a listener through the slow middle
   (Zeigarnik effect); answering too early is why lectures lose the ear.
3. **2–3 blocks of anecdote → mechanism → reflection.** Each block opens from
   the CANON story bank — war stories told first-person, not "an example:" —
   teaches one mechanism, and **ends with a moment of reflection**: one sentence
   tying the mechanism back to the performance moment. One idea per sentence;
   signposting ("here's the part everyone gets wrong…"). No tables, no bullets,
   no symbols; key terms repeated deliberately.
4. **Payoff** — answer the open loop explicitly, with the canon number.
5. **Peak-end close** — the keystone sentence verbatim + the trap question + its
   one-sentence answer + a one-line tease of the next module's real question
   (the Serial cliffhanger — it matches the chapter's spiral bridge). Listeners
   remember the emotional peak and the ending; design the ending, never fade out.

- **Normalization layer before TTS** (symbol → spoken-word map): `→`→"leads to",
  `10x`→"ten times", `hit@k`→"hit at K", `$4.5k`→"four and a half thousand dollars",
  `p95`→"p ninety five", `SIGKILL`→"sig kill". This is the difference between
  a podcast and a robot reading fragments.

## The podcast contract (what keeps people tuning in)

| Podcast trick (where it's proven) | Rule here |
|---|---|
| Parasocial intimacy — direct address, self-disclosure, one familiar voice (every top-10 show; parasocial strength tracks hours listened) | Speak to "you"; first-person stories; **one consistent voice across the whole series** |
| Two voices beat one (The Daily — top-3 podcast in 2026) | **Two-voice dialogue is the DEFAULT** for narrated lessons: the naive host voices the learner's actual confusion, the expert answers. The `make_dialogue` machinery already exists |
| Habit loop — same day, same segments, tied to the commute (Huberman, Crime Junkie; irregular schedules are a leading churn cause) | **Consistency contract**: same opening formula, same segment order, same sign-off across every module. The commute becomes a ritual, not a random file |
| Attention resets every ~5–7 min (attention-arc research) | Every 4–6 min: a bigger gap + keystone re-anchor ("here's the one sentence so far: …") |
| Length discipline (Ira Glass: if it's boring, it's gone) | End when the point is made. Kill any block you'd skip while listening — boring is a bug, not a style |

Also emit a **chapters/timestamps file** per mp3 (segment names + offsets) —
scrubbing matters once files pass a few minutes. Fixed paths (the Course
Package exporter picks these up verbatim): `audio/<name>.transcript.json`
(sentence-level `{segments:[{start_s,end_s,text}]}`) and
`audio/<name>.chapters.json` (`{segments:[{offset_s,title}]}`), next to the
audio file, same stem.

## Episode QA (listen-level, before the sample gate ships)

- **Open-loop check:** the question planted in the first 30 s is answered before
  the close — check the script, then the audio
- **Peak-end check:** the last 30 s contains the keystone sentence verbatim; an
  ending that trails off gets rewritten
- **Boredom kill rule:** any block you'd skip while listening gets cut
- **Reset check:** no stretch >6 min without a keystone re-anchor or segment break

## The recall quiz (retrieval practice, audible)

Built FROM the drill deck — its layer-1 questions verbatim, never re-authored
(see running-training-drills). Format per item:

```
question verbatim → 5–7 s silence → compressed answer (~30–45 s:
thesis + one number + ends on mechanism) → next
```

- **TTS can't make silence** — insert it as zeros during the same per-sentence
  gap assembly you already do. Fixed, even gaps; the learner times their recall
  against them.
- Answers in the quiz are the *compressed* form — the full ≤90 s answer lives in
  the deck/slides reveal. The quiz is the poke, not the lecture.
- **Question types, ranked by how hard they burn** (the testing effect favors
  production over recognition — always):
  1. Free recall — "explain X from scratch"
  2. Mechanism-why — "why does Y happen, not just what it is"
  3. Scenario application — "traffic goes ten-x — what breaks first?"
  4. Contrast pairs — "X vs Y — when does each win?"
  5. Misconception trap — "here's a claim; it's wrong; correct it"
  6. Number + meaning — "the number, what it measures, when it flips"
- **Banned:** yes/no, multiple choice, bare definitions, and leading questions
  that cue the answer ("which layer handles…?"). They test recognition — the
  exact failure the drill layer exists to prevent.
- **The daily mix** is shuffled and weakest-first (drill CSV log), one file,
  regenerated whenever the log changes materially. This is step 1 of the daily
  ritual made portable.

## TTS stack (local, open source, verified on macOS)

| Choice | Stack | Notes |
|---|---|---|
| Quality | **Kokoro** via `kokoro-onnx` + `soundfile` + `espeakng-loader` + `phonemizer-fork` (uv `--with`) | 310 MB ONNX model; near-commercial voice; multiple voices |
| Fallback | Piper (`piper-tts`) → macOS `say` premium voices | Piper = fast/robotic; `say` = decent, zero-install |
| STT | `whisper.cpp` (`whisper-cli` + ggml model) | local, free, fast on Apple Silicon |
| Glue | `ffmpeg` / `ffprobe` | durations, decode checks, mp3 conversion |

**Sample gate before batch:** render ONE test paragraph in 3–4 voices
(Kokoro voice A / voice B / Piper / `say`), have the learner pick, *then* batch.
Mass-generating with an unapproved voice wastes a full regeneration cycle.

## Pipeline mechanics that prevent the classic failures

- Assemble per-sentence audio with small gaps (numpy concatenate), bigger pauses
  between sections/paragraphs — flat TTS pacing is the #1 quality complaint
- **Every subprocess argument is a string** (`"-qscale:a", "4"` not `4`) — int args
  crash *after* the long synthesis finishes
- `sys.path.insert` needs `str(Path)` — `PosixPath` objects silently break imports
- **Chunk long synthesis**: one module per background job (jobs >5–10 min get killed
  mid-write); verify outputs after each (size + `ffprobe` duration + decode check)
- Two-voice dialogue (the DEFAULT lesson format — see the podcast contract):
  alternate voices per line with gaps; naive host = learner's inner voice
- Keep scripts as source of truth (`scripts/*.md`); MP3s are build artifacts

## The drill loop (STT → objective scoring → critique)

```
record (any mic) → ffmpeg resample → whisper-cli transcribe →
metrics: duration, words, WPM (target ~150), filler-word count →
append CSV log → print a fixed-rubric critique prompt for the AI session
```

Rubric: thesis-first · ≤90 s · one real number · one volunteered caveat · ends on a
mechanism · filler quotes · one hostile follow-up question. Objective numbers first
(duration/WPM/fillers), subjective grading second.

**Teach-back variant** (same loop, different stimulus): *"Explain this module to
a naive listener, 90 seconds, from memory."* Scored by the identical rubric —
the naive listener is the point: it forces mechanism over jargon. Cheapest
high-value exercise in the system; zero new infrastructure.

## Common mistakes

| Mistake | Fix |
|---|---|
| TTS-ing markdown with symbols/tables | Write speech-native scripts + normalization layer |
| Flat robotic pacing | Per-sentence synthesis with gaps; pick a quality voice via sample gate |
| Batch generation before voice sign-off | One sample, learner picks, then batch |
| Long TTS jobs in one process | One module per job; verify after each; string-only args |
| No integrity check | `ffprobe` duration + `ffmpeg -f null` decode check per file |
| Recall quiz with no recall gap (TTS "ate" the pause) | Insert zero-silence during gap assembly; fixed, even gaps |
| Answers the core question in the first minute, then loses the ear | Open loop: plant the question, promise the payoff, pay off at the end |
| Every module's intro/outro sounds different | Consistency contract: same formula, segment order, sign-off — ritual beats novelty |
| Ends with a whimper ("…so yeah, that's it") | Peak-end: last 30 s = keystone verbatim + next-module tease |
| Definitions first, stakes never | Cold open leads with the failure's cost; definitions come after the listener cares |

---

---
name: running-training-drills
description: Use when building the drill/retention layer of training material — flashcards, drill decks, cheat sheets, daily recall rituals, mock-interview setups, or when a learner has studied material but can't recall it under pressure. Triggers on "make flashcards/drill deck/cheat sheet", "help me memorize", "test me", "night before" prep.
---

# Running Training Drills

## Overview

Learning without a retention layer decays in days; performance moments are
**recall under pressure**. Core principle: **drills test reconstruction, not
recognition** — the learner must produce the answer from nothing, out loud,
timed.

Full methodology: see the **creating-training-materials** skill

## Source contract

Drill cards are **derived from the chapter's retrieval-practice section** and
its worked numbers — never from memory. Read the master plan's **CANON** +
**BUILD SPEC** first (deck size, drill intensity, which modules are ON). Card
answers quote canon numbers/terms verbatim and cite the module ID; a trap answer
that contradicts the chapter is the classic drift bug. The night-before
one-pager's numbers come from CANON Numbers, full stop. Layer OFF → no deck.

## The drill deck (per knowledge item)

One card, three layers, revealed in order (v-clicks on slides, collapsed sections in md):

1. **The question, verbatim** — the real performance stimulus
2. **The strong answer** — thesis-first, one number, one volunteered caveat, ends on
   a mechanism; ≤ the performance time budget (e.g. 90 seconds ≈ 210–230 words at ~150 wpm)
3. **The trap** — the follow-up a senior examiner asks next, with its model answer

Plus per card: an **anchor** — the figure/memory-image the answer hangs on.

The deck has **three renderings of the same cards** — never author content
twice: slides (v-click reveal), this md, and the **audio recall quiz**
(question → 5–7 s silence → compressed answer; see producing-training-audio).

## The night-before artifact

One page, hand-rewritten by the learner (typing is thinking): per item — one-sentence
thesis, one number, one trap. Nothing else. If it doesn't fit one page, the
prioritization (master/skim/ignore) wasn't brutal enough.

## The daily ritual (10 minutes, non-negotiable)

1. Yesterday's recall quiz, closed-book, **out loud**
2. Re-record ONE performance answer from memory; score it objectively
3. Flip through anchor images (the pictures ARE the memory)
4. Log fumbled items → they open tomorrow's session

## Objective scoring (make performance measurable)

For spoken performance: record → transcribe (whisper) → compute duration, words,
**WPM** (~150 target), filler-word count → log to CSV → trend across days. Rubric
for AI grading, fixed and hostile: thesis-first, time budget, number present,
caveat present, ends-on-mechanism, filler quotes, one follow-up question.

**Mock performance prompt** (hand to any AI):
> "Act as a hostile senior examiner. Ask me the questions one at a time [list].
> After each answer: grade 1–10, say exactly what a real examiner would push on,
> then ask that follow-up. Don't let vague answers slide."

## Retention schedule

- Days learning: daily ritual after each session
- Days drilling: full deck, recorded, scored, weakest items re-drilled same day
- Night before: cheat sheet rewritten by hand + heard once as audio
- Performance morning: cheat sheet audio/page only — no new material

## Two more exercises that earn their keep

1. **Timed hostile cascade** — formalize the mock prompt above into a written
   artifact: question → trap → *deeper trap*, each step with its own time
   budget. The chain forces depth; a flat Q&A list lets the learner plateau at
   their rehearsed first answer.
2. **Learner-authored cards** — the learner writes 3 exam questions + answers
   per module; check them against CANON before anything enters the deck.
   Strongest generation effect available, and the byproduct is valuable: wrong
   facts the learner believed become **trap cards**; genuinely new facts go into
   CANON (append-only) like any other.

## Package export (optional — only when exporting a Course Package)

Downstream consumers parse `drill_bank.json`, not the md deck. When packaging, emit
`drills/drill_bank.json` derived from the deck: one item per card — question
verbatim, strong answer split into `thesis / number / caveat / mechanism`, the
trap + answer, anchor figure path, `time_budget_s`, and the fixed rubric array
(see `docs/COURSE_PACKAGE_SPEC.md` §4 in the skills repo). Cards keep their
module ID; each item also needs a concept id from the package manifest.
Recognition-style items stay banned here too.

## Common mistakes

| Mistake | Fix |
|---|---|
| Flashcards test recognition ("what does X stand for?") | Cards test reconstruction ("answer this full question") |
| No time pressure in drills | Every performance item has its real time budget, enforced |
| Cheat sheet grows unbounded | One page; the prioritization table is the enforcement |
| Skipping the daily ritual when busy | It's 10 minutes; it's the entire retention layer |
| Vague mastery bar | Observable behaviors with numbers, defined at design time |
| Quiz/audio questions authored separately from the deck | The deck is the single source; slides + audio quiz render it |

---

# PITFALLS — tool gotchas found the hard way

Every entry below caused a real failure during a full training-material build.
Check this list **before** generating batches and **before** declaring done.

## Universal

- [ ] **Hand-edited generated artifacts?** Never. Sources in plain text; artifacts
  regenerated by scripts. One Makefile at the root.
- [ ] **Long jobs (>5 min) unchunked?** Background job runners kill at their timeout —
  mid-write. Split into parallel small jobs; log progress; verify after each.
- [ ] **Sample gate skipped?** Generate ONE sample artifact → learner sign-off →
  *then* batch. Mass regeneration with an unapproved voice/style is a wasted cycle.
- [ ] **Stale artifacts next to fresh ones?** Delete aggressively or version names;
  confusion is guaranteed otherwise.
- [ ] **`.gitignore` from commit one:** `.env`, models, node_modules, MP3s, PNGs,
  generated PDFs, logs, caches.

## Python / notebooks

- [ ] **Never hand-write `.ipynb` JSON.** Author `.py` percent-format (`# %%`),
  generate with nbformat; validate cell counts after build.
- [ ] **Every API-touching lab needs stub mode** (deterministic fallback embedder/chat)
  so the QA harness can run offline and deterministically.
- [ ] **Shared client module** (`_llm.py`-style) from cell 1 — env loader, chat(),
  embed(), fallbacks. No API plumbing duplicated in notebooks.
- [ ] **QA harness order:** compile ALL cells → run offline labs end-to-end → run
  network labs with stubs → one real-API smoke per lab. Compile-only is not enough.
- [ ] **Cell hygiene:** every cell runnable in order from a fresh kernel; no hidden
  global state.

## Subprocess / shell

- [ ] **Every subprocess list-arg is a string.** `"-qscale:a", "4"` not `4` — int
  args crash at the END of long jobs, after the expensive work.
- [ ] **`sys.path.insert` needs `str(Path)`** — a `PosixPath` object silently breaks
  imports (ModuleNotFoundError with the file visibly present).
- [ ] **Verify CLI endpoints/flags with `--help` / one curl BEFORE coding against
  them.** Assumed flags (`-o` vs `--output`) and missing browser packages cost
  three failed exports in one real build.

## Figures / diagrams

- [ ] **Visually inspect every rendered figure** — read the PNG. Layout clipping,
  overlapping annotations, and "annotation contradicts the data" bugs are caught
  only by looking.
- [ ] **Mermaid in slides:** `{scale: 0.5}` default; TD layout for many nodes; wide
  LR charts overflow white cards.
- [ ] **Charts must not lie:** if a callout says "drops 11 points", the data must
  drop 11 points. Regenerate the series if the annotation is right and the data isn't.
- [ ] **Pedagogy QA for figures:** does the highlighted element actually demonstrate
  the claim the text makes? (A real bug: an attention demo where the highlighted
  word didn't win attention.)

## Slides

- [ ] **Export always with** `--wait 3000 --wait-until networkidle` — async content
  (Mermaid) exports blank otherwise; blank diagrams are discovered by the learner.
- [ ] **Install set:** `@slidev/cli` + `@slidev/theme-default` + `playwright-chromium`
  (plain `playwright` does not satisfy the exporter). Flags: `--output` (not `-o`).
- [ ] **Per-slide PNG QA** (`--format png --range 2,5`) for every figure/diagram slide:
  overflow and clipping are the norm; fix with inline `max-height` caps.
- [ ] **White "figure cards"** for light-background figures on dark slides.

## Audio

- [ ] **Authored as speech, not converted:** speech-native scripts + a normalization
  layer (symbols → spoken words) BEFORE TTS. TTS'd markdown = robotic fragments.
- [ ] **Per-sentence synthesis with gaps** for pacing; bigger gaps between sections.
- [ ] **Voice sample gate** before batch generation.
- [ ] **Integrity check every file:** `ffprobe` duration + `ffmpeg -f null` decode.
  A half-written MP3 from a killed job looks like a healthy file until played.
- [ ] **Model files gitignored**, downloaded by a setup step, never committed.

## PDF export (md → pdf)

- [ ] **PDFs are build artifacts, never hand-edited** — regenerate from the md
  source (`make pdf` / `scripts/export_pdf.sh`), same rule as MP3s.
- [ ] **Verify every export:** `%PDF` magic + non-trivial size catches a blank
  run; then *visually inspect page 1* — a blank diagram in a PDF is discovered
  by the learner, not by you. (A real build shipped blank-diagram PDFs once.)
- [ ] **Chrome headless, not pandoc+LaTeX** — code blocks and tables survive;
  pandoc mangles them more often than not.
- [ ] **Angle-bracket placeholders get eaten:** md→HTML converters treat
  `<X min>` / `<Title>` as raw HTML and silently delete them. Escape `<`/`>`
  before conversion, except allowed raw tags (`<details>`, `<summary>`, `<br>`)
  — export_pdf.sh does this; keep it that way.
- [ ] **`<details>` solutions print collapsed** — hidden solutions in a printed
  cheat sheet are invisible solutions. Force-open every `<details>` before
  print (small load script); export_pdf.sh does this.

## Material-design QA (non-tool, but fails like a tool)

- [ ] **Every claim demonstrated by a runnable artifact** — or cut the claim.
- [ ] **Direction-aware gates:** if a metric is lower-is-better (e.g. FPR), the
  regression gate must invert the comparison — gates that fail builds on
  *improvements* destroy trust in the gate.
- [ ] **Demo shows its own claim:** if the text says "it attends to X", the rendered
  weights must show X winning. Check the highlight, not just the render.
- [ ] **One spine, stated once:** when a skill + its template + a playbook all
  describe the same structure, ONE file is authoritative and the others say so —
  an agent cold-starting on the template will otherwise guess which wins (found
  by a real skill-application test).
- [ ] **Numbers labeled by provenance:** `[measured]` vs `[order-of-magnitude]` —
  unlabeled environment-specific numbers force the reader to guess whether they
  can reproduce or even trust them.
