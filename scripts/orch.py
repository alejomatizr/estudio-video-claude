#!/usr/bin/env python3
"""Motor orquestal del estudio: partitura (dict/JSON) → stems + mezcla WAV, con las librerías SFZ libres.

Reemplaza a sfz_render.py (que queda por compatibilidad). Implementa el plan de sound-design/MOCKUP-MIDI.md §6:
  · SFZ: <control>/<global>/<master>/<group>/<region>, #define, #include, default_path, WAV y FLAC (soundfile).
  · Selección: key/lokey/hikey, lovel/hivel, sw_last + sw_default (keyswitch por articulación), trigger
    attack/first/legato, seq_length/seq_position, lorand/hirand, xfin/xfout por vel y CC1 (todas las capas suenan).
  · Ganancia: volume, group_volume, master_volume, amplitude, gain_cc1/volume_cc1, set_cc1, amp_veltrack.
  · Envolvente ADSR (ampeg_delay/attack/hold/decay/sustain/release, ampeg_vel2attack), release desde el nivel actual.
  · Filtro: fil_type lpf_1p/lpf_2p, cutoff, cutoff_cc1, fil_keytrack/keycenter, fil_veltrack; y filtro dinámico
    propio para VSCO (las notas suaves más oscuras). Crossfade sintético entre capas de velocidad de VSCO por CC1.
  · Loops: loop_mode/loop_start/loop_end (desenrollado con crossfade) y loop automático para muestras sin loop.
  · Remuestreo soxr HQ (transposición + 44.1→48 kHz en un paso), caché.
  · Humanización AR(1) por pista (semilla estable), compensación de ataque medida, legato simulado, gates por
    articulación, curvas de CC por intención (swell, crescendo, arco de frase).
  · Escenario: paneo de potencia constante con ancho, reflexiones tempranas + cola por envío, EQ por sección.

Ejecutar con tools/media/.venv/bin/python (soundfile, soxr, scipy).

Partitura:
{
  "tempo": 124 | [[beat, bpm], ...] (escalones; "ramp": true para rampas lineales),
  "seed": 7, "length": 30.0 (opcional, s), "room": {"er_db": -14, "tail_db": -18, "rt60": 2.2},
  "tracks": [{
     "name": "celli", "sfz": "<ruta .sfz>", "family": "strings|brass|woodwinds|perc|keys|voices|plucked",
     "pan": 0.35, "width": 0.5, "gain_db": 0, "send_db": 0, "humanize": true, "legato": false,
     "art": "spiccato" (keyswitch por defecto si el .sfz tiene sw_*), "dyn_filter": true|false|null(auto),
     "xfade": 18 (zona de crossfade sintético entre capas de velocidad; 0 = apagado),
     "notes": [{"p": 50 | "d3", "b": 0.0 (beat) | "t": 0.0 (s), "d": 0.25 (beats|s), "v": 90, "art": "..."}],
     "cc1": [[beat, valor], ...] | {"shape": "swell|cresc|dim|phrase", "from": b0, "to": b1, "lo": 40, "hi": 110},
     "cc11": igual que cc1 (por defecto 110)
  }]}
"""
from __future__ import annotations

import json
import re
import sys
import zlib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np

SR = 48000
CTRL = 48                                  # resolución de control: 1 ms
ROOT = Path(__file__).resolve().parents[1]
CACHE_DIR = ROOT / "projects" / "musica" / "orquesta" / "cache"

# ───────────────────────────────────────────── SFZ
NOTE = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}


def note_num(v) -> int:
    if isinstance(v, (int, np.integer)):
        return int(v)
    v = str(v).strip().lower()
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    m = re.fullmatch(r"([a-g])([#b]?)(-?\d+)", v)
    if not m:
        raise ValueError(f"nota desconocida: {v}")
    return NOTE[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]] + (int(m[3]) + 1) * 12   # c4 = 60


def _f(r, k, d=0.0):
    try:
        return float(r.get(k, d))
    except ValueError:
        return d


@dataclass
class Instrument:
    path: Path
    regions: list
    control: dict
    sw_labels: dict = field(default_factory=dict)    # articulación (minúsculas) → nota del keyswitch
    sw_default: int | None = None
    has_sw: bool = False


def _tokens(sfz: Path, defines: dict, depth=0, root: Path | None = None):
    # spec SFZ: los #include son relativos al .sfz RAÍZ (Big Rusty / Virtuosity anidan includes así);
    # si no existe ahí, se prueba relativo al archivo que incluye (compatibilidad con mapas sueltos)
    root = root or sfz.parent
    text = re.sub(r"//[^\n]*", "", sfz.read_text(errors="ignore"))
    out = []
    for ln in text.splitlines():
        m = re.match(r'\s*#define\s+(\$\w+)\s+(\S+)', ln)
        if m:
            defines[m[1]] = m[2]; continue
        for k in sorted(defines, key=len, reverse=True):
            ln = ln.replace(k, defines[k])
        m = re.match(r'\s*#include\s+"([^"]+)"', ln)
        if m and depth < 8:
            inc = root / m[1].replace("\\", "/")
            if not inc.exists():
                inc = sfz.parent / m[1].replace("\\", "/")
            if inc.exists():
                out.extend(_tokens(inc, defines, depth + 1, root))
            continue
        for k in sorted(defines, key=len, reverse=True):
            ln = ln.replace(k, defines[k])
        out.append(ln)
    return out


