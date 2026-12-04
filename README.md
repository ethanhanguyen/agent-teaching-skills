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
quick-ref) where understanding is built before it's compressed, and **every claim
is executed before it ships**.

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
| **[creating-training-figures](skills/creating-training-figures/)** | figures generated from real experiment data; one "killer failure figure" per module |
| **[building-training-slides](skills/building-training-slides/)** | Slidev drill decks (question → commit → reveal), reliable PDF export |
| **[producing-training-audio](skills/producing-training-audio/)** | speech-native narrated lessons, an audible recall quiz (weakest-first daily mix), and a record→transcribe→score drill loop |
| **[running-training-drills](skills/running-training-drills/)** | reconstruction drills, daily retention ritual, hostile cascades, learner-authored cards, night-before one-pager, mock-examiner prompts |
| **[packaging-training-package](skills/packaging-training-package/)** | publishing: assemble + validate the Course Package (`manifest.json`, content-addressed assets, Opus audio, drill bank) for the learning platform |

## Install

**One skill** (they're self-contained — copy the folder):
```bash
git clone https://github.com/ethanhanguyen/agent-teaching-skills.git
mkdir -p ~/.claude/skills
cp -R agent-teaching-skills/skills/creating-training-materials ~/.claude/skills/
```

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

Then, in an agent session: *"create training materials for \<topic\>"* — the
orchestrator skill runs the phases: **Diagnose → Design → Build → Verify → Drill.**

## Publishing to the platform

Finished projects ship as a **Course Package** — one canonical artifact the
learning platform ingests: `manifest.json` (CANON, concept graph, drill bank,
asset index with sha256), Opus audio + transcripts, drills as JSON, QA
receipts. Spec: **[docs/COURSE_PACKAGE_SPEC.md](docs/COURSE_PACKAGE_SPEC.md)**.
Run `make package` in a scaffolded project (or the
**packaging-training-package** skill) to assemble + validate it.

The platform itself lives in a separate repo:
[agent-teaching-platform](https://github.com/ethanhanguyen/agent-teaching-platform)
(creator Studio, learner PWA, publish pipeline). This repo stays
skills-only — the package spec above is the only coupling between the two.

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
