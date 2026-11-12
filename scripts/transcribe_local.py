#!/usr/bin/env python3
"""Local, free drop-in replacement for video-use's ElevenLabs Scribe transcription.

ASR text: whisper.cpp large-v3-turbo (Metal, sequential decoding). Word timing:
WhisperX wav2vec2 forced alignment. Plus:
  - a filler-rich initial prompt, so Whisper keeps "eh / este / o sea / mmm"
    verbatim instead of normalizing them away;
  - a coverage check: stretches of speech with no aligned words (Whisper
    sometimes ends a 30s window early and silently drops sentences) are
    re-transcribed on their own and merged back in;
  - a voiced-region repair pass: low-confidence words that the aligner parked in
    silence (typical for fillers) are snapped to the unclaimed voiced blob
    between their neighbours, and leftover voiced blobs with no word become
    "(sonido?)" audio events — likely dropped fillers / hesitations to review.

Writes Scribe-shaped JSON ({"words": [{text,start,end,type,speaker_id}]}) to
<edit_dir>/transcripts/<stem>.json, so pack_transcripts.py, timeline_view.py,
render.py and scripts/edl_to_words.py work unchanged. Cached per source.

Run with the studio's STT venv:
    tools/stt/.venv/bin/python scripts/transcribe_local.py projects/<n>/raw \
        --edit-dir projects/<n>/edit --language es
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import warnings
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

SR = 16000
STUDIO = Path(__file__).resolve().parent.parent
WHISPER_CPP_MODEL = STUDIO / "tools" / "models" / "ggml-large-v3-turbo-q5_0.bin"
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".mts", ".wav", ".mp3", ".m4a", ".aac", ".flac"}
FILLER_PROMPTS = {
    "es": "Eh, este... mmm, o sea, eeh, pues, bueno, ¿no? Hmm, digamos, em.",
    "en": "Um, uh... hmm, like, you know, I mean, uh, so, er.",
}
LOW_SCORE = 0.6  # below this, a word's alignment is treated as suspect


# ---------------------------------------------------------------- audio

def extract_audio(src: Path, dst: Path, audio_track: int) -> None:
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-map", f"0:a:{audio_track}",
         "-vn", "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", str(dst)],
        check=True,
    )


def load_wav(path: Path) -> np.ndarray:
    import wave
    with wave.open(str(path)) as w:
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def voiced_blobs(audio: np.ndarray, hop_s: float = 0.01, min_len: float = 0.06,
                 bridge: float = 0.08) -> list[tuple[float, float]]:
    """Energy VAD with an adaptive threshold → merged voiced intervals (seconds)."""
    hop = int(SR * hop_s)
    n = len(audio) // hop
    if n == 0:
        return []
    frames = audio[: n * hop].reshape(n, hop)
    db = 20 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-9)
    floor, peak = np.percentile(db, 10), np.percentile(db, 99)
    thr = max(floor + 0.35 * (peak - floor), peak - 40)
    on = db > thr
    blobs: list[list[float]] = []
    i = 0
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]:
                j += 1
            s, e = i * hop_s, j * hop_s
            if blobs and s - blobs[-1][1] <= bridge:
                blobs[-1][1] = e
            else:
                blobs.append([s, e])
            i = j
        else:
            i += 1
    return [(s, e) for s, e in blobs if e - s >= min_len]


# ---------------------------------------------------------------- repair

def _overlap(a0: float, a1: float, b0: float, b1: float) -> float:
    return max(0.0, min(a1, b1) - max(a0, b0))


def _norm(text: str) -> str:
    return "".join(ch for ch in text.lower() if ch.isalnum())


def fill_missing(words: list[dict], duration: float) -> None:
    """wav2vec2 can't align digits ("2,99%", "1,41"), so those words come back untimed.
    Spread each untimed run across the gap between its timed neighbours, weighted
    by character length — that gap is where the number was actually spoken."""
    i = 0
    while i < len(words):
        if words[i].get("start") is not None and words[i].get("end") is not None:
            i += 1
            continue
        j = i
        while j < len(words) and (words[j].get("start") is None or words[j].get("end") is None):
            j += 1
        lo = words[i - 1]["end"] if i else 0.0
        hi = words[j]["start"] if j < len(words) else min(duration, lo + 0.5 * (j - i))
        if hi - lo < 0.05 * (j - i):
            hi = lo + 0.05 * (j - i)
        weights = [max(1, len(w["text"])) for w in words[i:j]]
        t, total = lo, sum(weights)
        for w, wt in zip(words[i:j], weights):
            span = (hi - lo) * wt / total
            w["start"], w["end"], w["score"] = round(t, 3), round(t + span, 3), 0.0
            w["interpolated"] = True
            t += span
        i = j


def repair(words: list[dict], blobs: list[tuple[float, float]], duration: float) -> list[dict]:
    # 1. fill missing times (numbers etc.)
    fill_missing(words, duration)

    def claimed_by_others(b: tuple[float, float], skip: int) -> bool:
        cover = sum(_overlap(b[0], b[1], x["start"], x["end"]) for k, x in enumerate(words) if k != skip)
        return cover > 0.3 * (b[1] - b[0])

    # 2. relocate / snap suspect words
    for i, w in enumerate(words):
        if w.get("score", 1.0) >= LOW_SCORE or w.get("interpolated"):
            continue
        if any(ch.isdigit() for ch in w["text"]):  # multi-syllable when spoken; never shrink to one blob
            continue
        lo = words[i - 1]["end"] if i else 0.0
        hi = words[i + 1]["start"] if i + 1 < len(words) else duration
        if hi <= lo:
            continue
        window = [(max(b[0], lo), min(b[1], hi)) for b in blobs if _overlap(b[0], b[1], lo, hi) > 0.04]
        free = [b for b in window if not claimed_by_others(b, i)]
        if not free:
            continue
        best = max(free, key=lambda b: (_overlap(b[0], b[1], w["start"], w["end"]), b[1] - b[0]))
        if _overlap(best[0], best[1], w["start"], w["end"]) == 0:
            best = max(free, key=lambda b: b[1] - b[0])
        w["start"], w["end"], w["repaired"] = round(best[0], 3), round(best[1], 3), True

    # 3. unclaimed voiced blobs → possible dropped filler / hesitation
    events = []
    for b in blobs:
        if b[1] - b[0] < 0.15:
            continue
        if sum(_overlap(b[0], b[1], x["start"], x["end"]) for x in words) < 0.2 * (b[1] - b[0]):
            events.append({"text": "(sonido?)", "start": round(b[0], 3), "end": round(b[1], 3),
                           "type": "audio_event"})
    return sorted(words + events, key=lambda x: x["start"])


def to_scribe(items: list[dict], language: str) -> dict:
    out: list[dict] = []
    prev_end = None
    for it in items:
        if prev_end is not None and it["start"] > prev_end:
            out.append({"text": " ", "start": round(prev_end, 3), "end": round(it["start"], 3),
                        "type": "spacing", "speaker_id": "speaker_0"})
        entry = {"text": it["text"], "start": round(it["start"], 3), "end": round(it["end"], 3),
                 "type": it.get("type", "word"), "speaker_id": "speaker_0"}
        if "score" in it:
            entry["score"] = round(float(it["score"]), 3)
        if it.get("repaired"):
            entry["repaired"] = True
        if it.get("interpolated"):
            entry["interpolated"] = True
        out.append(entry)
        prev_end = max(prev_end or 0.0, it["end"])
    text = " ".join(x["text"] for x in out if x["type"] == "word")
    return {"language_code": language, "text": text, "words": out, "engine": "local-whispercpp+wav2vec2"}


# ---------------------------------------------------------------- main

def write_wav(audio: np.ndarray, path: Path) -> None:
    import wave
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())


def asr_whisper_cpp(audio: np.ndarray, lang: str | None, prompt: str | None, offset: float = 0.0) -> list[dict]:
    """whisper.cpp → [{start, end, text}] segments (seconds, absolute via offset)."""
    with tempfile.TemporaryDirectory() as tmp:
        wav, out = Path(tmp) / "a.wav", Path(tmp) / "out"
        write_wav(audio, wav)
        cmd = ["whisper-cli", "-m", str(WHISPER_CPP_MODEL), "-l", lang or "auto", "-np", "-oj",
               "-of", str(out), "-f", str(wav)]
        if prompt:
            cmd += ["--prompt", prompt]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        data = json.loads((out.with_suffix(".json")).read_text())
    segs = []
    for s in data.get("transcription", []):
        text = s.get("text", "").strip()
        if text and not text.startswith("["):
            segs.append({"start": s["offsets"]["from"] / 1000 + offset,
                         "end": s["offsets"]["to"] / 1000 + offset, "text": text})
    return segs


def asr_whisperx(audio: np.ndarray, lang: str | None, prompt: str | None, args, models: dict) -> tuple[list[dict], str]:
    import whisperx
    if "asr" not in models:
        models["asr"] = whisperx.load_model(
            args.model, "cpu", compute_type="int8", language=lang,
            asr_options={"initial_prompt": prompt, "suppress_numerals": False},
            vad_method="silero", threads=os.cpu_count() or 4,
        )
    result = models["asr"].transcribe(audio, batch_size=args.batch_size, language=lang)
    return result["segments"], result.get("language", lang) or "es"


NUM_RE = re.compile(r"(\d+(?:[.,]\d+)*)\s*(%?)")
DECIMAL_WORD = {"es": "coma", "en": "point"}
PERCENT_WORD = {"es": "por ciento", "en": "percent"}


def spoken_form(token: str, lang: str) -> str:
    """'29,07%,' → 'veintinueve coma cero siete por ciento' (alignment only).
    wav2vec2 has no digit characters, so digits would otherwise stay untimed and
    squeeze every following word in the segment."""
    if not any(ch.isdigit() for ch in token):
        return token
    from num2words import num2words

    def say_int(s: str) -> str:
        try:
            return num2words(int(s), lang=lang)
        except Exception:
            return " ".join(num2words(int(d), lang="en") for d in s)

    def repl(m: re.Match) -> str:
        num, pct = m.group(1), m.group(2)
        dec_sep = "," if lang == "es" else "."
        parts = num.split(dec_sep)
        whole = parts[0].replace(".", "").replace(",", "")
        out = say_int(whole)
        if len(parts) > 1 and parts[1]:
            frac = parts[1]
            frac_words = " ".join(say_int(d) for d in frac) if frac.startswith("0") else say_int(frac)
            out += f" {DECIMAL_WORD.get(lang, 'coma')} {frac_words}"
        if pct:
            out += f" {PERCENT_WORD.get(lang, 'por ciento')}"
        return f" {out} "

    out = re.sub(r"\s+", " ", NUM_RE.sub(repl, token)).strip()
    out = re.sub(r"([(¿¡])\s+", r"\1", out)
    return re.sub(r"\s+([,.;:!?)])", r"\1", out)


def align(segments: list[dict], audio: np.ndarray, lang: str, models: dict) -> list[dict]:
    import whisperx
    if not segments:
        return []
    if models.get("align_lang") != lang:
        models["align"] = whisperx.load_align_model(language_code=lang, device="cpu")
        models["align_lang"] = lang
    model_a, meta = models["align"]

    # Align each whisper segment on its own, as a spoken-form copy ("2,99%" → "dos coma
    # noventa y nueve por ciento"), and map spoken words back to the original tokens.
    # Per segment on purpose: whisperx silently drops a segment it cannot align, which
    # with one global mapping shifts every later word (video-02: 840 vs 743 tokens).
    words: list[dict] = []
    failed = 0
    for s in segments:
        toks = s["text"].split()
        if not toks:
            continue
        spoken = [spoken_form(t, lang) for t in toks]
        sizes = [len(sp.split()) for sp in spoken]
        seg = {"start": s["start"], "end": s["end"], "text": " ".join(spoken)}
        try:
            aligned = whisperx.align([seg], model_a, meta, audio, "cpu", return_char_alignments=False)
            flat = [w for w in aligned.get("word_segments", []) if w.get("word", "").strip()]
        except Exception:
            flat = []
        if len(flat) != sum(sizes):
            # Unalignable segment: spread its tokens over the segment's own time span.
            failed += 1
            span = max(s["end"] - s["start"], 0.05 * len(toks))
            weights = [max(1, len(t)) for t in toks]
            t0, total = s["start"], sum(weights)
            for tok, wt in zip(toks, weights):
                d = span * wt / total
                words.append({"text": tok, "start": round(t0, 3), "end": round(t0 + d, 3),
                              "score": 0.0, "interpolated": True})
                t0 += d
            continue
        k = 0
        for tok, n in zip(toks, sizes):
            chunk = flat[k:k + n]
            k += n
            starts = [w["start"] for w in chunk if w.get("start") is not None]
            ends = [w["end"] for w in chunk if w.get("end") is not None]
            scores = [w.get("score", 0.0) for w in chunk if w.get("start") is not None]
            words.append({"text": tok, "start": min(starts) if starts else None,
                          "end": max(ends) if ends else None,
                          "score": float(np.mean(scores)) if scores else 0.0})
    if failed:
        print(f"  note: {failed}/{len(segments)} segments could not be aligned; their words were "
              f"spread over the segment span (flagged interpolated)", flush=True)
    return words


def find_holes(words: list[dict], blobs: list[tuple[float, float]], duration: float,
               min_unclaimed: float = 1.2) -> list[tuple[float, float]]:
    """Gaps between aligned words that contain >= min_unclaimed s of voiced audio."""
    timed = sorted((w for w in words if w.get("start") is not None and w.get("end") is not None),
                   key=lambda w: w["start"])
    edges = [0.0] + [x for w in timed for x in (w["start"], w["end"])] + [duration]
    holes = []
    for a, b in zip(edges[0::2], edges[1::2]):  # (gap start, gap end) pairs
        if b - a < min_unclaimed:
            continue
        voiced = sum(_overlap(s, e, a, b) for s, e in blobs)
        if voiced >= min_unclaimed:
            holes.append((a, b))
    return holes


def transcribe_one(src: Path, edit_dir: Path, args, models: dict) -> Path:
    out_dir = edit_dir / "transcripts"
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = "" if args.audio_track == 0 else f".track{args.audio_track}"
    out_path = out_dir / f"{src.stem}{suffix}.json"
    if out_path.exists() and out_path.stat().st_mtime >= src.stat().st_mtime and not args.force:
        print(f"cached: {out_path.name}")
        return out_path

    t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "a.wav"
        extract_audio(src, wav, args.audio_track)
        audio = load_wav(wav)
    duration = len(audio) / SR
    print(f"  {src.name}: {duration:.1f}s audio", flush=True)

    lang = args.language
    prompt = args.prompt if args.prompt is not None else FILLER_PROMPTS.get(lang or "", None)
    if args.engine == "whisperx":
        segments, lang = asr_whisperx(audio, lang, prompt, args, models)
    else:
        if not WHISPER_CPP_MODEL.exists():
            sys.exit(f"missing whisper.cpp model: {WHISPER_CPP_MODEL}")
        segments = asr_whisper_cpp(audio, lang, prompt)
        lang = lang or "es"
    words = align(segments, audio, lang, models)
    fill_missing(words, duration)
    blobs = voiced_blobs(audio)

    # Coverage check: re-transcribe speech the first pass skipped.
    recovered = 0
    for a, b in find_holes(words, blobs, duration):
        lo, hi = max(0.0, a - 0.15), min(duration, b + 0.15)
        sub = audio[int(lo * SR): int(hi * SR)]
        segs = asr_whisper_cpp(sub, lang, None, offset=lo) if WHISPER_CPP_MODEL.exists() else []
        new = align(segs, audio, lang, models)
        fill_missing(new, duration)
        new = [w for w in new if a - 0.05 <= w["start"] and w["end"] <= b + 0.05]
        # Guard against duplicates: skip if the text already exists within ±4s.
        nearby = {_norm(w["text"]) for w in words if w["end"] > a - 4 and w["start"] < b + 4}
        fresh = [w for w in new if _norm(w["text"]) not in nearby]
        if new and len(fresh) >= 0.6 * len(new):
            words += new
            recovered += len(new)
            print(f"  recovered {len(new)} words in hole {a:.1f}-{b:.1f}s: "
                  f"{' '.join(w['text'] for w in new)[:80]}", flush=True)
    words.sort(key=lambda w: w["start"])

    items = repair(words, blobs, duration)
    data = to_scribe(items, lang)
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=1))

    n_rep = sum(1 for x in items if x.get("repaired"))
    n_ev = sum(1 for x in items if x.get("type") == "audio_event")
    print(f"  → {out_path.name}: {len(words)} words ({recovered} recovered), {n_rep} repaired, "
          f"{n_ev} (sonido?) in {time.time() - t0:.0f}s [{lang}, {args.engine}]", flush=True)
    return out_path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+", type=Path, help="Video/audio files or directories")
    ap.add_argument("--edit-dir", type=Path, default=None, help="Default: <input parent>/edit")
    ap.add_argument("--language", default=None, help="ISO code (es, en…). Omit to auto-detect")
    ap.add_argument("--engine", choices=["whisper-cpp", "whisperx"], default="whisper-cpp",
                    help="ASR text engine (alignment is always wav2vec2)")
    ap.add_argument("--model", default="large-v3-turbo", help="WhisperX model (--engine whisperx)")
    ap.add_argument("--prompt", default=None, help="Override the filler-rich initial prompt")
    ap.add_argument("--batch-size", type=int, default=4)
    ap.add_argument("--audio-track", type=int, default=0)
    ap.add_argument("--force", action="store_true", help="Re-transcribe even if cached")
    args = ap.parse_args()

    files: list[Path] = []
    for p in args.inputs:
        p = p.resolve()
        if p.is_dir():
            files += sorted(f for f in p.iterdir() if f.suffix.lower() in VIDEO_EXTS)
        elif p.exists():
            files.append(p)
        else:
            sys.exit(f"not found: {p}")
    if not files:
        sys.exit("no media files found")

    models: dict = {}
    for f in files:
        edit_dir = (args.edit_dir or (f.parent / "edit")).resolve()
        transcribe_one(f, edit_dir, args, models)
        gc.collect()


if __name__ == "__main__":
    main()
