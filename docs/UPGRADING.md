# Upgrading legacy training projects

Training projects are **standalone folders** built at a point in time — their
repo-owned files (scripts, Makefile, PITFALLS.md) are copies that can drift as
this repo moves. Two mechanisms keep them aligned:

1. **`skills.lock`** — every scaffolded project records the conventions version,
   the skills git sha, and sha256 baselines of every repo-owned copy.
2. **`scripts/doctor.sh <project> [--fix]`** — compares a project against repo
   HEAD and reconciles (see below).

## `doctor.sh` behavior

| Situation | Action |
|---|---|
| repo-owned copy unchanged since install (baseline in `skills.lock`) | refreshed to repo HEAD |
| repo-owned copy user-modified (baseline mismatch / no baseline) | repo version written to `<file>.new` — **original never touched**; you merge |
| scaffold piece missing entirely (pre-scaffold projects) | backfilled |
| derived layers out of date (transcripts, drill bank, receipts, syllabus) | printed as a **regeneration checklist** — a script cannot fix derived content, only the build can |

Exit codes: `0` fresh · `1` fixes applied · `2` manual regeneration pending ·
`3` usage error.

Run dry first (no flag), review, then `--fix`. Re-running after `--fix` is
idempotent: already-fresh projects report `FRESH`.

## Convention changelog

### spec v1.2 — figure data contract + figure factory kit (2026-12)

