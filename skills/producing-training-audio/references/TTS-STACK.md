# TTS/STT stack, sound design, mastering — reference

Loaded on demand: stack selection, the voice sample gate, or sound-design setup.
The audio SKILL.md's pipeline + QA rules do not depend on this file.

## TTS stack (local, open source, verified on macOS; re-checked Dec 2026)

| Choice | Stack | Notes |
|---|---|---|
| Quality | **Kokoro** (82M, Apache-2.0 code+weights) via `kokoro-onnx` (0.6.x) + `soundfile` + `espeakng-loader` + `phonemizer-fork` (uv `--with`) | Still the top open model (TTS Arena). Models: **fp16 (`kokoro-v1.0.onnx` 164 MB, spectral corr 0.999 vs fp32) is the default** — it halves first-run download for no audible cost; fp32 (326 MB) only when a pipeline demands it; int8 (114 MB, 0.916) is a last resort |
| Multilingual | `kokoro-v1.1-zh.onnx` + `misaki[zh]` (Chinese+English); `misaki.espeak` G2P for fr/es/it/pt/hi on v1.0 | Pick model + voices from the manifest's `language` field; non-English voices need a listening sample gate of their own |
| Fallback | Piper (`piper-tts`) → macOS `say` premium voices | Piper = fast/robotic; **note:** the maintained fork (`OHF-Voice/piper1-gpl`) is GPL-3.0 — the archived `rhasspy/piper` was MIT. `say` = decent, zero-install |
| Avoid | Chatterbox (retired/archived Aug 2026), XTTS-v2 (CPML non-commercial), F5-TTS weights (CC-BY-NC) | Nothing non-commercial or unmaintained rides in a shipped package |
| GPU-optional upgrade | **Dia2** (Nari Labs, Apache-2.0): dialogue-native two-speaker + word timestamps | English-only, ~2 min/generation, CUDA-first. The premium option for the two-voice default; per-line Kokoro stays the default (deterministic, exact per-sentence timings, consistent voices) |
| Hosted/cloud builds | same Kokoro ONNX on CPU containers (~3× real-time; RTF ≈ 0.3 measured) | no GPU needed for narration-scale audio; the container needs the `espeak-ng` system library (phonemizer dep); LLM-authored scripts stay workspace-side, synthesis is a compile step |
| STT | `whisper.cpp` (`whisper-cli` + ggml model) | local, free, fast on Apple Silicon; multilingual + robust; now ships **built-in Silero VAD** (`download-vad-model.sh` + `--vad`) |
| STT (optional engine) | **Parakeet TDT 0.6B** v2 (EN, 6.05 % WER vs whisper large-v3 7.44 %) / v3 (25 European langs) via `sherpa-onnx` (CPU) or FluidAudio (Apple ANE, ~20× RT) | ~640 MB INT8; ideal for the drill loop's clean single-speaker mic audio; opt-in `--engine`, whisper.cpp stays the default |
| Glue | `ffmpeg` / `ffprobe` | durations, decode checks, mp3 conversion, loudness, Opus |

**Sample gate before batch:** render ONE test paragraph in 3–4 voices, have the
learner pick, then batch — full procedure in the audio SKILL.md's sample gate.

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
