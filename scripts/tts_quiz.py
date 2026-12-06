#!/usr/bin/env python3
"""tts_quiz.py — compile the audible recall quiz FROM the drill bank (spec v1.1 §6).

The drill bank is the single source ("never author content twice" made
mechanical): question verbatim → fixed silence gap → compressed answer
assembled from the item's answer fields (thesis + number + mechanism).

Per-sentence synthesis doubles as the transcript: sentence timings accumulate
during synthesis — exact, no forced alignment. Output per module (next to the
audio, same stem — the exporter picks these up verbatim):

    audio/mp3/<module>_quiz.wav
    audio/mp3/<module>_quiz.transcript.json   # {segments: [{start_s,end_s,text}]}
    audio/mp3/<module>_quiz.chapters.json     # {segments: [{offset_s,title}]}

Usage:
  uv run --with kokoro-onnx --with soundfile --with espeakng-loader \
    --with phonemizer-fork python3 scripts/tts_quiz.py <project-dir> \
    [--module M02] [--voice af_heart] [--gap 6.0] [--speed 1.0]

Models: audio/models/kokoro-v1.0.onnx + audio/models/voices.bin
(310 MB ONNX — download once per project; see producing-training-audio).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import wave
from pathlib import Path

SAMPLE_RATE = 24000
QUIZ_STEM_SUFFIX = "_quiz"

# symbol → spoken-word normalization (the audio skill's rule: symbols become
# spoken words, never facts into new numbers). Extend per project as needed.
DEFAULT_NORMALIZE = {
    "→": " leads to ", "⇒": " leads to ", "×": " times ", "≤": " at most ",
    "≥": " at least ", "≈": " about ", "≠": " not equal to ", "%": " percent ",
    "&": " and ", "+": " plus ", "$": " dollars ", "°C": " degrees celsius ",
    "e.g.": "for example", "i.e.": "that is", "vs": "versus",
}


def normalize(text: str) -> str:
    out = text
    for sym, spoken in DEFAULT_NORMALIZE.items():
        out = out.replace(sym, spoken)
    out = re.sub(r"\b(\d+(?:\.\d+)?)x\b", r"\1 times", out)      # 10x → ten times
    out = re.sub(r"\bp(\d{2})\b", r"p \1", out)                  # p95 → p 95
    return re.sub(r"\s{2,}", " ", out).strip()


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?;:])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def compressed_answer(ans: dict) -> str:
    """The quiz is the poke, not the lecture: thesis + one number + mechanism."""
    bits = [(ans.get("thesis") or "").strip()]
    if ans.get("number"):
        bits.append(f"The number: {ans['number']}.")
    if ans.get("mechanism"):
        mech = (ans.get("mechanism") or "").strip()
        bits.append(mech[0].upper() + mech[1:] if mech else mech)
    return " ".join(b for b in bits if b)


def load_bank(project: Path) -> dict:
    path = project / "drills" / "drill_bank.json"
    if not path.exists():
        sys.exit(f"error: no drill bank at {path} — the quiz is derived from it")
    return json.loads(path.read_text(encoding="utf-8"))


def select_items(items: list[dict], module: str | None = None
                 ) -> tuple[dict[str, list[dict]], int]:
    """Group speakable items by module. Attachment drills (code_review/sketch —
    the visual/performance variants, spec v1.1) are EXCLUDED: 'review this
    snippet' spoken into a microphone with no snippet is a broken quiz.
    Returns (by_module, excluded_count)."""
    by_module: dict[str, list[dict]] = {}
    excluded = 0
    for it in items:
        if it.get("attachment") or it.get("type") in ("code_review", "sketch"):
            excluded += 1
            continue
        if (it.get("question") or "").strip() and (it.get("answer") or {}).get("thesis"):
            by_module.setdefault(it.get("module") or "M00", []).append(it)
    if module:
        keep = by_module.get(module) or []
        excluded += sum(len(v) for k, v in by_module.items() if k != module)
        by_module = {module: keep} if keep else {}
    return by_module, excluded


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project", type=Path)
    ap.add_argument("--module", help="one module (e.g. M02); default: every module in the bank")
    ap.add_argument("--voice", default="af_heart")
    ap.add_argument("--gap", type=float, default=6.0, help="recall gap seconds (5–7 s per the skill)")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--model", type=Path, default=None)
    ap.add_argument("--voices", type=Path, default=None)
    args = ap.parse_args()
    project = args.project.resolve()

    try:
        from kokoro_onnx import Kokoro
    except ImportError:
        sys.exit("error: kokoro-onnx not installed — run via `uv run --with "
                 "kokoro-onnx --with soundfile --with espeakng-loader "
                 "--with phonemizer-fork python3 scripts/tts_quiz.py ...`")
    import numpy as np
    import soundfile as sf  # noqa: F401  (kokoro-onnx needs it; used via Kokoro)

    model = args.model or project / "audio" / "models" / "kokoro-v1.0.onnx"
    voices = args.voices or project / "audio" / "models" / "voices.bin"
    if not (model.exists() and voices.exists()):
        sys.exit(f"error: TTS models missing ({model}, {voices}) — download the "
                 "310 MB ONNX bundle once per project (producing-training-audio)")

    bank = load_bank(project)
    by_module, excluded = select_items(bank.get("items") or [], args.module)
    if not by_module:
        sys.exit("error: no speakable drill items (question + thesis, no "
                 "attachment) found" + (f" in {args.module}" if args.module else ""))
    if excluded:
        print(f"note: {excluded} attachment drill(s) (code_review/sketch) "
              "excluded — visual/performance drills don't compile to audio")

    kokoro = Kokoro(str(model), str(voices))
    gap_samples = int(args.gap * SAMPLE_RATE)
    out_dir = project / "audio" / "mp3"
    out_dir.mkdir(parents=True, exist_ok=True)

    for module, mod_items in sorted(by_module.items()):
        stem = f"{module.lower()}{QUIZ_STEM_SUFFIX}"
        segments: list[dict] = []      # transcript (sentence-level)
        chapters: list[dict] = []      # per-question scrub landmarks
        t = 0.0                        # cursor, seconds

        def say(text: str, kind: str = "speech") -> None:
            nonlocal t
            for sent in split_sentences(normalize(text)) or [normalize(text)]:
                samples, _ = kokoro.create(sent, voice=args.voice, speed=args.speed)
                dur = len(samples) / SAMPLE_RATE
                segments.append({"start_s": round(t, 3), "end_s": round(t + dur, 3),
                                 "text": sent})
                _collect(np.asarray(samples, dtype=np.float32))
                t += dur

        chunks: list = []

        def _collect(samples) -> None:
            chunks.append(samples)

        lead = f"Recall quiz, module {module}. {len(mod_items)} questions. " \
               f"After each question you get {int(args.gap)} seconds — answer out loud."
        chapters.append({"offset_s": 0.0, "title": f"{module} recall quiz"})
        say(lead)

        for i, it in enumerate(mod_items, 1):
            chapters.append({"offset_s": round(t, 3),
                             "title": f"Q{i} {it.get('concept') or it.get('id', '')}"})
            say(f"Question {i}. {it['question']}")
            t += args.gap
            chunks.append(np.zeros(gap_samples, dtype=np.float32))  # TTS can't make silence
            say(f"Answer. {compressed_answer(it['answer'])}")
            chunks.append(np.zeros(int(0.8 * SAMPLE_RATE), dtype=np.float32))
            t += 0.8

        audio = np.concatenate(chunks) if chunks else np.zeros(0, dtype=np.float32)
        wav = out_dir / f"{stem}.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SAMPLE_RATE)
            w.writeframes((np.clip(audio, -1.0, 1.0) * 32767).astype(np.int16).tobytes())
        (out_dir / f"{stem}.transcript.json").write_text(
            json.dumps({"segments": segments}, ensure_ascii=False, indent=1), encoding="utf-8")
        (out_dir / f"{stem}.chapters.json").write_text(
            json.dumps({"segments": chapters}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{stem}.wav: {len(mod_items)} questions, {t / 60:.1f} min, "
              f"{len(segments)} transcript segments")

    print("\nNext: make package (the exporter transcodes wav → Opus 32 kbps mono "
          "and indexes transcript + chapters).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
