# Course Package Spec — v1.3

> A portable format for finished training material. **Any consumer** can ingest
> a package conforming to this spec — a learning platform, a static viewer,
> another agent, or an archive. Consumers enforce everything marked **MUST**;
> everything marked **SHOULD** produces a warning, not a rejection.
>
> **v1.1 (additive over v1.0):** code exercises (`code.exercise`/`code.tests`
> + `exercises[]` + `verify/exercises.json`), interactive figures
> (`figure.params`), drill `attachment` + `code_review`/`sketch` types,
> `audio.quiz` re-derived (compiled from the drill bank), text `pdf` moved to
> platform-derived, `text.masterplan`/`slides` demoted to legacy warn-tier.
> Rationale: the material-role criteria + audience gate (kept in the platform
> repo's `docs/MATERIAL_ROLES.md`, ADR-027). v1.0 packages stay valid; new
> roles are optional.
>
> **v1.2 (additive over v1.1):** the figure data contract goes mechanical —
> `figure.data` is pinned to CSV with a header row, `figure.params` columns
> and ranges are validated against it (no more "check by hand"), and figures
> SHOULD ship their generating data (warn when missing). Nothing new to
> author: the checks fire only where the assets already exist; v1.0/v1.1
> packages validate unchanged.
>
> **v1.3 (additive over v1.2):** the **illustration lane** — a `figure` asset
> MAY declare `kind: "illustration"` (default `kind: "data"`; absent =
> `data`, so v1.0–v1.2 packages validate unchanged). An illustration is a
> no-dataset graphic (annotated schematic, visual analogy, icon/stack
> diagram, mechanism still) whose provenance is its generating SOURCE file,
> which stays in the workspace (`figures/src/illustrations/`) — sources stay
> home (spec goal 3). An `illustration`-kind figure is exempt from the
> `figure.data` companion rule and from `figure.params` (no dataset to
> re-render); it still requires the `figure` role, index entry, and hash.
> The exporter stamps `kind` automatically from the workspace's
> `figures/src/illustrations/` source dir — authors add nothing by hand.

## 0. Compatibility & openness (normative for consumers)

- **Versioning.** `spec_version` is `major.minor`. Within a major, every
  minor MUST be accepted: minors are additive (new optional roles, new
  optional manifest fields, new drill types). A consumer that does not know
  a newer minor's vocabulary degrades gracefully (below) and says so. A
  major bump (a breaking shape change) is the only coordinated event.
- **Open-world vocabulary.** A consumer that encounters a role, drill type,
  or attachment kind it does not know MUST NOT reject the package. Unknown
  roles ride as raw content-addressed blobs (they are indexed and
  hash-verified like every asset — integrity is orthogonal to vocabulary);
  unknown drill types render as generic recall cards; graders skip what
  they cannot grade. Known-but-violated relationships (a `code` attachment
  pointing at an asset whose known role is not `code.exercise`) remain
  errors.
- **Integrity never relaxes.** Hash/size mismatches, unindexed files, path
  traversal, and dangling references (modules ↔ concepts, drills →
  module/concept, manifest pointers → asset index) reject at every version.
- **Deprecation ladder.** Roles retire active → deprecated (warn, still
  served) → removed (no longer emitted; validators warn, never reject, on
  legacy packages that carry them). `pdf`, `text.masterplan`, and `slides`
  followed this ladder in v1.1.

Design goals, in order:

1. **Learner never downloads the course** — the manifest is fetched first
   (~KB), assets lazy-load per module through a CDN.
2. **Storage/transfer cost is a first-class constraint** — content-addressed
   assets, speech-optimized audio, derivatives only (originals stay on the
   creator's machine).
3. **One source of truth per layer** — the package carries the *derived,
   learner-facing* forms; the creator's build project stays home.
4. **Everything verifiable** — QA receipts travel with the package, so a
   consumer can re-check and badge a course without re-running the build.

---

## 1. Package layout

A package is a directory (optionally tarred+gzipped as
`<course_id>_v<version>.tpkg.tar.gz`):

```
package/
  manifest.json                     # the contract (see §3)
  assets/
    text/
      00_MASTER_PLAN.md             # LEGACY (v1.1: SHOULD NOT ship) — creator-side
                                    # source; lives in the workspace/sources export
      01_SYLLABUS.md                # the learner routing table
      chapters/<NN>_<slug>.md       # long-form chapters (L1)
      quickref/*.md                 # compressed one-pagers (L0)
    exercises/                      # auto-graded code exercises (v1.1; see §7)
      <module>.md                   # statement: task, starter code, hints, collapsed solution
      tests/<module>_tests.py       # hidden test battery (graded mechanically)
      requirements.txt              # flattened deps for tier screening
    figures/                        # SVG preferred; PNG accepted
      <name>.svg
      data/<name>.csv|json          # underlying data, when it exists
      <name>.params.json            # optional (v1.1): interactive knobs — see §3
                                    # (v1.3: `kind: "illustration"` figures ship
                                    #  WITHOUT data/ — their source stays in the
                                    #  workspace under figures/src/illustrations/)
    slides/                         # LEGACY-optional (v1.1): deck PDF exports
      <name>.pdf                    #   (creator rehearsal artifact; hosted builds
                                    #   default OFF; consumers render drills natively)
    audio/                          # speech assets, derivative-only
      <module|name>.opus            # Opus 24–32 kbps mono (MUST for new packages)
      <name>.transcript.json        # sentence-level transcript w/ timings
      <name>.chapters.json          # segment names + offsets
    labs/
      <module>.ipynb                # built notebook
      src/<module>.py               # percent-format source (optional)
      requirements.txt              # flattened deps for tier screening
    drills/
      drill_bank.json               # the machine-readable drill bank (see §4)
  verify/
    coherence.json                  # output/receipt of the coherence gate
    lab_qa.json                     # output of the lab QA harness (run_mode: stub|real)
    exercises.json                  # (v1.1) exercises-QA receipt: hidden tests pass
                                    #   on the reference solution (run_mode: real)
    provenance.json                 # output of the CANON provenance gate
    provenance/                     # per-fact src: receipts (url, fetched, quote)
      F01.md
```

> **v1.1 note — text `pdf/` moved to platform-derived.** Learner-facing PDFs of
> chapters/syllabus/quickref are no longer package roles: the presentation is
> consumer-owned (ADR-005 logic), so a consumer renders md → HTML → print PDF
> from the *same* HTML the learner sees. Creator-side `make pdf` stays a local
> convenience; the exporter no longer collects `pdf/` into the package.

Rules:

- **MUST** — every file under `assets/` and `verify/` appears in the manifest's
  asset index. Unindexed files are a validation error (drift prevention).
- **MUST** — audio in packages built by `export_package.py` is Opus; a raw MP3
  is accepted only when `ffmpeg` was unavailable on the creator machine
  (manifest records `transcode: "skipped"`).
- **MUST NOT** — include build intermediates, TTS models, `.env`, virtualenvs,
  node_modules, or the creator's raw recordings.
- **MUST NOT** (v1.1) — include text PDFs (`pdf/`); they are platform-derived
  from the rendered HTML (see the layout note above).
- **SHOULD NOT** (v1.1) — ship `00_MASTER_PLAN.md` or slide decks: the
  manifest already carries diagnosis/build_spec/CANON projections of the plan
  (sources stay home — spec goal 3), and drills render natively from the
  drill bank. Legacy packages that include them validate with a warning.
- **SHOULD** (v1.2) — figures are SVG with their generating data alongside —
  `assets/figures/data/<same-stem>.csv`, header row = column names; PNG is a
  fallback, not the default. The validator warns when a figure ships without
  its data companion. A figure whose mechanism rewards exploration MAY add
  `<name>.params.json` (interactive knobs — see §3); the validator enforces
  the knob contract mechanically (every `column` exists in the data header;
  `min < max`, `step > 0`, `default` within `[min, max]`).
- **SHOULD** (v1.3) — a `figure` asset MAY carry `kind: "illustration"`: a
  no-dataset graphic whose provenance is its generating source file (kept in
  the workspace under `figures/src/illustrations/`, never shipped). The
  data-companion and `figure.params` rules do not apply to it; every other
  rule (indexed, hashed, SVG-preferred) applies unchanged. Illustrations
  carry canon terms verbatim and no unprovenanced numbers.
- **SHOULD** — every module with layers ON has its chapter, figure, drill
  coverage, and (if audio layer ON) its narrated lesson.

## 2. Identity, versioning, deltas

- A course is identified by `course.id` (slug) + integer `course.version`
  (starts at 1, increments per publish).
- **Every publish is an immutable snapshot.** Never mutate a published
  package; publish a new version.
- The `package_id` derives from the manifest body, which includes
  `created_at` — so **re-exporting unchanged content still yields a new
  package_id**. Republishing under an already-published version number is
  rejected as "same version, different content": bump `course.version` on
  every re-export you intend to publish.
- Assets are content-addressed by `sha256`. A delta republish contains only
  new/changed blobs plus a new manifest — consumers dedupe by hash, so a
  one-line fix transfers kilobytes, not the whole course.
- `course.previous_version` (optional) documents the lineage.

## 3. `manifest.json` schema

> An informative JSON Schema for this section lives at
> `docs/manifest.schema.json` (authoring tools / third-party consumers).
> The enforced contract remains `scripts/validate_package.py`; the schema
> is deliberately open-world (role vocabulary lives in `docs/ROLES.json`,
> not in the schema's enums).

Top level:

| Field | Type | Req | Notes |
|---|---|---|---|
| `spec_version` | string | MUST | `major.minor` (§0): `"1.0"`, `"1.1"`, … — any `1.*` is acceptable to a consumer; minors are additive |
| `package_id` | string | MUST | `sha256:` + sha256 of the canonical manifest body — `json.dumps(<manifest minus package_id>, sort_keys=True)` (default separators), set by the exporter last. Consumers re-derive it and reject a mismatch; never hand-edit `manifest.json` |
| `created_at` | string | MUST | ISO 8601 UTC |
| `creator` | object | MUST | `{name, handle, contact}` — all three MAY be placeholders in v1 |
| `license` | string | MUST | SPDX id (`MIT`, `CC-BY-4.0`, `CC-BY-SA-4.0`, …) or `custom:<ref>` |
| `course` | object | MUST | see below |
| `diagnosis` | object | SHOULD | from MASTER_PLAN Phase 1 (level, timeline, daily budget, formats) |
| `build_spec` | object | SHOULD | the derived build spec table (days, depth mix, layers ON/OFF) |
| `canon` | object | MUST | `keystone`, `glossary[]`, `facts[]`, `stories[]` — see §5 |
| `modules` | array | MUST | ≥1; see below |
| `concepts` | array | MUST | the concept graph; drills and mastery hang off these |
| `syllabus` | object | MUST | `{path, sha256}` of `01_SYLLABUS.md` |
| `drills` | object | SHOULD | `{path, sha256, count}` of the drill bank |
| `labs` | array | SHOULD | one per lab: `{module, notebook, tier, deps[]}` |
| `exercises` | array | SHOULD (v1.1) | one per code exercise: `{module, concept, statement, tests, tier, deps[]}` — see §7 |
| `practice` | array | SHOULD (v1.1 draft, additive) | read-only practice sheets rendered by consumers as documents: `{path, title, minutes?}` — minutes are creator-authored; paths must be indexed assets with role `text.practice`. For paper-first courses (calc drills, mock exams, case reviews) the drill engine deliberately does *not* gamify. **Worksheet convention (additive, no new fields):** a sheet MAY carry Anki-cloze blanks `{{id::value}}` (e.g. `{{c1::$12.0M}}`) — consumers that support it extract the id→value map at ingest, render the blank as an input field, and check learner input against it; consumers that don't, render the sheet exactly as before. The hidden value lives in the markdown source only and MUST tie to the module's verify-script output (the sheet's own citation is the authoring-time QA gate — the oracle is parsed FROM the sheet, so sheet and answers cannot drift). Repeat an id to require the same value in several places (first value wins). Leave real math as `\(...\)` / `$$…$$` — a bare `$` is currency, never a math delimiter |
| `requires` | object | MAY (additive) | `{spec: "1.x", capabilities: ["code.exercise.grader", …]}` — what a consumer needs to light up every surface. Consumers lacking a capability degrade that surface with an honest note (the ADR-012 logic). Unknown capability names are fine — degradation is the contract, not an error |
| `assets` | array | MUST | full asset index, see below |
| `verify` | object | SHOULD | `{coherence: {status, path}, lab_qa: {status, path}, exercises: {status, path}, run_at}` |
| `tool` | object | SHOULD | `{skills: "agent-teaching-skills <version/git-sha>", exporter: "1.1"}` |

`course`:

| Field | Notes |
|---|---|
| `id` | slug, unique per consumer registry |
| `title` | human title |
| `outcome_promise` | **MUST**. The measurable performance moment ("answer 15 questions in ≤90 s each, with one real number and one volunteered caveat"). This is the course page's contract — not a content description. |
| `keystone` | MUST. The one-sentence mental model (verbatim from CANON). |
| `language` | BCP-47, default `en` |
| `estimated_days`, `daily_minutes` | from the BUILD SPEC |
| `version`, `previous_version` | int / int\|null |

`modules[]`: `{id, title, scope, depth: master|framework|skim, chapter?, audio[]?,
figures[]?, slides?, lab?, concepts[]}` — each `*` is an asset index reference
(path) or array of them. Every module MUST have ≥1 concept. Layer OFF → field
absent (never an empty stub).

`concepts[]`: `{id, title, module, depth}` — ids are stable across versions;
the consumer's mastery ledger keys on them. Convention: `c<module#>.<n>` (e.g.
`c03.2`).

`assets[]`: `{path, sha256, bytes, role, module?, transcript_path?, kind?}` —
`role` ∈ `text.masterplan | text.syllabus | text.chapter | text.quickref |
text.practice | figure | figure.params | figure.data | slides | audio.lesson |
audio.quiz | transcript | audio.meta | lab | lab.src | code.exercise |
code.tests | drills.bank | verify`. On `figure` assets, `kind` ∈
`data | illustration` (v1.3, default/absent = `data`) — see §1's v1.3 note.

> **v1.1 role notes.** The `pdf` role is retired (platform-derived — layout
> note in §1). `text.masterplan` and `slides` are **legacy warn-tier**: valid,
> but the validator warns and hosted builds default them OFF. New roles:
> `figure.params` (`<name>.params.json` next to the figure — declares
> interactive knobs: `{params: [{name, column?, min, max, step, default,
> label?}], note?}`; values must exist in the figure's `data/` columns — the
> consumer re-renders the chart from `figure.data` when the learner drags a
> knob; the canonical SVG stays the static render — **spec v1.2: the
> validator enforces this mechanically** — every `column` must exist in the
> sibling `figure.data` CSV header, and the range arithmetic must be sane),
> `code.exercise` (`assets/exercises/<module>.md`) and `code.tests`
> (`assets/exercises/tests/<module>_tests.py`) — see §7.

## 4. Drill bank (`drill_bank.json`)

Derived FROM the drill deck's cards (never re-authored from memory):

```json
{
  "course_id": "attention-transformers",
  "version": 3,
  "items": [
    {
      "id": "D-M02-004",
      "module": "M02",
      "concept": "c02.1",
      "type": "free_recall | mechanism_why | scenario | contrast | trap | number_meaning | code_review | sketch",
      "question": "the real performance stimulus, verbatim",
      "answer": {
        "thesis": "one-sentence answer spine",
        "number": "F-id or verbatim canon number, or null",
        "caveat": "the volunteered caveat, or null",
        "mechanism": "ends-on-mechanism closing"
      },
      "trap": { "question": "the senior-examiner follow-up", "answer": "…" },
      "anchor": "assets/figures/attention.svg | null",
      "attachment": { "kind": "code | sketch | figure_ref",
                      "path": "indexed-asset path | null",
                      "note": "one-line setup/instruction | null" },
      "time_budget_s": 90,
      "rubric": ["thesis-first", "number present", "caveat present",
                 "ends-on-mechanism", "≤ time budget"]
    }
  ]
}
```

- **MUST** — every item's `module` and `concept` resolve; `type` in enum;
  question + answer non-empty; `time_budget_s` > 0.
- **MUST** (v1.1) — a `code_review` item's `attachment.kind` is `"code"`: the
  flawed snippet rides either inline (`attachment.path` null + `note` carries
  the snippet reference) or as an indexed asset path; the answer's thesis is
  the review verdict (bug + severity + fix), graded against the review rubric.
  A `sketch` item's `attachment.kind` is `"sketch"` — the consumer opens a
  blank/seeded canvas; grading is rubric-based (the coach/examiner), never
  mechanical. An `attachment.path` MUST resolve to an indexed asset
  (`figure_ref` ⇒ role `figure`/`figure.data`; `code` ⇒ role `code.exercise`).
- **MUST NOT** — recognition-style items (yes/no, multiple choice, bare
  definitions) — the drill skills already ban these; the validator re-checks.
- **SHOULD** — `rubric` mirrors the deck's fixed hostile rubric; the consumer's
  grader uses it verbatim.
- **SHOULD** (v1.1) — question and answer text stay TTS-clean (no tables,
  symbols normalized per the audio skill): the recall-quiz audio is compiled
  from this bank (§6), so the bank is the single source.

## 5. CANON in the manifest

The CANON is the grounding index for the learner-side coach. Carried verbatim
from MASTER_PLAN (append-only evolution across versions):

- `keystone`: string.
- `glossary[]`: `{term, definition, banned[]}` — banned synonyms are drift.
- `facts[]`: `{id, value, measures, source}` — ids `F01…` stable per course.
- `stories[]`: `{id, project, numbers, module}` — ids `S01…`.
- **MUST** — drill answers and canon facts are consistent: a fact cited by a
  drill must exist in `facts[]` (validator checks id references).
- **SHOULD** — coach prompts on the consumer side retrieve from this section
  first.

MASTER_PLAN CANON comes in two shapes and the exporter parses both:

- **bullet style** — `**Glossary**` / `**Numbers**` bold headers, then
  `- term: definition (banned: x, y)` and `- F01: value — source:` lines.
- **table style** — `### 5.1 Glossary` / `### 5.2 Numbered facts` /
  `### 5.3 Story bank` / `### 5.4 Module IDs` sub-headings, then markdown
  tables: `| F01 | fact | provenance |`, `| term | banned synonyms |`,
  `| story | module | F-ids | status |` (story ids assigned in row order),
  `| M01 | day | title |`.
- `manifest.src.json` MAY carry a `canon` key — any of the four fields set
  there wins over the MASTER_PLAN parse (the src is authoritative).

## 6. Audio rules (storage/transfer-critical)

- Codec **Opus, mono, 24–32 kbps**, container `.opus` (ogg). One narrated
  lesson per module (~4–6 min ⇒ ~1–2 MB) — speech at 32 kbps mono is
  transparent for voice; 1 hour ≈ 10–15 MB vs ~55 MB MP3.
- `transcript.json`: `{segments: [{start_s, end_s, text}]}` — sentence-level.
  Powers synced transcripts, search, skimming, and accessibility.
- `chapters.json`: `{segments: [{offset_s, title}]}` — scrub landmarks from the
  audio skill's timestamps file.
- Quiz audio (`audio.quiz`) and daily-mix files are per-module; consumers
  recompiles daily mixes itself from the drill bank + learner state (a static
  pre-rendered daily mix is a SHOULD, not the mechanism).
- **v1.1 — `audio.quiz` is re-derived, not authored:** compile it
  mechanically from `drill_bank.json` (question verbatim → fixed 5–7 s
  silence → compressed answer assembled from thesis/number/mechanism) —
  `scripts/tts_quiz.py` does this with the same Kokoro stack; per-sentence
  synthesis doubles as the transcript (sentence timings accumulate during
  synthesis — exact, no forced alignment). Attachment drills (`code_review`/
  `sketch`) are excluded from the compiled quiz — they are visual/performance
  drills. Hand-authored quiz audio still
  validates (warn), but the bank is the single source: "never author content
  twice" made mechanical.

## 7. Labs & exercises tiering

- `tier: "client"` — runs in the learner's browser (Pyodide/WASM class).
  `deps[]` **MUST** be within the client allowlist (v1: `numpy`, `matplotlib`,
  stdlib; v1.1 exercises add `pytest` — pure Python, micropip-installable).
  Everything else ⇒ `tier: "sandbox"` (consumer-side runner; later phase). The
  packaging skill assigns the tier; the validator checks the allowlist.
- `requirements.txt` is flattened and exact — it is the screening input.
- **v1.1 — code exercises** (`assets/exercises/`): the statement md carries
  task + starter code + hints + a *collapsed* solution (the labs convention);
  `tests/<module>_tests.py` is the hidden battery; the manifest's
  `exercises[]` declares `{module, concept, statement, tests, tier, deps[]}`.
  The client tier grades **in the learner's browser** (Pyodide + pytest via
  micropip — zero consumer-side compute); the sandbox tier waits for the
  consumer-side runner, exactly like labs.
- Tests must **pass on the reference solution before packaging** —
  `scripts/exercises_qa.py` writes `verify/exercises.json` (`run_mode:
  "real"`). A test battery that never ran is an unverified claim, exactly
  like a CANON fact from memory.

## 8. Verify receipts

- `verify/coherence.json` — mechanical coherence gate output (module IDs cited,
  numbers ∈ CANON, glossary compliance).
- `verify/lab_qa.json` — lab harness results; `run_mode` is `stub` or `real`
  (`real` ⇒ the SMOKE step ran — the only mode that counts as measured evidence
  for CANON `exec:` facts).
- `verify/provenance.json` — CANON provenance gate output: every fact's
  provenance type (exec/src/user) and its checkable receipt. `src:` receipts
  live in `verify/provenance/<FID>.md` (url, fetch date, verbatim quote).
- `verify/exercises.json` (v1.1) — exercises-QA receipt: every hidden test
  battery passed against the reference solution; `run_mode` is `real` when the
  harness actually executed the tests.
- **SHOULD** — present for a *verified* badge; missing ⇒ package is still
  valid but ships unbadged. Consumers MAY re-run the coherence gate
  themselves at ingest (they ship the same script).

## 9. What a consumer does with a package (informative)

1. Validate (spec above) → 2. optionally re-run coherence gate → 3. ingest
   blobs content-addressed (dedup across versions and courses) → 4. store
   derivatives hot and originals cold (the consumer's storage policy) →
   5. render md → responsive HTML at ingest (presentation is consumer-owned,
   device-adaptive) → 6. index manifest (search: title, outcome, concepts,
   glossary, transcript text) → 7. serve the snapshot.

Consumers may also derive learner-facing affordances from the manifest's
STRUCTURE (modules[] fields + asset roles) without creators declaring them —
e.g. a scenario support matrix (commute needs narrated audio, night_before
needs the quickref one-pager) or a "built layers" contract card. Derive from
structure, not from `build_spec` prose: the exporter copies build_spec
verbatim from the MASTER_PLAN and the validator warns when its layer claims
drift from the shipped assets. A v1.1 SHOULD may let creators pin
`build_spec.presets` overrides explicitly.

v1.1 additions to the derivation set: **learner PDFs** are printed by the
consumer from its own rendered HTML (never shipped); **`audio.quiz`** is
compiled by the consumer (or the exporter's `tts_quiz.py`) from the drill
bank; **`figure.params`** turns the figure data explorer into a
slider-driven re-render; **`code.exercise`/`code.tests`** power an in-browser
grader (client tier) whose attempts flow into the consumer's ledger.

## 10. Non-goals (v1)

- No DRM or encryption (licensing enforcement is a consumer's concern).
- No learner state in the package — progress ledgers live consumer-side.
- No slide HTML/SPA bundling — consumers render drill decks natively from
  the drill bank; deck PDFs ride along for desktop/print.
- No payment metadata — monetization is a consumer-layer concern.
