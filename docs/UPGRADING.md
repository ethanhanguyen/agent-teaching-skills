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
