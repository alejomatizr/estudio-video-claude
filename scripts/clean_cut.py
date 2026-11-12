#!/usr/bin/env python3
"""Build a video-use EDL that keeps the speech and drops fillers + dead air.

Single-take "clean cut" helper. The editorial decisions (which tokens are fillers,
which spans are retakes) are made by reading takes_packed.md / the transcript —
this script only turns those decisions into word-boundary-safe ranges:

  - every kept token is covered; removed tokens and --cut spans never are;
  - a new range starts wherever a removed token/span sits between two kept
    tokens, or the gap between them is >= --gap (silence trimming);
  - range edges are padded (--pre / --post, video-use Hard Rule 7) and then
    snapped outward to the voiced blob the edge word sits in, so trailing
    syllables the aligner under-measured are not clipped — but never into a
    removed token or --cut span.

Audio events "(sonido?)" are dropped by default; keep the ones that turned out
to be real speech with --keep-event <start>.

Run with the STT venv (needs numpy):
    tools/stt/.venv/bin/python scripts/clean_cut.py projects/<n>/edit/transcripts/raw.json \
        --source projects/<n>/raw/raw.mp4 --remove 0.66 80.76 --keep-event 89.85 \
        --cut 72.00-72.39 -o projects/<n>/edit/edl.json
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from transcribe_local import SR, extract_audio, load_wav, voiced_blobs  # noqa: E402


def probe_fps(video: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=r_frame_rate", "-of", "csv=p=0", str(video)],
                         capture_output=True, text=True, check=True).stdout.strip().split(",")[0].splitlines()[0]
    num, _, den = out.partition("/")
    return float(num) / float(den or 1)


def near(t: float, targets: list[float], tol: float = 0.02) -> bool:
    return any(abs(t - x) <= tol for x in targets)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("transcript", type=Path)
    ap.add_argument("--source", type=Path, required=True, help="Source video the transcript belongs to")
    ap.add_argument("--remove", type=float, nargs="*", default=[], help="Start times of tokens to drop")
    ap.add_argument("--keep-event", type=float, nargs="*", default=[], help="Start times of (sonido?) events to keep")
    ap.add_argument("--cut", nargs="*", default=[], help="Explicit source spans to drop, e.g. 72.00-72.39")
    ap.add_argument("--keep", nargs="*", default=[],
                    help="Retake mode: source spans to KEEP, in OUTPUT order (may reorder takes), e.g. 76.6-92.3 102.8-112.5")
    ap.add_argument("--gap", type=float, default=0.4, help="Split ranges on silences >= this (s)")
    ap.add_argument("--pre", type=float, default=0.08, help="Padding before first kept word (s)")
    ap.add_argument("--post", type=float, default=0.15, help="Padding after last kept word (s)")
    ap.add_argument("--min-range", type=float, default=0.25, help="Drop kept ranges shorter than this")
    ap.add_argument("-o", "--output", type=Path, required=True)
    args = ap.parse_args()

    data = json.loads(args.transcript.read_text())
    tokens = [w for w in data["words"] if w.get("type") != "spacing"]
    cuts = [tuple(float(x) for x in c.split("-")) for c in args.cut]
    keeps = [tuple(float(x) for x in k.split("-")) for k in args.keep]

    def span_of(w: dict) -> int | None:
        mid = (w["start"] + w["end"]) / 2
        return next((i for i, (a, b) in enumerate(keeps) if a <= mid <= b), None)

    def removed(w: dict) -> bool:
        if keeps and span_of(w) is None:
            return True
        if near(w["start"], args.remove):
            return True
        if w.get("type") == "audio_event" and not near(w["start"], args.keep_event):
            return True
        dur = max(w["end"] - w["start"], 1e-3)  # mostly inside a --cut span
        return any(max(0.0, min(w["end"], b) - max(w["start"], a)) > 0.5 * dur for a, b in cuts)

    # Blocked spans = removed tokens + explicit cuts. Ranges must never enter them.
    blocked = sorted([(w["start"], w["end"]) for w in tokens if removed(w)] + cuts)

    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "a.wav"
        extract_audio(args.source, wav, 0)
        audio = load_wav(wav)
    duration = len(audio) / SR
    blobs = voiced_blobs(audio)

    # Group kept tokens into ranges — per keep span, in the order the spans were given
    # (plain mode = one span covering everything).
    spans = keeps or [(0.0, float("inf"))]
    groups: list[tuple[int, list[dict]]] = []
    for si, (ka, kb) in enumerate(spans):
        prev = None
        for w in tokens:
            if keeps and span_of(w) != si:
                continue
            if removed(w):
                prev = "removed"
                continue
            if (prev is None or prev == "removed" or (w["start"] - prev["end"]) >= args.gap
                    or any(a < w["start"] and b > prev["end"] for a, b in cuts)):  # a --cut in the pause
                groups.append((si, [w]))
            else:
                groups[-1][1].append(w)
            prev = w

    def limit_left(t: float) -> float:
        return max([b for a, b in blocked if a < t] + [0.0])  # any blocked span starting before t

    def limit_right(t: float) -> float:
        return min([a for a, b in blocked if b > t] + [duration])  # any blocked span ending after t

    ranges = []
    for si, g in groups:
        s, e = g[0]["start"], g[-1]["end"]
        lo_lim, hi_lim = limit_left(s), limit_right(e)
        if keeps:
            lo_lim, hi_lim = max(lo_lim, spans[si][0] - 0.01), min(hi_lim, spans[si][1] + 0.01)
        start = s - args.pre
        end = e + args.post
        for a, b in blobs:  # snap outward to the voiced blob the edge word sits in
            if a <= s <= b:
                start = min(start, a - 0.03)
            if a <= e <= b:
                end = max(end, b + 0.05)
        start = max(start, lo_lim + 0.01, 0.0)
        end = min(end, hi_lim - 0.01, duration)
        if end - start >= args.min_range:
            ranges.append([round(start, 3), round(end, 3), g, si])

    # Frame-align every edge. render.py rounds each segment's VIDEO up to whole frames
    # while AUDIO keeps the exact length, so off-grid ranges drift A/V sync by up to
    # one frame per cut, cumulatively (55 cuts ≈ 1s of lip-sync error).
    fps = probe_fps(args.source)
    for r in ranges:
        r[0] = round(round(r[0] * fps) / fps, 4)
        r[1] = round(round(r[1] * fps) / fps, 4)
    ranges = [r for r in ranges if r[1] - r[0] >= args.min_range]

    # Never overlap neighbouring ranges (within the same keep span; spans may be reordered).
    for i in range(1, len(ranges)):
        if ranges[i][3] == ranges[i - 1][3] and ranges[i][0] < ranges[i - 1][1]:
            mid = round(round((ranges[i][0] + ranges[i - 1][1]) / 2 * fps) / fps, 4)
            ranges[i - 1][1], ranges[i][0] = mid, mid

    name = args.source.stem
    edl = {
        "version": 1,
        "sources": {name: str(args.source.resolve())},
        "ranges": [{"source": name, "start": s, "end": e,
                    "quote": " ".join(w["text"] for w in g)} for s, e, g, _ in ranges],
        "grade": "none",
        "overlays": [],
        "total_duration_s": round(sum(r[1] - r[0] for r in ranges), 3),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(edl, ensure_ascii=False, indent=2))
    src_speech = tokens[-1]["end"] - tokens[0]["start"]
    print(f"{len(ranges)} ranges, {edl['total_duration_s']:.1f}s (source {duration:.1f}s, "
          f"speech span {src_speech:.1f}s), removed {sum(1 for w in tokens if removed(w))} tokens → {args.output}")


if __name__ == "__main__":
    main()
