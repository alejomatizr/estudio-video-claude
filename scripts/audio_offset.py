#!/usr/bin/env python3
"""Find the time offset between two recordings of the same event (multicam sync).

    audio_offset.py <reference> <other> [--windows N]

Prints `offset` such that  t_other = t_reference + offset.
Correlates band-passed audio globally (FFT), then re-checks in N windows
spread over the overlap to detect clock drift between devices.
Inputs: any file ffmpeg can read (mono 8 kHz is extracted internally).
"""
import argparse, subprocess, sys
import numpy as np

SR = 8000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR),
                          "-af", "highpass=f=150,lowpass=f=3500", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    return x - x.mean()


def xcorr(a, b):
    """Lag L (samples) maximizing sum a[n] * b[n + L]; plus normalized peak."""
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    c = np.fft.irfft(np.conj(np.fft.rfft(a, n)) * np.fft.rfft(b, n), n)
    c = np.concatenate([c[-(len(a) - 1):], c[:len(b)]])  # lags -(len(a)-1) .. len(b)-1
    i = int(np.argmax(np.abs(c)))
    peak = abs(c[i]) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12)
    return i - (len(a) - 1), peak


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reference")
    ap.add_argument("other")
    ap.add_argument("--windows", type=int, default=6)
    ap.add_argument("--win", type=float, default=30.0, help="window length for drift check (s)")
    a = ap.parse_args()
    ref, oth = load(a.reference), load(a.other)
    lag, peak = xcorr(ref, oth)
    off = lag / SR
    print(f"global offset: {off:+.4f} s  (peak {peak:.3f})")
    # drift check: windows of the reference, searched ±2 s around the global lag
    t0, t1 = max(0.0, -off), min(len(ref) / SR, len(oth) / SR - off)
    W = int(a.win * SR)
    for k in range(a.windows):
        ts = t0 + (t1 - t0 - a.win) * (k + 0.5) / a.windows
        s = int(ts * SR)
        seg = ref[s:s + W]
        o0 = s + lag - 2 * SR
        o1 = o0 + W + 4 * SR
        if o0 < 0 or o1 > len(oth) or np.std(seg) < 1e-4:
            continue
        l2, p2 = xcorr(seg, oth[o0:o1])
        print(f"  t_ref={ts:7.1f}s  offset {(o0 + l2 - s) / SR:+.4f} s  (peak {p2:.3f})")


if __name__ == "__main__":
    sys.exit(main())
