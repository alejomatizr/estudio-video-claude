#!/usr/bin/env python3
"""Muestrario del kit de géneros (scripts/genre_kit.py): seis piezas cortas que estrenan cada puente nuevo.
  1 reggaetón  92 BPM  dembow, 808 en tresillo, pad y pluck de Surge, sidechain
  2 lo-fi      82 BPM  batería jazz con swing de MPC y redoblante empujado, Wurlitzer con cinta y bitcrush, vibráfono, vinilo
  3 cumbia     92 BPM  guacharaca (güiro), llamador (quinto), tambora (tumba), maracas, acordeón GM + acordeón simulado
  4 funk      104 BPM  notas fantasma, bajo Black&Blue, guitarra Emily con chorus, saxos alto/tenor/barítono en golpes
  5 synthwave 100 BPM  reverb compuerta en el redoblante, Surge (bajo en octavas, arpegio, Juno strings), sidechain
  6 trap      140 BPM  hi-hats con redobles de fusas y tresillos, 808 con glide, campanas de Surge
Uso:  tools/media/.venv/bin/python examples/generos/muestrario.py [nombre ...]
"""
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "scripts"))
import orch  # noqa: E402
from genre_kit import PATTERNS, ROOMS, GenreScore, chord, chords_bars, voice  # noqa: E402

OUT = "projects/musica/generos/out"
PIECES = {}


def piece(fn):
    PIECES[fn.__name__] = fn
    return fn


def line(out, notes, start, v=95):
    """notes = [(nota|None, dur), ...] en beats."""
    b = start
    for p, d in notes:
        if p is not None:
            out(p, b, d * 0.95, v)
        b += d


# ───────────────────────────────────────────── 1. reggaetón
@piece
def reggaeton():
    sc = GenreScore(tempo=92, seed=1, room=ROOMS["seco"])
    prog = chords_bars(["Am", "F", "C", "G"] * 4)
    pad = sc.surge_lane("pad", "Pads/MKS-70 Warm Pad", gain_db=-10, pan=0.0, width=1.0, depth=0.4)
    pluck = sc.surge_lane("pluck", "Plucks/Nice Pluck 2", gain_db=-9, pan=0.15, depth=0.35)
    sc.comp(pad, prog, 0, rhythm="X" + "." * 15, n=4, lo=57, hi=76, dur=3.9, v=80)
    sc.arp(pluck, prog, 0, pattern=(2, 1, 0, 1, 3, 1, 0, 1), step=0.5, lo=64, hi=81, v=96, gate=0.6)
    sc.drums("rock", {k: PATTERNS["dembow"][k] for k in ("kick", "snare")}, bar=4, bars=12)
    sc.drums("rock", {"hh": "x.x.x.x.x.x.x.x."}, bar=4, bars=12, vel={"x": 80})
    sc.perc("clap", "...x..x....x..x.", 4, 12, peak=-11)
    for k in range(4, 16):                                       # 808 en el tresillo (3+3+2), fundamental del acorde
        r, _, _ = chord(prog[k][2])
        p = 33 + (r - 9) % 12 if (r - 9) % 12 < 7 else 33 + (r - 9) % 12 - 12
        for pos, d in ((0, 1.4), (1.5, 1.4), (3.0, 0.9)):
            sc.sub808(p, sc.B(k) + pos, dur_beats=d, v=105, gain_db=-2)
    sc.duck("pad", "rock_kick", depth_db=6, release=0.2)
    sc.mix("rock_kick", gain_db=-1); sc.mix("pluck", gain_db=5); sc.mix("pad", gain_db=3)
    return sc


