---
name: creating-training-materials
description: Use when the user asks to create training material, teaching material, a study plan, course, tutorial, exam prep, interview prep, learning curriculum, or onboarding docs — or when existing training/learning material is criticized as too shallow, too compressed, "just a cheat sheet", or not working as a teaching session. Also use when the user says "teach me X properly" or "build a curriculum for X". Also use when asked to revise, update, or republish an existing course — e.g. from a failure heatmap, a beyond-scope digest, or creator revision notes.
---

# Creating Training Materials

## Overview

A layered production system for building training material that survives contact
with a real learner. Core principle: **define the performance moment first, build
understanding before compression, and make every claim runnable.**

Full methodology: [references/PLAYBOOK.md](references/PLAYBOOK.md)
Tool pitfalls and pre-flight checks: [references/PITFALLS.md](references/PITFALLS.md)

## Route: build or revise?

- **No existing course** → the Workflow below (Diagnose → Design → Build →
  Verify → Drill → Package).
- **An existing course needs a revision** — a failure-heatmap digest, a
  beyond-scope log, creator revision notes, or "update/republish course X" →
  the **revise route**: read
  [references/REVISION.md](references/REVISION.md) and follow it. Same gates
  at full strength, append-only CANON, immutable concept/module ids, version
  bump + lineage — never a from-scratch rebuild over a published course
  (renamed ids orphan learner history; `scripts/revision_check.py` enforces).

## The five layers (each has ONE job)

```
L4 EVIDENCE   real examples, numbers, war stories, figures → credibility + memory
L3 DRILL      flashcards, mock performance, timers         → recall under pressure
L2 LABS       guided experiments, break-on-purpose         → application
L1 CHAPTERS   long-form teaching sessions                  → understanding from zero
L0 QUICKREF   compressed summaries, cheat sheet            → review after learning
+ EXERCISES   statement + hidden tests (spec v1.1)         → performance, machine-graded
              (the labs family's graded sibling; derives from chapters + labs)
```

**The failure this system prevents:** a cheat-sheet masquerading as a teacher.
Compression (L0) only works *after* expansion (L1). Never start at L0.

## Workflow — run the phases in order

### Phase 1 — Diagnose (ask before writing anything)

Get explicit answers to:
1. **Performance moment:** what will the learner *do*, under pressure, on the day? (e.g. "answer 15 questions in 90s each, with numbers")
2. **Real level vs claimed level:** true beginner, or framing device (explain-from-zero but fast-paced)?
3. **Timeline** (pacing is content) and **daily time budget**
4. **Format preferences** (docs / notebooks / slides / audio?) — ask AFTER deriving the recommended plan below; the question confirms a proposal, it doesn't open a from-scratch choice
5. **Available evidence:** the learner's real projects, numbers, war stories
6. **Destination directory:** where the project lives (scaffold.sh target). Ask explicitly; propose a default like `~/<topic-slug>` and confirm.
7. **Destination + approvals (the profile):** who consumes the output, and who signs off samples. `personal` (default): self-consumed locally — packaging is optional. `publish`: the output must cross a validation boundary (a platform ingest, another consumer) — packaging + pre-flight validation are part of done. `interactive` (default): a human in this session signs off sample artifacts; `design-gate`: a recorded approval artifact does (headless builds — see the Interaction contract below). Propose the defaults and let the user confirm in the same single reply as the layer table; in a headless run, resolve both from the pre-supplied BUILD SPEC/DIAGNOSIS and record the resolution in the build report.

**Layer defaults — derive, then confirm (never ask the user to decide from scratch).**
After Q1–3 + Q5 are answered, classify every performance behavior and derive
the layer plan; present it as ONE table the user confirms or overrides in a
single reply. The confirmed table is written verbatim into the BUILD SPEC
(machine-readable; sub-skills read it instead of guessing).

Behavior → surface + oracle tier:

| Performance behavior | Surface | Oracle |
|---|---|---|
| recall/explain within a time budget | drill bank (existing engine) | hostile rubric (T3) |
| numeric computation "to the dollar" | calc practice sheet with cloze blanks | verify script values (T1, deterministic) |
| review an artifact / find planted errors | case sheet with blank findings table | T1 on the planted values |
| code production | code exercises battery (spec v1.1) | hidden pytest battery (T1) |
| spoken performance | audio recall quiz + record-transcribe-score loop | transcript metrics + rubric (T2) |
| interpretation / argumentation | mock-examiner mode | hostile rubric (T3) |
| diagram / architecture | sketch attachment | rubric (T3) |

