#!/usr/bin/env python3
"""Prueba las librerías de tools/samples/generos con el motor del estudio (scripts/orch.py), porque no puedo oírlas:
  1. inventario: cada .sfz → ¿carga?, regiones, rango de teclas, muestras que faltan, keyswitches
  2. render: una escala (instrumentos melódicos) o todas las teclas mapeadas (baterías/percusión) por .sfz elegido
  3. medición: pico, RMS, cuántas notas sonaron (onsets) vs. cuántas se pidieron, clics, afinación (pyin) en melódicos
Uso:
  tools/media/.venv/bin/python examples/generos/probar_librerias.py inventario
  tools/media/.venv/bin/python examples/generos/probar_librerias.py render
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "scripts"))
import orch  # noqa: E402

LIB = Path("tools/samples/generos")
OUT = Path("projects/musica/generos/pruebas")


def inventario():
    rows = []
    for sfz in sorted(LIB.rglob("*.sfz")):
        lib = sfz.relative_to(LIB).parts[0]
        try:
            inst = orch.load_instrument(str(sfz))
            regs = inst.regions
            miss = sum(1 for r in regs if not Path(r["_path"]).exists())
            lo = min((r["_lo"] for r in regs), default=None)
            hi = max((r["_hi"] for r in regs), default=None)
            rows.append(dict(lib=lib, sfz=str(sfz), ok=bool(regs) and miss == 0, regions=len(regs), missing=miss,
                             lo=lo, hi=hi, sw=inst.has_sw))
        except Exception as e:  # noqa: BLE001
            rows.append(dict(lib=lib, sfz=str(sfz), ok=False, error=f"{type(e).__name__}: {e}"[:160]))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "inventario.json").write_text(json.dumps(rows, indent=1))
    by = {}
    for r in rows:
        b = by.setdefault(r["lib"], [0, 0, 0])
        b[0] += 1; b[1] += r["ok"]; b[2] += r.get("regions", 0)
    for lib, (n, ok, regs) in by.items():
        print(f"{lib:24s} sfz={n:3d} cargan={ok:3d} regiones={regs}")
    for r in rows:
        if not r["ok"]:
            print("  FALLA", r["sfz"], r.get("error") or f"regiones={r.get('regions')} faltan={r.get('missing')}")


def render(picks):
    import librosa
    import soundfile as sf
    OUT.mkdir(parents=True, exist_ok=True)
    report = {}
    for name, (sfz, kind, fam) in picks.items():
        inst = orch.load_instrument(sfz)
        keys = sorted({k for r in inst.regions for k in range(r["_lo"], r["_hi"] + 1)} - {r.get("_sw") for r in inst.regions})
        if kind == "melodic":
            lo, hi = keys[0], keys[-1]
            mid = [p for p in keys if lo + (hi - lo) * 0.2 <= p <= lo + (hi - lo) * 0.8]
            notes = [p for p in mid if p % 12 in (0, 2, 4, 5, 7, 9, 11)][::2][:16]
            dur = 1.0
        else:
            notes = keys[:48]
            dur = 0.5
        tr = {"name": name, "sfz": sfz, "family": fam, "humanize": False, "pan": 0.0,
              "notes": [{"p": p, "b": i * dur * 2, "d": dur, "v": 100} for i, p in enumerate(notes)]}
        score = {"tempo": 120, "tracks": [tr], "room": {"rt60": 0.8, "er_db": -30, "tail_db": -40}}
        try:
            wav, rep = orch.render_score(score, OUT, stems=False, name=name)
        except Exception as e:  # noqa: BLE001
            report[name] = {"error": f"{type(e).__name__}: {e}"[:200]}
            print(f"{name:22s} ERROR {report[name]['error']}")
            continue
        y, sr = sf.read(wav, dtype="float32"); m = y.mean(1)
        on = librosa.onset.onset_detect(y=m, sr=sr, units="time", delta=0.08)
        rms = 20 * np.log10(np.sqrt(np.mean(m ** 2)) + 1e-9)
        res = dict(sfz=sfz, kind=kind, notas=len(notes), onsets=len(on), peak_db=round(20 * np.log10(np.abs(m).max() + 1e-9), 1),
                   rms_db=round(rms, 1), clics=rep["_mix"]["clicks"], rango=[keys[0], keys[-1]] if keys else None)
        if kind == "melodic":
            yy = librosa.resample(m, orig_sr=sr, target_sr=22050)
            f0, vf, _ = librosa.pyin(yy, fmin=40, fmax=2000, sr=22050, frame_length=4096)
            f0 = f0[vf & ~np.isnan(f0)]
            if len(f0):
                c = 100 * (librosa.hz_to_midi(f0) - np.round(librosa.hz_to_midi(f0)))
                res["afinacion_cents_mediana"] = round(float(np.median(np.abs(c))), 1)
        report[name] = res
        print(f"{name:22s} notas={res['notas']:3d} onsets={res['onsets']:3d} pico={res['peak_db']:6.1f} dB "
              f"rms={res['rms_db']:6.1f} clics={res['clics']} afin={res.get('afinacion_cents_mediana', '-')}")
    (OUT / "render_report.json").write_text(json.dumps(report, indent=1, default=float))


if __name__ == "__main__":
    if sys.argv[1] == "inventario":
        inventario()
    else:
        picks = json.loads(Path(sys.argv[2]).read_text())
        render(picks)
