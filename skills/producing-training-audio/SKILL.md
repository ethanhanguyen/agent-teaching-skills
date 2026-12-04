---
name: producing-training-audio
description: Use when creating audio versions of training material, narrated lessons, podcasts, or a practice/drill loop with transcription and scoring. Triggers on "make audio/narration/MP3/podcast", "read this to me", "I want to listen on my commute", or when generated audio sounds robotic, mangles symbols, or reads like text instead of speech.
---

# Producing Training Audio

## Overview

Audio trains a different muscle than reading — usually the *performance* muscle
(speaking under pressure) or the passive-review muscle (commute listening). Core
principle: **audio must be authored as speech, not converted from text.**

## Source contract

Audio scripts are **derived from the module's chapter**, re-authored as speech —
never from memory, never TTS'd prose. Read the master plan's **CANON** +
**BUILD SPEC** first (audio ON? one file per module? target duration?). Spoken
numbers are canon numbers verbatim — the normalization layer converts *symbols*
to spoken words, never *facts* to new numbers. Cite the module ID in the script
header. Layer OFF means no narrated lessons, no recall quiz, no drill loop.

## The three audio products

1. **Narrated lessons** — commute review. One file per module (~4–6 min).
2. **The recall quiz** — active retrieval, commute-compatible. Questions verbatim
   from the drill deck → timed silence → compressed answer. One file per module
   + a shuffled daily mix ordered weakest-first from the drill CSV log.
3. **The drill loop** — record → transcribe → score → critique → re-record.
   Highest value-per-line in the whole system: it trains the actual performance.

## Speech-native scripting (the content rule)

Do NOT TTS your markdown. Write a script per module (~700 words) that is *heard*:
- Cold open with the real scenario/question ("Question eight: traffic goes ten-x…")
- One idea per sentence; signposting ("here's the part everyone gets wrong…")
- No tables, no bullets, no symbols; key terms repeated deliberately
- Ends with the trap question + its one-sentence answer
- **Normalization layer before TTS** (symbol → spoken-word map): `→`→"leads to",
  `10x`→"ten times", `hit@k`→"hit at K", `$4.5k`→"four and a half thousand dollars",
  `p95`→"p ninety five", `SIGKILL`→"sig kill". This is the difference between
  a podcast and a robot reading fragments.

## The recall quiz (retrieval practice, audible)

Built FROM the drill deck — its layer-1 questions verbatim, never re-authored
(see running-training-drills). Format per item:

```
question verbatim → 5–7 s silence → compressed answer (~30–45 s:
thesis + one number + ends on mechanism) → next
```

- **TTS can't make silence** — insert it as zeros during the same per-sentence
  gap assembly you already do. Fixed, even gaps; the learner times their recall
  against them.
- Answers in the quiz are the *compressed* form — the full ≤90 s answer lives in
  the deck/slides reveal. The quiz is the poke, not the lecture.
- **Question types, ranked by how hard they burn** (the testing effect favors
  production over recognition — always):
  1. Free recall — "explain X from scratch"
  2. Mechanism-why — "why does Y happen, not just what it is"
  3. Scenario application — "traffic goes ten-x — what breaks first?"
  4. Contrast pairs — "X vs Y — when does each win?"
  5. Misconception trap — "here's a claim; it's wrong; correct it"
  6. Number + meaning — "the number, what it measures, when it flips"
- **Banned:** yes/no, multiple choice, bare definitions, and leading questions
  that cue the answer ("which layer handles…?"). They test recognition — the
  exact failure the drill layer exists to prevent.
- **The daily mix** is shuffled and weakest-first (drill CSV log), one file,
  regenerated whenever the log changes materially. This is step 1 of the daily
  ritual made portable.

## TTS stack (local, open source, verified on macOS)

| Choice | Stack | Notes |
|---|---|---|
| Quality | **Kokoro** via `kokoro-onnx` + `soundfile` + `espeakng-loader` + `phonemizer-fork` (uv `--with`) | 310 MB ONNX model; near-commercial voice; multiple voices |
| Fallback | Piper (`piper-tts`) → macOS `say` premium voices | Piper = fast/robotic; `say` = decent, zero-install |
| STT | `whisper.cpp` (`whisper-cli` + ggml model) | local, free, fast on Apple Silicon |
| Glue | `ffmpeg` / `ffprobe` | durations, decode checks, mp3 conversion |

**Sample gate before batch:** render ONE test paragraph in 3–4 voices
(Kokoro voice A / voice B / Piper / `say`), have the learner pick, *then* batch.
Mass-generating with an unapproved voice wastes a full regeneration cycle.

## Pipeline mechanics that prevent the classic failures

- Assemble per-sentence audio with small gaps (numpy concatenate), bigger pauses
  between sections/paragraphs — flat TTS pacing is the #1 quality complaint
- **Every subprocess argument is a string** (`"-qscale:a", "4"` not `4`) — int args
  crash *after* the long synthesis finishes
- `sys.path.insert` needs `str(Path)` — `PosixPath` objects silently break imports
- **Chunk long synthesis**: one module per background job (jobs >5–10 min get killed
  mid-write); verify outputs after each (size + `ffprobe` duration + decode check)
- Two-voice dialogue: alternate voices per line with gaps → instant mock-interview audio
- Keep scripts as source of truth (`scripts/*.md`); MP3s are build artifacts

## The drill loop (STT → objective scoring → critique)

```
record (any mic) → ffmpeg resample → whisper-cli transcribe →
metrics: duration, words, WPM (target ~150), filler-word count →
append CSV log → print a fixed-rubric critique prompt for the AI session
```

Rubric: thesis-first · ≤90 s · one real number · one volunteered caveat · ends on a
mechanism · filler quotes · one hostile follow-up question. Objective numbers first
(duration/WPM/fillers), subjective grading second.

**Teach-back variant** (same loop, different stimulus): *"Explain this module to
a naive listener, 90 seconds, from memory."* Scored by the identical rubric —
the naive listener is the point: it forces mechanism over jargon. Cheapest
high-value exercise in the system; zero new infrastructure.

## Common mistakes

| Mistake | Fix |
|---|---|
| TTS-ing markdown with symbols/tables | Write speech-native scripts + normalization layer |
| Flat robotic pacing | Per-sentence synthesis with gaps; pick a quality voice via sample gate |
| Batch generation before voice sign-off | One sample, learner picks, then batch |
| Long TTS jobs in one process | One module per job; verify after each; string-only args |
| No integrity check | `ffprobe` duration + `ffmpeg -f null` decode check per file |
| Recall quiz with no recall gap (TTS "ate" the pause) | Insert zero-silence during gap assembly; fixed, even gaps |
