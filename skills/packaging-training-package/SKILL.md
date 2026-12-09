---
name: packaging-training-package
description: Use when exporting finished training material as a portable Course Package — assembling the package (manifest, content-addressed assets, Opus audio, drill bank) from a completed training project, or when asked to "package" or "export" the material. Runs after all layers are built and verified.
---

# Packaging Training Package

## Overview

Turns a completed training project (the scaffold.sh layout) into a **Course
Package** — a portable, self-verifying artifact any consumer can ingest
(a learning platform, a static viewer, another agent, an archive). Core
principle: **semantic fields are agent-authored, mechanical fields are
script-computed.** You never hand-compute a hash; the script never invents a
concept graph.

Spec: [docs/COURSE_PACKAGE_SPEC.md](../../docs/COURSE_PACKAGE_SPEC.md) — read
it before your first packaging run. The validator is the contract's enforcer;
a package that fails validation does not ship.

## Source contract

You package a **finished, verified project** — never a half-built one. Prereqs:
all layers ON in the BUILD SPEC exist, `make coherence` passes (it runs the
provenance gate first: every CANON fact typed `exec:`/`src:`/`user:`),
QA receipts exist (`verify/`-class outputs, including `verify/provenance.json`
and the `verify/provenance/*.md` source receipts — the exporter collects them). Packaging is a derivative step: everything in
the package is derived from the project's sources; you re-author nothing except
the semantic manifest fields, and those only *re-express* MASTER_PLAN/CANON —
never invent. New fact mid-packaging ⇒ append to CANON first, rebuild affected
layers, then package.

## The two-step split

**Step 1 — you author `package/manifest.src.json`** (semantic, judgment):

```json
{
  "course": { "id": "attention-transformers", "title": "…",
              "outcome_promise": "answer 15 questions in ≤90 s each…",
              "language": "en" },
  "creator": { "name": "…", "handle": "…", "contact": "…" },
  "license": "CC-BY-SA-4.0",
  "concepts": [ { "id": "c01.1", "title": "…", "module": "M01", "depth": "master" } ],
  "modules": [ { "id": "M01", "title": "…", "scope": "…", "depth": "framework",
                 "concepts": ["c01.1"] } ],
  "labs": [ { "module": "M02", "notebook": "assets/labs/M02.ipynb",
              "tier": "client|sandbox", "deps": ["numpy"] } ],
  "exercises": [ { "module": "M02", "concept": "c02.1",
                   "statement": "assets/exercises/M02_collections.md",
                   "tests": "assets/exercises/tests/M02_collections_tests.py",
                   "tier": "client", "deps": ["pytest"] } ]
}
```

- `concepts[]` — the mastery graph. Derive from MASTER (master/framework/skim
  prioritization) + each module's scope; one concept per atomic, testable idea.
  Ids are **stable across versions** — a consumer's mastery ledger keys on
  them, so renaming a concept id orphans learner history. `c<module#>.<n>`.
- `outcome_promise` — verbatim from the MASTER_PLAN's measurable mastery
  definition; it is the course page's contract.
- `labs[].tier` — `client` only when deps ⊆ {numpy, matplotlib, stdlib};
  otherwise `sandbox` (validator enforces the allowlist).
- `exercises[]` (spec v1.1) — same tier logic (`pytest` joins the client
  allowlist). Statement md + hidden tests are mechanical assets; module/concept
  are semantic. The test battery must have passed `scripts/exercises_qa.py`
  (`verify/exercises.json`, `run_mode: real`) before you package — tests that
  never ran are an unverified claim.
- `diagnosis`/`build_spec` — copy from MASTER_PLAN; they drive a consumer's
  scenario re-planning.

**Step 2 — the exporter computes the rest** (mechanical):

```bash
python3 scripts/export_package.py <project-dir>   # from the skills repo
```

It parses MASTER_PLAN CANON as a fallback skeleton (if `manifest.src.json` is
missing it generates one and stops — fill it), collects layer outputs by
convention, transcodes audio → Opus 32 kbps mono (needs `ffmpeg`; skips with a
warning otherwise), hashes every file (sha256), merges your semantic fields
over the skeleton, writes `package/manifest.json`, bundles
`<course_id>_v<version>.tpkg.tar.gz`, and prints a per-role size report.

Then validate:

```bash
python3 scripts/validate_package.py <project-dir>/package
```

Fix every **error**; review every **warning** (missing transcript, missing QA
receipts, unbadged export). Iterate until clean.

## Publish profile gates (Destination: publish)

When the BUILD SPEC's Destination row says `publish`, validation is not the
last step — the **publish pre-flight** is:

```bash
python3 scripts/publish_preflight.py <project-dir>
```