# ───────────────────────────────────────────── 2. lo-fi boom bap
@piece
def lofi():
    sc = GenreScore(tempo=82, seed=2, room=ROOMS["estudio"])
    prog = chords_bars(["Dm9", "G13", "Cmaj9", "A7"] * 4)
    keys = sc.sink("epiano", "wurli", name="epiano_wurli")
    sc.comp(keys, prog, 0, rhythm="X.........x..x..", n=4, lo=53, hi=74, dur=1.8, v=78, accent=10)
    sc.drums("jazz", {"kick": PATTERNS["boombap"]["kick"], "snare": PATTERNS["boombap"]["snare"]}, bar=2, bars=14,
             vel={"X": 100, "x": 82})
    sc.drums("jazz", {"hh": "x.x.x.x.x.x.x.x."}, bar=2, bars=14, vel={"x": 72})
    sc.swing("jazz_hh", 0.60, grid=0.5)                           # corcheas con swing de MPC
    sc.swing("jazz_kick", 0.60, grid=0.5)
    sc.push("jazz_snare", 22)                                    # el redoblante del boom bap va tarde
    bass = sc.sink("bass_fashion", "clean", name="bass")
    for k in range(2, 16):
        r, pcs, _ = chord(prog[k][2])
        root = min((p for p in range(33, 48) if p % 12 == r)); fifth = min((p for p in range(root, root + 12) if p % 12 == pcs[2]))
        bass(root, sc.B(k), 1.4, 100); bass(fifth, sc.B(k) + 2.5, 0.9, 88); bass(root, sc.B(k) + 3.5, 0.4, 80)
    vib = sc.sink("vibes", "soft", name="vibes")
    mel = [(77, 1.5), (76, .5), (72, 2), (71, 1), (74, 1), (76, 2), (74, 1.5), (76, .5), (79, 2), (73, 1), (76, 1), (79, 1), (81, 1)]
    line(vib, mel, sc.B(4), v=82); line(vib, mel, sc.B(8), v=86); line(vib, mel[:9] + [(74, 4)], sc.B(12), v=84)
    sc.fx("epiano", ("tape", 9, 0.5), ("lp", 6500), ("bitcrush", 12))
    sc.fx("vibes", ("tape", 6, 0.45), ("lp", 7000))
    sc.fx("jazz_", ("lp", 9000), ("sat", 1.6))
    # vinilo: siseo muy bajo + crujidos esparcidos (generado, sin muestras)
    import soundfile as sf
    n = int((sc.sec(sc.B(16)) + 3) * orch.SR); rng = np.random.default_rng(9)
    hiss = rng.normal(0, 0.004, (n, 2))
    pops = np.zeros((n, 2)); idx = rng.choice(n - 50, int(n / orch.SR * 6), replace=False)
    for i in idx:
        pops[i:i + 30] += rng.normal(0, 0.15) * np.exp(-np.arange(30) / 4)[:, None]
    f = Path(orch.CACHE_DIR) / "lanes" / "vinilo.wav"; f.parent.mkdir(parents=True, exist_ok=True)
    sf.write(f, (hiss + pops).astype(np.float32), orch.SR)
    sc.audio.append(dict(file=str(f), t=0.0, gain_db=-6, mono_low=False, depth=0.0, send_db=-40, width=1.0))
    sc.mix("epiano", gain_db=-5); sc.mix("bass", gain_db=9); sc.mix("jazz_", gain_db=6); sc.mix("vibes", gain_db=-2)
    return sc


# ───────────────────────────────────────────── 3. cumbia
@piece
def cumbia():
    sc = GenreScore(tempo=92, seed=3, room=ROOMS["seco"])
    prog = chords_bars(["C", "C", "G", "G", "G", "G", "C", "C"] * 2)
    sc.perc("guiro_med", "X...X...X...X...", 0, 16, peak=-13)          # guacharaca: larga en el tiempo…
    sc.perc("guiro_hit", "..xx..xx..xx..xx", 0, 16, peak=-15)          # …y dos cortas ("chu-chucu")
    sc.perc("quinto_open", "..x...x...x...x.", 2, 14, peak=-11)        # llamador en el contratiempo
    sc.perc("tumba_open", "X.......X..x....", 2, 14, peak=-9)          # tambora
    sc.perc("maracas", "x.x.x.x.x.x.x.x.", 2, 14, peak=-17)
    sc.bass(sc.sink("bass_fashion", "clean", name="bass"), prog, 0, style="cumbia", lo=31, hi=50, v=100)
    acc = sc.sink("accordion_sim", "sustain", name="acordeon_acordes")
    sc.comp(acc, prog, 0, rhythm="..x...x...x...x.", n=3, lo=60, hi=76, dur=0.4, v=96)
    mel = sc.gm_lane("acordeon_melodia", "accordion", gain_db=-1, pan=-0.1, depth=0.35)
    m8 = [(67, .5), (72, .5), (76, 1), (74, .5), (72, .5), (76, 1), (79, 1.5), (76, .5), (72, 2),
          (71, .5), (74, .5), (79, 1), (77, .5), (76, .5), (74, 1), (71, 2), (None, 2),
          (71, .5), (74, .5), (77, 1), (76, .5), (74, .5), (71, 1), (74, 1.5), (72, .5), (71, 2),
          (72, .5), (76, .5), (79, 1), (77, .5), (76, .5), (74, 1), (72, 4)]
    line(mel, m8, sc.B(4), v=100); line(mel, m8, sc.B(8), v=104)
    sc.mix("acordeon_acordes", gain_db=6)                               # el saxcordion viene muy bajo (−34 dB)
    sc.mix("acordeon_melodia", gain_db=10); sc.mix("bass", gain_db=7)
    return sc


