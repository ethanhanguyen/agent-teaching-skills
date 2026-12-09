# TRAINING-PLAYBOOK (auto-generated — edit skills/*.md, then rerun build-codex.sh)

---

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

**Before writing — validate the learner profile exists** (performance moment,
real level, evidence inventory) — read it from the master plan, don't ask.
Missing it? Route to
**creating-training-materials** Phase 1 first — a chapter written without a
learner diagnosis is written for nobody.

Skeleton template: [templates/chapter-skeleton.md](templates/chapter-skeleton.md)
Full methodology: see the **creating-training-materials** skill

## Interaction contract (non-deadlock)

This skill runs inside the orchestrator's Interaction contract
(creating-training-materials): never block on a question no human can answer —
resolve from the master plan + BUILD SPEC, record the decision in the build
report. The learner-profile check above is a *validation*, never an ask; with
`approvals: design-gate` any sample-related sign-off uses the recorded-candidate
pattern (produce one, record its path, continue).

## Source contract

Chapters are the **upstream for every drill layer** — slides, audio, drills, and
figures derive from what you write here. Before writing: read the master plan's
**CANON** section (keystone, glossary, canonical numbers, story bank, module IDs)
and **BUILD SPEC** (this chapter's depth target and word cap). Honor the BUILD
SPEC's Destination row: a `publish` build follows the publish conventions
(stable module IDs, contractual emit format — see the packaging skill); a
`personal` build is identical minus the packaging gates. Use canon terms
verbatim (banned synonyms are drift), cite the module ID (`Module: M03`) in the
header, and append any new load-bearing number/term to CANON (append-only) as
you write. If the BUILD SPEC says chapters are skim-only or off, write to that
spec — don't default to full depth.

## The module brief (emit with every chapter — the derivation pack)

When the chapter lands, write `briefs/<MODULE>.md` (~40–60 lines) while the
chapter text is still in context — the compact pack every downstream layer of
this module reads **instead of re-reading the full chapter and the whole
master plan**:

- module ID, keystone sentence, this module's BUILD SPEC rows (depth, word cap, layers ON)
- CANON terms this chapter uses (verbatim) + the banned synonyms that apply
- CANON numbers this chapter states (verbatim, with fact IDs)
- story IDs used (`S##`) with one-line summaries
- the retrieval-practice section **verbatim** (questions, traps, model answers) — the literal upstream of the drill deck and the audio quiz
- failure stories (symptom → root cause) — the upstream of `code_review` attachments and audio anecdote blocks
- go-deeper pointers

Rules: regenerate the brief whenever the chapter changes (a stale brief is
upstream drift); the brief is a **build input, not a learner artifact** — it
never ships in the package and the coherence gate still checks the generated
artifacts against CANON, so a lossy brief cannot drift silently. Cost rule for
downstream layers: read the brief; when a layer genuinely needs more (audio
re-authoring, slides), read the **specific chapter section**, never the whole
file again.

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
- **Predict-first prompts** at key junctures — the prediction gap is the
  learning moment. **Emit format is contractual** (the platform's ingest
  detects it mechanically): a *standalone paragraph* starting with the exact
  prefix `Predict-first:` followed by the question in italics, placed
  **immediately before the fenced code block it predicts**. Example:

  ````markdown
  Predict-first: *what does this print — and how many list objects exist?*

  ```python
  a = [1, 2, 3]
  b = a
  ```

  ````

  Prose variations ("Before reading on: …") don't render as interactive
  predict cells — keep the literal prefix when the chapter wants the cell.
- **Stakeholder 60-second translation** — every **load-bearing concept** gets a
  contractual block at its **first introduction**, immediately after the
  paragraph in which the concept is fully built (normally in §3, sometimes §4).
  Load-bearing = any term you append to the CANON glossary while writing this
  chapter, plus every term in the chapter's keystone sentence. SKIM-tier terms
  are exempt. **Emit format is contractual** (mirrors `Predict-first:`): a
  *standalone paragraph* starting with the exact prefix `In 60 seconds:` — the
  translation addressed to a non-technical stakeholder, ≤150 words (~60 s at
  speaking pace), no canon-banned synonyms, at most one analogy + where it
  breaks. Pass test: a non-technical stakeholder could re-transmit *what it
  does and why it matters* from the block alone.
- **Every recommendation carries its boundary.** A chapter should volunteer at
  least three limitations (one per major recommendation section, §3–§7).
- **Numbers over adjectives** — every claim that can carry a number, carries one.
  Label each number `[measured]` (from the lab/artifact) or `[order-of-magnitude]`
  (from documented rates) — a worked example should be reproducible in the lab
  where feasible; if environment-specific, state the environment.
- **Word budget:** 3,500–6,000 words core. Rough allocation: cold open + problem
  ≈ 20%, mechanism (+depth) ≈ 35%, worked example ≈ 15%, failures/tradeoffs/
  clinic/spiral ≈ 25%, retrieval + go-deeper ≈ 5%. Extended sections sit outside
  the core band. Stakeholder blocks count inside the core band
  (mechanism allocation).
- **Misconception selection:** pick the 3–6 that (a) change a real decision or
  (b) actually surfaced in conversations/incidents. Not the ten you can name.
- **Standalone chapters:** if no curriculum context exists, the spiral bridge
  connects to adjacent knowledge the learner already has ("what they knew before,
  what they'll likely meet next") — or omit it and say why.
- **No orphan content:** every section maps to a performance behavior (else cut it)
- **Lab optional:** a chapter may ship without a lab — say so explicitly in the
  header instead of referencing a notebook that doesn't exist.

## The media mix (what gets text vs figure vs table vs code — rule-driven, not vibes)

The chapter's media is selected by the BUILD SPEC and CANON, never by taste:

| Element | Rule |
|---|---|
| **Worked example w/ numbers** | depth ≥ framework; every number must exist in CANON — an unmeasured number routes to the lab *first* (`exec:` fact), then the chapter states it |
| **Figure/graph** | only when the mechanism has a shape worth recalling; one killer *failure* figure per module is the **floor** — every mechanism section (§3–§6) carries a `<!-- FIG slot: claim (data: experiment) -->` when a cached dataset can back it (target 3–6/chapter); data must come from real experiment code — **no labs layer, no graph** (figures from imagination are decoration); structure diagrams are Mermaid, not data figures |
| **Mermaid diagram** | pipelines/loops/decision trees; visual-only (speech can't read it) |
| **Illustration** | the claim has a shape but **no dataset** (analogy + where it breaks, annotated schematic, contrast layout, staged mechanism) — mark `<!-- ILL slot: claim \| form \| must-show -->` from the brief's load-bearing set only; ~1–2/chapter inside the 3–6 visual budget; carries canon **terms**, never numbers; never replaces the killer data figure (see creating-training-figures) |
| **Code block** | *readable* mechanism code only — runnable code belongs to the lab or the `exercises/` layer (spec v1.1); never duplicate a runnable into prose |
| **Table** | allowed, but if the module's audio layer is ON the table's content must also exist as prose — **tables can't be spoken**; the audio script reads the twin, not the grid |
| **Math** | write LaTeX (`$…$` inline, `$$…$$` display) — the platform renders KaTeX at ingest and the print path renders it too; don't ASCII-fake equations |
| **Retrieval practice** | non-negotiable in every chapter — it is the literal upstream of `drill_bank.json` (derived-from rule) |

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
| Jargon concept survives the chapter with no stakeholder translation | Add the `In 60 seconds:` block at first introduction (see Rules) |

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

---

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

## Illustrations (no-dataset graphics — the second lane, spec v1.3)

Some load-bearing claims have a **shape but no dataset**: the anatomy of a
mechanism, a visual analogy (and where it breaks), an N-way contrast, a
layered stack with icons. Those are **illustrations** — neither data figures
(the factory would refuse them: no CSV) nor flowcharts (Mermaid's lane). They
get their own lane with a different honesty contract and the same QA funnel:

- **Provenance = the source file**, version-controlled under
  `figures/src/illustrations/<stem>.{excalidraw,d2,py,html}` — every output
  must trace to a source, or `make figures` fails (stems project-unique: a
  stem colliding with a `figures/data/<stem>.csv` is a build error)
- **Numbers are banned in illustrations.** A data figure earns its numbers
  from a measured run; an illustration has no dataset to verify against —
  it carries canon TERMS verbatim, never canon NUMBERS. The claim it shows
  is structural ("the window cuts the sentence in half" as a *drawing*),
  never numeric ("drops 11 points" belongs to the data figure)
- **Same QA funnel:** outputs land as `figures/<stem>.svg` (+ `.png`) and
  register on the contact sheet (`fk.register`) — one look still covers
  every figure; the 50% shrink test and "does the must-show element
  demonstrate the claim?" checks apply unchanged
- **Deterministic or it didn't happen:** pinned exporter versions
  (`figure_config.json → illustration.exporters`), fixed roughness seeds,
  embedded fonts. Re-running the lane must be byte-stable — check with a
  checksum the first time you add a lane

### Which tool for which illustration (routing, not vibes)

| Illustration type | Source file | Renderer | Why this one |
|---|---|---|---|
| Annotated schematic, visual analogy, concept explainer | `.excalidraw` | `@moona3k/excalidraw-export` (pure computation: roughjs + resvg, no browser) | hand-drawn look honestly signals "explanation, not to-scale spec"; JSON is agent-native and open; MIT |
| Architecture / layered stacks with real icons | `.d2` | `d2` CLI (ELK layout; `--sketch` for hand-drawn) | icons + containers/grids + theming Mermaid can't do; single binary |
| Math / geometry mechanism build-up | `.py` (Manim scene, ONE `Scene` class) | `manim -ql -s` (last frame = the still) | deterministic, publication-grade; end the scene at the exact state the text claims about |
| Typography/icon explainer card | `.html` (a `#figure` element) | Playwright screenshot (`deviceScaleFactor`, `document.fonts.ready`) | full CSS + icon sets; Chromium already ships for the slides layer |

Banned from technical figures: AI image generation (e.g. FLUX/SDXL/Gemini
image models) — no factual fidelity, non-deterministic, GPU-bound; decorative
covers at most, only in `personal` builds, never in a `figure` slot.
Prior art: coleam00/excalidraw-diagram-skill (methodology: "diagrams that
argue, not display" — uncited-license, borrow the ideas); axtonliu/
smart-illustrator (MIT: tri-engine routing + length→count heuristics; its
AI-image engine is rejected here for the honesty gates above).

### The ILL slot (chapter-side contract)

Same discipline as FIG slots — the claim is declared before the drawing:

```
<!-- ILL slot: <claim verbatim from the module brief> |
     form: analogy|schematic|contrast|staged |
     must-show: <the elements the text claims about> |
     breaks: <where the analogy breaks> -->
```

Selection is brief-driven, never vibes (see writing-teaching-chapters):
1. claims come from the brief's load-bearing set — keystone sentence, CANON
   glossary terms, retrieval-practice questions, failure stories
2. shape test: numbers+data → data figure; pure structure → Mermaid;
   shape-no-data → ILL slot; verbal-only → stays text
3. budget: ~1–2 illustrations/chapter (inside the 3–6 total visual budget);
   the killer data-figure is mandatory and never replaced by an illustration
4. closure: the text cites the illustration at point-of-use; QA checks the
   must-show elements are actually visible; retrieval practice drills the
   same claim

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
| Illustration with a number in it | numbers belong to data figures; an illustration carries canon terms only — no dataset verifies a drawn number |
| Illustration output with no source file | build error (make_illustrations.py) — the source under figures/src/illustrations/ IS the provenance |
| Skipping visual inspection | contact sheet → look → fix → re-render, every time |
| Inconsistent style across figures | the kit's shared style, one `figure_config.json` |
| Decorative diagrams | every figure cited from the text at point-of-use |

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
never from memory, never TTS'd prose. Read the module's **brief**
(`briefs/<MODULE>.md`) first (CANON terms/numbers verbatim, story IDs,
BUILD SPEC rows: audio ON? one file per module? target duration?); when
re-authoring needs the chapter's prose, read the **specific sections** —
§5 worked example and §6 failure stories — not the whole file. Honor
the BUILD SPEC's Destination row: `publish` builds emit Opus derivatives +
transcripts to the packaging skill's contract; `personal` builds skip the
publish gates. Spoken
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

## Hook engineering (what keeps the ear)

The first 30 s decide — podcasts lose 20–35 % of listeners inside the first
minute. The cold open above is the skeleton; these are the archetypes that fill
it and the discipline that keeps them honest:

- **Five hook archetypes** (pick one per episode, rotate across the series):
  *curiosity gap* (withhold one specific fact), *bold claim* (falsifiable,
  anti-conventional-wisdom), *relatable pain* ("you've debugged this at 2 a.m."),
  *pattern interrupt*, *open loop* (start the story, defer the resolution).
- **Payoff-first discipline:** write the payoff before the hook, then open the
  *smallest honest gap* that points at it. If you can't state what the listener
  will know by the end, it's bait — and listeners feel bait. A curiosity gap is
  a debt; open only loops you pay back in the same episode.
- **Nested loops:** before you close one question, raise the next — there is
  always an open question. Each anecdote block closes its own loop and opens
  the next one; the chapter's spiral bridge (close) is the outermost loop.
- **Kokoro reads punctuation, nothing else.** No SSML, no `[happy]` tags, no
  ALL-CAPS emphasis — prosody comes from punctuation, voice choice, and
  `speed`. Write delivery into the text: em-dashes for hesitations, short
  sentences for punch, ellipses before a cliffhanger beat, one-word sentences
  for the reveal.

## Episode QA (listen-level, before the sample gate ships)

- **Open-loop check:** the question planted in the first 30 s is answered before
  the close — check the script, then the audio
- **Peak-end check:** the last 30 s contains the keystone sentence verbatim; an
  ending that trails off gets rewritten
- **Boredom kill rule:** any block you'd skip while listening gets cut
- **Reset check:** no stretch >6 min without a keystone re-anchor or segment break

## The recall quiz (retrieval practice, audible)

Built FROM the drill bank — spec v1.1 makes this mechanical: the quiz audio is
**compiled from `drill_bank.json`**, never hand-authored (the bank is the
single source; drift is impossible by construction). `scripts/tts_quiz.py`
does the compile: question verbatim → fixed 5–7 s silence → compressed answer
assembled from the item's `answer` fields (thesis + number + mechanism):

```
question verbatim → 5–7 s silence → compressed answer (~30–45 s:
thesis + one number + ends on mechanism) → next
```

- **Per-sentence synthesis doubles as the transcript** — sentence timings
  accumulate during synthesis, so `audio/<stem>.transcript.json` is exact with
  no forced-alignment step; the per-question offsets land in
  `audio/<stem>.chapters.json` as scrub landmarks.
- **Attachment drills don't compile** — `code_review`/`sketch` items are
  visual/performance drills; `tts_quiz.py` excludes them (a snippet can't be
  spoken) and says so in its output.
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
  ritual made portable. Locally this mix is a study-loop artifact you compile;
  in a shipped package the **consumer** recompiles the daily mix from the drill
  bank + the learner's own ledger state — a static pre-rendered mix is a
  convenience, never the mechanism (spec §6).

TTS/STT stack, sound design (optional production value — brand cues, music
rules, voice blends, master chain), and the mastering chain:
[references/TTS-STACK.md](references/TTS-STACK.md) — load once at stack choice
/ voice sample gate / sound-design setup, not on every audio build; the
pipeline rules below do not depend on it.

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
record (any mic) → ffmpeg resample → [DeepFilterNet3 denoise — optional,
  noisy rooms] → Silero VAD trim (dead air gone first) →
whisper-cli transcribe →
metrics: duration, words, WPM (target ~150), filler-word count →
append CSV log → print a fixed-rubric critique prompt for the AI session
```

Preprocessing rules:

- **VAD-trim before metrics.** Dead air inflates duration and deflates WPM —
  the numbers lie about the performance. whisper.cpp ships Silero VAD
  (`--vad`); the standalone Silero ONNX (~2 MB, MIT) covers the metric path.
- **DeepFilterNet3 denoise (MIT/Apache-2.0, RTF ≈ 0.19 on CPU)** for noisy-room
  recordings: cleaner playback of the learner's own attempts (less cringe on
  re-listen → more re-records) *and* better transcription accuracy. RNNoise
  (BSD) is the lightweight fallback.

Rubric: thesis-first · ≤90 s · one real number · one volunteered caveat · ends on a
mechanism · filler quotes · one hostile follow-up question. Objective numbers first
(duration/WPM/fillers), subjective grading second.

**Teach-back variant** (same loop, different stimulus): *"Explain this module to
a naive listener, 90 seconds, from memory."* Scored by the identical rubric —
the naive listener is the point: it forces mechanism over jargon. Cheapest
high-value exercise in the system; zero new infrastructure.

## Interaction contract (non-deadlock)

This skill runs inside the orchestrator's Interaction contract
(creating-training-materials): never block on a question no human can answer —
resolve from the master plan + BUILD SPEC, record the decision in the build
report. With `approvals: design-gate`, every "learner picks / sign-off" step
becomes the recorded-candidate pattern: produce ONE sample, record its path in
the build report, continue.

## Common mistakes

| Mistake | Fix |
|---|---|
| TTS-ing markdown with symbols/tables | Write speech-native scripts + normalization layer |
| Flat robotic pacing | Per-sentence synthesis with gaps; pick a quality voice via sample gate |
| Batch generation before voice sign-off | One sample, learner picks, then batch. Headless (`design-gate`): produce ONE sample, record its path as the sign-off candidate in the build report, then batch — the review gate signs off after the build |
| Long TTS jobs in one process | One module per job; verify after each; string-only args |
| No integrity check | `ffprobe` duration + `ffmpeg -f null` decode check per file |
| Recall quiz with no recall gap (TTS "ate" the pause) | Insert zero-silence during gap assembly; fixed, even gaps |
| Answers the core question in the first minute, then loses the ear | Open loop: plant the question, promise the payoff, pay off at the end |
| Every module's intro/outro sounds different | Consistency contract: same formula, segment order, sign-off — ritual beats novelty |
| Ends with a whimper ("…so yeah, that's it") | Peak-end: last 30 s = keystone verbatim + next-module tease |
| Definitions first, stakes never | Cold open leads with the failure's cost; definitions come after the listener cares |
| SSML/emotion tags in the script (`<break>`, `[happy]`) | Kokoro reads punctuation only — write prosody into the punctuation, or insert a CC0 `sfx:` clip at compile |
| Music bed under narration "for polish" | Bookends + segment breaks only — a bed under teaching speech fights the mechanism being learned |
| WPM/duration computed on the raw recording | VAD-trim dead air first, else the metrics lie about the performance |

---

# TTS/STT stack, sound design, mastering — reference

Loaded on demand: stack selection, the voice sample gate, or sound-design setup.
The audio SKILL.md's pipeline + QA rules do not depend on this file.

## TTS stack (local, open source, verified on macOS; re-checked Dec 2026)

| Choice | Stack | Notes |
|---|---|---|
| Quality | **Kokoro** (82M, Apache-2.0 code+weights) via `kokoro-onnx` (0.6.x) + `soundfile` + `espeakng-loader` + `phonemizer-fork` (uv `--with`) | Still the top open model (TTS Arena). Models: **fp16 (`kokoro-v1.0.onnx` 164 MB, spectral corr 0.999 vs fp32) is the default** — it halves first-run download for no audible cost; fp32 (326 MB) only when a pipeline demands it; int8 (114 MB, 0.916) is a last resort |
| Multilingual | `kokoro-v1.1-zh.onnx` + `misaki[zh]` (Chinese+English); `misaki.espeak` G2P for fr/es/it/pt/hi on v1.0 | Pick model + voices from the manifest's `language` field; non-English voices need a listening sample gate of their own |
| Fallback | Piper (`piper-tts`) → macOS `say` premium voices | Piper = fast/robotic; **note:** the maintained fork (`OHF-Voice/piper1-gpl`) is GPL-3.0 — the archived `rhasspy/piper` was MIT. `say` = decent, zero-install |
| Avoid | Chatterbox (retired/archived Aug 2026), XTTS-v2 (CPML non-commercial), F5-TTS weights (CC-BY-NC) | Nothing non-commercial or unmaintained rides in a shipped package |
| GPU-optional upgrade | **Dia2** (Nari Labs, Apache-2.0): dialogue-native two-speaker + word timestamps | English-only, ~2 min/generation, CUDA-first. The premium option for the two-voice default; per-line Kokoro stays the default (deterministic, exact per-sentence timings, consistent voices) |
| Hosted/cloud builds | same Kokoro ONNX on CPU containers (~3× real-time; RTF ≈ 0.3 measured) | no GPU needed for narration-scale audio; the container needs the `espeak-ng` system library (phonemizer dep); LLM-authored scripts stay workspace-side, synthesis is a compile step |
| STT | `whisper.cpp` (`whisper-cli` + ggml model) | local, free, fast on Apple Silicon; multilingual + robust; now ships **built-in Silero VAD** (`download-vad-model.sh` + `--vad`) |
| STT (optional engine) | **Parakeet TDT 0.6B** v2 (EN, 6.05 % WER vs whisper large-v3 7.44 %) / v3 (25 European langs) via `sherpa-onnx` (CPU) or FluidAudio (Apple ANE, ~20× RT) | ~640 MB INT8; ideal for the drill loop's clean single-speaker mic audio; opt-in `--engine`, whisper.cpp stays the default |
| Glue | `ffmpeg` / `ffprobe` | durations, decode checks, mp3 conversion, loudness, Opus |

**Sample gate before batch:** render ONE test paragraph in 3–4 voices, have the
learner pick, then batch — full procedure in the audio SKILL.md's sample gate.

## Restrained sound design (production value without gimmicks)

Optional, but the same consistency contract as the voice:

- **Three brand cues, picked once at the sample gate:** a CC0 intro stinger
  (3–5 s), a short transition cue between segments, an outro sign-off cue —
  reused identically across every module. Sources: Pixabay (no attribution
  needed), Freesound **filtered to CC0** (licenses vary *per sound* — check
  each; a CC-BY-NC clip inside a shipped package is a license bug), Mixkit.
  Store in `audio/brand/`, note the source URL next to each file.
- **Music never under teaching speech.** A continuous bed competes with the
  mechanism being learned — cues live at bookends and segment breaks only.
  Ducking (`ffmpeg sidechaincompress`) exists for the rare justified bed, not
  for narration.
- **Non-verbal beats** (laughs, sighs): Kokoro can't synthesize them — cut them
  from the script, or insert a CC0 clip at a marked `sfx:laugh` point during
  assembly (clip + gap). Dia2 generates them natively if a GPU build justifies
  it.
- **Signature voice:** blend two Kokoro style vectors (weighted average, e.g.
  `af_bella:60,af_sky:40`) for a voice nobody else ships. Host and expert get
  different blends of the same family — "two voices, one show."
- **Master chain per finished file** (light touch — TTS is already clean):
  `ffmpeg -af "highpass=f=80,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=-1.5dB" -ar 24000 out.opus`
  loudnorm upsamples internally — **pin the output rate** (`-ar 24000`). On
  gap-structured audio (the quiz's recall silences) use two-pass/linear mode:
  single-pass dynamic mode pumps gain around long silences. Skip loudnorm on
  quiz audio compiled by `tts_quiz.py` — same model + same voice is already
  level-consistent by construction.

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
its worked numbers — never from memory. Read the module's **brief**
(`briefs/<MODULE>.md`) first — it carries the retrieval section **verbatim**
(questions, traps, model answers), the canon numbers, and this module's BUILD
SPEC rows (deck size, drill intensity, which modules are ON); open the master
plan only when the brief is missing. Honor
the BUILD SPEC's Destination row: a `publish` build emits the machine-readable
drill bank with the publish conventions (see "Publish conventions" below);
a `personal` build may skip the bank unless packaging is wanted. Card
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
Spec v1.1: the quiz is *compiled from `drill_bank.json`* (`scripts/tts_quiz.py`)
— keep question/answer text TTS-clean (no tables; normalize symbols; the bank
is the single source).

## Attachment drills (spec v1.1 — performance variants)

Two card types carry an `attachment` and probe a *performance* muscle the
spoken deck can't:

- **`code_review`** — the attachment is a flawed snippet; the learner reviews
  it. The snippet comes **from the chapter's failure-modes section** (real bug
  classes, never synthetic gibberish); the answer's thesis is the review
  verdict: bug named + severity + the fix — graded against the review rubric.
  The trap is the "but it works on my machine" defense.
- **`sketch`** — the attachment is a blank/seeded canvas pointer (whiteboard
  drill); the learner draws the architecture/flow, the coach grades against a
  rubric. Design questions stop being verbal-only.

Rules: `attachment.kind` ∈ `code | sketch | figure_ref`; an `attachment.path`
must resolve to an indexed package asset (`figure_ref` ⇒ figure role, `code`
⇒ `code.exercise`); `code_review`/`sketch` items REQUIRE an attachment.
Time budgets stay honest — a review card gets the time a real review takes.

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

## Practice sheets (paper-first courses — `text.practice`)

Some subjects are pen-and-paper: mock exams, case reviews, calculation drills.
Author them as plain md files in `drills/` (any name that isn't
`drill_bank.json` or `cheat_sheet.md`) — the exporter ships them with role
`text.practice` and the manifest's `practice[]` entries carry `{path, title,
minutes?}`. Rules:

- They are **read-only documents** — the consumer renders them through the
  chapter pipeline; the drill engine deliberately does *not* gamify them
- They are derived-from the chapter (like every layer) and cite module IDs
- A paper-first course may carry ONLY practice sheets + a thin drill bank —
  that is an honest BUILD SPEC, not a gap

**Worksheet blanks (spec v1.1 additive):** a sheet MAY carry fill-in blanks in
Anki cloze syntax — `{{c1::$12.0M}}`. Consumers that support them render an
input field and check learner input against the hidden value; every other
consumer (print, PDF, plain viewer) shows a blank line. Rules:

- The hidden value MUST tie to the module's verify-script output — the same
  run that canonized the number (cite the script in the sheet header, as calc
  drills already do). An answer that exists only in the author's head is the
  drift bug in disguise
- Repeat an id to require the same value in several places (one check covers
  all of them); first value wins
- Keep real math in `\(...\)` / `$$…$$` — a bare `$` is currency, never a
  math delimiter (a renderer that eats `$250M … $5M` as one formula is the
  classic notation-collision failure; the platform's ingest lint now catches
  it, but don't author it in the first place)
- The platform's checker is client-side and tolerance-exact for numbers; ids
  like `c1`… are stable labels, not content

## Package export (optional — only when exporting a Course Package)

Downstream consumers parse `drill_bank.json`, not the md deck. When packaging, emit
`drills/drill_bank.json` derived from the deck: one item per card — question
verbatim, strong answer split into `thesis / number / caveat / mechanism`, the
trap + answer, anchor figure path, `time_budget_s`, and the fixed rubric array
(see `docs/COURSE_PACKAGE_SPEC.md` §4 in the skills repo). Recognition-style
items stay banned here too. Attachment cards (`code_review`,
`sketch`) carry their `attachment` (`kind` + `path`/`note`) — and are
**excluded from the compiled audio quiz** (a snippet can't be spoken); the
quiz compiles from the speakable items only (`scripts/tts_quiz.py`).

### Publish conventions (the drill bank contract — Destination: publish)

These are contract, not style — a consumer's engine and the packaging
pre-flight enforce them:

- **Concept ids** — the manifest's concept ids for this module, `c<module
  number>.<n>` (module M03 → `c03.1`, plus `c03.2`… when the manifest carries
  more than one concept for the module); every item's `concept` field
  references one of these ids. The ids are stable across versions (a
  consumer's mastery ledger keys on them — renaming orphans learner history).
- **Item `type`** — every item carries a `type` from the consumer's known set:
  `free_recall`, `number_meaning`, `mechanism_why`, `contrast`, `scenario`,
  `trap`. An item without a type degrades to a generic recall card at serve
  time; on a `publish` build a missing type fails the packaging pre-flight
  (on `personal` it's strongly recommended — same cost, future-proof).
- **Item ids** — `D-<MODULE>-<NNN>` (e.g. `D-M01-001`), stable across versions.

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
  *then* batch (headless: record the sample as the sign-off candidate in the
  build report — the review gate signs off after the build). Mass regeneration
  with an unapproved voice/style is a wasted cycle.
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

## Illustrations (spec v1.3 lane)

- [ ] **Verify exporter flags with `--help` first** — the same letter means
  different things per tool: D2's `-s` is *sketch*, mermaid-cli's `-s` is
  *puppeteer scale*, manim's `-s` is *save last frame*. Assumed flags cost
  re-runs.
- [ ] **Illustrations carry terms, never numbers** — no dataset verifies a
  drawn number; the "drops 11 points" claim belongs to a data figure. Canon
  terms verbatim, canon numbers out.
- [ ] **Fonts break silently** — an SVG rendered without its intended font
  swaps glyphs at raster time (resvg/rsvg font fallback). Embed fonts or ship
  text as paths; the contact-sheet look is the only reliable catch.
- [ ] **Playwright screenshots need pinned Chromium + `document.fonts.ready` +
  fixed `deviceScaleFactor`** — unpinned hosts render differently; the
  deterministic re-run check (checksum twice) is the proof.
- [ ] **Manim stills: end the scene at the claimed state** — `-s` saves the
  LAST frame; a scene that animates past the claim illustrates something else.
- [ ] **Stem collisions are build errors** — an illustration stem colliding
  with a `figures/data/<stem>.csv` overwrites a data figure silently if not
  enforced; make_illustrations.py fails the build instead.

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
- [ ] **Kokoro ignores SSML, emotion tags, ALL-CAPS** — punctuation + voice +
  `speed` are the only prosody levers; write delivery into the text.
- [ ] **Freesound licenses vary per sound** — filter CC0 before download; a
  CC-BY-NC clip inside a shipped package is a license bug.
- [ ] **Music never under teaching speech** — cues at bookends/segment breaks
  only; a continuous bed fights the mechanism being learned.
- [ ] **`loudnorm` upsamples internally** — pin `-ar 24000` after it; use
  two-pass/linear mode on gap-structured audio (dynamic mode pumps around
  long silences).
- [ ] **VAD-trim recordings before WPM metrics** — dead air inflates duration
  and deflates WPM; whisper.cpp ships Silero VAD (`--vad`).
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
- [ ] **Facts carry typed provenance, not recalled citations** — a CANON number
  sourced from model memory (or a citation that was never fetched) is an
  invention with good grammar. Only `exec:` (real-run output — stub mode does
  not count), `src:` (fetched + quoted in `verify/provenance/`), or `user:`
  (learner material). `make coherence` fails unprovenanced facts.

## Token economy (cost without quality loss — every gate stays full strength)

- [ ] **Downstream layers re-reading the full chapter?** Read the module brief
  (`briefs/<MODULE>.md`) instead — canon terms/numbers, story IDs, the
  retrieval section verbatim. When prose is genuinely needed (audio re-authoring,
  slides), read the specific section, never the whole file. A 7-module build
  otherwise re-reads every chapter ~4 times.
- [ ] **Re-opening the whole master plan per layer?** Same rule — the brief
  carries this module's CANON/BUILD SPEC rows; open the plan only when the
  brief is missing or you are sizing the whole build.
- [ ] **Gates only at Phase 4?** Run `make coherence` + provenance +
  `exercises_qa.py` at each module boundary — the scripts cost zero tokens;
  late drift detection costs a regeneration burst.
- [ ] **One worker per layer?** Wasteful re-priming. One context per module
  (chapter stays hot for its derivations); the orchestrator keeps receipts.
- [ ] **Every step on the frontier model?** The BUILD SPEC's routing row maps
  tiers: frontier for learner-facing prose, mid-tier for gate-policed
  derivations, scripts for everything mechanical. Never route around a gate.
- [ ] **Batching chapters before a voice sample?** M01's §1–3 is the chapter
  voice/style sample — sign-off before the remaining chapters, same as the
  audio voice gate. Seven chapters in the wrong voice is a full rewrite.