It runs the validator first (its errors fail here too), then enforces the
stricter publish contract: every drill item carries a known `type` (the
validator only warns — an untyped item degrades to a generic recall card at
serve time), and the id contracts hold (`c<module#>.<n>` concepts numbering
from `.1`, `M<nn>` modules, `D-<MODULE>-<NNN>` items). Failures print in plain
language with a fix hint — a creator who cannot read a schema must still be
able to fix the cause. The validator also rejects unknown material roles, so
the role criteria are enforced mechanically; consult `ROLES.json`
(`scripts/emit_roles.py` regenerates it) rather than guessing.

A publish build ships only when the pre-flight exits 0. On `personal`,
packaging itself is optional and this section does not apply.

## Revisions (v2 and beyond)

Republishing an existing course? That is the revise route
(creating-training-materials → references/REVISION.md), not a fresh build.
Packaging-side, three mechanical facts change:

- `course.version` bumps by exactly 1 — republishing under a shipped version
  is rejected as "same version, different content";
- `course.previous_version` records the lineage (the platform seeds it from
  its own state; a local revision sets it by hand);
- concept/module ids are immutable across versions — verify with
  `python3 scripts/revision_check.py <previous-manifest> <project-dir>`
  before bundling. Assets are content-addressed, so the delta republish
  carries only what changed (a one-line fix republishes kilobytes).

## Drill bank (usually your only real authoring work)

A consumer's drill engine runs on `drill_bank.json`, not your md deck. If
the drill layer didn't already emit it (see running-training-drills → package
export), derive it **from the deck cards** — question verbatim, strong answer
split into thesis/number/caveat/mechanism, the trap + its answer, anchor figure
path, time budget, and the rubric array. One item per card; the card's module
ID and a concept id from your `concepts[]` are required fields. Recognition-style
items are banned here exactly as they are in the deck. Attachment cards
(`code_review`/`sketch`) carry `attachment` (`kind` + indexed `path` or
inline `note`) — see the drills skill; they are excluded from the compiled
audio quiz.

## What gets packaged vs. what stays home

| Packaged (derived, learner-facing) | Stays home (source/intermediate) |
|---|---|
| chapters + syllabus md, quickref md | **00_MASTER_PLAN.md (v1.1: sources stay home — the manifest carries its projections)** |
| — | `briefs/*.md` — module derivation packs (build inputs, like the master plan; never learner-facing) |
| audio as Opus + transcript + chapters json | raw MP3/WAV, per-sentence intermediates |
| figures SVG + data (+ optional params.json) | figure PNG intermediates, `slides/public/figs`, node_modules |
| built `.ipynb` + src + flattened deps | `__pycache__`, checkpoints |
| exercise statement + hidden tests + flattened deps | exercise **reference solutions** (`exercises/solutions/` — the collapsed solution in the statement is the learner-facing one) |
| drill_bank.json, verify receipts | drill CSV logs, scratch |
| — | text PDFs (v1.1: platform-derived from rendered HTML) |

The exporter enforces this split; don't fight it by hand-adding files. Slide
decks and the master plan are legacy warn-tier: they validate, but hosted
builds don't ship them (`--include-masterplan` opts back in explicitly).

## Common mistakes

| Mistake | Fix |
|---|---|
| Packaging before `make coherence` passes | Fix the build first; the package inherits your drift |
| Hand-editing `manifest.json` (the output) | Edit `manifest.src.json` and re-run the exporter |
| Renaming concept ids on v2 | Ids are stable — the mastery ledger depends on it |
| Shipping MP3 because ffmpeg is missing | Install ffmpeg (brew install ffmpeg); Opus halves transfer cost |
| Inventing a concept graph from memory | Derive from the prioritization table + module scopes |
| Packaging with unprovenanced CANON facts | `make coherence` runs the provenance gate first — fix the facts, not the package |
| Exporting without QA receipts | Package ships unbadged; usually not what you want |
| Deck content differing from drill_bank.json | The bank is derived from the deck, one item per card, verbatim questions |
| Packaging a test battery that never ran (v1.1) | `scripts/exercises_qa.py` first — `verify/exercises.json` or the package ships unbadged with a warning |
| Hand-carrying 00_MASTER_PLAN.md or text PDFs into the package (v1.1) | Don't — the manifest carries the plan's projections; PDFs are platform-derived. Both warn; the exporter excludes them by default |
| Re-authoring quiz audio from memory (v1.1) | Compile it from the bank: `scripts/tts_quiz.py` — verbatim by construction |
| Republishing a revision without a version bump/lineage | `scripts/revision_check.py` fails the publish — bump `course.version`, set `previous_version`, keep concept/module ids |
