#!/usr/bin/env python3
"""Measure audio and video timing offsets of B relative to A, window by window.

Audio: 100 Hz RMS envelope, cross-correlated per window.
Video: frame-difference "motion energy" (30 fps, grayscale, a crop that avoids
overlays), cross-correlated per window. If B's audio and video offsets differ
in a window, B is out of sync there (relative to A).

    tools/stt/.venv/bin/python scripts/av_sync_check.py A.mp4 B.mp4 [--crop x,y,w,h] [--win 8]
"""
from __future__ import annotations

import argparse
import subprocess

import numpy as np

FPS = 30
ENV_HZ = 100


def audio_env(path: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // ENV_HZ
    n = len(a) // hop
    return np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1))


def motion(path: str, crop: str | None) -> np.ndarray:
    vf = (f"crop={crop.replace(',', ':')}," if crop else "") + f"fps={FPS},scale=64:36,format=gray"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, 36, 64).astype(np.float32)
    return np.r_[0, np.abs(np.diff(f, axis=0)).mean((1, 2))]


def best_lag(a: np.ndarray, b: np.ndarray, max_lag: int) -> tuple[int, float]:
    a = (a - a.mean()) / (a.std() + 1e-9)
    best, best_c = 0, -9.0
    for lag in range(-max_lag, max_lag + 1):
        if lag >= 0:
            x, y = a[: len(a) - lag] if lag else a, b[lag:]
        else:
            x, y = a[-lag:], b[: len(b) + lag]
        m = min(len(x), len(y))
        if m < 10:
            continue
        yy = (y[:m] - y[:m].mean()) / (y[:m].std() + 1e-9)
        c = float((x[:m] * yy).mean())
        if c > best_c:
            best, best_c = lag, c
    return best, best_c


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--crop", default=None, help="x,y,w,h crop applied to BOTH videos")
    ap.add_argument("--win", type=float, default=8.0)
    ap.add_argument("--max-lag", type=float, default=0.5)
    args = ap.parse_args()

    ea, eb = audio_env(args.a), audio_env(args.b)
    ma, mb = motion(args.a, args.crop), motion(args.b, args.crop)
    dur = min(len(ea) / ENV_HZ, len(eb) / ENV_HZ, len(ma) / FPS, len(mb) / FPS)
    print(f"{'window':>13}  {'audio ms':>8} {'(c)':>5}  {'video ms':>8} {'(c)':>5}  {'A/V diff':>8}")
    t = 0.0
    while t + args.win <= dur + 1e-6:
        a0, a1 = int(t * ENV_HZ), int((t + args.win) * ENV_HZ)
        la, ca = best_lag(ea[a0:a1], eb[a0:a1], int(args.max_lag * ENV_HZ))
        v0, v1 = int(t * FPS), int((t + args.win) * FPS)
        lv, cv = best_lag(ma[v0:v1], mb[v0:v1], int(args.max_lag * FPS))
        am, vm = la * 1000 / ENV_HZ, lv * 1000 / FPS
        flag = "  ◀" if abs(am - vm) > 60 and ca > 0.5 and cv > 0.5 else ""
        print(f"{t:6.1f}-{t + args.win:6.1f}  {am:8.0f} {ca:5.2f}  {vm:8.0f} {cv:5.2f}  {am - vm:8.0f}{flag}")
        t += args.win


if __name__ == "__main__":
    main()