The figures layer's cost structure changes: experiments run once (`make
data` → `figures/data/*.csv`), figures are derivatives of the cached data,
and density gets a floor instead of a cap. **Nothing is required for
existing packages** — every validator change is additive and fires only
where the assets exist.

| Change | Migration |
|---|---|
| `figure.data` pinned to CSV with a header row; `figure.params` `column` values validated against it mechanically (the old "check by hand" note is gone), plus `min < max`, `step > 0`, `default` in range | move JSON caches out of `figures/data/` (they stay home in `verify/runs/` or `figures/src/`); export CSVs; fix the columns the validator names |
| A published figure without its data companion warns; `figure.params` without a sibling figure or data companion warns; non-CSV `figure.data` warns | add `figures/data/<same-stem>.csv` next to figures that ship |
| Scaffold ships the figure factory: `figures/src/figure_kit.py` (shared kit: style/save/mechanical QA/logging/contact sheet from `figure_config.json`), starter `experiments.py` + `make_figures.py`; new stamp-guarded `make data` target; `make figures` reads cached CSVs only — figure edits never re-run experiments | adopt via doctor (`refresh` or `.new` merge); wire an existing `make_figures.py` onto the kit (`fk.init` / `read_data` / `save` / `finish`) |
| The visual-QA sweep renders one contact sheet (`verify/qa_figures_contact_sheet.png`, warnings badged) — inspect the sheet, then look individually only at flagged figures | add `verify/qa_figures_contact_sheet.png` to the project `.gitignore` |
| Exporter emits `spec_version: 1.2`; older consumers degrade gracefully (spec §0) | nothing — re-export when you next package |

### spec v1.1 — material-role changes (2026-12, ADR-027)

Role decisions decided with the material-role criteria (audience gate +
six criteria; the platform repo carries the rationale in
`docs/MATERIAL_ROLES.md`). **Nothing is required for existing projects** —
all changes are additive; legacy roles warn, never reject.

| Change | Migration |
|---|---|
| New roles: `code.exercise` + `code.tests` (+ `exercises[]` manifest array + `verify/exercises.json`), `figure.params` | author exercises under `exercises/` (statement + stem-matched hidden tests + reference solution); run `make exercises`; optionally add `<figure>.params.json` |
| Drill bank: `attachment` field; new types `code_review` (flawed snippet from the chapter's failure modes) and `sketch` (whiteboard) | add attachments to new cards; existing banks validate unchanged |
| `audio.quiz` is **compiled from the drill bank** (`scripts/tts_quiz.py`), not hand-authored | re-run `make quiz-audio` when the bank changes; hand-authored quiz audio still validates (warn) |
| Text `pdf/` no longer packaged (platform derives print PDFs from rendered HTML) | delete nothing; the exporter stops collecting `pdf/` |
| `00_MASTER_PLAN.md` and slide decks are legacy warn-tier (sources stay home; drills render natively from the bank) | the exporter excludes the master plan by default (`--include-masterplan` opts in); slide decks only build when the BUILD SPEC turns slides ON |
| `make exercises` + `make quiz-audio` targets; scaffold carries `exercises/`, `scripts/exercises_qa.py`, `scripts/tts_quiz.py` | adopt via doctor (`.new` or refresh) |

### v1.1 (current) — CANON provenance gate

| Change | Migration |
|---|---|
| CANON Numbers require **typed provenance**: `exec:<path>` (real-run output; stub receipts rejected), `src:<URL>` (receipt `verify/provenance/<FID>.md` with url/fetched/quote), or `user:<path>` — memory is not a source | re-provenance existing facts (doctor flags them): fetch the source and write the receipt, point at a saved run output in `verify/runs/`, or cut the fact |
| New `scripts/provenance_check.py`; `make coherence` now runs `provenance` first | adopt via doctor (`.new` or refresh), then `make coherence` |
| Lab-QA receipt carries `run_mode` (stub/real) | re-run `make qa --smoke`-equivalent to stamp real runs |
| `verify/provenance.json` + receipts ship in the Course Package verify/ section | re-export when you next package |

### v1 — over v0 (pre-lock legacy projects)

| Change | Migration |
|---|---|
| Audio must ship with `audio/<stem>.transcript.json` (sentence-level) and `audio/<stem>.chapters.json` next to each audio file | transcribe the **existing** mp3s with whisper (the audio skill's drill-loop machinery) — no re-synthesis needed |
| Drill deck needs a machine-readable `drills/drill_bank.json` (one item per card; thesis/number/caveat/mechanism, trap, rubric) | author it from the deck cards via the **packaging-training-package** skill — derived, never re-invented |
| `coherence_check.sh` / `lab_qa.py` write receipts to `verify/coherence.json` / `verify/lab_qa.json` | adopt the new scripts (`*.new` from doctor, or accept repo version), then `make coherence && make qa` |
| `Makefile` gains a `package` target | merge `Makefile.new`, or append the target |
| Course Package format defined (`docs/COURSE_PACKAGE_SPEC.md` v1.0) with `manifest.src.json` at the project root | only needed when exporting — packaging skill |

### v0 → what "legacy" means

Projects without `skills.lock` are v0 (built before this file existed). Doctor
feature-probes them, backfills scaffold pieces, and treats every repo-owned
copy as "unknown baseline" — hence the `.new` files rather than in-place
refreshes.

## Recommended order per legacy project

```bash
~/agent-teaching-skills/scripts/doctor.sh ~/training-material-outputs/<proj>          # dry-run
~/agent-teaching-skills/scripts/doctor.sh ~/training-material-outputs/<proj> --fix    # apply
# merge *.new files (or accept repo versions), then inside the project:
make coherence && make qa          # receipts now exist
# transcribe audio (whisper) -> *.transcript.json / *.chapters.json
# author drills/drill_bank.json (packaging-training-package skill)
make package                        # when you want the exportable artifact
```

The regeneration work (transcription, drill bank, receipts) is per-project and
deliberately explicit — it reruns the gates that make the material trustworthy
instead of silently trusting old outputs.

## Destination profile (added after the conventions lock)

Master plans authored before the profile existed carry no `Destination` /
`Approvals` rows. That is fine: **the default is `personal` / `interactive`**
— a project without the rows behaves exactly as it always did (packaging
optional). To publish an old project, add the two rows to its BUILD SPEC
table (`publish` + the approvals mode you use) and follow the packaging
skill's publish gates; doctor.sh never rewrites a master plan, so the rows
are a deliberate, per-project decision.
