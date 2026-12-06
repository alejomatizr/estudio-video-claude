#!/usr/bin/env python3
"""Remap cached Scribe transcripts onto the OUTPUT timeline of a video-use cut.

Bridge between stage 1 (video-use: transcribe + cut) and stage 2 (HyperFrames:
motion graphics / captions). Reads <edit>/edl.json + <edit>/transcripts/*.json
and writes a flat word array — the format HyperFrames' captions and overlays
(skill `hyperframes`, references/captions.md and overlays.md) consume:

    [{"text": "Hola", "start": 0.12, "end": 0.40}, ...]

Output time = word.start - range.start + range_offset (video-use Hard Rule 5),
so the cut never has to be re-transcribed.

Usage:
    python3 scripts/edl_to_words.py projects/<name>/edit/edl.json \
        -o projects/<name>/motion/transcript.json [--keep-events]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def remap(edl: dict, transcripts_dir: Path, keep_events: bool) -> list[dict]:
    out: list[dict] = []
    offset = 0.0
    for r in edl["ranges"]:
        src = r["source"]
        seg_start, seg_end = float(r["start"]), float(r["end"])
        tr_path = transcripts_dir / f"{src}.json"
        if not tr_path.exists():
            print(f"warning: no transcript for {src}, segment has no words", file=sys.stderr)
            offset += seg_end - seg_start
            continue
        words = json.loads(tr_path.read_text()).get("words", [])
        for w in words:
            kind = w.get("type")
            if kind != "word" and not (keep_events and kind == "audio_event"):
                continue
            ws, we = w.get("start"), w.get("end")
            if ws is None or we is None or we <= seg_start or ws >= seg_end:
                continue
            text = (w.get("text") or "").strip()
            if not text:
                continue
            start = max(ws, seg_start) - seg_start + offset
            end = min(we, seg_end) - seg_start + offset
            out.append({"text": text, "start": round(start, 3), "end": round(max(end, start + 0.05), 3)})
        offset += seg_end - seg_start
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edl", type=Path, help="Path to edit/edl.json")
    ap.add_argument("-o", "--output", type=Path, required=True, help="Output transcript.json")
    ap.add_argument("--keep-events", action="store_true", help="Include audio events like (laughs)")
    args = ap.parse_args()

    edl_path = args.edl.resolve()
    edl = json.loads(edl_path.read_text())
    words = remap(edl, edl_path.parent / "transcripts", args.keep_events)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(words, ensure_ascii=False, indent=1))
    total = sum(float(r["end"]) - float(r["start"]) for r in edl["ranges"])
    print(f"{len(words)} words → {args.output} (cut duration ≈ {total:.2f}s)")


if __name__ == "__main__":
    main()
