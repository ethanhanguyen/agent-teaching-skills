# Revising a published course (the revision flywheel)

The revision loop is the product: a learner fails drills → the failure
heatmap + beyond-scope digest name the weak concepts → the creator revises
**at the upstream layer** → republish. This doc is the revise route's
methodology; the orchestrator's revise intake is the entry point.

## Intake

A revise run starts from **an existing course**, never a blank scaffold:

- A training project directory (`00_MASTER_PLAN.md` + `manifest.src.json`
  present) — the normal case for a locally-built course.
- The platform's sources tarball (Track B round-trip: the Studio's workspace
  sources, exported before GC, are skills-project-compatible by design).

Plus the **revision intent**: the failure heatmap digest, the beyond-scope
log, and/or the creator's own notes. Vague intent ("make it better") is
refused — a revision without named weak concepts is a rebuild in disguise.

## The rules (what keeps learner history alive)

1. **IDs are immutable.** Concept ids (`c<module#>.<n>`) and module ids
   (`M<nn>`) are the mastery ledger's keys across versions. Never rename,
   never renumber, never remove within a major version. New concepts append
   with the next free number (`c03.2` after `c03.1`). `scripts/revision_check.py`
   enforces this mechanically — renamed ids orphan every learner's history.
2. **CANON is append-only** (ADR-026). New facts get new FIDs appended;
   an existing fact's value or provenance does not silently change — a
   corrected fact updates its value *and* its provenance receipt together,
   visibly, in the same revision.
3. **Fix upstream, propagate downstream.** The heatmap names a concept; the
   fix belongs in the layer that *teaches* it (usually the chapter section),
   then derived-from regeneration refreshes what it feeds (drill items
   `D-<MODULE>-*`, audio segment, figure, quickref row). Patching only the
   drill item is drift — the chapter still teaches the thing learners fail.
4. **Scope is surgical.** Only the affected modules' layers rebuild. The
   derived-from rule tells you which downstream artifacts are stale: if an
   artifact's upstream changed, it regenerates; otherwise it is untouched
   (content-addressed assets dedup — a one-line fix republishes kilobytes).
   The module brief regenerates with its chapter — a stale brief would feed
   downstream layers the old canon.
5. **Gates are never waived for small diffs.** A revision ships with the
   same receipts as v1: provenance gate, coherence gate, QA harness,
   packaging validation, publish pre-flight. "It's just a tweak" is how an
   unverified claim ships.

## The route (orchestrator steps)

1. Load the previous `package/manifest.json` (or `manifest.src.json`) +
   `00_MASTER_PLAN.md`; load the revision intent.
2. Map each failure to concept → module → the layers that teach it. Present
   the map (module | failing concepts | layers to touch) and get approval —
   interactive, or via the design-gate approval artifact.
3. Apply the CANON patch (append-only). New facts carry typed provenance
   like any first-class fact.
4. Fix the upstream layers; regenerate stale downstream layers only.
5. Run the full Phase-4 gates (unchanged, full strength).
6. Bump `course.version`, set `course.previous_version` to the shipped
   version, then `revision_check.py` (id stability + lineage) →
   `make package` → `publish_preflight.py` → ship.

The delta republish carries only changed assets (content-addressed); the
platform's pipeline handles the rest.