@lru_cache(maxsize=64)
def load_instrument(path: str) -> Instrument:
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    defines = {}
    for bank in list(p.parent.glob("*.bank.xml")) + list(p.parent.parent.glob("*.bank.xml")):   # variables de Sforzando
        for nm, val in re.findall(r'<Define\s+name="(\$\w+)"\s+value="([^"]*)"', bank.read_text(errors="ignore")):
            defines.setdefault(nm, val)
    lines = _tokens(p, defines)
    parts = re.split(r"(<\w+>)", "\n".join(lines))
    ctx = {"control": {}, "global": {}, "master": {}, "group": {}}
    level, regions = None, []
    for tok in parts:
        h = re.fullmatch(r"<(\w+)>", tok.strip())
        if h:
            level = h[1]
            if level == "global":
                ctx["global"], ctx["master"], ctx["group"] = {}, {}, {}
            elif level == "master":
                ctx["master"], ctx["group"] = {}, {}
            elif level == "group":
                ctx["group"] = {}
            elif level == "region":
                regions.append({**ctx["global"], **ctx["master"], **ctx["group"]})
            continue
        for m in re.finditer(r"(\w+)=(.*?)(?=\s+\w+=|\s*$)", tok.strip(), re.S):
            k, v = m[1], m[2].strip()
            if level == "region" and regions:
                regions[-1][k] = v
            elif level in ctx:
                ctx[level][k] = v
    dp = ctx["control"].get("default_path", "")
    inst = Instrument(p, [], ctx["control"])
    for r in regions:
        if "sample" not in r or r.get("sample", "").startswith("*"):
            continue
        rel = (dp + r["sample"]).replace("\\", "/")
        cand = p.parent / rel
        if not cand.exists():                          # mapas incluidos cargados sueltos: rutas relativas al padre
            for up in (p.parent.parent, p.parent.parent.parent):
                if (up / rel).exists():
                    cand = up / rel; break
        r["_path"] = str(cand.resolve())
        if "key" in r:
            r["_lo"] = r["_hi"] = note_num(r["key"])
            r.setdefault("pitch_keycenter", r["key"])
        else:
            r["_lo"], r["_hi"] = note_num(r.get("lokey", 0)), note_num(r.get("hikey", 127))
        r["_kc"] = note_num(r.get("pitch_keycenter", 60))
        r["_lv"], r["_hv"] = int(_f(r, "lovel", 0)), int(_f(r, "hivel", 127))
        if "sw_last" in r:
            inst.has_sw = True
            r["_sw"] = note_num(r["sw_last"])
            lab = r.get("sw_label", "")
            if lab:
                inst.sw_labels[lab.lower()] = r["_sw"]
            if "sw_default" in r and inst.sw_default is None:
                inst.sw_default = note_num(r["sw_default"])
        inst.regions.append(r)
    return inst


def find_sw(inst: Instrument, art: str | None):
    if not inst.has_sw:
        return None
    if art:
        a = art.lower()
        alias = {"sustain": ["sus", "sustain", "vib"], "spiccato": ["spic"], "pizz": ["pizz"], "tremolo": ["trem"],
                 "staccato": ["stac"], "marcato": ["marc"], "legato": ["sus", "leg"]}.get(a, [a])
        for lab, n in inst.sw_labels.items():
            if any(x in lab for x in alias):
                return n
    return inst.sw_default if inst.sw_default is not None else min(r["_sw"] for r in inst.regions if "_sw" in r)


# ───────────────────────────────────────────── muestras
_samples: dict = {}


def sample(path: str):
    if path not in _samples:
        import soundfile as sf
        x, sr = sf.read(path, dtype="float32", always_2d=True)
        if x.shape[1] == 1:
            x = np.repeat(x, 2, 1)
        _samples[path] = (np.ascontiguousarray(x[:, :2]), sr)
    return _samples[path]


def rms_env(x, sr, win=0.006):
    n = max(1, int(win * sr))
    return np.sqrt(np.convolve((x ** 2).mean(1), np.ones(n) / n, "same") + 1e-12)


@lru_cache(maxsize=4096)
def onset_info(path: str):
    """(latencia de −20 dB, offset de meseta −3 dB) en segundos de la muestra cruda."""
    x, sr = sample(path)
    e = rms_env(x[: int(1.2 * sr)], sr)
    pk = e.max() + 1e-9
    lat = int(np.argmax(e >= pk * 0.1)) / sr
    plat = int(np.argmax(e >= pk * 0.707)) / sr
    return lat, plat