Layer ON/OFF defaults (extends the Phase-2 depth rules):

- **Performance bench** (was "labs"): auto-ON whenever any behavior is
  production-type — the FORM follows the domain class: deterministic-calculus
  → T1 sheets; psychomotor → T2 recorder; interpretive → T3 examiner; code →
  exercises. A course whose "lab" would be a code notebook for a non-code
  domain is a form error — the bench is the domain's rehearsal surface
- chapters: OFF only if ≤2 days (drill-first) — existing rule
- slides: OFF when Destination is `publish` — a publish consumer renders drills
  natively from the drill bank; a personal build may switch slides ON as a
  rehearsal artifact
- audio: OFF unless the learner declared a commute/mobile context or asked
- quickref: ON when the plan has a performance morning
- **Tier honesty:** if the consumer is offline/print-first, every T1/T2
  surface must also ship a paper twin (blank lines, collapsed answer key) —
  an interactive surface the learner can't reach is decoration

Present the result as: `layer/surface | ON/OFF | oracle tier | one-line why`,
with "override any row in your reply" as the only ask.

### Phase 2 — Design

- Map every topic to a **performance behavior**; cut what maps to nothing
- **Derive the BUILD SPEC from the diagnosis** (write it into the master plan —
  sub-skills read it instead of guessing): days → module count + depth mix
  (≤2 days: drill-first, chapters skim-only; 3–7: Framework depth, 1 chapter/day;
  >14: Master depth + recorded artifacts) · daily minutes → chapter word caps
  (≈ reading minutes × 200 wpm) and lab count (labs ≈ 30% of budget) ·
  format preferences → layers ON/OFF (an OFF layer means its skill is skipped) ·
  level → explain-from-zero density · evidence inventory → story→module map ·
  destination + approvals → the profile rows (Destination / Approvals) ·
  **long-pole latency → expected minutes per layer** (audio ≈ 3× real-time on
  CPU; the recall quiz ≈ ~1 min per bank item; slide exports ≈ 30–60 s per
  deck) — recorded so background jobs are scheduled early instead of
  discovered at the end of the build ·
  **routing → model class per generation step** (see Model routing below —
  recorded in the BUILD SPEC like every other derived row)
- **Model routing (cost without quality loss):** the BUILD SPEC's routing row
  assigns a generation tier per step; the executing harness maps tiers to
  models and records the mapping in the build report.
  - **Frontier** — learner-facing prose where quality IS the product: chapters,
    misconception clinic, audio scripts, module briefs.
  - **Mid-tier** — mechanical-ish derivations the gates already police: drill
    bank derivation, exercise statements + hidden tests, `manifest.src.json`
    semantic fields, `make_figures.py`, quickref rows.
  - **None (scripts only)** — everything mechanical: quiz-audio compile from the
    bank, notebook generation, exporter/validator, receipts, hashing.
  Default: frontier for anything a learner reads or hears. Dropping a step to
  mid-tier is allowed only where a mechanical gate or a sample sign-off catches
  degradation (coherence, `exercises_qa.py`, rubric-graded sample) — recorded
  like every derived decision.
- Build the **evidence inventory** (story bank): project → numbers → story per topic
- Write the **measurable mastery definition** (observable behaviors with numbers)
- Pick the **keystone mental model**: one sentence that organizes the whole domain
- Brutal prioritization table per concept: **master / skim / delegate-to-AI / ignore**
- Fill the **CANON section** of the master plan: keystone sentence, glossary
  (canonical terms + banned synonyms), numbered facts with **typed provenance**,
  story bank, module IDs (M01…). This is the coherence contract for every
  downstream layer.
