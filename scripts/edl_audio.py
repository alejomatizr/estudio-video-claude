#!/usr/bin/env python3
"""Render an EDL's audio (sample-exact cuts + 30 ms fades, in EDL order) to a WAV — fast.

ffmpeg's filtergraph route (one atrim branch per range, all fed from the same input) is
O(ranges × source length): 400 ranges over a 33-min source took 20+ min. Here each source is
decoded ONCE to a temporary PCM file, memory-mapped, and the ranges are sliced out with numpy
(seconds). Same result as render_cut.audio_graph: atrim by sample → afade tri in/out 30 ms → concat.

    tools/stt/.venv/bin/python scripts/edl_audio.py edl.json -o out.wav [--sr 48000] [--mono16k]
"""
import argparse
import json
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

FADE = 0.03


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("edl", type=Path)
    ap.add_argument("-o", "--output", type=Path, required=True)
    ap.add_argument("--sr", type=int, default=48000)
    ap.add_argument("--channels", type=int, default=2)
    a = ap.parse_args()
    edl = json.loads(a.edl.read_text())
    names = list(edl["sources"])
    sr, ch = a.sr, a.channels
    with tempfile.TemporaryDirectory() as tmp:
        pcm = {}
        for n in names:
            raw = Path(tmp) / f"{len(pcm)}.f32"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", edl["sources"][n], "-vn", "-ac", str(ch), "-ar", str(sr),
                            "-f", "f32le", str(raw)], check=True)
            pcm[n] = np.memmap(raw, dtype=np.float32, mode="r").reshape(-1, ch)
        nf = int(round(FADE * sr))
        with wave.open(str(a.output), "wb") as w:
            w.setnchannels(ch)
            w.setsampwidth(2)
            w.setframerate(sr)
            for r in edl["ranges"]:
                src = pcm[r.get("source", names[0])]
                s0, s1 = round(r["start"] * sr), round(r["end"] * sr)
                seg = np.array(src[max(0, s0):min(len(src), s1)], dtype=np.float32)
                if len(seg) == 0:
                    continue
                if r.get("gain_db"):  # per-speaker level matching (multi-person room mic)
                    seg *= np.float32(10 ** (r["gain_db"] / 20))
                k = min(nf, len(seg))
                ramp = np.linspace(0.0, 1.0, k, endpoint=False, dtype=np.float32)[:, None]
                seg[:k] *= ramp
                seg[-k:] *= ramp[::-1]
                w.writeframes((np.clip(seg, -1, 1) * 32767).astype("<i2").tobytes())
    print(f"{len(edl['ranges'])} ranges → {a.output}")


if __name__ == "__main__":
    main()
