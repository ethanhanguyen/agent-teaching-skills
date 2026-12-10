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

## Plain-English pass (mass readability)

A large share of the audience reads English as a second language. Density is
not rigor — **re-transmittability is**. The stakeholder blocks above are
per-concept; this pass governs the *prose around them*, and it does not touch
CANON wording: the plain phrase **introduces** the CANON term, it never
replaces it or drifts into synonyms.

| Criterion | Rule |
|---|---|
| **Plain phrase first, term second** | every load-bearing concept enters as what happens + why it matters, then the CANON term ("…a pile engineers call a *dead-letter queue*") — never a term alone |
| **No naked notation** | `O(1)`, `±10%`, `→`, `(event, attempt)`, abbreviations like "at-least-once" — spell each out in a clause before (or instead of) the symbol |
| **One idea per sentence** | most sentences under ~20 words; split em-dash/colon chains into separate sentences; any sentence that must be re-read fails the pass |
| **Numbers as lists with reasons** | one line per number, reason attached ("Fourth and fifth wait about 8 seconds — the maximum pause you chose"), never packed into a colon chain |
| **Consequences justify choices** | "processing twice is cheaper for the customer than losing it forever", not "at-least-once beats at-most-once" |
| **Everyday anchors** | "busy periods", not "traffic spikes"; "waiting line", "pile" — physical metaphors mapping 1:1 onto the technical object |
| **No build debris in learner prose** | receipts (`verify/runs/…`), battery/grading references, chapter cross-refs belong in the brief or a clearly marked aside — never inside a narrated example |
| **Re-tell gate** | a non-programmer, non-native reader can retell the scenario, the key numbers, and the failure modes in their own words after one read; read the draft aloud — any sentence you wouldn't say to a smart friend gets rewritten |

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
| Narrated example only the already-expert can read (term-only jargon, symbol-dense sentences, packed number chains) | Run the plain-English pass: plain phrase first, term second; numbers as lists with reasons; re-tell gate |
