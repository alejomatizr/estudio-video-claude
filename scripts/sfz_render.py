#!/usr/bin/env python3
"""Sampler SFZ mínimo en numpy: MIDI (o lista de notas) → WAV estéreo 48 kHz.

Sirve para las librerías libres del estudio (VSCO 2 CE, Sonatina) sin DAW ni sfizz.
Soporta: <control> default_path, #define $VAR, <global>/<master>/<group>/<region>, sample, key/lokey/hikey,
pitch_keycenter, lovel/hivel, tune, transpose, volume, amp_veltrack, ampeg_attack/ampeg_release, offset,
seq_length/seq_position (round robin), trigger=release se ignora. Sin loops: si la nota es más larga que la
muestra, termina con la muestra (las sustentadas de VSCO duran varios segundos).

    sfz_render.py INSTR.sfz IN.mid OUT.wav [--gain-db 0] [--tail 2.5] [--program-track 0]
    (como módulo)  render(sfz_path, notes=[(pitch, start_s, end_s, velocity), ...]) → np.ndarray (n, 2)
"""
from __future__ import annotations

import argparse
import re
import wave

from pathlib import Path

import numpy as np

SR = 48000
NOTE = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}


def note_num(v: str) -> int:
    v = v.strip().lower()
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    m = re.fullmatch(r"([a-g])([#b]?)(-?\d+)", v)
    if not m:
        raise ValueError(f"nota SFZ desconocida: {v}")
    n = NOTE[m[1]] + (1 if m[2] == "#" else -1 if m[2] == "b" else 0)
    return n + (int(m[3]) + 1) * 12          # convención SFZ: c4 = 60


def parse(sfz: Path, defines=None, base=None):
    """Devuelve lista de regiones (dict con opcodes heredados) y la carpeta base de muestras."""
    defines = dict(defines or {})
    base = base or sfz.parent
    text = sfz.read_text(errors="ignore")
    text = re.sub(r"//[^\n]*", "", text)
    regions, ctx = [], {"control": {}, "global": {}, "master": {}, "group": {}}
    level = None
    out_base = base
    # #include y #define
    lines = []
    for ln in text.splitlines():
        m = re.match(r'\s*#define\s+(\$\w+)\s+(\S+)', ln)
        if m:
            defines[m[1]] = m[2]
            continue
        m = re.match(r'\s*#include\s+"([^"]+)"', ln)
        if m:
            sub, _ = parse(sfz.parent / m[1], defines, base)
            regions.extend(sub)
            continue
        for k, v in defines.items():
            ln = ln.replace(k, v)
        lines.append(ln)
    tokens = re.split(r"(<\w+>)", "\n".join(lines))
    for tok in tokens:
        hm = re.fullmatch(r"<(\w+)>", tok.strip())
        if hm:
            level = hm[1]
            if level in ("global", "master", "group", "control"):
                ctx[level] = {}
                if level == "global":
                    ctx["master"], ctx["group"] = {}, {}
                if level == "master":
                    ctx["group"] = {}
            if level == "region":
                regions.append({**ctx["global"], **ctx["master"], **ctx["group"], "_dp": ctx["control"].get("default_path", "")})
            continue
        # opcodes: clave=valor; el valor de sample puede tener espacios hasta el siguiente opcode
        for m in re.finditer(r"(\w+)=(.*?)(?=\s+\w+=|\s*$)", tok.strip(), re.S):
            k, v = m[1], m[2].strip()
            if level == "region" and regions:
                regions[-1][k] = v
            elif level in ctx:
                ctx[level][k] = v
    for r in regions:
        r.setdefault("_base", str(out_base))
    return regions, out_base


def _read_wav(path: str) -> np.ndarray:
    with wave.open(path) as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    if sw == 2:
        x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
    elif sw == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3)
        x = ((b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16)) << 8 >> 8).astype(np.float32) / 8388608
    elif sw == 4:
        x = np.frombuffer(raw, "<i4").astype(np.float32) / 2147483648
    else:
        x = (np.frombuffer(raw, np.uint8).astype(np.float32) - 128) / 128
    x = x.reshape(-1, ch)
    if ch == 1:
        x = np.repeat(x, 2, 1)
    return x[:, :2], sr


