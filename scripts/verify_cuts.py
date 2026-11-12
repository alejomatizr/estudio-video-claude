#!/usr/bin/env python3
"""Check every cut of an EDL by ear (whisper.cpp) before rendering video.

Renders ONLY the EDL audio (same graph as render_cut.py), then transcribes a
±W s window around each cut and prints it next to the words that should be
there (tail of the previous range | head of the next). Whisper "cleans" long
files, so windows are transcribed one by one.

    python3 scripts/verify_cuts.py projects/<n>/edit/edl.json [--win 2.3] [--only 12,40]
"""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_cut import SR, audio_graph  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MODEL = ROOT / "tools/models/ggml-large-v3-turbo-q5_0.bin"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl", type=Path)
    ap.add_argument("--win", type=float, default=2.3)
    ap.add_argument("--only", default=None, help="comma-separated cut numbers")
    ap.add_argument("--language", default="es")
    a = ap.parse_args()
    edl = json.loads(a.edl.read_text())
    names = list(edl["sources"])
    for r in edl["ranges"]:
        r.setdefault("source", names[0])
    only = {int(x) for x in a.only.split(",")} if a.only else None
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "edl.wav"
        subprocess.run([sys.executable, str(Path(__file__).with_name("edl_audio.py")), str(a.edl), "-o", str(wav),
                        "--sr", "16000", "--channels", "1"], check=True, capture_output=True)
        t = 0.0
        for i, r in enumerate(edl["ranges"][:-1], 1):
            t += r["end"] - r["start"]
            nxt = edl["ranges"][i]
            if only and i not in only:
                continue
            w = Path(tmp) / "w.wav"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, t - a.win):.3f}", "-t", f"{2 * a.win:.3f}",
                            "-i", str(wav), str(w)], check=True)
            heard = subprocess.run(["whisper-cli", "-m", str(MODEL), "-l", a.language, "-nt", "-np", str(w)],
                                   capture_output=True, text=True).stdout.replace("\n", " ").strip()
            exp = " ".join(r["quote"].split()[-5:]) + " | " + " ".join(nxt["quote"].split()[:5])
            print(f"#{i:3d} out {t:7.2f}s  {r['source']}@{r['end']:.2f}->{nxt['source']}@{nxt['start']:.2f}\n"
                  f"      want: {exp}\n      heard: {heard}", flush=True)


if __name__ == "__main__":
    main()
