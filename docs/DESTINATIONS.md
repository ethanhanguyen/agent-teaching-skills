# Destination profiles

Every training project has a **destination profile** — two rows in the BUILD
SPEC of `00_MASTER_PLAN.md`:

| Row | Values | Default |
|---|---|---|
| `Destination` | `personal` / `publish` | `personal` |
| `Approvals` | `interactive` / `design-gate` | `interactive` |

`scaffold.sh` stamps the profile into the project's `Makefile`; the `all`
target routes by it. The profile decides what "done" means — not how the
layers are built.

## `personal` (default)

A self-consumed build, run locally by one person for one person.

- Packaging is **optional** — the artifact is the project folder itself.
- `make all` closes out with PDF exports of the learner-facing material
  (skipped gracefully when Chrome is unavailable).
- No stable-ID discipline required beyond what keeps the layers coherent.

## `publish`

The material must survive being handed to strangers, so it crosses a
validation boundary.

- **Packaging is part of done**: `make package` assembles and validates the
  Course Package (`manifest.json`, content-addressed assets, drill bank).
- `scripts/publish_preflight.py` runs as a gate before export.
- PDF exports default **off** — the consuming platform derives them.
- Publish conventions apply: stable concept/module IDs, typed drill items
  (see [COURSE_PACKAGE_SPEC.md](COURSE_PACKAGE_SPEC.md)).

## `--approvals design-gate`

Marks a **headless build** — one driven by an automated build runner rather
than an interactive agent session. Sign-offs resolve from recorded approvals
in the master plan; the agent never blocks on a question it can't ask.

## Revising a published course

Revising already-published material is its own route: immutable IDs, version
bump + lineage, `scripts/revision_check.py`. See
[creating-training-materials → references/REVISION.md](../skills/creating-training-materials/references/REVISION.md).