- **Provenance rule (truthfulness gate):** every CANON Number cites where it
  comes from in reality — `exec:<path>` (a file produced by a real run; the
  lab-QA receipt's `run_mode` must be `real`, stub output is not evidence),
  `src:<URL>` (a page you actually fetched during the build — websearch /
  webfetch / docs lookup, quote saved to `verify/provenance/<FID>.md`), or
  `user:<path>` (learner's own material). **Citing from memory is banned:**
  a recalled number or recalled citation is an unverified claim. `make
  coherence` runs `provenance_check.py` and fails unprovenanced facts.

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
| Code exercises (L2, spec v1.1) | **building-training-labs** (its exercises section; `scripts/exercises_qa.py` for the receipt) |
| Figures/diagrams (L4) | **creating-training-figures** |
| Slide decks (L3) | **building-training-slides** (optional/legacy — Destination: publish defaults OFF) |
| Audio + drill loop (L3) | **producing-training-audio** (quiz audio compiles from the drill bank) |
| Drill deck + cheat sheet (L3) | **running-training-drills** |

Use **scripts/scaffold.sh** (repo root) to bootstrap the project skeleton first:
`scaffold.sh <target-dir> "<topic>"` — folders, Makefile, `_llm.py` with stub mode,
QA harness, templates. Then fill layers with the sub-skills.

**One context per module (worker pattern):** build modules one at a time, and
all ON layers of a module inside one working context — the chapter text stays
hot for its brief and every derivation, so nothing re-reads it. The
orchestrator session keeps receipts and the build report, not chapter prose.
(In a subagent harness: one worker per module, not one worker per layer.)

**Derived-from rule (how layers stay coherent):** every downstream layer is
generated *FROM* the upstream artifact **via its module brief**
(`briefs/<MODULE>.md` — emitted by the chapter skill) plus the master plan's
CANON/BUILD SPEC — never from the model's memory. Slides ← that module's
chapter. Audio script ← chapter (§5/§6 by pointer). Drill cards ← the brief's
verbatim retrieval section. Figures ← real lab data. Exercises ← the chapter +
the lab it extends (spec v1.1). Chapters ← master plan. Downstream layers
compress and re-author
natively; they never invent facts, terms, or numbers. New facts get appended to
CANON (append-only) before anything builds on them.

**Module checkpoint (drift dies at the module boundary):** when a module's ON
layers are all built, run the mechanical gates for that module *immediately* —
`make coherence` (it runs the provenance gate first), plus `exercises_qa.py`
when exercises are ON — before starting the next module. The scripts cost zero
tokens; catching drift here means the next module starts from a clean canon
instead of the whole build inheriting a regeneration burst at Phase 4. Phase 4
remains the final full gate at unchanged strength.

**Long poles start early, run in the background:** audio synthesis (~3×
real-time on CPU), quiz compilation (~1 min per bank item), and slide exports
are minutes-scale jobs. The Makefile stamp-guards them (re-runs only rebuild
stale sources), so kick each one off as soon as its upstream exists — a
module's audio script can synthesize while the next module's chapter is
written — instead of stacking them as a serial tail at the end of the build.
Every build target appends its duration to `verify/timings.log`; the latency
row of the BUILD SPEC is where those numbers land for the next build.

### Phase 4 — Verify (non-negotiable)

- Every runnable artifact gets **executed**: compile-all cells, stub-mode run, one real-API smoke test
- **Exercise batteries get executed** (spec v1.1): `make exercises` — every hidden
  test file must pass on its reference solution; the receipt is
  `verify/exercises.json` (`run_mode: real`). Tests that never ran are an
  unverified claim, exactly like a CANON fact from memory
- Every generated figure/PDF/slide gets **visually inspected** (render → look):
  figures sweep via the kit's contact sheet
  (`verify/qa_figures_contact_sheet.png` — all figures in one grid, warnings
  badged), then individual looks for warn-flagged figures and for figures the
  text makes load-bearing claims about
- **Sample gate before batch, per layer:** ONE sample artifact per layer →
  learner sign-off → then batch that layer. Chapters: module M01's §1–3 is the
  voice/style sample before the remaining chapters are written. Audio: one
  sample in 3–4 voices. Figures: M01's killer figure (style sample). A layer
  that is OFF has no gate. Mass regeneration with an unapproved voice/style is
  a wasted cycle — this gate is the cheapest insurance in the system
- Every claim in the material must be demonstrated by a runnable artifact — or cut
- **Provenance gate:** run `make coherence` — it first checks every CANON fact
  has typed provenance (`exec:` real-run output / `src:` fetched receipt /
  `user:` material) before checking layer drift; `verify/provenance.json` lands
  with the other receipts. Receipt completeness: the cited `exec:` file must
  actually *contain* the fact's number — if the verify script doesn't print a
  cited value, extend the script until every CANON fact appears in its output
- **Wall-clock is a receipt too:** every Makefile build target appends
  `target | seconds | date` to `verify/timings.log` — transcribe the notable
  durations (synthesis, exports, SMOKE) into the build report, so the next
  build's latency budget starts from data instead of guesses
- **Coherence gate:** every number in slides/audio/drills exists in CANON; terms
  match the glossary (no banned synonyms); artifacts cite module IDs (`M03`);
  story IDs used in any layer exist in the CANON story bank (no orphan or
  re-used `S##` IDs — chapters re-telling different stories under the same ID
  is drift); every module has its chapter + figure + drill (where layers are
  ON). Run `make coherence` (or `scripts/coherence_check.sh .`) for the
  mechanical part
- **Planted-error artifacts are computed, not invented** (case studies, fake
  packs): the wrong values must be the *output of a script applying the wrong
  rule* — the mirror of the verify script — and the fake artifact must foot
  internally under its own math. An invented "plausible" wrong number is an
  unverified claim; an unplanted footing error trains the learner on noise

### Phase 5 — Drill & retain

Daily ritual (recall quiz → re-record → check anchors), spaced practice, drill to
the mastery bar, re-measure. The retention layer is a first-class build.
**`01_SYLLABUS.md` is the drill-phase checklist** — its checkpoint gates decide
advancement; its spaced-review rows are ordered weakest-first from the drill log.

### Phase 6 — Package (Destination-conditional — export a portable Course Package)

`personal`: optional — package only when you want a portable artifact.
`publish`: **mandatory** — the validated package IS the deliverable; a publish
build without one is not done. Either way, only after Phase 4's gates pass.
Load **packaging-training-package**: author
`manifest.src.json` (concepts, modules, labs tiers, `exercises[]`, license) at the
project root, emit `drills/drill_bank.json`, compile the recall quiz from the
bank when the audio layer is ON (`make quiz-audio`), then run `make package`
(exporter + validator; spec: `docs/COURSE_PACKAGE_SPEC.md`). A package that
fails validation does not ship. On `publish`, finish with the strict
pre-flight — `python3 scripts/publish_preflight.py <project>` — and ship only
on exit 0 (the packaging skill's "Publish profile gates" section).

## Interaction contract (non-deadlock — universal, every destination)

**Never block on a question no human can answer.** In a headless build (the
platform's build runner, an automation, `approvals: design-gate`) there is no
chat human mid-build: the tool that would ask is denied, and a stalled layer
dies on the wall-clock cap. Every interactive step below has a resolution; in
an interactive session the ask happens as written, in a headless run the
resolution fires and the decision is recorded in the build report
(`verify/build-report.md`):

| Interactive step | Interactive session | Headless / `design-gate` resolution |
|---|---|---|
| Diagnosis Q1–Q6 | ask (Phase 1) | `DIAGNOSIS.json` / pre-supplied plan is the source — validate completeness; a missing field derives from the defaults (≤2 days → drill-first; budget unknown → 45 min; level unknown → explain-from-zero; no evidence inventory → empty story bank) and is recorded |
| Destination directory | ask; propose default | the workspace IS the pre-supplied project directory |
| Layer-table confirm (one reply) | present + confirm | the approved design (design-gate) IS the confirmation — proceed as approved |
| Sample gate (one artifact per layer, before that layer's batch) | one sample → learner sign-off → batch that layer | produce ONE sample per layer, record its path as the sign-off candidate in the build report, then batch — the platform's sign-off gate reviews samples before packaging, not mid-build |
| Voice sign-off (audio) | one sample, learner picks | same as sample gate: sample + recorded candidate path |
| Format preferences | confirm the derived proposal | `BUILD_SPEC.json` layers are authoritative — never re-ask |

The resolver's rule of order: pre-supplied input → derived default → (only if
a human is reachable) ask. A derived decision is never silent: it lands in the
build report with its derivation.

## Common mistakes

| Mistake | Fix |
|---|---|
| Starting from content instead of the performance | Phase 1 is mandatory |
| One doc trying to be all layers | One source of truth per layer |
| Converting md → slides/audio verbatim | Re-author natively per medium |
| Skipping the evidence inventory | Generic material → generic learner |
| Mass-generating before a sample gate | One sample, sign-off, then batch |
| Layers drift apart (numbers/terms contradict across chapters vs slides vs drills) | CANON section + derived-from rule + `make coherence` gate |
| Fact sourced "from memory" (a recalled number or citation) | Typed provenance: exec:/src:/user: only — fetch the source or measure it, or cut the fact |
| Planted errors invented by hand (plausible wrong numbers that match no rule; fake pack doesn't foot) | Generate the wrong pack with a wrong-rule script — planted values are computed outputs, receipted like the verify script |
| Preferences collected but ignored (days/budget/formats don't change the build) | Derive the BUILD SPEC in Phase 2; sub-skills read it, layers OFF = skill skipped |
| Skipping packaging on a `publish` build | Destination: publish makes Phase 6 mandatory — the validated package is the deliverable |
| Blocked on a question no human can answer (headless / `design-gate` build) | Interaction contract: resolve from the BUILD SPEC + defaults, record the decision in the build report, never block |
