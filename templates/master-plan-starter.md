# 00 — MASTER PLAN: <Topic>

> Fill every `<angle-bracket>` before building anything. This file is the contract.

**Goal:** <the performance moment, stated as observable behavior — e.g. "answer 15
questions in ≤90 s each, with one real number and one volunteered caveat per answer">
**Method:** Pareto (20% first) → FAFO (experiments before theory) → AI-first →
go deeper on demand. **Time:** <N days, ~X min/day>.

**Learner diagnosis (fill honestly):**
- Real level vs claimed level: <true beginner | framing device: explain-from-zero, fast-paced>
- Timeline: <days>, daily budget: <minutes>
- Formats: <docs / labs / slides / audio / drills>
- Evidence inventory: <their real projects, numbers, war stories — THE story bank>

## The keystone mental model (memorize)

> **<One sentence that organizes the entire domain.>**

## BUILD SPEC (derived from the diagnosis above — sub-skills read this, never guess)

| Field | Value | Derives from |
|---|---|---|
| Days | <N> | timeline |
| Daily budget | <X min> | timeline |
| Depth mix | <Master + recorded / Framework / Skim-only, drill-first> | days + performance moment |
| Chapters | <count> × ≤<W> words each | days, daily minutes (cap ≈ reading minutes × 200 wpm) |
| Labs | <count> × ≤<min> each (≈ 30% of daily budget) | daily minutes |
| Figures | killer + <N> point-of-use slots (≈1 per mechanism section, target 3–6/chapter) | depth mix + section count |
| Layers ON | <figures / slides / audio / labs / exercises / chapters / quickref> | format preferences |
| Layers OFF — skip that skill | <...> | format preferences |
| PDF exports | <pdf-default> | reading preference (phone/print/no-terminal learners) |
| Drill intensity | <deck size, mock count, ritual length> | performance moment + days |
| Destination | <destination> | who consumes the output |
| Approvals | <approval-mode> | who signs off samples |
| Story → module map | <S01→M03, ...> | evidence inventory |

Defaults the orchestrator applies unless you override: ≤2 days → drill-first
(chapters skim-only), 3–7 days → 1 chapter/day at Framework depth, >14 days →
Master depth with recorded performance artifacts. Anything not in the Layers ON
list is OFF — its skill is skipped entirely.

**Destination** defaults to `personal`: the output is consumed by you, locally —
packaging (Phase 6) is optional and receipts stay minimal. `publish` means the
output must cross a validation boundary (a platform ingest, another consumer):
packaging + pre-flight validation are part of done, and the publish conventions
apply (stable concept/module IDs, typed drill items — see the packaging skill).
**Approvals** defaults to `interactive` (a human in this session signs off
sample artifacts); `design-gate` marks a headless build — sign-offs resolve
from the recorded approval artifacts (the platform's review gate) and the agent
never blocks on a question no human can answer.

PDF exports follow the profile too: `on` for `personal` (the consumption
format — `make all` exports them, skipping gracefully when Chrome is missing),
`off` for `publish` (the platform derives PDFs from rendered HTML; packages do
not carry text PDFs).

## CANON (single source of truth — every layer reads this, never invents)

> Downstream layers (slides, audio, drills, figures) are generated FROM the
> upstream artifact + this section. They compress and re-author; they never
> invent facts. New facts get appended here (append-only) before use.
> Every Number carries typed provenance (exec:/src:/user:); the gate
> (`make coherence` → provenance_check.py) fails facts sourced from memory.

**Keystone:** <the one sentence, verbatim — repeated in every layer>

**Glossary** (canonical term: definition; banned synonyms are drift):
- <term>: <one-line definition> (banned: <synonym1>, <synonym2>)

**Numbers** (fact ID: value + what it measures — typed provenance; memory is
not a source. `exec:` = file produced by a real run · `src:` = URL fetched
during the build, receipt goes in `verify/provenance/<FID>.md` · `user:` =
learner's own material):

- F01: <e.g. 50ms→25ms, p95 latency> — source: exec:verify/runs/m03_latency.json
- F02: <value + what it measures> — source: src:<URL>
- F03: <value + what it measures> — source: user:<path/to/learner/file>

**Story bank** (story ID: project → numbers → module):
- S01: <project> → <numbers> → <module>

**Modules:**
- M01: <one-line scope>

## The performance moments → where they're trained

| # | Question/Task | Module | Depth target |
|---|---|---|---|
| 1 | <...> | 0X | Master (recorded) / Framework / Delivery drill |

## Brutal prioritization

- **MASTER** (explain from zero + demo): <concepts>
- **SKIM** (recognize, one sentence): <terms>
- **DELEGATE to AI** (look up when needed): <APIs, prices, current events>
- **IGNORE this period**: <academic noise>

## The five layers

```
L4 EVIDENCE  figures/ · war stories        → anchors
L3 DRILL     drill deck · slides · audio   → Days N-1, N
L2 LABS      notebooks/                    → 30 min/day, after reading
L1 CHAPTERS  chapters/                     → the long-form teaching sessions
L0 QUICKREF  0X_*.md                       → compressed 20%
```

## Schedule

> The day-by-day routing — which file to read/listen/do/drill, with exact paths,
> checkpoint gates, and spaced-review slots — lives in **`01_SYLLABUS.md`**,
> generated FROM this plan's CANON + BUILD SPEC (template:
> `templates/syllabus-starter.md`). This section is the one-line-per-day
> contract; the syllabus is the authoritative, learner-facing expansion. Update
> the syllabus as layers land; don't fork the schedule into two sources.

| Day | Chapter + Lab | Output by end of day |
|---|---|---|
| 1 | Ch 1 (<X min) + lab | <observable output> |
| ... | | |
| N-1 | Drill deck | all answers recorded + scored |
| N | Mock + patch | weak spots re-drilled; night-before one-pager |

## Daily ritual (10 min, non-negotiable)

1. Yesterday's recall quiz, closed-book, out loud
2. Re-record ONE performance artifact from memory; score it
3. Flip through anchor figures
4. Fumbles open tomorrow's session

## Definition of mastery (measurable)

1. <behavior with number> 2. <behavior> 3. <rebuild-from-memory> 4. ...

## Anti-goals

- No re-reading chapters once drill phase starts
- No new sources before the drill days — FAFO > input
- Behind schedule? Cut depth, never cut drilling.