_cache: dict = {}


def sample(path: str):
    if path not in _cache:
        _cache[path] = _read_wav(path)
    return _cache[path]


def resolve(r) -> str:
    p = (r["_dp"] + r["sample"]).replace("\\", "/")
    return str((Path(r["_base"]) / p).resolve())


def pick(regions, pitch, vel, rr):
    c = []
    for r in regions:
        if r.get("trigger", "attack") != "attack" or "sample" not in r:
            continue
        if "key" in r:
            lo = hi = note_num(r["key"])
        else:
            lo, hi = note_num(r.get("lokey", "0")), note_num(r.get("hikey", "127"))
        if not (lo <= pitch <= hi):
            continue
        if not (int(r.get("lovel", 0)) <= vel <= int(r.get("hivel", 127))):
            continue
        c.append(r)
    if not c:
        return None
    seqs = [r for r in c if "seq_length" in r]
    if seqs:
        L = int(seqs[0]["seq_length"])
        want = rr % L + 1
        c = [r for r in c if int(r.get("seq_position", 1)) == want] or c
    return c[0]


def render(sfz_path, notes, tail=2.5, gain_db=0.0) -> np.ndarray:
    regions, _ = parse(Path(sfz_path))
    if not regions:
        raise SystemExit(f"sin regiones en {sfz_path}")
    end = max(n[2] for n in notes) + tail
    out = np.zeros((int(end * SR) + 1, 2), np.float32)
    rr = {}
    for pitch, t0, t1, vel in notes:
        k = rr.get(pitch, 0); rr[pitch] = k + 1
        r = pick(regions, int(pitch), int(vel), k)
        if r is None:
            continue
        x, sr = sample(resolve(r))
        key = note_num(r.get("pitch_keycenter", r.get("key", "60")))
        cents = (pitch - key - int(r.get("transpose", 0))) * 100 + float(r.get("tune", 0))
        ratio = 2 ** (cents / 1200) * sr / SR              # paso de lectura por muestra de salida
        off = int(r.get("offset", 0))
        dur = t1 - t0
        rel = float(r.get("ampeg_release", 0.3))
        att = float(r.get("ampeg_attack", 0.0))
        nout = int(min((dur + rel) * SR, (len(x) - off) / ratio))
        if nout <= 8:
            continue
        pos = off + np.arange(nout) * ratio
        i = pos.astype(np.int64); f = (pos - i)[:, None]
        i = np.clip(i, 0, len(x) - 2)
        y = x[i] * (1 - f) + x[i + 1] * f
        env = np.ones(nout, np.float32)
        if att > 0:
            a = min(nout, int(att * SR)); env[:a] = np.linspace(0, 1, a)
        rs = int(dur * SR)
        if rs < nout:
            env[rs:] *= np.exp(-np.arange(nout - rs) / (max(rel, 0.01) * SR / 4.6))
        vt = float(r.get("amp_veltrack", 100)) / 100
        g = 10 ** ((float(r.get("volume", 0)) + gain_db) / 20) * ((1 - vt) + vt * (vel / 127) ** 2)
        s = int(t0 * SR)
        e = min(len(out), s + nout)
        out[s:e] += (y[: e - s] * (env[: e - s] * g)[:, None]).astype(np.float32)
    return out


def write_wav(path, x):
    pk = np.abs(x).max()
    if pk > 0.98:
        x = x * (0.98 / pk)
    y = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sfz"); ap.add_argument("mid"); ap.add_argument("out")
    ap.add_argument("--gain-db", type=float, default=0.0)
    ap.add_argument("--tail", type=float, default=2.5)
    a = ap.parse_args()
    import pretty_midi
    pm = pretty_midi.PrettyMIDI(a.mid)
    notes = [(n.pitch, n.start, n.end, n.velocity) for ins in pm.instruments for n in ins.notes]
    x = render(a.sfz, notes, a.tail, a.gain_db)
    write_wav(a.out, x)
    print(f"ok {a.out} {len(x)/SR:.2f}s · {len(notes)} notas · pico {np.abs(x).max():.2f}")


if __name__ == "__main__":
    main()
