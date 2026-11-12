#!/usr/bin/env python3
"""Mix a soundtrack from a JSON cue sheet: voice + ducked music bed + free music + SFX.

Cue sheet:
{
  "duration": 266.9,                                   # seconds, output length
  "voice":  [{"file": "...", "start": 10.43}],          # dialogue tracks (placed, not processed)
  "music":  [{"file": "...", "start": 0, "offset": 9.2, "dur": 11.2,
              "gain_db": 0, "fade_in": 0, "fade_out": 0.8, "duck": false}],
  "sfx":    [{"file": "...", "time": 33.1, "gain_db": -14, "offset": 0.4}],   # offset optional
  "duck":   {"threshold": 0.02, "ratio": 8, "attack": 15, "release": 400, "eq": "bass=g=-4:f=110"},
  "target_lufs": -14
}
Music with "duck": true is sidechain-compressed by the voice (drops under speech,
breathes back in the gaps). Output: two-pass loudnorm'd WAV/M4A.

    python3 scripts/music_mix.py cues.json -o mix.wav
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

SR = 48000


def place(label_in: str, c: dict, out: str, fx: str = "") -> str:
    # sample-exact trim + placement: two cues cut from the same track (a splice, a crossfade)
    # stay phase-coherent, so the overlap doesn't comb-filter
    n = int(round(c["start"] * SR))
    parts = [f"[{label_in}]aresample={SR},aformat=channel_layouts=stereo"]
    if "offset" in c or "dur" in c:
        s0 = int(round(c.get("offset", 0) * SR))
        parts.append(f"atrim=start_sample={s0}" + (f":end_sample={s0 + int(round(c['dur'] * SR))}" if "dur" in c else ""))
        parts.append("asetpts=PTS-STARTPTS")
    if c.get("gain_db"):
        parts.append(f"volume={c['gain_db']}dB")
    if c.get("fade_in"):
        parts.append(f"afade=t=in:st=0:d={c['fade_in']}")
    if c.get("fade_out") and "dur" in c:
        parts.append(f"afade=t=out:st={max(0.0, c['dur'] - c['fade_out']):.4f}:d={c['fade_out']}")
    if fx:
        parts.append(fx)
    parts.append(f"adelay={n}S|{n}S")
    return ",".join(parts) + f"[{out}]"


def build_graph(cues: dict, bed_only: bool = False) -> tuple[list[str], str]:
    files: list[str] = []
    chains: list[str] = []
    T = cues["duration"]

    def add(path: str) -> str:
        files.append(path)
        return f"{len(files) - 1}:a"

    def bus(labels: list[str], name: str) -> str | None:
        if not labels:
            return None
        if len(labels) == 1:
            chains.append(f"[{labels[0]}]apad=whole_dur={T}[{name}]")
        else:
            chains.append("".join(f"[{l}]" for l in labels)
                          + f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0,apad=whole_dur={T}[{name}]")
        return name

    v = []
    for i, c in enumerate(cues.get("voice", [])):
        chains.append(place(add(c["file"]), c, f"v{i}"))
        v.append(f"v{i}")
    md, mf = [], []
    for i, c in enumerate(cues.get("music", [])):
        chains.append(place(add(c["file"]), c, f"m{i}"))
        (md if c.get("duck") else mf).append(f"m{i}")
    s = []
    for i, c in enumerate(cues.get("sfx", [])):
        chains.append(place(add(c["file"]), {**c, "start": c["time"]}, f"s{i}"))
        s.append(f"s{i}")

    voice = bus(v, "voice")
    duckbus = bus(md, "mduck")
    freebus = bus(mf, "mfree")
    sfxbus = bus(s, "sfx")
    final = []
    if voice:
        chains.append("[voice]asplit=2[vmix][vsc]")
        if bed_only:  # stem for QC: everything except the dialogue (ducking still driven by it)
            chains.append("[vmix]anullsink")
        else:
            final.append("vmix")
    if duckbus:
        d = cues.get("duck", {})
        if d.get("eq"):  # e.g. thin the bed's lows so a four-on-the-floor kick doesn't fight the voice
            chains.append(f"[mduck]{d['eq']}[mduckeq]")
            duckbus = "mduckeq"
        if voice:
            chains.append(f"[{duckbus}][vsc]sidechaincompress=threshold={d.get('threshold', 0.02)}:ratio={d.get('ratio', 8)}"
                          f":attack={d.get('attack', 15)}:release={d.get('release', 400)}:makeup=1[mducked]")
            final.append("mducked")
        else:
            final.append(duckbus)
    elif voice:
        chains.append("[vsc]anullsink")
    if freebus:
        final.append("mfree")
    if sfxbus:
        final.append("sfx")
    chains.append("".join(f"[{l}]" for l in final)
                  + f"amix=inputs={len(final)}:normalize=0:dropout_transition=0,atrim=0:{T},"
                    f"alimiter=limit=0.95:level=false[out]")
    return files, ";".join(chains)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cues", type=Path)
    ap.add_argument("-o", "--output", type=Path, required=True, help=".wav or .m4a")
    ap.add_argument("--bed-only", action="store_true", help="QC stem: music + SFX without the voice, no loudnorm")
    args = ap.parse_args()
    cues = json.loads(args.cues.read_text())
    files, graph = build_graph(cues, args.bed_only)
    target = cues.get("target_lufs", -14)
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.wav"
        gfile = Path(tmp) / "graph.txt"
        gfile.write_text(graph)
        inputs = [x for f in files for x in ("-i", f)]
        subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-/filter_complex", str(gfile),
                        "-map", "[out]", "-ar", str(SR), "-c:a", "pcm_s16le", str(raw)], check=True)
        if args.bed_only:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-c:a", "pcm_s16le", str(args.output)], check=True)
            print(f"bed-only stem → {args.output}")
            return
        m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af",
                            f"loudnorm=I={target}:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        js = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", m, re.S).group(0))
        ln = (f"loudnorm=I={target}:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
              f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:"
              f"linear=true,aresample={SR},alimiter=limit=0.87:level=false:attack=1:release=60")  # true-peak safety (SFX hits)
        codec = ["-c:a", "aac", "-b:a", "256k"] if args.output.suffix == ".m4a" else ["-c:a", "pcm_s16le"]
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", ln, *codec, str(args.output)], check=True)
    print(f"{len(files)} inputs ({len(cues.get('voice', []))} voice, {len(cues.get('music', []))} music, "
          f"{len(cues.get('sfx', []))} sfx) · {cues['duration']:.2f}s · {js['input_i']} LUFS → {target} → {args.output}")


if __name__ == "__main__":
    main()
