# Course Package Spec — v1.0

> The contract between the **skills repo** (which produces training projects)
> and the **platform** (which publishes and serves them). One canonical format;
> every publish is a package conforming to this spec. The platform's validator
> enforces everything marked **MUST**; everything marked **SHOULD** produces a
> warning, not a rejection.

Design goals, in order:

1. **Learner never downloads the course** — the manifest is fetched first
   (~KB), assets lazy-load per module through a CDN.
2. **Storage/transfer cost is a first-class constraint** — content-addressed
   assets, speech-optimized audio, derivatives only (originals stay on the
   creator's machine).
3. **One source of truth per layer** — the package carries the *derived,
   learner-facing* forms; the creator's build project stays home.
4. **Everything verifiable** — QA receipts travel with the package, so the
   platform can re-check and badge a course without re-running the build.

---

## 1. Package layout

A package is a directory (optionally tarred+gzipped as
`<course_id>_v<version>.tpkg.tar.gz`):

```
package/
  manifest.json                     # the contract (see §3)
  assets/
    text/
      00_MASTER_PLAN.md             # internal — platform may keep private
      01_SYLLABUS.md                # the learner routing table
      chapters/<NN>_<slug>.md       # long-form chapters (L1)
      quickref/*.md                 # compressed one-pagers (L0)
    pdf/                            # learner-facing PDF exports, if built
      *.pdf
    figures/                        # SVG preferred; PNG accepted
      <name>.svg
      data/<name>.csv|json          # underlying data, when it exists
    slides/                         # deck PDF exports (rehearsal artifact)
      <name>.pdf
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
    lab_qa.json                     # output of the lab QA harness
```

Rules:

- **MUST** — every file under `assets/` and `verify/` appears in the manifest's
  asset index. Unindexed files are a validation error (drift prevention).
- **MUST** — audio in packages built by `export_package.py` is Opus; a raw MP3
  is accepted only when `ffmpeg` was unavailable on the creator machine
  (manifest records `transcode: "skipped"`).
- **MUST NOT** — include build intermediates, TTS models, `.env`, virtualenvs,
  node_modules, or the creator's raw recordings.
- **SHOULD** — figures are SVG with their generating data alongside; PNG is a
  fallback, not the default.
- **SHOULD** — every module with layers ON has its chapter, figure, drill
  coverage, and (if audio layer ON) its narrated lesson.

## 2. Identity, versioning, deltas

- A course is identified by `course.id` (slug) + integer `course.version`
  (starts at 1, increments per publish).
- **Every publish is an immutable snapshot.** Never mutate a published
  package; publish a new version.
- Assets are content-addressed by `sha256`. A delta republish contains only
  new/changed blobs plus a new manifest — the platform dedupes by hash, so a
  one-line fix transfers kilobytes, not the whole course.
- `course.previous_version` (optional) documents the lineage.

## 3. `manifest.json` schema

Top level:

| Field | Type | Req | Notes |
|---|---|---|---|
| `spec_version` | string | MUST | `"1.0"` |
| `package_id` | string | MUST | `sha256` over the canonical manifest body (set by exporter) |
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
| `assets` | array | MUST | full asset index, see below |
| `verify` | object | SHOULD | `{coherence: {status, path}, lab_qa: {status, path}, run_at}` |
| `tool` | object | SHOULD | `{skills: "agent-teaching-skills <version/git-sha>", exporter: "1.0"}` |

`course`:

| Field | Notes |
|---|---|
| `id` | slug, unique on the platform |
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
the platform's mastery ledger keys on them. Convention: `c<module#>.<n>` (e.g.
`c03.2`).

