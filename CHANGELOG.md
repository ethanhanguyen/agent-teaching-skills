# Changelog

All notable changes to the skill suite are documented here.
Projects pin their baseline via `skills.lock` (written by `scaffold.sh`);
`scripts/doctor.sh <project> [--fix]` reconciles projects against a new
version. See [docs/UPGRADING.md](docs/UPGRADING.md).

## [Unreleased]

- **writing-teaching-chapters**: plain-English pass (mass readability) —
  eight prose criteria so chapters and narrated examples read for non-native
  readers (plain phrase first, CANON term second; one idea per sentence;
  numbers as lists with reasons; no build debris in learner prose; re-tell
  gate). Chapter skeleton carries the style line; labs Common-mistakes table
  bans build debris in learner-facing prose.
- **install.sh**: detection-first install — creates skill dirs only for
  harnesses actually on the machine (Claude Code / OpenCode / Codex),
  force with `--claude/--opencode/--codex/--all`, preview with `--dry-run`,
  `--unlink` now removes only this repo's links and prunes dirs it emptied.
- **CI**: new fresh-dev smoke gate (`scripts/smoke_install.sh`) — empty-HOME
  install, scaffold contract substitution, clobber guard.
- **scaffold.sh**: refuses to overwrite an existing project without `--force`.
- **profile_lint.py**: whitespace-tolerant needle matching; drills skill
  concept-id wording restored (fixes CI red that predates v0.1.0).

## [0.1.0] — 2026-12-09

First tagged release. The 8-skill suite as deployed and hardened across a
real 7-day interview-prep build:

- **creating-training-materials** — orchestrator: diagnosis → layer plan →
  BUILD SPEC → syllabus; destination profiles (`personal`/`publish`,
  `interactive`/`design-gate`); revision route.
- **writing-teaching-chapters** — 11-part teaching spine, misconception
  clinic, worked numbers.
- **building-training-labs** — predict-first notebooks, break-on-purpose
  experiments, QA harness with stub mode.
- **creating-training-figures** — figures from real experiment data, killer
  failure figure mandate, point-of-use slots.
- **building-training-slides** — Slidev drill decks, reliable PDF export.
- **producing-training-audio** — narrated lessons, audible recall quiz,
  record→transcribe→score loop.
- **running-training-drills** — reconstruction drills, daily ritual, hostile
  cascades, night-before one-pager.
- **packaging-training-package** — Course Package export: `manifest.json`,
  sha256 asset index, drill bank, QA receipts, validation gate.

Tooling: `install.sh`, `scaffold.sh`, `doctor.sh`, `publish_preflight.py`,
`revision_check.py`, Makefile-driven incremental builds, CI
(byte-compile + ROLES + schema + packaging selftest + profile lint).

[0.1.0]: https://github.com/ethanhanguyen/agent-teaching-skills/releases/tag/v0.1.0
