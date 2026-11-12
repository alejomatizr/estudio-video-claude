#!/usr/bin/env python3
"""Lee el QR desde fotogramas de un video renderizado, como lo vería un celular a distancia.

Para cada tiempo pedido extrae el fotograma, lo reduce a la escala que tendría en la
cámara de un teléfono a cierta distancia del televisor, y lo decodifica con dos lectores
independientes (zbarimg y OpenCV). Falla si alguno no lee la URL esperada.

    tools/media/.venv/bin/python scripts/qr_check.py final/loop.mp4 \
        --url https://example.com --at 1,20,50 --tv-inches 55 --distance 2
"""
import argparse, math, subprocess, sys, tempfile
from pathlib import Path

import cv2


def frame_at(video, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", video,
                    "-frames:v", "1", out], check=True)


def phone_scale(width_px, tv_inches, distance_m, phone_hfov_deg=70, phone_px=4000):
    """Fracción del ancho del fotograma que ve la cámara del teléfono, en píxeles del sensor."""
    tv_width_m = tv_inches * 0.0254 * 16 / math.hypot(16, 9)
    view_width_m = 2 * distance_m * math.tan(math.radians(phone_hfov_deg / 2))
    sensor_px_for_tv = phone_px * tv_width_m / view_width_m
    return min(1.0, sensor_px_for_tv / width_px)


def zbar(path):
    r = subprocess.run(["zbarimg", "-q", "--raw", path], capture_output=True, text=True)
    return r.stdout.strip()


def opencv(path):
    img = cv2.imread(path)
    data, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--url", required=True)
    ap.add_argument("--at", default="0", help="tiempos en s, separados por coma")
    ap.add_argument("--tv-inches", type=float, default=55)
    ap.add_argument("--distance", type=float, default=2.0, help="metros")
    ap.add_argument("--blur", type=float, default=1.0, help="sigma de desenfoque (cámara/movimiento)")
    a = ap.parse_args()

    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        for t in [float(x) for x in a.at.split(",")]:
            raw = f"{tmp}/f_{t}.png"
            frame_at(a.video, t, raw)
            img = cv2.imread(raw)
            s = phone_scale(img.shape[1], a.tv_inches, a.distance)
            sim = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            if a.blur > 0:
                sim = cv2.GaussianBlur(sim, (0, 0), a.blur)
            simp = f"{tmp}/sim_{t}.png"
            cv2.imwrite(simp, sim)
            res = {"zbar": zbar(simp), "opencv": opencv(simp)}
            good = all(v == a.url for v in res.values())
            ok &= good
            print(f"t={t:6.2f}s escala {s:.2f} ({sim.shape[1]}×{sim.shape[0]} px) "
                  f"zbar={'OK' if res['zbar'] == a.url else 'FALLA'} "
                  f"opencv={'OK' if res['opencv'] == a.url else 'FALLA'}")
    print("RESULTADO:", "OK" if ok else "FALLA")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
