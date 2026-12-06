#!/usr/bin/env python3
"""Kit de géneros del estudio: extiende compose_kit.Score para componer salsa, cumbia, reggaetón, bachata, trap,
boom bap, house, funk, jazz, bossa, synthwave… (guía: sound-design/GENEROS.md, §21 es el diseño de este archivo).

Qué agrega:
  · Instrumentos de tools/samples/generos (baterías Big Rusty y Virtuosity, guitarras, bajos, saxos, E-pianos,
    percusión latina de VCSL), con rango medido y la octava compensada (Black&Blue suena 8va abajo).
  · Patrones de 16 pasos en texto ("X...x..g") → notas:  sc.drums("rock", {"kick": "X...X...", ...}, bar, bars)
    y sc.perc("guiro_med", "X.xx…", bar, bars). Cada golpe se normaliza a un pico objetivo (calibración en caché).
  · Swing y empuje por pista:  sc.swing("rock_hh", 0.58), sc.push("rock_snare", 20)  (ms tarde, boom bap).
  · Efectos por pista con pedalboard o numpy:  sc.fx("gtr_emily_clean", ("dist", 18), ("lp", 6000), ...).
    Incluye "gated" (reverb compuerta 80s), "tape" (wow), "murga" (trombón sucio), "duck" (sidechain al bombo).
  · Puentes de audio:  sc.surge_lane(nombre, patch) → carril que acepta notas y se renderiza con Surge XT;
    sc.gm_lane(nombre, programa GM) → fluidsynth + MuseScore General (acordeón, bandoneón, nylon…).
  · Generadores: comp (acordes con conducción de voces sobre un ritmo), bass (root8, octaves, tumbao, bachata,
    walking, reggaeton, cumbia, offbeat), arp, trap_hats.

Ejemplo (examples/generos/muestrario.py tiene seis piezas completas):
    from genre_kit import *
    sc = GenreScore(tempo=92, seed=1, room=ROOMS["seco"])
    sc.drums("rock", PATTERNS["dembow"], bar=0, bars=8)
    pad = sc.surge_lane("pad", "Pads/Growth", gain_db=-6)
    sc.comp(pad, chords_bars(["Am", "F", "C", "G"] * 2), bar=0, rhythm="X...............", n=4, lo=57, hi=76)
    sc.render("projects/musica/generos/out", "dembow_demo")
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import orch  # noqa: E402
import compose_kit as ck  # noqa: E402
from compose_kit import DYN, INSTR, PC, Key, Score, voice  # noqa: E402,F401

ROOT = Path(__file__).resolve().parents[1]
G = "tools/samples/generos/"
V = G + "vcsl/"
WRAP = Path("projects/musica/generos/sfz")
CAL = Path("projects/musica/generos/cal")
MSG = G + "musescore_general/MuseScore_General.sf3"

# ───────────────────────────────────────────── SFZ envoltorio (Shinyguitar acústica / eléctrica por separado)
_SHINY = "../../../../" + G + "shinyguitar/Shinyguitar/"


def _ensure_wrappers():
    (ROOT / WRAP).mkdir(parents=True, exist_ok=True)
    for kind in ("acoustic", "electric"):
        p = ROOT / WRAP / f"shiny_{kind}.sfz"
        body = (f"// envoltorio generado por scripts/genre_kit.py: Shinyguitar {kind}, una sola capa\n<control>\n"
                f"default_path={_SHINY}Samples/\n#include \"{_SHINY}Programs/{kind}_one.sfz\"\n")
        if not p.exists() or p.read_text() != body:
            p.write_text(body)


_ensure_wrappers()


# ───────────────────────────────────────────── instrumentos
def _I(fam, rng, arts, pan=0.0, comfy=None, **kw):
    return dict(fam=fam, pan=pan, sample=rng, comfy=comfy or rng, expr=None, arts=arts, **kw)


_BG = G + "black_green_guitars/Programs/"
_BB = G + "black_blue_basses/Programs/"
_BEAR = G + "bear_sax/Bear_Sax/Programs/1-solo-mono.sfz"
INSTR.update({
    # baterías (mapa General MIDI: ver KITS)
    "drums_rock": _I("perc", (0, 127), {"hit": G + "big_rusty_drums/Programs/01-full.sfz"}),
    "drums_jazz": _I("perc", (0, 127), {"hit": G + "virtuosity_drums/Programs/02-full-kit.sfz"}),
    # guitarras
    "gtr_green": _I("plucked", (40, 86), {"twang": _BG + "04-green_twang.sfz", "staccato": _BG + "05-green_staccato.sfz",
                                          "hammer": _BG + "06-green_hammer-on.sfz"}, pan=-0.3, comfy=(40, 84)),
    "gtr_black": _I("plucked", (40, 86), {"twang": _BG + "07-black_twang.sfz", "staccato": _BG + "08-black_staccato.sfz",
                                          "btb": _BG + "09-black_behind_the_bridge.sfz"}, pan=0.3, comfy=(40, 84)),
    "gtr_shiny": _I("plucked", (40, 91), {"acoustic": str(WRAP / "shiny_acoustic.sfz"),
                                          "electric": str(WRAP / "shiny_electric.sfz"),
                                          "both": G + "shinyguitar/Shinyguitar/Programs/main.sfz"}, pan=-0.2, comfy=(40, 86)),
    "gtr_emily": _I("plucked", (40, 96), {"clean": G + "emilyguitar/Emilyguitar/emily_clean.sfz",
                                          "basic": G + "emilyguitar/Emilyguitar/emily_basic.sfz"}, pan=0.25, comfy=(40, 86)),
    # bajos
    "bass_fashion": _I("plucked", (28, 72), {"clean": G + "fashionbass/Fashionbass/fashionbass_clean.sfz",
                                             "drive": G + "fashionbass/Fashionbass/fashionbass.sfz",
                                             "shifty": G + "fashionbass/Fashionbass/fashionbass_shifty.sfz"},
                       comfy=(28, 60), mono_low=True),
    "bass_bb": _I("plucked", (35, 76), {"pluck": _BB + "05-darkblack_pluck.sfz", "ghost": _BB + "07-darkblack_ghost.sfz",
                                        "stac": _BB + "09-darkblack_stac.sfz", "btb": _BB + "10-darkblack_btb.sfz"},
                  comfy=(35, 72), mono_low=True, key_offset=12),          # suena 8va abajo de la tecla
    # vientos
    "sax_alto": _I("woodwinds", (49, 80), {"sustain": G + "weresax/Weresax/Programs/Sax.sfz"}, pan=0.2),
    "accordion_sim": _I("woodwinds", (45, 84), {"sustain": G + "weresax/Weresax/Programs/saxcordion.sfz"},
                        pan=-0.15, vel_off=0),
    "sax_bari": _I("woodwinds", (36, 68), {a: _BEAR for a in ("sustain", "staccato", "growl", "marcato")}, pan=0.1),
    "sax_tenor": _I("woodwinds", (44, 89), {"sustain": V + "Aerophones/Reed Aerophones/Tenor Saxophone - Vibrato.sfz",
                                            "nonvib": V + "Aerophones/Reed Aerophones/Tenor Saxophone - Non-Vibrato.sfz",
                                            "staccato": V + "Aerophones/Reed Aerophones/Tenor Saxophone - Staccato.sfz"},
                    pan=-0.2),
    # teclados y láminas
    "epiano": _I("keys", (33, 96), {"wurli": G + "greg_sullivan_epianos/Wurlitzer EP200/Wurlitzer EP200.sfz",
                                    "cp80": G + "greg_sullivan_epianos/CP80/CP80.sfz",
                                    "pianet": G + "greg_sullivan_epianos/Pianet T/Pianet T.sfz"}, pan=-0.1),
    "vibes": _I("plucked", (53, 89), {"soft": V + "Idiophones/Struck Idiophones/Vibraphone - Soft Mallets.sfz",
                                      "hard": V + "Idiophones/Struck Idiophones/Vibraphone - Hard Mallets.sfz"}),
    "marimba": _I("plucked", (41, 97), {"hit": V + "Idiophones/Struck Idiophones/Marimba.sfz"}),
    "kalimba": _I("plucked", (59, 84), {"hit": V + "Idiophones/Plucked Idiophones/Kalimba, Kenya.sfz"}),
})
_VP = {  # percusión de VCSL: archivo → {golpe: tecla}
    "Membranophones/Struck Membranophones/Bongos.sfz": dict(bongo_hi=60, bongo_hi_mute=61, bongo_hi_roll=62, bongo_lo=63,
                                                            bongo_lo_mute=64, bongo_lo_roll=65),
    "Membranophones/Struck Membranophones/Conga.sfz": dict(conga_mute=60, conga_open=61, quinto_mute=62, quinto_open=63,
                                                           tumba_mute=64, tumba_open=65),
    "Idiophones/Struck Idiophones/Guiro.sfz": dict(guiro_fast=60, guiro_hit=61, guiro_med=62, guiro_slow=63),
    "Idiophones/Struck Idiophones/Shaker, Small.sfz": dict(shaker_roll=60, shaker_slap=61, shaker_down=62, shaker_up=63,
                                                           shaker_hi_down=64, shaker_hi_up=65),
    "Idiophones/Struck Idiophones/Shaker, Large.sfz": dict(shakerL_hit=60, shakerL_down=61, shakerL_up=62),
    "Idiophones/Struck Idiophones/Cabasa.sfz": dict(cabasa_hit=60, cabasa_rub=61),
    "Idiophones/Struck Idiophones/Cajon.sfz": dict(cajon_bass=60, cajon_mid=61, cajon_slap=62),
    "Idiophones/Struck Idiophones/Claps.sfz": dict(clap=60, clap_solo=61),
    "Idiophones/Struck Idiophones/Claves.sfz": dict(claves=60, claves2=61),
    "Idiophones/Struck Idiophones/Cowbells.sfz": dict(cowbell=60, cowbell_mute=61, cowbell_normal=62, cowbell2_double=63,
                                                      cowbell2_mute=64, cowbell2=65),
    "Idiophones/Struck Idiophones/Agogo Bells.sfz": dict(agogo_hi=60, agogo_lo=61),
    "Idiophones/Struck Idiophones/Tambourine 1.sfz": dict(tamb_hit=60, tamb_roll=61, tamb_shake=62),
    "Idiophones/Struck Idiophones/Woodblock.sfz": dict(woodblock=60, woodblock2=61, woodblock3=62),
    "Idiophones/Struck Idiophones/Slit Drum.sfz": dict(slit_hi=60, slit_lo=61),
    "Membranophones/Struck Membranophones/Snare Drum, Modern 1.sfz": dict(snare_ns=60, snare_sn=61, snare_roll_ns=62,
                                                                           snare_roll=63, snare_stick=64, snare_taps=65),
}
PERC = {}
for _f, _m in _VP.items():
    _nm = "vp_" + re.sub(r"\W+", "_", Path(_f).stem.lower()).strip("_")
    INSTR[_nm] = _I("perc", (0, 127), {"hit": V + _f})
    for _hit, _k in _m.items():
        PERC[_hit] = (_nm, _k)

KITS = {  # nombre → (instrumento, {pieza: tecla})
    "rock": ("drums_rock", dict(kick=36, snare=38, rim=40, sidestick=37, hh=42, hh_pedal=44, hh_open=46, crash=49,
                                ride=51, ride_bell=53, tom_floor=41, tom_lo=43, tom_mid=45, tom_hi=47, china=57)),
    "jazz": ("drums_jazz", dict(kick=36, snare=38, rim=40, sidestick=37, crossstick=88, hh=42, hh_pedal=44, hh_open=46,
                                crash=49, ride=51, ride_bell=53, tom_lo=41, tom_hi=48, snare_roll=96, snare_flam=95,
                                tamb=54, cowbell=56, bongo_hi=60, bongo_lo=61, conga_mute=62, conga_hi=63, conga_lo=64,
                                timbal_hi=65, timbal_lo=66, agogo_hi=67, agogo_lo=68, cabasa=69, maracas=70,
                                guiro_short=73, guiro_long=74, claves=75, wblock_hi=76, wblock_lo=77, cuica_mute=78,
                                cuica_open=79, triangle_mute=80, triangle=81, shaker=82)),
}
# pico objetivo por tipo de golpe (dB a velocidad 110), como el PEAK_TARGET de la salsa
ROLE_PEAK = dict(kick=-6, snare=-7, rim=-8, sidestick=-12, crossstick=-12, hh=-14, hh_pedal=-16, hh_open=-13, crash=-12,
                 ride=-14, ride_bell=-14, china=-13, tom_floor=-8, tom_lo=-8, tom_mid=-8, tom_hi=-8, snare_roll=-10,
                 snare_flam=-8)
PERC_PEAK_DEFAULT = -10.0
ROOMS = {"seco": {"rt60": 0.6, "er_db": -18, "tail_db": -30}, "estudio": {"rt60": 1.0, "er_db": -15, "tail_db": -24},
         "club": {"rt60": 1.4, "er_db": -14, "tail_db": -21}, "sala": {"rt60": 2.2, "er_db": -12, "tail_db": -15}}
VEL = {"X": 118, "x": 92, "f": 70, "g": 30, "o": 100, "O": 120, "r": 80}

# ───────────────────────────────────────────── patrones (sound-design/GENEROS.md)
PATTERNS = {
    "house": {"kick": "X...X...X...X...", "snare": "....X.......X...", "hh": "x.o.x.o.x.o.x.o."},
    "techno": {"kick": "X...X...X...X...", "hh": "x.x.x.x.x.x.x.x.", "rim": "......x.......x."},
    "disco": {"kick": "X...X...X...X...", "snare": "....X.......X...", "hh": "xxoxxxoxxxoxxxox"},
    "dembow": {"kick": "X...X...X...X...", "snare": "...x..x....x..x.", "hh": "x.x.x.x.x.x.x.x."},
    "boombap": {"kick": "X.........X..x..", "snare": "....X.......X...", "hh": "x.x.x.x.x.x.x.x."},
    "trap": {"kick": "X......x..X.....", "snare": "........X.......", "hh": "x.x.x.x.x.x.x.x."},
    "funk": {"kick": "X..x..x...X.....", "snare": ".g..X..g.g..X..g", "hh": "xxxx.xxxxxxx.xxo"},
    "rock": {"kick": "X.......X.x.....", "snare": "....X.......X...", "hh": "x.x.x.x.x.x.x.x."},
    "dnb": {"kick": "X.........x.....", "snare": "....X.......X...", "hh": "x.x.x.x.x.x.x.x."},
    "afrobeats": {"kick": "X.....x...X.....", "snare": "...x......x..x..", "hh": "x.xxx.xxx.xxx.xx"},
    "amapiano": {"kick": "X...X...X...X...", "hh": "..o...o...o...o.", "rim": "...x..x....x...."},
    "bossa": {"kick": "X..x....X..x....", "sidestick": "X..X..X...X..X..", "hh": "x.x.x.x.x.x.x.x."},
    "swing": {"ride": "X..x.xX..x.x", "hh_pedal": "...X.....X..", "kick": "g..g..g..g.."},   # 12 pasos (tresillo)
}
PERC_PATTERNS = {
    "clave_23": "....X...X.......X.....X.....X...",
    "clave_32": "X.....X.....X.......X...X.......",
    "guacharaca": "X.xxX.xxX.xxX.xx", "llamador": "..x...x...x...x.",
    "guira_derecho": "X.x.X.x.X.x.X.x.", "guira_majao": "X...X...X...X...", "guira_mambo": "X.....x.X.....x.",
    "shaker16": "xgxgxgxgxgxgxgxg", "tresillo": "X..x..x.X..x..x.",
}


# ───────────────────────────────────────────── calibración de golpes (render corto, en caché)
def _calibrate(inst, keys):
    CAL.mkdir(parents=True, exist_ok=True)
    sfz = INSTR[inst]["arts"]["hit"]
    sig = hashlib.md5(f"{sfz}{sorted(keys)}{Path(ROOT / sfz).stat().st_mtime}".encode()).hexdigest()[:10]
    f = ROOT / CAL / f"{inst}_{sig}.json"
    if f.exists():
        return {int(k): v for k, v in json.loads(f.read_text()).items()}
    import soundfile as sf
    keys = sorted(set(keys))
    tr = {"name": "cal", "sfz": sfz, "family": "perc", "humanize": False,
          "notes": [{"p": p, "b": i * 2.0, "d": 1.0, "v": 110} for i, p in enumerate(keys)]}
    wav, _ = orch.render_score({"tempo": 120, "tracks": [tr], "room": {"rt60": 0.3, "er_db": -80, "tail_db": -80}},
                               ROOT / CAL, stems=False, name=f"_{inst}")
    y, sr = sf.read(wav)
    m = np.abs(y).max(1)
    out = {p: round(float(20 * np.log10(m[int(i * sr):int((i + 0.95) * sr)].max() + 1e-9)), 1) for i, p in enumerate(keys)}
    f.write_text(json.dumps(out))
    Path(wav).unlink(missing_ok=True)
    return out


# ───────────────────────────────────────────── armonía
QUAL = {"": [0, 4, 7], "m": [0, 3, 7], "7": [0, 4, 7, 10], "maj7": [0, 4, 7, 11], "m7": [0, 3, 7, 10],
        "m9": [0, 3, 7, 10, 14], "maj9": [0, 4, 7, 11, 14], "9": [0, 4, 7, 10, 14], "13": [0, 4, 10, 14, 21],
        "6": [0, 4, 7, 9], "m6": [0, 3, 7, 9], "69": [0, 4, 7, 9, 14], "dim": [0, 3, 6], "dim7": [0, 3, 6, 9],
        "m7b5": [0, 3, 6, 10], "sus4": [0, 5, 7], "sus2": [0, 2, 7], "5": [0, 7], "add9": [0, 4, 7, 14],
        "madd9": [0, 3, 7, 14], "7sus4": [0, 5, 7, 10], "aug": [0, 4, 8]}


def chord(sym):
    """'Am7' → (fundamental pc, [pcs], calidad). Admite bajo: 'C/E'."""
    sym, _, bass = sym.partition("/")
    m = re.match(r"([A-G][b#]?)(.*)", sym)
    root = PC[m[1].lower()]
    pcs = [(root + i) % 12 for i in QUAL[m[2]]]
    return (PC[bass.lower()] if bass else root), list(dict.fromkeys(pcs)), m[2]


def chords_bars(symbols, beats_per_bar=4):
    """['Am', 'F G', ...] (un elemento por compás, dos acordes = medio compás cada uno) → [(beat, dur, sym), ...]."""
    out = []
    for i, s in enumerate(symbols):
        parts = s.split()
        for j, p in enumerate(parts):
            out.append((i * beats_per_bar + j * beats_per_bar / len(parts), beats_per_bar / len(parts), p))
    return out


def chord_at(prog, beat):
    for b, d, s in prog:
        if b <= beat + 1e-9 < b + d:
            return s
    return prog[-1][2]


# ───────────────────────────────────────────── efectos por pista
def _pb(y, board):
    from pedalboard import Pedalboard
    return Pedalboard(board)(np.ascontiguousarray(y.T, dtype=np.float32), orch.SR).T


def apply_fx(y, specs):
    """y: (n, 2) float32. specs: [("dist", 18), ("lp", 6000), ...]. Devuelve el mismo largo."""
    import pedalboard as P
    from scipy.signal import fftconvolve, lfilter
    y = y.astype(np.float32)
    act = np.abs(y).max(1) > 1e-5
    if not act.any():
        return y
    r0 = float(np.sqrt(np.mean(y[act] ** 2)))
    for spec in specs:
        kind, *a = spec if isinstance(spec, (tuple, list)) else (spec,)
        kw = a[-1] if a and isinstance(a[-1], dict) else {}
        a = [x for x in a if not isinstance(x, dict)]
        if kind == "dist":
            y = _pb(y, [P.Distortion(drive_db=a[0] if a else 15)])
        elif kind == "sat":
            s = y * (a[0] if a else 2.0) / (np.percentile(np.abs(y[act]), 99.5) + 1e-9)
            y = np.tanh(s)
        elif kind == "murga":
            b, aa = orch.biquad("peak", 900, 0.8, 5.0); x = lfilter(b, aa, y, axis=0)
            s = x * (a[0] if a else 2.4) / (np.percentile(np.abs(x[act]), 99.5) + 1e-9)
            y = np.tanh(s + 0.15 * s * s)
            b, aa = orch.biquad("hp", 40); y = lfilter(b, aa, y, axis=0)
            b, aa = orch.biquad("lp", 7000); y = lfilter(b, aa, y, axis=0)
        elif kind == "bitcrush":
            y = _pb(y, [P.Bitcrush(bit_depth=a[0] if a else 10)])
        elif kind == "lp":
            y = _pb(y, [P.LowpassFilter(cutoff_frequency_hz=a[0])])
        elif kind == "hp":
            y = _pb(y, [P.HighpassFilter(cutoff_frequency_hz=a[0])])
        elif kind == "chorus":
            y = _pb(y, [P.Chorus(rate_hz=kw.get("rate", 0.8), depth=kw.get("depth", 0.3), mix=kw.get("mix", 0.4))])
        elif kind == "phaser":
            y = _pb(y, [P.Phaser(rate_hz=kw.get("rate", 0.5), mix=kw.get("mix", 0.5))])
        elif kind == "comp":
            y = _pb(y, [P.Compressor(threshold_db=a[0] if a else -18, ratio=a[1] if len(a) > 1 else 4,
                                     attack_ms=kw.get("attack", 5), release_ms=kw.get("release", 80))])
            continue                                              # el compresor sí cambia el nivel a propósito
        elif kind == "delay":
            y = y + _pb(y, [P.Delay(delay_seconds=a[0], feedback=kw.get("fb", 0.3), mix=1.0)]) * kw.get("mix", 0.25)
        elif kind == "reverb":
            y = _pb(y, [P.Reverb(room_size=kw.get("room", 0.6), wet_level=kw.get("wet", 0.25), dry_level=1.0)])
        elif kind == "gated":                                     # reverb compuerta 80s: cola densa que se corta en seco
            ms = a[0] if a else 320
            n = int(ms / 1000 * orch.SR); rng = np.random.default_rng(5)
            ir = rng.normal(0, 1, (n, 2)).astype(np.float32) * np.linspace(1, 0.55, n)[:, None]
            ir[-int(0.004 * orch.SR):] *= np.linspace(1, 0, int(0.004 * orch.SR))[:, None]
            wet = np.stack([fftconvolve(y[:, c], ir[:, c])[:len(y)] for c in range(2)], 1)
            wet *= np.sqrt(np.mean(y[act] ** 2)) / (np.sqrt(np.mean(wet[act] ** 2)) + 1e-9)
            y = y + wet * kw.get("mix", 0.6)
        elif kind == "tape":                                      # wow: modulación lenta de tono (± cents)
            cents, hz = (a + [8, 0.6])[:2] if a else (8, 0.6)
            t = np.arange(len(y)) / orch.SR
            dev = (2 ** (cents / 1200) - 1) / (2 * np.pi * hz) * np.sin(2 * np.pi * hz * t)
            src = np.clip(np.arange(len(y)) + dev * orch.SR, 0, len(y) - 1)
            y = np.stack([np.interp(src, np.arange(len(y)), y[:, c]) for c in range(2)], 1).astype(np.float32)
        elif kind == "duck":                                      # sidechain: {"times": [s...], "depth_db", "release"}
            g = np.ones(len(y), np.float32)
            rel = kw.get("release", 0.18); dep = 10 ** (-kw.get("depth_db", 8) / 20)
            k = int(rel * orch.SR); curve = dep + (1 - dep) * (1 - np.exp(-np.linspace(0, 4, k)))
            for t0 in kw["times"]:
                s0 = int(t0 * orch.SR)
                if s0 < len(g):
                    seg = curve[:len(g) - s0]
                    g[s0:s0 + len(seg)] = np.minimum(g[s0:s0 + len(seg)], seg)
            y = y * g[:, None]
            continue
        elif kind == "gain":
            y = y * 10 ** (a[0] / 20)
            continue
        else:
            raise ValueError(f"efecto desconocido: {kind}")
        act2 = np.abs(y).max(1) > 1e-5
        y *= r0 / (np.sqrt(np.mean(y[act2] ** 2)) + 1e-12)       # misma sonoridad que antes del efecto
    return y.astype(np.float32)


_base_render_track = orch.render_track


def _fx_render_track(tr, tm, n_out, seed):
    y, st = _base_render_track(tr, tm, n_out, seed)
    if tr.get("fx"):
        y = apply_fx(y, tr["fx"])
    return y, st


if getattr(orch.render_track, "__name__", "") != "_fx_render_track":
    orch.render_track = _fx_render_track


# ───────────────────────────────────────────── carriles de audio (Surge XT, General MIDI)
class Lane:
    """Carril de notas que se renderiza fuera de orch (Surge XT o fluidsynth) y entra a la mezcla como audio."""

    def __init__(self, score, kind, name, source, gain_db=0.0, pan=0.0, width=0.8, depth=0.35, fx=(), mono_low=True,
                 bank=0):
        self.score, self.kind, self.name, self.source = score, kind, name, source
        self.gain_db, self.pan, self.width, self.depth, self.fx = gain_db, pan, width, depth, list(fx)
        self.mono_low, self.bank, self.notes = mono_low, bank, []

    def note(self, p, b, d, v=100):
        self.notes.append((int(p), float(b), float(d), int(v)))

    def __call__(self, p, b, d, v=100):
        self.note(p, b, d, v)

    def render(self, tm, ducks):
        import soundfile as sf
        ev = [(p, tm.sec(b), tm.sec(b + d) - tm.sec(b), v) for p, b, d, v in self.notes]
        if not ev:
            return None
        fx = list(self.fx) + [("duck", {"times": t, **k}) for nm, t, k in ducks if self.name.startswith(nm)]
        key = hashlib.md5(json.dumps([self.kind, self.source, self.bank, ev, fx], default=str).encode()).hexdigest()[:12]
        out = Path(orch.CACHE_DIR) / "lanes" / f"{self.kind}_{key}.wav"
        if not out.exists():
            secs = max(t0 + d for _, t0, d, _ in ev) + 3.0
            if self.kind == "surge":
                from surge import Surge
                y = Surge(self.source).render(ev, secs, sr=orch.SR).T
            else:
                y = _fluid_render(self.source, self.bank, ev, secs)
            y = apply_fx(y, fx) if fx else y
            out.parent.mkdir(parents=True, exist_ok=True)
            sf.write(out, y, orch.SR, subtype="FLOAT")
        return dict(file=str(out), t=0.0, gain_db=self.gain_db, pan=self.pan, width=self.width, depth=self.depth,
                    mono_low=self.mono_low, send_db=-6, fade_out=0.5)


def _fluid_render(program, bank, ev, secs):
    import tempfile

    import mido
    import soundfile as sf
    with tempfile.TemporaryDirectory() as td:
        mid = mido.MidiFile(ticks_per_beat=960)
        tr = mido.MidiTrack(); mid.tracks.append(tr)
        tr.append(mido.MetaMessage("set_tempo", tempo=500000))          # 120 BPM: 1 s = 2 beats = 1920 ticks
        tr.append(mido.Message("control_change", control=0, value=bank, channel=0))
        tr.append(mido.Message("program_change", program=program, channel=0))
        msgs = []
        for p, t0, d, v in ev:
            msgs.append((t0, mido.Message("note_on", note=p, velocity=v, channel=0)))
            msgs.append((t0 + d, mido.Message("note_off", note=p, velocity=0, channel=0)))
        msgs.sort(key=lambda m: (m[0], m[1].type == "note_on"))
        last = 0
        for t, m in msgs:
            tick = int(round(t * 1920)); tr.append(m.copy(time=tick - last)); last = tick
        mp, wp = Path(td) / "x.mid", Path(td) / "x.wav"
        mid.save(mp)
        subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.7", "-r", str(orch.SR), "-F", str(wp),
                        str(ROOT / MSG), str(mp)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        y, _ = sf.read(wp, dtype="float32", always_2d=True)
    n = int(secs * orch.SR)
    return np.pad(y, ((0, max(0, n - len(y))), (0, 0)))[:max(n, len(y))]


GM = dict(accordion=21, bandoneon=23, nylon=24, steel=25, sax_alto=65, sax_tenor=66, clarinet=71, flute=73,
          harmonica=22, organ=17, steel_drums=114, trumpet=56, trombone=57)


# ───────────────────────────────────────────── partitura de géneros
class GenreScore(Score):
    def __init__(self, tempo=120, seed=7, room=None, ramp=False, beats_per_bar=4):
        super().__init__(tempo=tempo, seed=seed, room=room or ROOMS["estudio"], ramp=ramp)
        self.bpb = beats_per_bar
        self.lanes: list[Lane] = []
        self.ducks = []               # (prefijo de pista, fuente, {depth_db, release})
        self._gain_set = set()

    # — utilidades
    def B(self, bar):
        return bar * self.bpb

    def sink(self, inst, art, name=None, **kw):
        """Devuelve una función (p, b, d, v) que escribe en una pista SFZ (para pasarle a los generadores)."""
        return lambda p, b, d, v=90: self.note(inst, p, b, d, v, art, name, **kw)

    def surge_lane(self, name, patch, **kw):
        ln = Lane(self, "surge", name, patch, **kw); self.lanes.append(ln); return ln

    def gm_lane(self, name, program, bank=0, **kw):
        prog = GM.get(program, program) if isinstance(program, str) else program
        ln = Lane(self, "gm", name, prog, bank=bank, **kw); self.lanes.append(ln); return ln

    def _ensure_track_gain(self, name, inst, key, peak_target):
        if name in self._gain_set:
            return
        cal = _calibrate(inst, [key])
        self.tracks[name]["gain_db"] = self.tracks[name].get("gain_db", 0.0) + float(np.clip(peak_target - cal[key], -24, 24))
        self._gain_set.add(name)

    # — patrones
    def hits(self, inst, key, pattern, bar, bars=None, name=None, spb=16, art="hit", open_key=None, vel=None, dur=None,
             peak=None, accent=0):
        """Patrón de pasos ('X...x..g', '|' y espacios se ignoran) desde el compás `bar`, repetido `bars` compases."""
        s = re.sub(r"[\s|]", "", pattern)
        pat_bars = max(1, int(np.ceil(len(s) / spb)))
        bars = bars or pat_bars
        step = self.bpb / spb
        vel = {**VEL, **(vel or {})}
        name = name or f"{inst}_{key}"
        for rep in range(int(np.ceil(bars / pat_bars))):
            for i, c in enumerate(s):
                if c in ".-_":
                    continue
                b = self.B(bar) + rep * pat_bars * self.bpb + i * step
                if b >= self.B(bar + bars) - 1e-9:
                    break
                v = 14 * int(c) if c.isdigit() else vel[c]
                p = open_key if (c in "oO" and open_key) else key
                self.note(inst, p, b, dur or step * 0.9, int(np.clip(v + accent, 1, 127)), art, name)
        if peak is not None:
            self._ensure_track_gain(name, inst, key, peak)
        return name

    def drums(self, kit, rows, bar, bars=None, spb=16, peaks=None, vel=None):
        """rows = {"kick": "X...", "hh": "x.o.", ...} (piezas de KITS[kit]); pistas = f"{kit}_{pieza}"."""
        inst, km = KITS[kit]
        names = {}
        for piece, pat in rows.items():
            n_spb = 12 if len(re.sub(r"[\s|]", "", pat)) % 12 == 0 and len(re.sub(r"[\s|]", "", pat)) % 16 else spb
            names[piece] = self.hits(inst, km[piece], pat, bar, bars, name=f"{kit}_{piece}", spb=n_spb,
                                     open_key=km.get("hh_open") if piece == "hh" else None, vel=vel,
                                     peak=(peaks or {}).get(piece, ROLE_PEAK.get(piece, PERC_PEAK_DEFAULT)))
        return names

    def perc(self, hit, pattern, bar, bars=None, spb=16, peak=PERC_PEAK_DEFAULT, name=None, vel=None, kit="jazz"):
        """Un golpe de percusión latina: de VCSL (PERC) o de la percusión GM de Virtuosity (KITS['jazz'])."""
        if hit in PERC:
            inst, key = PERC[hit]
        else:
            inst, key = KITS[kit][0], KITS[kit][1][hit]
        return self.hits(inst, key, pattern, bar, bars, name=name or f"perc_{hit}", spb=spb, peak=peak, vel=vel)

    # — groove y efectos
    def swing(self, prefix, ratio=0.58, grid=0.25):
        """Swing en las pistas cuyo nombre empieza con `prefix`: ratio 0.5 = recto, 0.58 = MPC, 0.66 = tresillo."""
        for nm, t in self.tracks.items():
            if nm.startswith(prefix):
                t["_swing"] = (ratio, grid)
        for ln in self.lanes:
            if ln.name.startswith(prefix):
                ln.swing = (ratio, grid)

    def push(self, prefix, ms):
        for nm, t in self.tracks.items():
            if nm.startswith(prefix):
                t["_push_ms"] = ms

    def fx(self, prefix, *specs):
        hit = False
        for nm, t in self.tracks.items():
            if nm.startswith(prefix):
                t["fx"] = list(t.get("fx", [])) + list(specs); hit = True
        for ln in self.lanes:
            if ln.name.startswith(prefix):
                ln.fx += list(specs); hit = True
        if not hit:
            raise KeyError(f"no hay pista ni carril que empiece con {prefix!r}")

    def duck(self, prefix, source="rock_kick", depth_db=8, release=0.18):
        self.ducks.append((prefix, source, dict(depth_db=depth_db, release=release)))

    def mix(self, prefix, gain_db=None, pan=None, depth=None, width=None, send_db=None):
        for nm, t in self.tracks.items():
            if nm.startswith(prefix):
                for k, v in (("gain_db", gain_db), ("pan", pan), ("depth", depth), ("width", width), ("send_db", send_db)):
                    if v is not None:
                        t[k] = t.get(k, 0.0) + v if k == "gain_db" else v
        for ln in self.lanes:
            if ln.name.startswith(prefix):
                if gain_db is not None:
                    ln.gain_db += gain_db
                if pan is not None:
                    ln.pan = pan
                if depth is not None:
                    ln.depth = depth
                if width is not None:
                    ln.width = width

    # — generadores
    def comp(self, out, prog, bar, rhythm="X...............", n=4, lo=55, hi=76, v=85, dur=None, bars=None, spb=16,
             accent=8, anticipate=False):
        """Acordes con conducción de voces sobre un ritmo de pasos. out = sink (pista SFZ) o Lane."""
        s = re.sub(r"[\s|]", "", rhythm)
        step = self.bpb / spb
        bars = bars or int(np.ceil((prog[-1][0] + prog[-1][1]) / self.bpb))
        prev = None
        for i in range(int(bars * spb)):
            c = s[i % len(s)]
            if c in ".-_":
                continue
            b = self.B(bar) + i * step
            look = b + (step if anticipate and (i + 1) % (spb // 4) == 0 else 0)
            sym = chord_at(prog, look - self.B(bar))
            bass, pcs, _ = chord(sym)
            vs = voice(pcs, lo, hi, n=min(n, max(len(pcs), 3) if n > len(pcs) else n), prev=prev)
            prev = vs
            vv = v + (accent if c in "XO" else 0) - (25 if c == "g" else 0)
            for p in vs:
                out(p, b, dur or step * 0.95 * (4 if c in "XO" and spb == 16 else 1), vv)

    def bass(self, out, prog, bar, style="root8", lo=28, hi=52, v=100, bars=None):
        """Líneas de bajo por género: root8, octaves, offbeat, tumbao, bachata, cumbia, reggaeton, walking."""
        bars = bars or int(np.ceil((prog[-1][0] + prog[-1][1]) / self.bpb))
        rng = np.random.default_rng(self.seed + 17)

        def near(pc, target):
            return min((p for p in range(lo, hi + 1) if p % 12 == pc), key=lambda p: abs(p - target))
        prev = (lo + hi) // 2 - 4
        for k in range(bars):
            b0 = self.B(bar + k); rel = k * self.bpb
            sym = chord_at(prog, rel); r, pcs, q = chord(sym)
            nxt = chord(chord_at(prog, rel + self.bpb))[0]
            root = near(r, prev); fifth = near(pcs[2] if len(pcs) > 2 else pcs[-1], root + 5)
            if style == "root8":
                for i in range(8):
                    out(root, b0 + i * 0.5, 0.45, v - (0 if i % 2 == 0 else 10))
            elif style == "octaves":
                for i in range(8):
                    out(root + (12 if i % 2 else 0), b0 + i * 0.5, 0.4, v - (6 if i % 2 else 0))
            elif style == "offbeat":
                for i in range(4):
                    out(root, b0 + i + 0.5, 0.4, v)
            elif style == "tumbao":
                out(fifth, b0 + 1.5, 1.4, v - 10); out(near(nxt, root), b0 + 3.0, 2.4, v)
            elif style == "bachata":                                  # 1, 3, 4 (se salta el 2)
                out(root, b0, 0.9, v); out(fifth, b0 + 2, 0.9, v - 8); out(root, b0 + 3, 0.9, v - 4)
            elif style == "cumbia":                                   # fundamental en 1, quinta en 3, pasos en contratiempo
                out(root, b0, 1.4, v); out(fifth, b0 + 2, 1.4, v - 6)
                if rng.random() < 0.5:
                    out(near((r + 2) % 12, root), b0 + 3.5, 0.4, v - 14)
            elif style == "reggaeton":                                # tresillo 3+3+2 por compás
                for pos, vv in ((0, v), (1.5, v - 8), (3.0, v - 4)):
                    out(root, b0 + pos, 0.9 if pos < 3 else 0.9, vv)
            elif style == "walking":                                  # 1 raíz · 2 escala/acorde · 3 acorde · 4 aproximación
                ct = [near(pc, root + 4) for pc in pcs[1:3]]
                n2 = ct[0] if rng.random() < 0.6 else near(pcs[min(3, len(pcs) - 1)], root + 7)
                n3 = ct[1] if len(ct) > 1 else ct[0]
                target = near(nxt, n3)
                n4 = target + (1 if rng.random() < 0.5 else -1)
                for i, p in enumerate([root, n2, n3, n4]):
                    out(int(np.clip(p, lo, hi)), b0 + i, 0.95, v - (6 if i % 2 else 0))
            else:
                raise ValueError(style)
            prev = root

    def arp(self, out, prog, bar, pattern=(0, 1, 2, 3, 2, 1), step=0.25, lo=60, hi=84, v=90, bars=None, gate=0.8):
        bars = bars or int(np.ceil((prog[-1][0] + prog[-1][1]) / self.bpb))
        n_steps = int(bars * self.bpb / step)
        for i in range(n_steps):
            rel = i * step
            _, pcs, _ = chord(chord_at(prog, rel))
            tones = sorted(p for p in range(lo, hi + 1) if p % 12 in pcs)
            p = tones[pattern[i % len(pattern)] % len(tones)]
            out(p, self.B(bar) + rel, step * gate, v - (0 if i % 4 == 0 else 12))

    def trap_hats(self, bar, bars, kit="rock", roll_every=2, seed=None):
        rng = np.random.default_rng(seed or self.seed)
        inst, km = KITS[kit]
        name = f"{kit}_hh"
        for k in range(bars):
            b0 = self.B(bar + k)
            roll = (k % roll_every == roll_every - 1)
            for i in range(8 if roll else 16):
                v = 95 if i % 2 == 0 else 70
                self.note(inst, km["hh"], b0 + i * 0.25, 0.2, int(v + rng.normal(0, 5)), "hit", name)
            if roll:                                                  # 2.ª mitad: fusas o tresillos
                sub = 1 / 8 if rng.random() < 0.6 else 1 / 6
                t = b0 + 2.0
                while t < b0 + 4 - 1e-9:
                    self.note(inst, km["hh"], t, sub * 0.8, int(70 + 40 * (t - b0 - 2) / 2), "hit", name)
                    t += sub
        self._ensure_track_gain(name, inst, km["hh"], ROLE_PEAK["hh"])

    # — render
    def to_dict(self):
        d = super().to_dict()
        tm = orch.TempoMap(self.tempo, self.ramp)
        for t, src in zip(d["tracks"], self.tracks.values()):
            sw, push = src.get("_swing"), src.get("_push_ms", 0.0)
            if not (sw or push):
                continue
            notes = []
            for n in t["notes"]:
                n = dict(n); b = n["b"]
                if sw:
                    r, g = sw; k = b / g
                    if abs(k - round(k)) < 1e-6 and int(round(k)) % 2 == 1:
                        b += (r - 0.5) * 2 * g
                if push:
                    b += push / 1000 * tm.bpm(b) / 60
                n["b"] = max(0.0, b); notes.append(n)
            t["notes"] = notes
        return d

    def render(self, out_dir, name="mix", stems=True):
        tm = orch.TempoMap(self.tempo, self.ramp)
        ducks = []
        for prefix, src, kw in self.ducks:
            times = sorted({round(tm.sec(n["b"]), 4) for nm, t in self.tracks.items() if nm.startswith(src) for n in t["notes"]})
            ducks.append((prefix, times, kw))
            for nm, t in self.tracks.items():
                if nm.startswith(prefix):
                    t["fx"] = [f for f in t.get("fx", []) if not (isinstance(f, tuple) and f[0] == "duck")] + \
                              [("duck", {"times": times, **kw})]
        self.audio = [a for a in self.audio if not a.get("_lane")]
        for ln in self.lanes:
            if getattr(ln, "swing", None):
                r, g = ln.swing
                ln.notes = [(p, b + ((r - 0.5) * 2 * g if abs(b / g - round(b / g)) < 1e-6 and int(round(b / g)) % 2 else 0), d, v)
                            for p, b, d, v in ln.notes]
                ln.swing = None
            it = ln.render(tm, ducks)
            if it:
                it["_lane"] = ln.name
                self.audio.append(it)
        return super().render(out_dir, name, stems)
