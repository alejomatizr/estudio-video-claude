#!/usr/bin/env python3
"""Catálogo de efectos graves de cine (tools/samples/graves): clasifica y mide cada WAV.

Por archivo: tipo (boom, sub_drop, braam, drone, riser, downer, hit, whoosh, rumble, reverse, texture, stinger),
duración, punto de golpe (pico de energía, s), inicio audible (−20 dB, s), tonalidad si viene en el nombre ("(G#)",
"Angry E"), fracción de energía bajo 120 Hz y frecuencia dominante bajo 200 Hz.

    tools/media/.venv/bin/python scripts/fx_catalog.py            → projects/musica/cache/fx_catalog.json
    tools/media/.venv/bin/python scripts/fx_catalog.py --list     → tabla resumida
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "tools" / "samples" / "graves"
OUT = ROOT / "projects" / "musica" / "cache" / "fx_catalog.json"

RULES = [  # (regex sobre "carpeta/archivo" en minúsculas, tipo) — el primero que coincide gana
    (r"gunshot|pistol|shotgun|flash gun|impact gun|flash recive", "gunshot"),
    (r"sub.?drop|cinedrop|pm_cndp|subfall", "sub_drop"),
    (r"downer", "downer"),
    (r"braam", "braam"),
    (r"boom", "boom"),
    (r"rumble|lfe|sub.?sonic|sub wub|bass weight|low end elements", "rumble"),
    (r"drone|ambience|tension", "drone"),
    (r"riser|rise|swell", "riser"),
    (r"reverse", "reverse"),
    (r"whoosh|transition|pass\b|pan_", "whoosh"),
    (r"stinger|stutter", "stinger"),
    (r"texture|sequence|synth|sfx|sound_effect", "texture"),
    (r"impact|hit|thud|punch|slam|smash|ruin|angry|dramatic|drum", "hit"),
]
KEY_RE = re.compile(r"\(([A-G]#?b?)\)|\b([A-G]#?)\.wav$|\b([A-G]#?)\d?\.wav$")


def classify(rel: str) -> str:
    """Primero el nombre del archivo; si no dice nada, la carpeta (que a veces mezcla tipos: "Hits & Whooshes")."""
    folder, _, fname = rel.lower().rpartition("/")
    for s in (fname, folder):
        for rx, kind in RULES:
            if re.search(rx, s):
                return kind
    return "texture"


def key_of(name: str):
    m = re.search(r"\(([A-G][#b]?)\)", name) or re.search(r"\s([A-G][#b]?)\.wav$", name)
    return m.group(1) if m else None


def analyze(path: Path):
    import soundfile as sf
    from scipy.signal import butter, sosfilt
    x, sr = sf.read(str(path), dtype="float32", always_2d=True)
    m = x.mean(1)
    n = max(1, int(0.01 * sr))
    e = np.sqrt(np.convolve(m ** 2, np.ones(n) / n, "same") + 1e-12)
    pk = int(e.argmax())
    onset = int(np.argmax(e >= e.max() * 0.1))
    sos = butter(4, 120, "low", fs=sr, output="sos")
    lo = sosfilt(sos, m)
    low_frac = float((lo ** 2).sum() / ((m ** 2).sum() + 1e-12))
    seg = m[max(0, pk - sr // 4): pk + sr // 2]
    spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) if len(seg) > 64 else np.zeros(2)
    f = np.fft.rfftfreq(len(seg), 1 / sr) if len(seg) > 64 else np.zeros(2)
    band = (f > 20) & (f < 200)
    fdom = float(f[band][spec[band].argmax()]) if band.any() else 0.0
    return dict(sr=sr, ch=x.shape[1], dur=round(len(m) / sr, 3), peak_t=round(pk / sr, 3), onset_t=round(onset / sr, 3),
                peak_db=round(float(20 * np.log10(np.abs(m).max() + 1e-9)), 1), low_frac=round(low_frac, 3),
                f_low=round(fdom, 1))


def build():
    cat = []
    for p in sorted(LIB.rglob("*.wav")):
        if "/bajos/" in str(p):
            continue                                   # instrumentos de bajo: van por SFZ, no aquí
        rel = str(p.relative_to(LIB))
        try:
            a = analyze(p)
        except Exception as ex:                        # archivo dañado: se reporta y se salta
            print("no se pudo leer", rel, ex)
            continue
        cat.append(dict(file=str(p.relative_to(ROOT)), name=p.stem, lib=p.parent.name, kind=classify(rel),
                        key=key_of(p.name), **a))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(cat, indent=1))
    return cat


def load():
    return json.loads(OUT.read_text()) if OUT.exists() else build()


if __name__ == "__main__":
    cat = build()
    from collections import Counter
    print(len(cat), "efectos →", OUT.relative_to(ROOT))
    print(dict(Counter(c["kind"] for c in cat)))
    if "--list" in sys.argv:
        for c in sorted(cat, key=lambda c: (c["kind"], c["name"])):
            print(f"{c['kind']:9} {c['dur']:6.1f}s golpe@{c['peak_t']:5.2f}s grave {c['low_frac']:.2f} "
                  f"f0≈{c['f_low']:5.1f}Hz {c['key'] or '':3} {c['name'][:48]}")