`assets[]`: `{path, sha256, bytes, role, module?, transcript_path?}` —
`role` ∈ `text.masterplan | text.syllabus | text.chapter | text.quickref |
pdf | figure | figure.data | slides | audio.lesson | audio.quiz | transcript |
audio.meta | lab | lab.src | drills.bank | verify`.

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
      "type": "free_recall | mechanism_why | scenario | contrast | trap | number_meaning",
      "question": "the real performance stimulus, verbatim",
      "answer": {
        "thesis": "one-sentence answer spine",
        "number": "F-id or verbatim canon number, or null",
        "caveat": "the volunteered caveat, or null",
        "mechanism": "ends-on-mechanism closing"
      },
      "trap": { "question": "the senior-examiner follow-up", "answer": "…" },
      "anchor": "assets/figures/attention.svg | null",
      "time_budget_s": 90,
      "rubric": ["thesis-first", "number present", "caveat present",
                 "ends-on-mechanism", "≤ time budget"]
    }
  ]
}
```

- **MUST** — every item's `module` and `concept` resolve; `type` in enum;
  question + answer non-empty; `time_budget_s` > 0.
- **MUST NOT** — recognition-style items (yes/no, multiple choice, bare
  definitions) — the drill skills already ban these; the validator re-checks.
- **SHOULD** — `rubric` mirrors the deck's fixed hostile rubric; the platform's
  grader uses it verbatim.

## 5. CANON in the manifest

The CANON is the grounding index for the learner-side coach. Carried verbatim
from MASTER_PLAN (append-only evolution across versions):

- `keystone`: string.
- `glossary[]`: `{term, definition, banned[]}` — banned synonyms are drift.
- `facts[]`: `{id, value, measures, source}` — ids `F01…` stable per course.
- `stories[]`: `{id, project, numbers, module}` — ids `S01…`.
- **MUST** — drill answers and canon facts are consistent: a fact cited by a
  drill must exist in `facts[]` (validator checks id references).
- **SHOULD** — coach prompts on the platform retrieve from this section first.

## 6. Audio rules (storage/transfer-critical)

- Codec **Opus, mono, 24–32 kbps**, container `.opus` (ogg). One narrated
  lesson per module (~4–6 min ⇒ ~1–2 MB) — speech at 32 kbps mono is
  transparent for voice; 1 hour ≈ 10–15 MB vs ~55 MB MP3.
- `transcript.json`: `{segments: [{start_s, end_s, text}]}` — sentence-level.
  Powers synced transcripts, search, skimming, and accessibility.
- `chapters.json`: `{segments: [{offset_s, title}]}` — scrub landmarks from the
  audio skill's timestamps file.
- Quiz audio (`audio.quiz`) and daily-mix files are per-module; the platform
  recompiles daily mixes itself from the drill bank + learner state (a static
  pre-rendered daily mix is a SHOULD, not the mechanism).

## 7. Labs tiering

- `tier: "client"` — runs in the learner's browser (Pyodide/WASM class).
  `deps[]` **MUST** be within the client allowlist (v1: `numpy`, `matplotlib`,
  stdlib). Everything else ⇒ `tier: "sandbox"` (platform-side runner; later
  phase). The packaging skill assigns the tier; the validator checks the
  allowlist.
- `requirements.txt` is flattened and exact — it is the screening input.

## 8. Verify receipts

- `verify/coherence.json` — mechanical coherence gate output (module IDs cited,
  numbers ∈ CANON, glossary compliance).
- `verify/lab_qa.json` — lab harness results.
- **SHOULD** — present for a *verified* badge; missing ⇒ package is still
  valid but publishes unbadged. The platform MAY re-run the coherence gate
  itself at publish (it ships the same script).

## 9. What the platform does with a package (informative)

1. Validate (spec above) → 2. optionally re-run coherence gate → 3. ingest
   blobs content-addressed (dedup across versions and courses) → 4. originals
   to Coldline/Archive lifecycle, derivatives stay CDN-hot → 5. render md →
   responsive HTML at ingest (presentation is platform-owned, device-adaptive)
   → 6. index manifest (search: title, outcome, concepts, glossary, transcript
   text) → 7. publish snapshot.

## 10. Non-goals (v1)

- No DRM or encryption (licensing enforcement is a platform-layer concern).
- No learner state in the package — the progress ledger lives platform-side.
- No slide HTML/SPA bundling — the platform renders drill decks natively from
  the drill bank; deck PDFs ride along for desktop/print.
- No payment metadata — monetization is added at the platform layer later.
