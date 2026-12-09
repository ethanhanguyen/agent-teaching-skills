# agent-teaching-skills

[![CI](https://github.com/ethanhanguyen/agent-teaching-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/ethanhanguyen/agent-teaching-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](#requirements)
[![Node 18+](https://img.shields.io/badge/node-18%2B-blue.svg)](#requirements)

> **Agent skills that turn any topic into a complete, verified training system** —
> a day-by-day syllabus, teaching chapters, runnable labs, real-data figures,
> rehearsal slides, podcast-quality audio (+ an audible recall quiz), and a
> measurable drill layer. Learner-facing reading material exports to PDF;
> markdown stays the machine-readable source of truth.
> Works with Claude Code, OpenCode, and Codex.

**Diagnose → Design → Build → Verify → Drill** — *compression only works after expansion.*

Contents: [Why](#the-problem-this-solves) · [The 8 skills](#the-8-skills) ·
[Quickstart](#quickstart) · [How it works](#how-it-works) ·
[Course Package](#exporting-a-course-package) · [Upgrading](#keeping-projects-fresh) ·
[FAQ](#faq) · [Contributing](#contributing)

## The problem this solves

AI-generated training material fails the same way every time: a **cheat sheet
masquerading as a teacher** — dense conclusions with no build-up, unverified code,
markdown dumped into TTS, slides that summarize instead of drill. These skills
encode the opposite: a 5-layer system (evidence / drill / labs / chapters /
quick-ref) where understanding is built before it's compressed, **every claim
is executed before it ships**, and every canonical number carries **typed
provenance** — a real-run output, a fetched-and-quoted source, or the learner's
own material. Model memory is not a source.

Extracted from a real deployment: a full 7-day interview-prep build whose
failure modes (a regression gate that punished improvements, an attention demo
that didn't demonstrate its own claim, blank-diagram PDF exports, half-written
MP3s from killed jobs) are catalogued in the skills' pitfall lists.

## The 8 skills

| Skill | Use it for |
|---|---|
| **[creating-training-materials](skills/creating-training-materials/SKILL.md)** | the orchestrator — diagnosing the learner, designing the layer plan, routing the build, generating the syllabus |
| **[writing-teaching-chapters](skills/writing-teaching-chapters/SKILL.md)** | long-form teaching sessions (the 11-part spine, misconception clinic, worked numbers) |
| **[building-training-labs](skills/building-training-labs/SKILL.md)** | predict-first notebooks with break-on-purpose experiments + a QA harness |
| **[creating-training-figures](skills/creating-training-figures/SKILL.md)** | figures generated from real experiment data — one mandatory killer failure figure + point-of-use slots per mechanism section (target 3–6/chapter) |
| **[building-training-slides](skills/building-training-slides/SKILL.md)** | Slidev drill decks (question → commit → reveal), reliable PDF export |
| **[producing-training-audio](skills/producing-training-audio/SKILL.md)** | speech-native narrated lessons, an audible recall quiz (weakest-first daily mix), and a record→transcribe→score drill loop |
| **[running-training-drills](skills/running-training-drills/SKILL.md)** | reconstruction drills, daily retention ritual, hostile cascades, learner-authored cards, night-before one-pager, mock-examiner prompts |
| **[packaging-training-package](skills/packaging-training-package/SKILL.md)** | export: assemble + validate a portable Course Package (`manifest.json`, content-addressed assets, Opus audio, drill bank) |

## Quickstart

```bash
# 1. clone and install (auto-detects installed harnesses — creates nothing
#    for tools you don't use; force with --claude/--opencode/--codex/--all,
#    preview with --dry-run, remove with --unlink)
git clone https://github.com/ethanhanguyen/agent-teaching-skills.git
cd agent-teaching-skills && ./scripts/install.sh

# 2. scaffold a training project for any topic
./scripts/scaffold.sh ~/my-topic-training "My Topic"

# 3. fill ~/my-topic-training/00_MASTER_PLAN.md — it's the contract:
#    the diagnosis derives the BUILD SPEC (days → depth, layers on/off),
#    and the CANON section (glossary, numbers, module IDs) keeps every
#    layer coherent
```

**Then open a NEW agent session** — harnesses load skills at session start —
and say: *"create training materials for \<topic\>"*. The orchestrator skill
runs the phases: **Diagnose → Design → Build → Verify → Drill.**

Notes:

- Codex has no skill system: `install.sh` generates
  `codex/TRAINING-PLAYBOOK.md`; add `codex/AGENTS-snippet.md` to your
  `AGENTS.md` to wire it in.
- Prefer a single skill? Only instruction-only ones (e.g.
  **writing-teaching-chapters**) work as a bare folder copy — the rest call
  helper scripts from this repo, so keep the clone around.

**Destination profiles** (`personal`/`publish`, `interactive`/`design-gate`)
decide what "done" means — packaging, preflight gates, PDF exports, stable
IDs. Details: **[docs/DESTINATIONS.md](docs/DESTINATIONS.md)**.

## How it works

```mermaid
flowchart LR
    D["Diagnose<br/>learner · stakes · constraints"]
    S["Design<br/>layer plan · BUILD SPEC · CANON"]
    B["Build<br/>L1 → L0"]
    V["Verify<br/>QA receipts · every claim executed"]
    R["Drill<br/>recall under pressure"]
    P["Course Package<br/>manifest.json · sha256 asset index"]

    D --> S --> B --> V --> R
    B --> L
    R --> P

    subgraph L["the five layers"]
        direction LR
        L4["L4 EVIDENCE<br/>figures · war stories"] --- L3["L3 DRILL<br/>deck · slides · audio"] --- L2["L2 LABS<br/>notebooks"] --- L1["L1 CHAPTERS<br/>teaching sessions"] --- L0["L0 QUICKREF<br/>compressed 20%"]
    end
```

The orchestrator routes the build across the skills; each layer reads the same
CANON (glossary, canonical numbers, module IDs) so no layer contradicts
another. Verification produces receipts, not vibes: notebooks that ran,
figures generated from real experiment data, packages that validate against
[the schema](docs/manifest.schema.json).

## Repo boundary

This repo owns **build + export** only: training project → layers → verify →
portable Course Package. The package format is **consumer-agnostic** — a
learning platform, a static viewer, another agent, or an archive. Consumer
concerns (serving, learner state, rendering, payments) live elsewhere.

## Exporting a Course Package

Finished projects ship as a **Course Package** — one canonical, portable
artifact: `manifest.json` (CANON, concept graph, drill bank, asset index with
sha256), Opus audio + transcripts, drills as JSON, QA receipts. Spec:
**[docs/COURSE_PACKAGE_SPEC.md](docs/COURSE_PACKAGE_SPEC.md)**. Run
`make package` in a scaffolded project (or the **packaging-training-package**
skill) to assemble + validate it.

One consumer of this format is
[agent-teaching-platform](https://github.com/ethanhanguyen/agent-teaching-platform)
(creator Studio, learner PWA, publish pipeline — private, in development). The
package spec above is the only coupling between the two repos.

## Keeping projects fresh

<details>
<summary>Projects are standalone folders — repo-owned copies drift as this repo moves. Click for the reconciliation workflow.</summary>

**`skills.lock`** (written by `scaffold.sh`) records what was installed;
**`scripts/doctor.sh <project> [--fix]`** reconciles old projects against repo
HEAD — refreshes unmodified copies, never clobbers user-modified ones
(`.new` siblings instead), backfills missing scaffold pieces, and prints a
regeneration checklist. Details: **[docs/UPGRADING.md](docs/UPGRADING.md)**.

</details>

## Requirements

- An agent harness that loads skills (Claude Code / OpenCode; Codex via the
  generated prompt file from `install.sh`)
- For labs: Python 3.10+, [uv](https://docs.astral.sh/uv/), any OpenAI-compatible
  API key (labs include a stub mode that works without one)
- For slides: Node 18+. For audio: `ffmpeg` + `whisper.cpp` (TTS models download
  on first run)

## FAQ

**Is an API key required?**
Only for real lab runs. Labs include a stub mode that validates the logic
without network calls, so the build completes either way.

**Does this work with Codex / other harnesses?**
Claude Code and OpenCode get the skills natively (`install.sh` detects
installed harnesses and creates their skill dirs on a fresh machine — and
creates nothing for harnesses you don't have). Codex has no skill system:
`./scripts/install.sh --codex` generates `codex/TRAINING-PLAYBOOK.md` — add
`codex/AGENTS-snippet.md` to your `AGENTS.md` and the same pipeline is
available as a prompt file.

**Can I use the output commercially?**
Yes — MIT. Your training material is yours; these skills just build it.

**How long does a full build take?**
Proportional to scope. The reference deployment (7-day interview prep, all
layers) ran across multiple agent sessions; a single-layer build (e.g.
chapters + drills only) fits in one. The orchestrator's layer plan is where
you decide what to skip.

**What if my material is already written?**
The orchestrator starts from a diagnosis either way — existing material
becomes learner-supplied provenance and the CANON's source of truth.

**Why not just ask the model for a syllabus?**
You get a cheat sheet: conclusions without build-up, numbers nobody checked,
code nobody ran. The difference is the verification layer — every claim is
executed before it ships, and every number carries typed provenance.

## Contributing

Contributions need **provenance**: patterns from real builds, gotchas with
reproductions. See **[CONTRIBUTING.md](CONTRIBUTING.md)** for the bar and the
PR checklist.

## Provenance & license

Every pattern here came from a real training build — including what broke.
MIT.
