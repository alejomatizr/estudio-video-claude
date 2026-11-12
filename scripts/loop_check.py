#!/usr/bin/env python3
"""Verifica que un video enlace sin salto visible al repetirse.

Compara el salto último→primer fotograma con el movimiento normal entre fotogramas
consecutivos (SSIM y diferencia media). El loop pasa si el salto no es mayor que el
percentil 99 del movimiento normal del propio video.

    tools/media/.venv/bin/python scripts/loop_check.py final/loop.mp4
"""
import argparse, subprocess, sys

import numpy as np
from skimage.metrics import structural_similarity as ssim


def frames(video, w=480, h=270):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={w}:{h}",
                        "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    a = ap.parse_args()
    f = frames(a.video)
    diffs = np.abs(np.diff(f.astype(np.int16), axis=0)).mean(axis=(1, 2))
    seam_diff = np.abs(f[-1].astype(np.int16) - f[0]).mean()
    seam_ssim = ssim(f[-1], f[0], data_range=255)
    p99 = np.percentile(diffs, 99)
    ok = seam_diff <= max(p99, 0.5)
    print(f"fotogramas: {len(f)}")
    print(f"salto último→primero: diferencia media {seam_diff:.3f}, SSIM {seam_ssim:.4f}")
    print(f"movimiento normal: mediana {np.median(diffs):.3f}, p99 {p99:.3f}, máx {diffs.max():.3f}")
    print("RESULTADO:", "OK (sin salto visible)" if ok else "FALLA (el corte del loop se nota)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
