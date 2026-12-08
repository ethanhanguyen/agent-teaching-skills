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
never from memory, never TTS'd prose. Read the module's **brief**
(`briefs/<MODULE>.md`) first (CANON terms/numbers verbatim, story IDs,
BUILD SPEC rows: audio ON? one file per module? target duration?); when
re-authoring needs the chapter's prose, read the **specific sections** —
§5 worked example and §6 failure stories — not the whole file. Honor
the BUILD SPEC's Destination row: `publish` builds emit Opus derivatives +
transcripts to the packaging skill's contract; `personal` builds skip the
publish gates. Spoken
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

Do NOT TTS your markdown. Write a script per module (~700 words) that is *heard*.
The episode skeleton is stolen from the craft that keeps the biggest podcasts
sticky (Rogan's authenticity, The Daily's two voices, Serial's open loops, Ira
Glass's anecdote→reflection, the peak-end rule):

1. **Cold open with stakes** — the real scenario/question verbatim + what failure
   costs. Never open with a definition. ("Question eight: traffic goes ten-x.
   Miss this and everything behind it stalls…")
2. **Open loop** — plant the module's core question and explicitly promise the
   payoff ("hold this question — by the end you'll know why X fails"). An
   unanswered question is what pulls a listener through the slow middle
   (Zeigarnik effect); answering too early is why lectures lose the ear.
3. **2–3 blocks of anecdote → mechanism → reflection.** Each block opens from
   the CANON story bank — war stories told first-person, not "an example:" —
   teaches one mechanism, and **ends with a moment of reflection**: one sentence
   tying the mechanism back to the performance moment. One idea per sentence;
   signposting ("here's the part everyone gets wrong…"). No tables, no bullets,
   no symbols; key terms repeated deliberately.
4. **Payoff** — answer the open loop explicitly, with the canon number.
5. **Peak-end close** — the keystone sentence verbatim + the trap question + its
   one-sentence answer + a one-line tease of the next module's real question
   (the Serial cliffhanger — it matches the chapter's spiral bridge). Listeners
   remember the emotional peak and the ending; design the ending, never fade out.

- **Normalization layer before TTS** (symbol → spoken-word map): `→`→"leads to",
  `10x`→"ten times", `hit@k`→"hit at K", `$4.5k`→"four and a half thousand dollars",
  `p95`→"p ninety five", `SIGKILL`→"sig kill". This is the difference between
  a podcast and a robot reading fragments.

## The podcast contract (what keeps people tuning in)

| Podcast trick (where it's proven) | Rule here |
|---|---|
| Parasocial intimacy — direct address, self-disclosure, one familiar voice (every top-10 show; parasocial strength tracks hours listened) | Speak to "you"; first-person stories; **one consistent voice across the whole series** |
| Two voices beat one (The Daily — top-3 podcast in 2026) | **Two-voice dialogue is the DEFAULT** for narrated lessons: the naive host voices the learner's actual confusion, the expert answers. The `make_dialogue` machinery already exists |
| Habit loop — same day, same segments, tied to the commute (Huberman, Crime Junkie; irregular schedules are a leading churn cause) | **Consistency contract**: same opening formula, same segment order, same sign-off across every module. The commute becomes a ritual, not a random file |
| Attention resets every ~5–7 min (attention-arc research) | Every 4–6 min: a bigger gap + keystone re-anchor ("here's the one sentence so far: …") |
| Length discipline (Ira Glass: if it's boring, it's gone) | End when the point is made. Kill any block you'd skip while listening — boring is a bug, not a style |

Also emit a **chapters/timestamps file** per mp3 (segment names + offsets) —
scrubbing matters once files pass a few minutes. Fixed paths (the Course
Package exporter picks these up verbatim): `audio/<name>.transcript.json`
(sentence-level `{segments:[{start_s,end_s,text}]}`) and
`audio/<name>.chapters.json` (`{segments:[{offset_s,title}]}`), next to the
audio file, same stem.

## Hook engineering (what keeps the ear)

The first 30 s decide — podcasts lose 20–35 % of listeners inside the first
minute. The cold open above is the skeleton; these are the archetypes that fill
it and the discipline that keeps them honest:

- **Five hook archetypes** (pick one per episode, rotate across the series):
  *curiosity gap* (withhold one specific fact), *bold claim* (falsifiable,
  anti-conventional-wisdom), *relatable pain* ("you've debugged this at 2 a.m."),
  *pattern interrupt*, *open loop* (start the story, defer the resolution).
- **Payoff-first discipline:** write the payoff before the hook, then open the
  *smallest honest gap* that points at it. If you can't state what the listener
  will know by the end, it's bait — and listeners feel bait. A curiosity gap is
  a debt; open only loops you pay back in the same episode.
- **Nested loops:** before you close one question, raise the next — there is
  always an open question. Each anecdote block closes its own loop and opens
  the next one; the chapter's spiral bridge (close) is the outermost loop.
- **Kokoro reads punctuation, nothing else.** No SSML, no `[happy]` tags, no
  ALL-CAPS emphasis — prosody comes from punctuation, voice choice, and
  `speed`. Write delivery into the text: em-dashes for hesitations, short
  sentences for punch, ellipses before a cliffhanger beat, one-word sentences
  for the reveal.

## Restrained sound design (production value without gimmicks)

Optional, but the same consistency contract as the voice:

- **Three brand cues, picked once at the sample gate:** a CC0 intro stinger
  (3–5 s), a short transition cue between segments, an outro sign-off cue —
  reused identically across every module. Sources: Pixabay (no attribution
  needed), Freesound **filtered to CC0** (licenses vary *per sound* — check
  each; a CC-BY-NC clip inside a shipped package is a license bug), Mixkit.
  Store in `audio/brand/`, note the source URL next to each file.
- **Music never under teaching speech.** A continuous bed competes with the
  mechanism being learned — cues live at bookends and segment breaks only.
  Ducking (`ffmpeg sidechaincompress`) exists for the rare justified bed, not
  for narration.
- **Non-verbal beats** (laughs, sighs): Kokoro can't synthesize them — cut them
  from the script, or insert a CC0 clip at a marked `sfx:laugh` point during
  assembly (clip + gap). Dia2 generates them natively if a GPU build justifies
  it.
- **Signature voice:** blend two Kokoro style vectors (weighted average, e.g.
  `af_bella:60,af_sky:40`) for a voice nobody else ships. Host and expert get
  different blends of the same family — "two voices, one show."
- **Master chain per finished file** (light touch — TTS is already clean):
  `ffmpeg -af "highpass=f=80,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=-1.5dB" -ar 24000 out.opus`
  loudnorm upsamples internally — **pin the output rate** (`-ar 24000`). On
  gap-structured audio (the quiz's recall silences) use two-pass/linear mode:
  single-pass dynamic mode pumps gain around long silences. Skip loudnorm on
  quiz audio compiled by `tts_quiz.py` — same model + same voice is already
  level-consistent by construction.

## Episode QA (listen-level, before the sample gate ships)

- **Open-loop check:** the question planted in the first 30 s is answered before
  the close — check the script, then the audio
- **Peak-end check:** the last 30 s contains the keystone sentence verbatim; an
  ending that trails off gets rewritten
- **Boredom kill rule:** any block you'd skip while listening gets cut
- **Reset check:** no stretch >6 min without a keystone re-anchor or segment break

## The recall quiz (retrieval practice, audible)

Built FROM the drill bank — spec v1.1 makes this mechanical: the quiz audio is
**compiled from `drill_bank.json`**, never hand-authored (the bank is the
single source; drift is impossible by construction). `scripts/tts_quiz.py`
does the compile: question verbatim → fixed 5–7 s silence → compressed answer
assembled from the item's `answer` fields (thesis + number + mechanism):

```
question verbatim → 5–7 s silence → compressed answer (~30–45 s:
thesis + one number + ends on mechanism) → next
```

- **Per-sentence synthesis doubles as the transcript** — sentence timings
  accumulate during synthesis, so `audio/<stem>.transcript.json` is exact with
  no forced-alignment step; the per-question offsets land in
  `audio/<stem>.chapters.json` as scrub landmarks.
- **Attachment drills don't compile** — `code_review`/`sketch` items are
  visual/performance drills; `tts_quiz.py` excludes them (a snippet can't be
  spoken) and says so in its output.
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
  ritual made portable. Locally this mix is a study-loop artifact you compile;
  in a shipped package the **consumer** recompiles the daily mix from the drill
  bank + the learner's own ledger state — a static pre-rendered mix is a
  convenience, never the mechanism (spec §6).

## TTS stack (local, open source, verified on macOS; re-checked Dec 2026)

| Choice | Stack | Notes |
|---|---|---|
| Quality | **Kokoro** (82M, Apache-2.0 code+weights) via `kokoro-onnx` (0.6.x) + `soundfile` + `espeakng-loader` + `phonemizer-fork` (uv `--with`) | Still the top open model (TTS Arena). Models: `kokoro-v1.0.onnx` 326 MB — or **fp16 (164 MB, spectral corr 0.999 vs fp32)** when download time matters; int8 (114 MB, 0.916) is a last resort |
| Multilingual | `kokoro-v1.1-zh.onnx` + `misaki[zh]` (Chinese+English); `misaki.espeak` G2P for fr/es/it/pt/hi on v1.0 | Pick model + voices from the manifest's `language` field; non-English voices need a listening sample gate of their own |
| Fallback | Piper (`piper-tts`) → macOS `say` premium voices | Piper = fast/robotic; **note:** the maintained fork (`OHF-Voice/piper1-gpl`) is GPL-3.0 — the archived `rhasspy/piper` was MIT. `say` = decent, zero-install |
| Avoid | Chatterbox (retired/archived Aug 2026), XTTS-v2 (CPML non-commercial), F5-TTS weights (CC-BY-NC) | Nothing non-commercial or unmaintained rides in a shipped package |
| GPU-optional upgrade | **Dia2** (Nari Labs, Apache-2.0): dialogue-native two-speaker + word timestamps | English-only, ~2 min/generation, CUDA-first. The premium option for the two-voice default; per-line Kokoro stays the default (deterministic, exact per-sentence timings, consistent voices) |
| Hosted/cloud builds | same Kokoro ONNX on CPU containers (~3× real-time; RTF ≈ 0.3 measured) | no GPU needed for narration-scale audio; the container needs the `espeak-ng` system library (phonemizer dep); LLM-authored scripts stay workspace-side, synthesis is a compile step |
| STT | `whisper.cpp` (`whisper-cli` + ggml model) | local, free, fast on Apple Silicon; multilingual + robust; now ships **built-in Silero VAD** (`download-vad-model.sh` + `--vad`) |
| STT (optional engine) | **Parakeet TDT 0.6B** v2 (EN, 6.05 % WER vs whisper large-v3 7.44 %) / v3 (25 European langs) via `sherpa-onnx` (CPU) or FluidAudio (Apple ANE, ~20× RT) | ~640 MB INT8; ideal for the drill loop's clean single-speaker mic audio; opt-in `--engine`, whisper.cpp stays the default |
| Glue | `ffmpeg` / `ffprobe` | durations, decode checks, mp3 conversion, loudness, Opus |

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
- Two-voice dialogue (the DEFAULT lesson format — see the podcast contract):
  alternate voices per line with gaps; naive host = learner's inner voice
- Keep scripts as source of truth (`scripts/*.md`); MP3s are build artifacts

## The drill loop (STT → objective scoring → critique)

```
record (any mic) → ffmpeg resample → [DeepFilterNet3 denoise — optional,
  noisy rooms] → Silero VAD trim (dead air gone first) →
whisper-cli transcribe →
metrics: duration, words, WPM (target ~150), filler-word count →
append CSV log → print a fixed-rubric critique prompt for the AI session
```

Preprocessing rules:

- **VAD-trim before metrics.** Dead air inflates duration and deflates WPM —
  the numbers lie about the performance. whisper.cpp ships Silero VAD
  (`--vad`); the standalone Silero ONNX (~2 MB, MIT) covers the metric path.
- **DeepFilterNet3 denoise (MIT/Apache-2.0, RTF ≈ 0.19 on CPU)** for noisy-room
  recordings: cleaner playback of the learner's own attempts (less cringe on
  re-listen → more re-records) *and* better transcription accuracy. RNNoise
  (BSD) is the lightweight fallback.

Rubric: thesis-first · ≤90 s · one real number · one volunteered caveat · ends on a
mechanism · filler quotes · one hostile follow-up question. Objective numbers first
(duration/WPM/fillers), subjective grading second.

**Teach-back variant** (same loop, different stimulus): *"Explain this module to
a naive listener, 90 seconds, from memory."* Scored by the identical rubric —
the naive listener is the point: it forces mechanism over jargon. Cheapest
high-value exercise in the system; zero new infrastructure.

## Interaction contract (non-deadlock)

This skill runs inside the orchestrator's Interaction contract
(creating-training-materials): never block on a question no human can answer —
resolve from the master plan + BUILD SPEC, record the decision in the build
report. With `approvals: design-gate`, every "learner picks / sign-off" step
becomes the recorded-candidate pattern: produce ONE sample, record its path in
the build report, continue.

## Common mistakes

| Mistake | Fix |
|---|---|
| TTS-ing markdown with symbols/tables | Write speech-native scripts + normalization layer |
| Flat robotic pacing | Per-sentence synthesis with gaps; pick a quality voice via sample gate |
| Batch generation before voice sign-off | One sample, learner picks, then batch. Headless (`design-gate`): produce ONE sample, record its path as the sign-off candidate in the build report, then batch — the review gate signs off after the build |
| Long TTS jobs in one process | One module per job; verify after each; string-only args |
| No integrity check | `ffprobe` duration + `ffmpeg -f null` decode check per file |
| Recall quiz with no recall gap (TTS "ate" the pause) | Insert zero-silence during gap assembly; fixed, even gaps |
| Answers the core question in the first minute, then loses the ear | Open loop: plant the question, promise the payoff, pay off at the end |
| Every module's intro/outro sounds different | Consistency contract: same formula, segment order, sign-off — ritual beats novelty |
| Ends with a whimper ("…so yeah, that's it") | Peak-end: last 30 s = keystone verbatim + next-module tease |
| Definitions first, stakes never | Cold open leads with the failure's cost; definitions come after the listener cares |
| SSML/emotion tags in the script (`<break>`, `[happy]`) | Kokoro reads punctuation only — write prosody into the punctuation, or insert a CC0 `sfx:` clip at compile |
| Music bed under narration "for polish" | Bookends + segment breaks only — a bed under teaching speech fights the mechanism being learned |
| WPM/duration computed on the raw recording | VAD-trim dead air first, else the metrics lie about the performance |
