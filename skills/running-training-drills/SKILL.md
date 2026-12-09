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

- **Concept ids** — the manifest's concept ids for this module: the module's
  first concept is `c<module number>.1` (module M03 → `c03.1`), then
  `c03.2`… when the manifest carries more than one concept for the module;
  every item's `concept` field references one of these ids. The ids are
  stable across versions (a consumer's mastery ledger keys on them —
  renaming orphans learner history).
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