# ───────────────────────────────────────────── 4. funk
@piece
def funk():
    sc = GenreScore(tempo=104, seed=4, room=ROOMS["estudio"])
    prog = chords_bars(["E9", "E9", "A9", "E9"] * 4)
    sc.drums("rock", PATTERNS["funk"], bar=0, bars=16, vel={"g": 28})
    bass = sc.sink("bass_bb", "pluck", name="bass")
    riff = [(28, 0, .4, 118), (40, .75, .2, 92), (28, 1.5, .2, 100), (31, 2.0, .3, 98), (33, 2.5, .2, 92), (35, 3.0, .3, 96),
            (38, 3.5, .25, 90)]
    for k in range(16):
        tr = 5 if prog[k][2] == "A9" else 0
        for p, pos, d, v in riff:
            bass(p + tr, sc.B(k) + pos, d, v)
    gtr = sc.sink("gtr_emily", "clean", name="gtr")
    sc.comp(gtr, prog, 0, rhythm="x.xxx.x.x.xx.x.x", n=3, lo=62, hi=76, dur=0.12, v=88, accent=0)
    sc.fx("gtr", ("chorus", {"rate": 0.7, "depth": 0.25, "mix": 0.35}), ("comp", -20, 4))
    alto, tenor = sc.sink("sax_alto", "sustain", name="sax_alto"), sc.sink("sax_tenor", "staccato", name="sax_tenor")
    bari = sc.sink("sax_bari", "staccato", name="sax_bari")
    for k in (3, 7, 11, 15):                                            # golpes de metales al final de cada frase
        for pos in (0.5, 1.25, 2.0, 2.75):
            _, pcs, _ = chord(prog[k][2])
            vs = voice(pcs, 52, 76, n=3)
            bari(vs[0] - 12 if vs[0] > 60 else vs[0], sc.B(k) + pos, 0.3, 110)
            tenor(vs[1], sc.B(k) + pos, 0.3, 108); alto(vs[2], sc.B(k) + pos, 0.3, 112)
    sc.mix("sax", gain_db=-5); sc.mix("rock_snare", gain_db=1); sc.mix("gtr", gain_db=2)
    return sc


# ───────────────────────────────────────────── 5. synthwave
@piece
def synthwave():
    sc = GenreScore(tempo=100, seed=5, room=ROOMS["club"])
    prog = chords_bars(["Em", "C", "G", "D"] * 4)
    pad = sc.surge_lane("pad", "Polysynths/Juno-60 Strings", gain_db=-9, width=1.0, depth=0.5)
    sc.comp(pad, prog, 0, rhythm="X" + "." * 15, n=4, lo=55, hi=74, dur=3.95, v=85)
    arp = sc.surge_lane("arp", "Plucks/Hasselhoff", gain_db=-11, pan=-0.2, depth=0.45)
    sc.arp(arp, prog, 2, pattern=(0, 1, 2, 3, 4, 3, 2, 1), step=0.25, lo=64, hi=88, v=92, gate=0.55, bars=14)
    bass = sc.surge_lane("bass", "Basses/Square Bass", gain_db=-7, depth=0.15)
    sc.bass(bass, prog[4:], 4, style="octaves", lo=28, hi=47, v=104)
    sc.drums("rock", {"kick": "X.......X.......", "snare": "....X.......X..."}, bar=4, bars=12)
    sc.drums("rock", {"hh": "x.x.x.x.x.x.x.x."}, bar=4, bars=12, vel={"x": 78})
    sc.fx("rock_snare", ("gated", 320, {"mix": 0.9}))
    sc.duck("pad", "rock_kick", depth_db=7); sc.duck("bass", "rock_kick", depth_db=5)
    sc.mix("arp", gain_db=12); sc.mix("pad", gain_db=6)
    return sc


# ───────────────────────────────────────────── 6. trap
@piece
def trap():
    sc = GenreScore(tempo=140, seed=6, room=ROOMS["seco"])
    prog = chords_bars(["Cm", "Cm", "Ab", "G"] * 3)
    bell = sc.surge_lane("bell", "Plucks/Bell 1", gain_db=-10, pan=0.2, depth=0.45)
    sc.arp(bell, prog, 0, pattern=(0, 2, 1, 2, 3, 2, 1, 0), step=0.5, lo=72, hi=88, v=90, gate=0.7)
    pad = sc.surge_lane("pad", "Pads/Ghost Pad", gain_db=-14, width=1.0, depth=0.5)
    sc.comp(pad, prog, 0, rhythm="X" + "." * 15, n=3, lo=55, hi=70, dur=3.95, v=80)
    sc.drums("rock", {k: PATTERNS["trap"][k] for k in ("kick", "snare")}, bar=2, bars=10)
    sc.perc("clap", "........X.......", 2, 10, peak=-10)
    sc.trap_hats(2, 10, kit="rock", roll_every=2)
    for k in range(2, 12):                                             # 808 afinado con glide hacia la siguiente fundamental
        r, _, _ = chord(prog[k][2])
        p = 36 + r if r < 7 else 24 + r
        sc.sub808(p, sc.B(k), dur_beats=1.6, v=110, gain_db=-1)
        sc.sub808(p, sc.B(k) + 2.5, dur_beats=1.4, v=104, glide=-2 if k % 2 else 0, gain_db=-1)
    sc.mix("bell", gain_db=7); sc.mix("pad", gain_db=4)
    return sc


if __name__ == "__main__":
    names = sys.argv[1:] or list(PIECES)
    for nm in names:
        sc = PIECES[nm]()
        print(f"== {nm}: {sc.sec(sc.B(16 if nm != 'trap' else 12)):.1f} s, pistas {len(sc.tracks)}, carriles {len(sc.lanes)}")
        p, rep = sc.render(f"{OUT}/{nm}", name=nm)
        print("  ", p, rep["_mix"])
