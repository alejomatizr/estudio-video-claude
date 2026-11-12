#!/usr/bin/env python3
"""Render a clean cut from a video-use EDL in ONE pass, sample/frame-exact.

Replaces video-use's render.py for plain cuts (no overlays / burned subtitles —
those happen in HyperFrames). render.py extracts each range to its own MP4 and
stream-copies them together, which on phone footage causes two sync bugs:
  - AUDIO: each AAC segment keeps ~1024 samples of encoder priming → +21-32 ms per
    cut (54 cuts → +1.7 s of audio) → drift / jumps depending on the player.
  - VIDEO: per-segment `-ss` seeking on variable-frame-rate sources lands 1-2
    frames late → picture 33-66 ms behind the voice.

Here, from the source directly:
  video: fps=<fps> (timestamp-based CFR) → select(frames inside the ranges) →
         setpts=N/fps (re-time contiguously) → scale → [optional grade] → x264
  audio: per range atrim (sample-exact) → 30 ms fades (Hard Rule 3) → concat →
         two-pass loudnorm (-14 LUFS / -1 dBTP / LRA 11)
Range edges must be frame-aligned (scripts/clean_cut.py does that).

    python3 scripts/render_cut.py projects/<n>/edit/edl.json -o projects/<n>/edit/cut.mp4 [--fps 30]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

SR = 48000
FADE = 0.03
LOUD = "I=-14:TP=-1:LRA=11"


def fps_float(fps: str) -> float:
    num, _, den = str(fps).partition("/")
    return float(num) / float(den or 1)


def source_fps(path: str) -> str:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return out.strip().split(",")[0].splitlines()[0]


def source_sr(path: str) -> int:
    return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate",
                               "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip())


def audio_graph(edl: dict, src_index: dict[str, int] | None = None, extra: str | None = None) -> str:
    parts, labels = [], []
    rates = {n: source_sr(p) for n, p in edl["sources"].items()}
    first = next(iter(edl["sources"]))
    for i, r in enumerate(edl["ranges"]):
        # sample indices in the SOURCE's own rate (WhatsApp clips are often 44.1 kHz:
        # 48 kHz indices there land 9 % late and stretch every range)
        sr = rates[r.get("source", first)]
        s0, s1 = round(r["start"] * sr), round(r["end"] * sr)
        d = (s1 - s0) / sr
        k = (src_index or {}).get(r.get("source"), 0)
        parts.append(
            # trim FIRST: resampling the whole source in every one of N branches is O(N × length)
            # (400 ranges over a 33-min source took ~20 min)
            f"[{k}:a]atrim=start_sample={s0}:end_sample={s1},asetpts=PTS-STARTPTS,"
            f"aresample={SR},aformat=channel_layouts=stereo,"
            f"afade=t=in:st=0:d={FADE},afade=t=out:st={max(0.0, d - FADE):.6f}:d={FADE}[a{i}]")
        labels.append(f"[a{i}]")
    parts.append(f"{''.join(labels)}concat=n={len(labels)}:v=0:a=1" + (f",{extra}" if extra else "") + "[aout]")
    return ";".join(parts)


def video_chain(edl: dict, fps: str, extra: str | None, scale: str = "1920:1080:force_original_aspect_ratio=decrease") -> str:
    half = 0.5 / fps_float(fps)
    sel = "+".join(f"between(t,{r['start'] - half:.4f},{r['end'] - half:.4f})" for r in edl["ranges"])
    chain = f"fps={fps},select='{sel}',setpts=N/({fps})/TB,scale={scale}"  # () — 30000/1001
    return chain + (f",{extra}" if extra else "") + ",format=yuv420p"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edl", type=Path)
    ap.add_argument("-o", "--output", type=Path, required=True)
    ap.add_argument("--fps", default=None, help="Output frame rate, e.g. 30 or 30000/1001 (default: source r_frame_rate)")
    ap.add_argument("--grade", default=None, help="Optional raw ffmpeg video filter (color grade)")
    ap.add_argument("--crf", default="18")
    ap.add_argument("--scale", default="1920:1080:force_original_aspect_ratio=decrease",
                    help="ffmpeg scale args, e.g. 576:1024 to keep a vertical phone clip at native size")
    ap.add_argument("--afilter", default=None,
                    help="Optional ffmpeg audio filter before loudnorm, e.g. 'highpass=f=80,afftdn=nr=10:nf=-50:tn=1' (phone/WhatsApp audio)")
    args = ap.parse_args()

    edl = json.loads(args.edl.read_text())
    # Multi-source EDLs (e.g. two recording sessions) render in the same single pass:
    # audio pulls each range from its own input; video runs split on source changes.
    names = list(edl["sources"])
    srcs = [edl["sources"][n] for n in names]
    idx = {n: i for i, n in enumerate(names)}
    for r in edl["ranges"]:
        r.setdefault("source", names[0])
    fps = args.fps or source_fps(srcs[0])

    with tempfile.TemporaryDirectory() as tmp:
        wav, vid = Path(tmp) / "a.wav", Path(tmp) / "v.mp4"
        stt_py = Path(__file__).resolve().parent.parent / "tools" / "stt" / ".venv" / "bin" / "python"
        if stt_py.exists() and not args.afilter:
            # fast path: decode once + numpy slicing (the filtergraph is O(ranges × length))
            edl_tmp = Path(tmp) / "edl.json"
            edl_tmp.write_text(json.dumps(edl))
            subprocess.run([str(stt_py), str(Path(__file__).with_name("edl_audio.py")), str(edl_tmp), "-o", str(wav),
                            "--sr", str(SR), "--channels", "2"], check=True, capture_output=True)
        else:
            subprocess.run(["ffmpeg", "-y", "-v", "error", *[x for s in srcs for x in ("-i", s)],
                            "-filter_complex", audio_graph(edl, idx, args.afilter),
                            "-map", "[aout]", "-c:a", "pcm_s16le", str(wav)], check=True)
        # `select` emits frames in SOURCE order, so reordered takes are rendered as
        # chronological runs and joined (video-only stream copy is safe; the priming
        # problem is AAC-only). Audio above already follows the EDL order.
        runs: list[list[dict]] = []
        for r in edl["ranges"]:
            # ≤ 40 ranges per run: ffmpeg's expression parser runs out of memory on a
            # `select` with ~180 chained between() terms.
            if (runs and r["source"] == runs[-1][-1]["source"] and r["start"] >= runs[-1][-1]["end"] - 1e-6
                    and len(runs[-1]) < 40):
                runs[-1].append(r)
            else:
                runs.append([r])
        parts = []
        for i, run in enumerate(runs):
            part = Path(tmp) / f"v{i}.mp4"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-t", f"{run[-1]['end'] + 1:.3f}", "-i", edl["sources"][run[0]["source"]], "-map", "0:v:0",
                            "-vf", video_chain({"ranges": run}, fps, args.grade, args.scale),
                            "-r", str(fps), "-c:v", "libx264", "-preset", "medium", "-crf", args.crf,
                            "-g", str(round(fps_float(fps))), str(part)], check=True)
            parts.append(part)
        if len(parts) == 1:
            shutil.move(str(parts[0]), vid)
        else:
            lst = Path(tmp) / "parts.txt"
            lst.write_text("".join(f"file '{x}'\n" for x in parts))
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                            "-c", "copy", str(vid)], check=True)
        print(f"video: {len(edl['ranges'])} ranges in {len(runs)} chronological run(s)", flush=True)
        m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", f"loudnorm={LOUD}:print_format=json",
                            "-f", "null", "-"], capture_output=True, text=True).stderr
        js = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", m, re.S).group(0))
        ln = (f"loudnorm={LOUD}:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
              f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:"
              f"offset={js['target_offset']}:linear=true,aresample={SR}")
        out = Path(tmp) / "out.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-af", ln, "-c:a", "aac", "-b:a", "192k", "-dn", "-write_tmcd", "0", "-movflags", "+faststart",
                        str(out)], check=True)
        shutil.move(str(out), args.output)

    def probe(kind: str) -> float:
        return float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", f"{kind}:0", "-show_entries",
                                     "stream=duration", "-of", "csv=p=0", str(args.output)],
                                    capture_output=True, text=True).stdout.strip())

    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(args.output), "-vn", "-ac", "1", "-ar", str(SR),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    nfr = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                              "stream=nb_read_frames", "-of", "csv=p=0", str(args.output)],
                             capture_output=True, text=True).stdout.split()[0])  # ffprobe 9 may repeat it per stream group
    want = sum(round((r["end"] - r["start"]) * fps_float(fps)) for r in edl["ranges"])
    print(f"frames {nfr} (EDL {want}) | video {probe('v'):.3f}s | decoded audio {len(pcm) / 2 / SR:.3f}s "
          f"| {js['input_i']} LUFS → -14 → {args.output}")


if __name__ == "__main__":
    main()
