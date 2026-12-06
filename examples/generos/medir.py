#!/usr/bin/env python3
"""Mide y masteriza el muestrario (no puedo oírlo):
  · loudness integrado (pyloudnorm), pico, clics del render
  · balance por grupo (batería/percusión, bajo, armonía, melodía) desde los stems y los carriles de audio
  · verificaciones de groove sobre el AUDIO: swing del hi-hat y empuje del redoblante (lo-fi), dembow en la grilla
    (reggaetón), clave rítmica de la guacharaca (cumbia)
  · master: recorta la cola, lleva cada pieza a −14 LUFS con limitador a −1.5 dBFS, y arma muestrario.mp3
Uso: tools/media/.venv/bin/python examples/generos/medir.py
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "scripts"))
import librosa  # noqa: E402
import pyloudnorm as pyln  # noqa: E402
import soundfile as sf  # noqa: E402

OUT = Path("projects/musica/generos/out")
FIN = Path("projects/musica/generos/final")
ORDER = ["reggaeton", "lofi", "cumbia", "funk", "synthwave", "trap"]
TEMPO = dict(reggaeton=92, lofi=82, cumbia=92, funk=104, synthwave=100, trap=140)
GROUPS = {"bateria": ("rock_", "jazz_", "perc_"), "bajo": ("bass", "808"), "armonia": ("epiano", "gtr", "acordeon_acordes", "pad"),
          "melodia": ("vibes", "pluck", "arp", "bell", "acordeon_melodia", "sax")}


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def onsets(path, delta=0.07):
    y, sr = sf.read(path, dtype="float32"); m = y.mean(1) if y.ndim > 1 else y
    return librosa.onset.onset_detect(y=m, sr=sr, units="time", delta=delta, backtrack=False)


def group_of(name):
    for g, pre in GROUPS.items():
        if name.startswith(pre):
            return g
    return "otros"


def measure(nm):
    D = OUT / nm
    rep = json.loads((D / f"{nm}_report.json").read_text())
    score = json.loads((D / f"{nm}_score.json").read_text())
    y, sr = sf.read(D / f"{nm}.wav", dtype="float32")
    lufs = pyln.Meter(sr).integrated_loudness(y)
    acc = {}
    for tr in score["tracks"]:
        f = D / f"stem_{tr['name']}.wav"
        if f.exists():
            x, _ = sf.read(f, dtype="float32")
            acc.setdefault(group_of(tr["name"]), []).append(x)
    for it in score.get("audio", []):
        x, _ = sf.read(it["file"], dtype="float32", always_2d=True)
        x = x * 10 ** (it.get("gain_db", 0) / 20)
        s0 = int(round(float(it.get("t", 0)) * sr))                  # cada golpe de 808 en su tiempo, no todos en 0
        x = np.vstack([np.zeros((max(0, s0), x.shape[1]), np.float32), x[max(0, -s0):]])
        g = group_of(it.get("_lane") or ("808" if "808" in it["file"] else "otros"))
        acc.setdefault(g, []).append(x)
    bal = {}
    for g, xs in acc.items():
        n = max(len(x) for x in xs); s = np.zeros((n, 2), np.float32)
        for x in xs:
            s[:len(x)] += x if x.shape[1] == 2 else np.repeat(x, 2, 1)
        act = np.abs(s).max(1) > 1e-4
        bal[g] = round(float(db(s[act])), 1) if act.any() else None
    return dict(lufs=round(lufs, 1), peak=rep["_mix"]["peak"], clics=rep["_mix"]["clicks"], dur=round(len(y) / sr, 1), grupos=bal)


def groove_checks():
    res = {}
    spb = 60 / TEMPO["lofi"]
    on = onsets(OUT / "lofi" / "stem_jazz_hh.wav")
    ph = (on / spb) % 1.0                                            # fase dentro del tiempo: 0 = negra, ~0.6 = corchea con swing
    off = ph[(ph > 0.3) & (ph < 0.85)]
    res["lofi_swing_corchea_medida"] = round(float(np.median(off)), 3) if len(off) else None
    def late(f):
        return np.median([((t / spb) - round(t / spb)) * spb * 1000 for t in onsets(f)])
    ref = late(OUT / "lofi" / "stem_jazz_kick.wav")                   # el bombo no lleva empuje: es la referencia
    res["lofi_redoblante_tarde_vs_bombo_ms"] = round(float(late(OUT / "lofi" / "stem_jazz_snare.wav") - ref), 1)
    spb = 60 / TEMPO["reggaeton"]
    on = onsets(OUT / "reggaeton" / "stem_rock_snare.wav")
    pos = np.round(((on / spb) % 4) * 4) / 4
    u, c = np.unique(pos, return_counts=True)
    res["dembow_redoblante_posiciones"] = dict(zip([float(x) for x in u], [int(x) for x in c]))
    spb = 60 / TEMPO["cumbia"]
    on = onsets(OUT / "cumbia" / "stem_perc_guiro_hit.wav")              # el raspado largo tiene muchos ataques internos
    pos = np.round(((on / spb) % 1) * 4) / 4
    u, c = np.unique(pos, return_counts=True)
    res["guacharaca_cortas_fases"] = dict(zip([float(x) for x in u], [int(x) for x in c]))
    return res


def master(nm):
    FIN.mkdir(parents=True, exist_ok=True)
    y, sr = sf.read(OUT / nm / f"{nm}.wav", dtype="float32")
    env = np.abs(y).max(1); last = np.nonzero(env > 10 ** (-60 / 20))[0][-1]
    y = y[:min(len(y), last + int(0.8 * sr))]
    k = int(0.6 * sr); y[-k:] *= np.linspace(1, 0, k)[:, None]
    tmp = FIN / f"_{nm}.wav"; sf.write(tmp, y, sr, subtype="FLOAT")
    gain = -14.0 - pyln.Meter(sr).integrated_loudness(y)
    dst = FIN / f"{nm}.wav"
    for _ in range(3):
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", str(tmp), "-af",
                        f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=2:release=60:level=disabled",
                        "-c:a", "pcm_s24le", str(dst)], check=True)
        z, _ = sf.read(dst, dtype="float32"); L = pyln.Meter(sr).integrated_loudness(z)
        if abs(L + 14) < 0.3:
            break
        gain += -14 - L
    tmp.unlink()
    return round(L, 1), round(float(20 * np.log10(np.abs(z).max())), 1)


if __name__ == "__main__":
    report = {}
    for nm in ORDER:
        report[nm] = measure(nm)
        report[nm]["master_lufs"], report[nm]["master_pico_db"] = master(nm)
        print(nm, json.dumps(report[nm], ensure_ascii=False))
    report["groove"] = groove_checks()
    print("groove", json.dumps(report["groove"], ensure_ascii=False))
    # muestrario: las seis piezas con 1.5 s de silencio entre cada una
    lst = FIN / "_lista.txt"; sil = FIN / "_sil.wav"
    sf.write(sil, np.zeros((int(1.5 * 48000), 2), np.float32), 48000, subtype="PCM_24")
    lst.write_text("".join(f"file '{(FIN / f'{n}.wav').resolve()}'\nfile '{sil.resolve()}'\n" for n in ORDER))
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c:a", "libmp3lame", "-b:a", "320k", str(FIN / "muestrario_generos.mp3")], check=True)
    for n in ORDER:
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", str(FIN / f"{n}.wav"), "-c:a", "libmp3lame",
                        "-b:a", "320k", str(FIN / f"{n}.mp3")], check=True)
    lst.unlink(); sil.unlink()
    (FIN / "medicion.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print("listo:", FIN / "muestrario_generos.mp3")
