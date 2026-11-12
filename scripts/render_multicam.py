#!/usr/bin/env python3
"""Render an EDL as a simulated multicam from ONE wide high-res camera (e.g. 4K phone on a table).

Each EDL range may carry a `shots` list that switches the virtual camera mid-range:

    "cams":   {"wide": [x, y, w, h], "daniel": [x, y, w, h], ...}     (source pixels, 16:9 boxes)
    "ranges": [{"start": 10.0, "end": 18.4, "cam": "wide",
                "shots": [{"at": 13.2, "cam": "daniel"}]}, ...]       (`at` = source time)

Video: every (range × shot) piece is rendered on its own from the source — coarse input seek,
`-copyts` so timestamps stay absolute, `fps` on the absolute grid, frames picked by timestamp
(exact, no VFR `-ss` drift), crop → lanczos scale → optional grade — then stream-copied together.
Audio: the UNSPLIT ranges go through edl_audio.py (30 ms fades only at real cuts, never at a camera
switch), then optional filter chain + two-pass loudnorm. Range edges and shot switches are snapped to
the OUTPUT frame grid, so frames == audio exactly (no random-walk drift across hundreds of cuts).

    tools/stt/.venv/bin/python scripts/render_multicam.py projects/<n>/edit/edl.json -o cut.mp4 \
        [--fps 30] [--grade '<ffmpeg vf>'] [--afilter '<ffmpeg af>'] [--jobs 3] [--video-only]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SR = 48000
LOUD = "I=-16:TP=-1.5:LRA=11"


def snap(t: float, fps: float) -> float:
    return round(t * fps) / fps


def pieces(edl: dict, fps: float) -> list[dict]:
    out = []
    for r in edl["ranges"]:
        k0, k1 = round(r["start"] * fps), round(r["end"] * fps)  # frames k0 .. k1-1
        cuts = [(k0, r.get("cam", edl.get("default_cam", "wide")))]
        for s in sorted(r.get("shots", []), key=lambda s: s["at"]):
            k = round(s["at"] * fps)
            if k0 < k < k1:
                cuts.append((k, s["cam"]))
        for i, (k, cam) in enumerate(cuts):
            ke = cuts[i + 1][0] if i + 1 < len(cuts) else k1
            if ke > k:
                out.append({"source": r.get("source", next(iter(edl["sources"]))), "k0": k, "k1": ke, "cam": cam})
    return out


def render_piece(p: dict, src: str, box: list[int], fps_s: str, fps: float, grade: str | None, crf: str,
                 out: Path) -> int:
    x, y, w, h = box
    t0, n = p["k0"] / fps, p["k1"] - p["k0"]
    seek = max(0.0, t0 - 2.0)
    vf = (f"fps={fps_s},select='between(t,{(p['k0'] - 0.25) / fps:.5f},{(p['k1'] - 0.75) / fps:.5f})',"
          f"setpts=N/({fps_s})/TB,crop={w}:{h}:{x}:{y},scale=1920:1080:flags=lanczos"
          + (f",{grade}" if grade else "") + ",format=yuv420p")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-hwaccel", "videotoolbox", "-ss", f"{seek:.3f}", "-copyts",
                    "-i", src, "-map", "0:v:0", "-vf", vf, "-frames:v", str(n), "-r", fps_s,
                    "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-g", str(round(fps)),
                    "-video_track_timescale", "30000", str(out)], check=True)
    got = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                              "stream=nb_read_frames", "-of", "csv=p=0", str(out)],
                             capture_output=True, text=True).stdout.split()[0])
    if got != n:
        raise SystemExit(f"piece {p} rendered {got} frames, wanted {n}")
    return n


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edl", type=Path)
    ap.add_argument("-o", "--output", type=Path, required=True)
    ap.add_argument("--fps", default="30")
    ap.add_argument("--grade", default=None)
    ap.add_argument("--afilter", default=None, help="ffmpeg audio chain applied before loudnorm")
    ap.add_argument("--crf", default="19")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--video-only", action="store_true")
    ap.add_argument("--cache", type=Path, default=None,
                    help="persistent piece cache dir: unchanged shots are reused on re-render")
    ap.add_argument("--audio-only", action="store_true", help="write just the processed WAV to -o")
    a = ap.parse_args()

    fps_s = a.fps
    num, _, den = fps_s.partition("/")
    fps = float(num) / float(den or 1)
    edl = json.loads(a.edl.read_text())
    for r in edl["ranges"]:  # snap to the OUTPUT grid so audio samples == frames / fps
        r["start"], r["end"] = snap(r["start"], fps), snap(r["end"], fps)
    ps = pieces(edl, fps)
    total = sum(p["k1"] - p["k0"] for p in ps)

    with tempfile.TemporaryDirectory(dir=a.output.parent) as tmp:
        tmp = Path(tmp)
        wav = tmp / "a.wav"
        akey = hashlib.sha1(json.dumps([edl["ranges"], edl["sources"], a.afilter], sort_keys=True).encode()).hexdigest()[:16]
        acache = a.cache / f"audio_{akey}.wav" if a.cache else None
        if not a.video_only and acache and acache.exists():
            shutil.copy(acache, wav)
            print("audio: cached", flush=True)
        elif not a.video_only:
            e2 = tmp / "edl.json"
            e2.write_text(json.dumps(edl))
            subprocess.run([str(Path(__file__).resolve().parent.parent / "tools/stt/.venv/bin/python"),
                            str(Path(__file__).with_name("edl_audio.py")), str(e2), "-o", str(tmp / "raw.wav"),
                            "--sr", str(SR), "--channels", "2"], check=True, capture_output=True)
            chain = (a.afilter + "," if a.afilter else "")
            m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp / "raw.wav"), "-af",
                                f"{chain}loudnorm={LOUD}:print_format=json", "-f", "null", "-"],
                               capture_output=True, text=True).stderr
            js = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", m, re.S).group(0))
            ln = (f"loudnorm={LOUD}:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
                  f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:"
                  f"offset={js['target_offset']}:linear=true,aresample={SR}")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp / "raw.wav"), "-af", chain + ln,
                            "-c:a", "pcm_s16le", str(wav)], check=True)
            print(f"audio: {js['input_i']} LUFS → -16", flush=True)
            if acache:
                a.cache.mkdir(parents=True, exist_ok=True)
                shutil.copy(wav, acache)
            if a.audio_only:
                shutil.move(str(wav), a.output)
                return

        def key(p: dict) -> str:
            raw = json.dumps([edl["sources"][p["source"]], p["k0"], p["k1"], edl["cams"][p["cam"]], fps_s, a.grade,
                              a.crf], sort_keys=True)
            return hashlib.sha1(raw.encode()).hexdigest()[:16]

        if a.cache:
            a.cache.mkdir(parents=True, exist_ok=True)
            files = [a.cache / f"{key(p)}.mp4" for p in ps]
        else:
            files = [tmp / f"p{i:04d}.mp4" for i in range(len(ps))]
        todo = [(p, f) for p, f in zip(ps, files) if not f.exists()]
        print(f"video: {len(ps)} pieces, {len(ps) - len(todo)} cached", flush=True)
        with ThreadPoolExecutor(a.jobs) as ex:
            futs = [ex.submit(render_piece, p, edl["sources"][p["source"]], edl["cams"][p["cam"]], fps_s, fps,
                              a.grade, a.crf, f.with_suffix(".part.mp4")) for p, f in todo]
            for i, (fu, (p, f)) in enumerate(zip(futs, todo)):
                fu.result()
                f.with_suffix(".part.mp4").rename(f)
                if i % 25 == 0:
                    print(f"video: {i + 1}/{len(todo)} rendered", flush=True)
        lst = tmp / "parts.txt"
        lst.write_text("".join(f"file '{f.resolve()}'\n" for f in files))
        vid = tmp / "v.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                        str(vid)], check=True)
        out = tmp / "out.mp4"
        if a.video_only:
            shutil.move(str(vid), out)
        else:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v:0", "-map",
                            "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                            str(out)], check=True)
        shutil.move(str(out), a.output)

    nfr = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                              "stream=nb_read_frames", "-of", "csv=p=0", str(a.output)],
                             capture_output=True, text=True).stdout.split()[0])
    msg = f"frames {nfr} (EDL {total}, {total / fps:.3f}s) | {len(ps)} pieces"
    if not a.video_only:
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(a.output), "-vn", "-ac", "1", "-ar", str(SR),
                              "-f", "s16le", "-"], capture_output=True, check=True).stdout
        msg += f" | decoded audio {len(pcm) / 2 / SR:.3f}s"
    print(msg + f" → {a.output}")


if __name__ == "__main__":
    main()