def unroll(x, ls, le, need, X):
    if need <= le or le - ls < 64:
        return x
    L = le - ls
    seg = x[ls:le].copy()
    X = min(X, L // 2, ls)
    if X > 8:
        w = np.sin(0.5 * np.pi * np.linspace(0, 1, X))[:, None].astype(np.float32)
        seg[-X:] = seg[-X:] * np.cos(0.5 * np.pi * np.linspace(0, 1, X))[:, None] + x[ls - X:ls] * w
    reps = int(np.ceil((need - ls) / L)) + 1
    return np.concatenate([x[:ls]] + [seg] * reps)[: need + 1]


@lru_cache(maxsize=4096)
def auto_loop(path: str):
    """Puntos de loop para muestras sin loop: tramo estable, ≥1.2 s, correlación máxima. Caché en disco."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cf = CACHE_DIR / "loops.json"
    db = json.loads(cf.read_text()) if cf.exists() else {}
    if path in db:
        return tuple(db[path]) if db[path] else None
    x, sr = sample(path)
    n = len(x)
    res = None
    if n > 2.2 * sr:
        e = 20 * np.log10(rms_env(x, sr, 0.05) + 1e-9)
        lat, plat = onset_info(path)
        a = int(max(plat + 0.25, 0.6) * sr)
        tail = np.where(e > e[a:].max() - 9)[0]
        b = int(tail.max()) - int(0.15 * sr) if len(tail) else n - int(0.3 * sr)
        if b - a > 1.3 * sr:
            ls0 = a
            mono = x.mean(1)
            w = int(0.012 * sr)
            ref = mono[ls0 - w: ls0 + w]
            best, le = -2, b
            for c in range(max(ls0 + int(1.2 * sr), b - int(0.6 * sr)), b, 16):
                seg = mono[c - w: c + w]
                k = float(np.dot(ref, seg) / (np.linalg.norm(ref) * np.linalg.norm(seg) + 1e-9))
                if k > best:
                    best, le = k, c
            res = (ls0, le)
    db[path] = list(res) if res else None
    cf.write_text(json.dumps(db))
    return res


_rs_cache: dict = {}


def resampled(path: str, cents: float, need_src: int, loop):
    """Muestra (desenrollada si hace falta) transpuesta y convertida a 48 kHz con soxr HQ."""
    import soxr
    x, sr = sample(path)
    c = round(cents)
    if loop and need_src > loop[1]:
        need_b = int(np.ceil(need_src / (2 * sr)) * 2 * sr)            # cuantiza a 2 s para el caché
    else:
        need_b, loop = 0, None
    key = (path, c, need_b)
    if key not in _rs_cache:
        src = unroll(x, loop[0], loop[1], need_b, int(0.12 * sr)) if loop else x
        y = soxr.resample(src, sr * 2 ** (c / 1200), SR, "HQ").astype(np.float32)
        if len(_rs_cache) > 1500:
            _rs_cache.clear()
        _rs_cache[key] = y
    return _rs_cache[key]


# ───────────────────────────────────────────── tiempo, curvas
class TempoMap:
    def __init__(self, tempo, ramp=False):
        pts = [[0.0, float(tempo)]] if np.isscalar(tempo) else [[float(b), float(t)] for b, t in tempo]
        self.pts, self.ramp = pts, ramp

    def bpm(self, b):
        p = self.pts
        for i in range(len(p) - 1, -1, -1):
            if b >= p[i][0]:
                if self.ramp and i + 1 < len(p):
                    u = (b - p[i][0]) / (p[i + 1][0] - p[i][0])
                    return p[i][1] + u * (p[i + 1][1] - p[i][1])
                return p[i][1]
        return p[0][1]

    def sec(self, beat):
        if np.isscalar(self.pts) or len(self.pts) == 1 and not self.ramp:
            return beat * 60 / self.pts[0][1]
        n = max(1, int(beat * 64))
        bs = np.linspace(0, beat, n + 1)
        return float(np.trapezoid([60 / self.bpm(b) for b in bs], bs))


def curve(spec, tm: TempoMap, n_ctrl: int, default: float):
    """CC por intención → array a 1 ms."""
    t = np.arange(n_ctrl) / (SR / CTRL)
    if spec is None:
        return np.full(n_ctrl, default, np.float32)
    if isinstance(spec, (int, float)):
        return np.full(n_ctrl, float(spec), np.float32)
    if isinstance(spec, dict):
        specs = spec.get("segments", [spec])
        out = np.full(n_ctrl, float(spec.get("base", default)), np.float32)
        for s in specs:
            t0, t1 = tm.sec(s["from"]), tm.sec(s["to"])
            lo, hi = float(s.get("lo", 40)), float(s.get("hi", 110))
            m = (t >= t0) & (t <= t1)
            u = (t[m] - t0) / max(t1 - t0, 1e-3)
            sh = s["shape"]
            if sh == "swell":
                v = lo + (hi - lo) * np.sin(np.pi * u) ** s.get("p", 1.5)
            elif sh == "cresc":
                v = lo + (hi - lo) * u ** s.get("g", 2.0)
            elif sh == "dim":
                v = hi - (hi - lo) * u ** 0.6
            elif sh == "phrase":
                ss = np.clip((u - 0.8) / 0.2, 0, 1); ss = ss * ss * (3 - 2 * ss)
                v = lo + (hi - lo) * np.sin(np.pi * u) ** 1.2 - s.get("end_drop", 20) * ss
            else:
                v = np.full(m.sum(), hi)
            out[m] = v
            out[t > t1] = out[m][-1] if m.any() else out[t > t1]
        return out
    pts = sorted([(tm.sec(b), float(v)) for b, v in spec])
    return np.interp(t, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)


def wobble(n, rng, sigma=2.5, hz=0.7):
    w = rng.standard_normal(n // 200 + 4)
    w = np.convolve(w, np.hanning(9) / np.hanning(9).sum(), "same")
    return (np.interp(np.arange(n), np.arange(len(w)) * 200, w) * sigma / (w.std() + 1e-9)).astype(np.float32)


# ───────────────────────────────────────────── humanización
HUMAN = {  # σ inicio (s), σ vel, ρ, σ cents
    "strings_long": (0.014, 4, 0.7, 2.0), "strings_short": (0.006, 4, 0.7, 1.0),
    "woodwinds": (0.010, 4, 0.7, 2.0), "brass": (0.010, 4, 0.7, 2.0), "perc": (0.003, 3, 0.6, 0.0),
    "keys": (0.007, 4, 0.6, 0.0), "plucked": (0.007, 4, 0.6, 0.0), "voices": (0.015, 4, 0.7, 2.0),
}
SHORT = {"spiccato", "staccato", "pizz", "pizzicato", "marcato", "staccatissimo", "col_legno", "hit"}
GATE = {"legato": 1.0, "tenuto": 0.96, "sustain": 0.96, "detache": 0.8, "marcato": 0.78, "staccato": 0.4,
        "staccatissimo": 0.2}


def seeded(seed, name):
    return np.random.default_rng([int(seed), zlib.crc32(name.encode())])


# ───────────────────────────────────────────── filtro variable por bloques
def lpf_var(y, fc, poles=1):
    """Pasa-bajos de 1 polo (o 2 en cascada) con frecuencia de corte variable (array por muestra)."""
    from scipy.signal import lfilter
    blk = 64
    out = np.empty_like(y)
    for _ in range(poles):
        zi = np.zeros((1, y.shape[1]))
        for s in range(0, len(y), blk):
            f = float(np.clip(fc[min(s + blk // 2, len(fc) - 1)], 20, 0.45 * SR))
            a = np.exp(-2 * np.pi * f / SR)
            seg, zi = lfilter([1 - a], [1, -a], y[s:s + blk], axis=0, zi=zi)
            out[s:s + blk] = seg
        y = out.copy()
    return out


def biquad(kind, f0, q=0.707, gain_db=0.0):
    """Coeficientes del Audio EQ Cookbook (RBJ)."""
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q); c = np.cos(w)
    if kind == "hp":
        b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]; a = [1 + al, -2 * c, 1 - al]
    elif kind == "lp":
        b = [(1 - c) / 2, 1 - c, (1 - c) / 2]; a = [1 + al, -2 * c, 1 - al]
    elif kind == "peak":
        b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    elif kind == "hshelf":
        sq = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) + (A - 1) * c + sq), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sq)]
        a = [(A + 1) - (A - 1) * c + sq, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sq]
    else:
        raise ValueError(kind)
    return np.array(b) / a[0], np.array(a) / a[0]


SECTION_EQ = {   # §5.3 (inferido): limpieza de graves y aire por familia
    "strings": [("hp", 35, 0.707, 0), ("peak", 250, 0.9, -1.5)],
    "brass": [("hp", 40, 0.707, 0), ("peak", 300, 0.9, -1.0)],
    "woodwinds": [("hp", 120, 0.707, 0)], "voices": [("hp", 90, 0.707, 0)],
    "perc": [("hp", 28, 0.707, 0)], "keys": [("hp", 40, 0.707, 0)], "plucked": [("hp", 60, 0.707, 0)],
}


# ───────────────────────────────────────────── voces
def ampenv(n, r, vel, dur_s, rel_s=None):
    sr = SR
    dl = _f(r, "ampeg_delay"); at = max(0.0, _f(r, "ampeg_attack") + _f(r, "ampeg_vel2attack") * vel / 127)
    ho = _f(r, "ampeg_hold"); de = _f(r, "ampeg_decay"); su = _f(r, "ampeg_sustain", 100) / 100
    rl = _f(r, "ampeg_release", 0.3) if rel_s is None else rel_s
    t = np.arange(n) / sr
    e = np.zeros(n, np.float32)
    a0, a1 = dl, dl + at
    e[t >= a0] = 1.0
    if at > 0:
        m = (t >= a0) & (t < a1); e[m] = (t[m] - a0) / at
    if de > 0 and su < 1:
        m = t >= a1 + ho
        e[m] = su + (1 - su) * np.exp(-(t[m] - a1 - ho) / (de / 4.6))
    k = int(dur_s * sr)
    if k < n:
        lvl = e[k - 1] if k > 0 else 0.0
        e[k:] = lvl * np.exp(-(t[k:] - dur_s) / (max(rl, 0.01) / 4.6))
    f = min(n, int(0.005 * sr))
    if f > 1:
        e[-f:] *= np.linspace(1, 0, f)
    return e


@dataclass
class Note:
    p: int; t0: float; t1: float; v: int; art: str | None; legato_in: bool = False; tune: float = 0.0
    legato_out: bool = False


def schedule(tr, tm: TempoMap, rng):
    fam = tr.get("family", "strings")
    notes = []
    for n in tr["notes"]:
        if "t" in n:
            t0 = float(n["t"]); t1 = t0 + float(n["d"])
        else:
            t0 = tm.sec(float(n["b"])); t1 = tm.sec(float(n["b"]) + float(n["d"]))
        notes.append(Note(note_num(n["p"]), t0, t1, int(n.get("v", 90)), n.get("art", tr.get("art"))))
    notes.sort(key=lambda x: (x.t0, x.p))
    # gate por articulación
    for x in notes:
        g = GATE.get((x.art or "").lower())
        if g and not tr.get("legato"):
            x.t1 = x.t0 + (x.t1 - x.t0) * g
    # legato: solapamiento 50 ms con la siguiente nota de la misma línea
    if tr.get("legato"):
        for a, b in zip(notes, notes[1:]):
            if b.t0 - a.t1 < 0.03 and b.t0 > a.t0 + 0.05:
                a.t1 = b.t0 + 0.06
                a.legato_out = True
                b.legato_in = True
    if tr.get("humanize", True):
        key = fam + ("_short" if (tr.get("art") or "") in SHORT else "_long") if fam == "strings" else fam
        st, sv, rho, sc = HUMAN.get(key, HUMAN["strings_long"])
        d = dv = 0.0
        for x in notes:
            d = rho * d + np.sqrt(1 - rho ** 2) * rng.normal(0, st)
            dv = rho * dv + np.sqrt(1 - rho ** 2) * rng.normal(0, sv)
            sh = d + rng.normal(0, st / 3)
            x.t0 = max(0.0, x.t0 + sh); x.t1 = max(x.t0 + 0.03, x.t1 + sh + rng.normal(0, 1.5 * st))
            x.v = int(np.clip(round(x.v + dv), 1, 127))
            x.tune = rng.normal(0, sc)
    return notes


def cc_ok(inst, r):
    """Condiciones loccN/hiccN contra el valor inicial del controlador (set_ccN o 0; p. ej. pedal 64 suelto)."""
    for k, v in r.items():
        m = re.fullmatch(r"(lo|hi)cc(\d+)", k)
        if m and m[2] != "1":
            val = _f(inst.control, f"set_cc{m[2]}", 0.0)
            if (m[1] == "lo" and val < float(v)) or (m[1] == "hi" and val > float(v)):
                return False
    return True


def candidates(inst, x: Note, sw, active, rr_count, rng, xfade):
    """Regiones que suenan para la nota, con su peso estático (vel); las capas por CC1 se resuelven aparte."""
    r_all = [r for r in inst.regions if r["_lo"] <= x.p <= r["_hi"]
             and ("_sw" not in r or sw is None or r["_sw"] == sw) and cc_ok(inst, r)]
    trig_ok = []
    for r in r_all:
        tg = r.get("trigger", "attack")
        if tg == "attack" or (tg == "first" and not active) or (tg == "legato" and active):
            trig_ok.append(r)
    if not trig_ok:            # p.ej. Legato.sfz sin estado: toma "first"
        trig_ok = [r for r in r_all if r.get("trigger") in ("first", "legato")][:]
    # crossfade por velocidad declarado
    out = []
    for r in trig_ok:
        if "xfin_lovel" in r or "xfout_lovel" in r:
            g = 1.0
            if "xfin_lovel" in r:
                lo, hi = _f(r, "xfin_lovel"), _f(r, "xfin_hivel", 127)
                g *= np.clip((x.v - lo) / max(hi - lo, 1), 0, 1)
            if "xfout_lovel" in r:
                lo, hi = _f(r, "xfout_lovel"), _f(r, "xfout_hivel", 127)
                g *= 1 - np.clip((x.v - lo) / max(hi - lo, 1), 0, 1)
            if g > 1e-3:
                out.append((r, float(np.sin(np.pi / 2 * g)) if r.get("xf_velcurve", "power") == "power" else float(g)))
        elif r["_lv"] <= x.v <= r["_hv"] or xfade:
            out.append((r, 1.0))
    # round robin: seq y lorand/hirand
    seq = [o for o in out if "seq_length" in o[0]]
    if seq:
        L = int(_f(seq[0][0], "seq_length", 1)); want = rr_count % L + 1
        keep = [o for o in seq if int(_f(o[0], "seq_position", 1)) == want] or seq
        out = [o for o in out if "seq_length" not in o[0]] + keep
    rnd = rng.random()
    out = [o for o in out if not ("lorand" in o[0] or "hirand" in o[0])
           or _f(o[0], "lorand", 0) <= rnd < _f(o[0], "hirand", 1)] or out[:1]
    return out


def render_track(tr, tm: TempoMap, n_out: int, seed: int):
    inst = load_instrument(tr["sfz"])
    rng = seeded(seed, tr["name"])
    notes = schedule(tr, tm, rng)
    fam = tr.get("family", "strings")
    n_ctrl = n_out // CTRL + 2
    cc1 = curve(tr.get("cc1"), tm, n_ctrl, _f(inst.control, "set_cc1", 100))
    cc11 = curve(tr.get("cc11"), tm, n_ctrl, 110)
    if tr.get("humanize", True) and fam not in ("perc", "plucked", "keys"):
        cc11 = np.clip(cc11 + wobble(n_ctrl, rng, 2.0), 1, 127)
    up = lambda c, s, n: np.interp(np.arange(n) + s, np.arange(len(c)) * CTRL, c).astype(np.float32)
    sw = find_sw(inst, tr.get("art"))
    xfade = int(tr.get("xfade", 18)) if fam not in ("perc", "plucked", "keys") else 0
    dynf = tr.get("dyn_filter")
    out = np.zeros((n_out, 2), np.float32)
    rr, active_until = {}, []
    stats = {"notes": len(notes), "voices": 0, "missing": 0}
    for x in notes:
        art = (x.art or "").lower()
        nsw = find_sw(inst, x.art) if x.art else sw
        active = [e for e in active_until if e > x.t0 + 0.02]
        active_until = active
        k = rr.get(x.p, 0); rr[x.p] = k + 1
        cands = candidates(inst, x, nsw, bool(active) or x.legato_in, k, rng, xfade)
        if not cands:
            stats["missing"] += 1; continue
        short = art in SHORT or (x.t1 - x.t0) < 0.35
        # capas de velocidad de VSCO (sin xfin): crossfade sintético por dinámica
        layered = [c for c in cands if "xfin_lovel" not in c[0] and "xfout_lovel" not in c[0]]
        if xfade and len({(c[0]["_lv"], c[0]["_hv"]) for c in layered}) > 1:
            byl = sorted({(c[0]["_lv"], c[0]["_hv"]) for c in layered})
            dyn_static = x.v if short else None
            ws = []
            for c in layered:
                i = byl.index((c[0]["_lv"], c[0]["_hv"]))
                ws.append((c[0], i, len(byl)))
            cands = [(c, ("L", i, nl)) for c, i, nl in ws] + [c for c in cands if c not in layered]
        else:
            dyn_static = None
        for r, w in cands:
            path = r["_path"]
            if not Path(path).exists():
                stats["missing"] += 1; continue
            raw, srs = sample(path)
            lat, plat = onset_info(path)
            cents = (x.p - r["_kc"] + _f(r, "transpose")) * 100 + _f(r, "tune") + x.tune
            if "pitch_keytrack" in r:
                cents = (x.p - r["_kc"]) * _f(r, "pitch_keytrack", 100) + _f(r, "tune") + x.tune
            off = int(_f(r, "offset")) + int(rng.random() * _f(r, "offset_random"))
            if x.legato_in and art not in SHORT:
                off = max(off, int(plat * srs))
            ratio = 2 ** (cents / 1200)
            one_shot = r.get("loop_mode") == "one_shot" or art in ("pizz", "pizzicato", "hit") or fam in ("perc", "plucked")
            rel = _f(r, "ampeg_release", 0.3)
            if art in ("staccato", "staccatissimo") and not one_shot:
                rel = min(rel, 0.12)
            if x.legato_out:
                rel = 0.10                                     # se funde con la nota siguiente
            dur = (len(raw) - off) / srs / ratio if one_shot else (x.t1 - x.t0)
            need_s = dur + rel + 0.05
            loop = None
            if not one_shot:
                if "loop_start" in r and r.get("loop_mode", "loop_continuous") in ("loop_continuous", "loop_sustain"):
                    loop = (int(_f(r, "loop_start")), int(_f(r, "loop_end")))
                elif need_s * ratio * srs + off > len(raw) * 0.92:
                    loop = auto_loop(path)
            need_src = int(need_s * ratio * srs) + off + 64
            y = resampled(path, cents, need_src, loop)
            o48 = int(off * SR / srs / ratio)
            y = y[o48:]
            n = min(len(y), int(need_s * SR), n_out)
            if n < 32:
                continue
            y = y[:n].copy()
            # inicio: compensación de ataque (solo notas largas) y delay
            comp = 0.0
            if not short and not x.legato_in:
                comp = min(max(lat - off / srs, 0) / ratio + _f(r, "ampeg_attack") * 0.5, 0.25)
            elif x.legato_in:
                comp = 0.04
            s0 = int(max(0.0, x.t0 - comp + _f(r, "delay") + rng.random() * _f(r, "delay_random")) * SR)
            n = min(n, n_out - s0)
            if n < 32:
                continue
            y = y[:n]
            renv = {**r, "ampeg_attack": "0", "ampeg_vel2attack": "0"} if x.legato_in else r
            env = ampenv(n, renv, x.v, (dur if one_shot else x.t1 - x.t0) + comp, rel)
            if x.legato_in:
                fi = min(n, int(0.09 * SR)); env[:fi] *= np.sin(np.pi / 2 * np.linspace(0, 1, fi))
            c1 = up(cc1, s0, n); c11 = up(cc11, s0, n)
            # dinámica efectiva 0..1: notas cortas → velocidad; largas → CC1
            d = np.full(n, x.v / 127, np.float32) if (short or dyn_static is not None) else c1 / 127
            g_db = (_f(r, "volume") + _f(r, "group_volume") + _f(r, "master_volume") + tr.get("gain_db", 0.0))
            g_db = g_db + (_f(r, "gain_cc1") or _f(r, "volume_cc1")) * c1 / 127
            vt = _f(r, "amp_veltrack", 100) / 100
            vel_g = (1 - vt) + vt * (x.v / 127) ** 2
            amp = 10 ** (g_db / 20) * vel_g * _f(r, "amplitude", 100) / 100
            if not short and not one_shot:
                amp = amp * (c11 / 127) ** 2 * (1.0 if ("gain_cc1" in r or "volume_cc1" in r) else 0.55 + 0.45 * d)
            # capas: peso por dinámica
            if isinstance(w, tuple):
                _, i, nl = w
                pos = d * (nl - 1)
                if short:                                      # corta: capa por velocidad, sin mezcla
                    lay = 0 if x.v <= r["_hv"] and x.v >= r["_lv"] else -1
                    wt = np.full(n, 1.0 if lay == 0 else 0.0, np.float32)
                else:
                    zone = xfade / 127 * (nl - 1)
                    xx = np.clip((pos - (i - 0.5) + zone) / (2 * zone + 1e-6), 0, 1) if i > 0 else np.ones(n)
                    yy = 1 - np.clip((pos - (i + 0.5) + zone) / (2 * zone + 1e-6), 0, 1) if i < nl - 1 else np.ones(n)
                    wt = (np.sin(np.pi / 2 * xx) * np.cos(np.pi / 2 * (1 - yy))).astype(np.float32)
                if wt.max() < 1e-3:
                    continue
                amp = amp * wt
            else:
                amp = amp * w
            # cc-crossfade declarado (flauta de Sonatina: capa oscura)
            if "xfin_locc1" in r or "xfout_locc1" in r:
                if "xfin_locc1" in r:
                    lo, hi = _f(r, "xfin_locc1"), _f(r, "xfin_hicc1", 127); xx = np.clip((c1 - lo) / max(hi - lo, 1), 0, 1)
                else:
                    lo, hi = _f(r, "xfout_locc1"), _f(r, "xfout_hicc1", 127); xx = 1 - np.clip((c1 - lo) / max(hi - lo, 1), 0, 1)
                amp = amp * (xx if r.get("xf_cccurve", "power") == "gain" else np.sin(np.pi / 2 * xx))
            y = y * (env * amp)[:, None] if np.ndim(amp) else y * (env * amp)[:, None]
            # filtro
            if "cutoff" in r:
                f0 = _f(r, "cutoff")
                cents_f = _f(r, "cutoff_cc1") * c1 / 127 + _f(r, "fil_keytrack") * (x.p - note_num(r.get("fil_keycenter", 60))) \
                    + _f(r, "fil_veltrack") * x.v / 127
                fc = f0 * 2 ** (cents_f / 1200)
                y = lpf_var(y, np.broadcast_to(fc, (n,)), 2 if r.get("fil_type", "lpf_2p").endswith("2p") else 1)
            elif dynf or (dynf is None and fam in ("strings", "brass", "woodwinds", "voices")):
                f0n = 440 * 2 ** ((x.p - 69) / 12)
                fmin = max(800.0, 2.5 * f0n)
                fc = fmin * (18000 / fmin) ** (np.clip(d, 0, 1) ** 0.7)
                if fc.min() < 17000:
                    y = lpf_var(y, fc, 2 if fam == "brass" else 1)
            out[s0:s0 + n] += y
            stats["voices"] += 1
        active_until.append(x.t1)
    return out, stats


# ───────────────────────────────────────────── escenario y mezcla
def mono_lows(x, fc=120.0):
    """Graves en mono por M/S: se quita el contenido bajo `fc` SOLO de los lados (exacto; el centro no se toca)."""
    from scipy.signal import butter, sosfiltfilt
    m = (x[:, 0] + x[:, 1]) / 2; s = (x[:, 0] - x[:, 1]) / 2
    s = sosfiltfilt(butter(4, fc, "high", fs=SR, output="sos"), s)
    return np.stack([m + s, m - s], 1).astype(np.float32)


def pan_width(x, pan, width):
    m = x.mean(1); s = (x[:, 0] - x[:, 1]) / 2 * width
    th = (pan + 1) * np.pi / 4
    return np.stack([m * np.cos(th) * np.sqrt(2) + s, m * np.sin(th) * np.sqrt(2) - s], 1).astype(np.float32)


@lru_cache(maxsize=4)
def room_ir(rt60=2.2, seed=3):
    """Respuesta de sala sintética: reflexiones tempranas (taps 7–60 ms) + cola difusa con caída rt60."""
    rng = np.random.default_rng(seed)
    n = int(rt60 * SR * 1.1)
    t = np.arange(n) / SR
    tail = rng.standard_normal((n, 2)).astype(np.float32) * np.exp(-6.91 * t / rt60)[:, None]
    from scipy.signal import lfilter
    b, a = biquad("lp", 6500, 0.6); tail = lfilter(b, a, tail, axis=0)       # aire: la cola es más oscura
    pre = int(0.022 * SR)
    tail = np.concatenate([np.zeros((pre, 2), np.float32), tail[:-pre]])
    tail[: int(0.06 * SR)] *= np.linspace(0, 1, int(0.06 * SR))[:, None]
    er = np.zeros((int(0.08 * SR), 2), np.float32)
    for ms, g, ch in [(7, .5, 0), (11, .45, 1), (17, .38, 0), (23, .33, 1), (31, .27, 0), (37, .25, 1), (46, .2, 0), (58, .16, 1)]:
        er[int(ms * SR / 1000), ch] = g
    return er / np.sqrt((er ** 2).sum()), tail / np.sqrt((tail ** 2).sum())


def convolve(x, ir):
    from scipy.signal import fftconvolve
    return np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in range(2)], 1).astype(np.float32)


PAN = {"violins1": -0.45, "violins2": -0.2, "violas": 0.15, "celli": 0.35, "basses": 0.25, "horns": -0.25,
       "trumpets": 0.2, "trombones": 0.35, "tuba": 0.4, "timpani": -0.15, "harp": -0.55, "flute": -0.1}


def render_score(score: dict, out_dir, stems=True, name="mix"):
    import soundfile as sf
    from scipy.signal import lfilter
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    tm = TempoMap(score.get("tempo", 120), score.get("ramp", False))
    seed = int(score.get("seed", 7))
    length = score.get("length")
    if length is None:
        ends = []
        for tr in score["tracks"]:
            for n in tr["notes"]:
                ends.append(float(n["t"]) + float(n["d"]) if "t" in n else tm.sec(float(n["b"]) + float(n["d"])))
        for it in score.get("audio", []):
            ends.append(float(it["t"]) + float(it.get("dur", 6.0)))
        length = max(ends) + 4.0
    n_out = int(length * SR)
    room = score.get("room", {})
    er_ir, tail_ir = room_ir(float(room.get("rt60", 2.2)))
    dry = np.zeros((n_out, 2), np.float32); send_er = np.zeros_like(dry); send_tail = np.zeros_like(dry)
    report = {}
    for tr in score["tracks"]:
        y, st = render_track(tr, tm, n_out, seed)
        fam = tr.get("family", "strings")
        for kind, f0, q, g in SECTION_EQ.get(fam, []):
            b, a = biquad(kind, f0, q, g); y = lfilter(b, a, y, axis=0).astype(np.float32)
        y = pan_width(y, float(tr.get("pan", PAN.get(tr["name"], 0.0))), float(tr.get("width", 0.6)))
        if tr.get("mono_low"):
            y = mono_lows(y, 150)
        depth = float(tr.get("depth", {"brass": 0.6, "perc": 0.65, "woodwinds": 0.55}.get(fam, 0.45)))
        sd = 10 ** (float(tr.get("send_db", 0)) / 20)
        dry += y * (1 - 0.35 * depth)
        send_er += y * sd * (0.5 + 0.5 * depth)
        send_tail += y * sd * depth
        rms = float(np.sqrt((y ** 2).mean()) + 1e-12)
        st["rms_db"] = round(20 * np.log10(rms), 1); st["peak"] = round(float(np.abs(y).max()), 3)
        report[tr["name"]] = st
        if stems:
            sf.write(out_dir / f"stem_{tr['name']}.wav", y, SR, subtype="PCM_24")
    for it in score.get("audio", []):                       # efectos grabados (graves de cine, etc.)
        y, depth = audio_item(it)
        s0 = int(round(float(it["t"]) * SR))
        if s0 < 0:
            y = y[-s0:]; s0 = 0
        n = min(len(y), n_out - s0)
        if n <= 0:
            continue
        sd = 10 ** (float(it.get("send_db", -6)) / 20)
        dry[s0:s0 + n] += y[:n] * (1 - 0.35 * depth)
        send_er[s0:s0 + n] += y[:n] * sd * (0.5 + 0.5 * depth)
        send_tail[s0:s0 + n] += y[:n] * sd * depth
        report.setdefault("_audio", []).append({"file": Path(it["file"]).name, "t": round(float(it["t"]), 3),
                                                 "peak": round(float(np.abs(y).max()), 3)})
    er_db = float(room.get("er_db", -12)); tl_db = float(room.get("tail_db", -15))
    mix = dry + convolve(send_er, er_ir) * 10 ** (er_db / 20) * 8 + convolve(send_tail, tail_ir) * 10 ** (tl_db / 20) * 8
    if score.get("mono_below"):                         # graves en mono: no se cancelan en celular / Bluetooth
        mix = mono_lows(mix, float(score["mono_below"]))
    for t0, t1, fd in score.get("stops", []):           # stopdown: silencio total antes de un golpe
        g = np.ones(len(mix), np.float32)
        a0, a1, f = int(t0 * SR), int(t1 * SR), max(1, int(fd * SR))
        g[a0:a1] = 0.0
        g[max(0, a0 - f):a0] = np.linspace(1, 0, min(f, a0))
        g[a1:a1 + f] = np.linspace(0, 1, len(g[a1:a1 + f]))
        mix *= g[:, None]
    pk = np.abs(mix).max()
    if pk > 0.89:
        mix *= 0.89 / pk
    sf.write(out_dir / f"{name}.wav", mix, SR, subtype="PCM_24")
    report["_mix"] = {"peak": round(float(np.abs(mix).max()), 3), "clicks": click_count(mix), "seconds": round(length, 2)}
    (out_dir / f"{name}_report.json").write_text(json.dumps(report, indent=1))
    return out_dir / f"{name}.wav", report


def audio_item(it):
    """Carga un efecto grabado y lo prepara: 48 kHz (y transposición opcional), ganancia, recorte, fundido de salida,
    pasa-altos 25 Hz, graves en mono (< 120 Hz), capa de armónicos para celular y paneo. Devuelve (estéreo, depth)."""
    import soundfile as sf
    import soxr
    from scipy.signal import butter, sosfilt
    p = Path(it["file"]); p = p if p.is_absolute() else ROOT / p
    x, sr = sf.read(str(p), dtype="float32", always_2d=True)
    x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]
    if it.get("offset"):
        x = x[int(float(it["offset"]) * sr):]
    if it.get("dur"):
        x = x[: int(float(it["dur"]) * sr)]
    cents = float(it.get("cents", 0.0))
    y = soxr.resample(x, sr * 2 ** (cents / 1200), SR, "HQ").astype(np.float32)
    fo = float(it.get("fade_out", 0.05))
    k = min(len(y), int(fo * SR))
    if k > 1:
        y[-k:] *= np.linspace(1, 0, k)[:, None] ** 2
    y = sosfilt(butter(2, 25, "high", fs=SR, output="sos"), y, axis=0).astype(np.float32)
    if it.get("mono_low", True):
        y = mono_lows(y, 120)
    if it.get("phone"):                                  # armónicos 2.º–4.º: el oído reconstruye la fundamental
        lo = sosfilt(butter(4, 160, "low", fs=SR, output="sos"), y.mean(1))
        h = np.tanh(lo / (np.abs(lo).max() + 1e-9) * 4.0)
        h = sosfilt(butter(2, [180, 3500], "band", fs=SR, output="sos"), h)
        h *= np.abs(lo).max() * 10 ** (float(it.get("phone_db", -14)) / 20) * 2.5
        y = y + h[:, None].astype(np.float32)
    y *= 10 ** (float(it.get("gain_db", 0.0)) / 20)
    y = pan_width(y, float(it.get("pan", 0.0)), float(it.get("width", 0.8)))
    return y, float(it.get("depth", 0.4))


def click_count(x, thr=0.12):
    """Saltos de segunda derivada aislados (clics) por encima del umbral relativo al RMS local."""
    m = x.mean(1)
    d2 = np.abs(np.diff(m, 2))
    loc = np.sqrt(np.convolve(m ** 2, np.ones(480) / 480, "same"))[1:-1] + 1e-4
    return int(((d2 > thr) & (d2 > 8 * loc)).sum())


if __name__ == "__main__":
    sc = json.loads(Path(sys.argv[1]).read_text())
    p, rep = render_score(sc, sys.argv[2] if len(sys.argv) > 2 else Path(sys.argv[1]).with_suffix(""))
    print(p); print(json.dumps(rep, indent=1))
