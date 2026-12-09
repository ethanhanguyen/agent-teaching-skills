# agent-teaching-skills

> **Agent skills that turn any topic into a complete, verified training system** —
> a day-by-day syllabus, teaching chapters, runnable labs, real-data figures,
> rehearsal slides, podcast-quality audio (+ an audible recall quiz), and a
> measurable drill layer. Learner-facing reading material exports to PDF;
> markdown stays the machine-readable source of truth.
> Works with Claude Code, OpenCode, and Codex.

**Diagnose → Design → Build → Verify → Drill** — *compression only works after expansion.*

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
| **[creating-training-materials](skills/creating-training-materials/)** | the orchestrator — diagnosing the learner, designing the layer plan, routing the build, generating the syllabus |
| **[writing-teaching-chapters](skills/writing-teaching-chapters/)** | long-form teaching sessions (the 11-part spine, misconception clinic, worked numbers) |
| **[building-training-labs](skills/building-training-labs/)** | predict-first notebooks with break-on-purpose experiments + a QA harness |
| **[creating-training-figures](skills/creating-training-figures/)** | figures generated from real experiment data — one mandatory killer failure figure + point-of-use slots per mechanism section (target 3–6/chapter) — plus a code-driven **illustration lane** (Excalidraw/D2/Manim schematics and analogies, no dataset required, same QA contact sheet) |
| **[building-training-slides](skills/building-training-slides/)** | Slidev drill decks (question → commit → reveal), reliable PDF export |
| **[producing-training-audio](skills/producing-training-audio/)** | speech-native narrated lessons, an audible recall quiz (weakest-first daily mix), and a record→transcribe→score drill loop |
| **[running-training-drills](skills/running-training-drills/)** | reconstruction drills, daily retention ritual, hostile cascades, learner-authored cards, night-before one-pager, mock-examiner prompts |
| **[packaging-training-package](skills/packaging-training-package/)** | export: assemble + validate a portable Course Package (`manifest.json`, content-addressed assets, Opus audio, drill bank) |

## Install

**One skill** (they're self-contained — copy the folder):
```bash
git clone https://github.com/ethanhanguyen/agent-teaching-skills.git
mkdir -p ~/.claude/skills
cp -R agent-teaching-skills/skills/creating-training-materials ~/.claude/skills/
```

One caveat: **packaging-training-package** reads `docs/COURSE_PACKAGE_SPEC.md`
from this repo — copy it standalone only if you keep the repo around (or just
install all 8 with `install.sh`).

**All 8 + Codex playbook** (auto-detects Claude Code / OpenCode skill dirs):
```bash
git clone https://github.com/ethanhanguyen/agent-teaching-skills.git
cd agent-teaching-skills && ./scripts/install.sh
```

**Start a training project for any topic:**
```bash
./scripts/scaffold.sh ~/my-topic-training "My Topic"
# fill ~/my-topic-training/00_MASTER_PLAN.md — it's the contract: the diagnosis
# derives the BUILD SPEC (days→depth, layers on/off), and the CANON section
# (glossary, numbers, module IDs) keeps every layer coherent — then build layers
```

**The destination profile** (BUILD SPEC rows `Destination` / `Approvals`,
default `personal` / `interactive`): a `personal` build is self-consumed
locally — packaging is optional and `make all` closes out with PDF exports
(skipped gracefully when Chrome is missing). A `publish` build must cross a
validation boundary — packaging + `scripts/publish_preflight.py` are part of
done, PDF exports default off (the platform derives them), and the publish
conventions apply (stable concept/module IDs, typed drill items).
`--approvals design-gate` marks a headless build (the platform's build
runner): sign-offs resolve from recorded approvals and the agent never blocks
on a question. Revising an already-published course is its own route — see
**creating-training-materials → references/REVISION.md** (immutable IDs,
version bump + lineage, `scripts/revision_check.py`).

Then, in an agent session: *"create training materials for \<topic\>"* — the
orchestrator skill runs the phases: **Diagnose → Design → Build → Verify → Drill.**

## Keeping projects fresh

Projects are standalone folders whose repo-owned copies (scripts, Makefile)
drift as this repo moves. **`skills.lock`** (written by `scaffold.sh`) records
what was installed; **`scripts/doctor.sh <project> [--fix]`** reconciles old
projects against repo HEAD — refreshes unmodified copies, never clobbers
user-modified ones (`.new` siblings instead), backfills missing scaffold
pieces, and prints a regeneration checklist. Details:
**[docs/UPGRADING.md](docs/UPGRADING.md)**.

## Repo boundary

This repo owns **build + export** only: training project → layers → verify →
portable Course Package. The package format is **consumer-agnostic** — a
learning platform, a static viewer, another agent, or an archive. It knows
nothing about who consumes packages; consumer concerns (serving, learner
state, rendering, payments) live elsewhere.

## Exporting a Course Package

Finished projects ship as a **Course Package** — one canonical, portable
artifact: `manifest.json` (CANON, concept graph, drill bank, asset index with
sha256), Opus audio + transcripts, drills as JSON, QA receipts. Spec:
**[docs/COURSE_PACKAGE_SPEC.md](docs/COURSE_PACKAGE_SPEC.md)**. Run
`make package` in a scaffolded project (or the **packaging-training-package**
skill) to assemble + validate it.

One consumer of this format is
[agent-teaching-platform](https://github.com/ethanhanguyen/agent-teaching-platform)
(creator Studio, learner PWA, publish pipeline) — its docs live there. The
package spec above is the only coupling between the two repos.

## Requirements

- An agent harness that loads skills (Claude Code / OpenCode; Codex via the
  generated prompt file from `install.sh`)
- For labs: Python 3.10+, [uv](https://docs.astral.sh/uv/), any OpenAI-compatible
  API key (labs include a stub mode that works without one)
- For slides: Node 18+. For audio: `ffmpeg` + `whisper.cpp` (TTS models download
  on first run)

## Provenance & license

Every pattern here came from a real training build — including what broke.
MIT. Contributions need provenance: patterns from real builds, gotchas with
reproductions.
