#!/usr/bin/env python3
"""Cuatro piezas de prueba del kit (tensión, épica, emoción, humor). Motivo común: D–A–G–F.

    tools/media/.venv/bin/python examples/musica/cuatro_piezas.py [tension|epica|emocion|humor]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from compose_kit import CCDYN, Key, Score, voice  # noqa: E402

OUT = ROOT / "projects/musica/out"
k = Key("d", "minor")
MOTIF = [0, 7, 5, 3]          # D–A–G–F en semitonos sobre la tónica


def tension():
    """Suspenso (COMPOSICION-CINE §5.5): ostinato con bordadura de 2.ª menor + pedal + cluster en trémolo que crece.
    Armonía casi inmóvil: Dm – E♭/D – Dm – C#°/D. 8 compases a 90 + golpe."""
    sc = Score(tempo=90, seed=11, room={"rt60": 2.6, "er_db": -12, "tail_db": -13})
    # pedal de contrabajo D2 (re-atacado cada 4 compases), crece de pp a f
    for b in (0, 16):
        sc.note("basses", 26, b, 16, 60, "sustain")          # D1: la bordadura E♭3 no choca (LIL)
    sc.cc("basses_sustain", "cc1", {"shape": "cresc", "from": 0, "to": 32, "lo": 35, "hi": 105, "g": 2.2})
    # ostinato de chelos: bordadura D3 D3 E♭3 D3 (amenaza), entra en el compás 1, sube de registro en el 5
    pat = [50, 50, 51, 50]
    sc.ostinato("celli", pat, 0, 4, "16", "spiccato", dyn=55, accent=14, cresc=12)
    sc.ostinato("celli", [p for p in pat], 16, 2, "16", "spiccato", dyn=72, accent=14, cresc=8)
    sc.ostinato("celli", [p + 12 for p in pat], 24, 2, "3+3+2", "spiccato", dyn=82, accent=16, cresc=12)
    # violas doblan el ostinato una 8.ª arriba desde el compás 5
    sc.ostinato("violas", [p + 12 for p in pat], 16, 4, "3+3+2", "spiccato", dyn=62, accent=14, cresc=18)
    # cluster en trémolo: A4–B♭4 (2.ª menor) desde el compás 3, se suma C5 en el 5 y C#5 en el 7
    for p, b0 in ((69, 8), (70, 8), (72, 16), (73, 24)):
        sc.note("violins1" if p in (69, 72) else "violins2", p, b0, 32 - b0, 70, "tremolo")
    sc.cc("violins1_tremolo", "cc1", {"shape": "cresc", "from": 8, "to": 32, "lo": 25, "hi": 110, "g": 2.4})
    sc.cc("violins2_tremolo", "cc1", {"shape": "cresc", "from": 8, "to": 32, "lo": 25, "hi": 110, "g": 2.4})
    # timbal: latido suave en el 1 de cada compás desde el 5, redoble los dos últimos tiempos
    for bar in range(4, 8):
        sc.note("timpani", 38, bar * 4, 1, 50 + bar * 6, "hit")
    sc.note("timpani", 38, 30, 2, 85, "roll")
    sc.swell(32, "swell_med", 95)
    # silencio de una corchea y golpe en el compás 9: timbal + bombo + chelos/contrabajos marcato + piano grave
    hit = 32.0
    sc.note("timpani", 38, hit, 4, 125, "hit")
    sc.perc("bass_drum", hit, 120, 4)
    sc.perc("gong", hit, 100, 6)
    sc.note("piano", 26, hit, 4, 120, "hit"); sc.note("piano", 38, hit, 4, 110, "hit")
    sc.chord("celli", [38 + 12, 45 + 12], hit, 3, 120, "sustain", name="celli_hit")
    sc.chord("basses", [38], hit, 3, 120, "sustain", name="basses_hit")
    sc.tracks["celli_hit"]["cc1"] = {"shape": "dim", "from": hit, "to": hit + 3, "lo": 60, "hi": 120}
    sc.tracks["basses_hit"]["cc1"] = {"shape": "dim", "from": hit, "to": hit + 3, "lo": 60, "hi": 120}
    for nm, g in (("basses_sustain", 6), ("timpani_hit", 4), ("timpani_roll", 4), ("piano_hit", 2)):
        sc.tracks[nm]["gain_db"] = g
    return sc


def epica():
    """Épico (§5.5): i–♭VI–♭III–♭VII, quintas abiertas, ostinato en octavas, motivo en trompas al unísono."""
    sc = Score(tempo=90, seed=5, room={"rt60": 2.8, "er_db": -11, "tail_db": -12})
    prog = [1, 6, 3, 7] * 2                          # Dm Bb F C ×2, un acorde por compás
    roots = [k.pitch(d, 2) for d in prog]            # D2 B♭1→B♭2… (ajuste de octava abajo)
    roots = [r if r >= 34 else r + 12 for r in roots]
    # ostinato de chelos + contrabajos en octavas, corcheas con acentos sincopados (3+3+2)
    for bar, r in enumerate(roots):
        cel = [r + 12, r + 12, r + 24, r + 12] if r + 24 <= 67 else [r + 12] * 4
        sc.ostinato("celli", cel, bar * 4, 1, "3+3+2", "spiccato", dyn=78 + bar * 3, accent=16)
        sc.ostinato("basses", [r] * 4, bar * 4, 1, "8", "spiccato", dyn=80 + bar * 3, accent=14)
    # pad de quintas abiertas (power chords) en trombones y trompas graves, desde el compás 3
    prev = None
    for bar, d in enumerate(prog):
        if bar < 2:
            continue
        pcs = k.chord(d, "5")
        v = voice(pcs, 52, 70, 3, prev, spread="harmonic"); prev = v
        sc.chord("trombones", v, bar * 4, 4, 70 + bar * 4, "sustain")
    sc.cc("trombones_sustain", "cc1", {"shape": "cresc", "from": 8, "to": 32, "lo": 55, "hi": 118})
    # motivo en trompas al unísono (VSCO + sección de Sonatina = "4 trompas"), compases 5–8
    mot = [(50, 2), (57, 2), (55, 2), (53, 2), (50, 3), (57, 1), (60, 4)]   # D3 A3 G3 F3 | D3 A3 C4
    for inst_art, nm in (("sustain", "horns_a"), ("section", "horns_b")):
        sc.line("horns", mot, 16, dyn=96, art=inst_art, name=nm, legato=True)
        sc.cc(nm, "cc1", {"shape": "phrase", "from": 16, "to": 32, "lo": 85, "hi": 120, "end_drop": 5})
    # violines: trémolo en la quinta aguda del acorde, compases 5–8
    for bar in range(4, 8):
        top = k.degree_pc(prog[bar]) + 72
        top = top if top <= 81 else top - 12
        sc.note("violins1", top + 7 if top + 7 <= 86 else top, bar * 4, 4, 80, "tremolo")
    sc.cc("violins1_tremolo", "cc1", {"shape": "cresc", "from": 16, "to": 32, "lo": 70, "hi": 115})
    # timbales D2/A2: 1 · 2+ · 3 · 4a ; bombo en 1 y 3 desde el compás 5
    for bar in range(8):
        for off, p in ((0, 38), (1.5, 45), (2, 38), (3.5, 45)):
            if bar >= 2 or off == 0:
                sc.note("timpani", p, bar * 4 + off, 1, 92 + (10 if off == 0 else 0) + bar * 2, "hit")
        if bar >= 4:
            sc.perc("bass_drum", bar * 4, 105); sc.perc("bass_drum", bar * 4 + 2, 90)
    sc.perc("crash", 16, 110)
    sc.swell(32, "swell_long", 100)
    # final: tutti en D (quintas) + crash + bombo + timbal
    end = 32
    sc.chord("trombones", [38 + 12, 45 + 12], end, 4, 118, "sustain", name="tbn_end")
    sc.chord("horns", [50, 57, 62], end, 4, 120, "sustain", name="hn_end")
    sc.chord("celli", [38 + 12, 45 + 12], end, 4, 118, "sustain", name="vc_end")
    sc.chord("basses", [38], end, 4, 118, "sustain", name="cb_end")
    sc.note("violins1", 74, end, 4, 110, "tremolo", name="vn_end")
    for nm in ("tbn_end", "hn_end", "vc_end", "cb_end"):
        sc.tracks[nm]["cc1"] = {"shape": "dim", "from": end, "to": end + 4, "lo": 70, "hi": 122}
    sc.perc("crash", end, 120); sc.perc("bass_drum", end, 125)
    sc.note("timpani", 38, end, 4, 125, "hit")
    return sc


def emocion():
    """Triste/tierno (§5.5): cuerdas solas, legato, suspensiones. 60 BPM, 8 compases.
    Dm – B♭ – Gm – Asus4→A | Dm – B♭ – F/A – Gm(add9) → final suspendido en D (sin 3.ª)."""
    sc = Score(tempo=60, seed=8, room={"rt60": 3.0, "er_db": -11, "tail_db": -11})
    chords = [(1, None), (6, None), (4, None), (5, "sus4"), (1, None), (6, None), (3, None), (4, "madd9")]
    prev = None
    for bar, (d, kind) in enumerate(chords):
        pcs = k.chord(d, kind)
        v = voice(pcs, 53, 74, 3, prev); prev = v
        name = "pad"
        for p in v:
            inst = "violas" if p < 62 else "violins2"
            sc.note(inst, p, bar * 4, 4.1, 50, "sustain", name=f"{inst}_pad")
        if kind == "sus4":                            # suspensión 4–3: la 4.ª resuelve en el tiempo 3
            sc.note("violas", 62, bar * 4, 2, 50, "sustain", name="violas_pad")
    for nm in ("violas_pad", "violins2_pad"):
        if nm in sc.tracks:
            sc.cc(nm, "cc1", {"segments": [{"shape": "phrase", "from": 0, "to": 16, "lo": 38, "hi": 62, "end_drop": 8},
                                           {"shape": "phrase", "from": 16, "to": 32, "lo": 45, "hi": 72, "end_drop": 25}]})
    # bajo: chelos en el grave (sin contrabajos al principio, más frágil); contrabajo pizz suave desde el compás 5
    for bar, (d, _) in enumerate(chords):
        bass = k.pitch(d, 2) if bar != 6 else 45          # F/A: A2 en el bajo
        bass = bass if bass >= 38 else bass + 12
        sc.note("celli", bass, bar * 4, 4.05, 48, "sustain", name="celli_bass")
        if bar >= 4:
            sc.note("basses", bass - 12 if bass - 12 >= 31 else bass, bar * 4, 1, 55, "pizz")
    sc.cc("celli_bass", "cc1", {"shape": "phrase", "from": 0, "to": 32, "lo": 40, "hi": 66, "end_drop": 20})
    # melodía: motivo D–A–G–F en el chelo solista (registro expresivo A3–A4), con respuesta
    mel1 = [(62, 2), (69, 2), (67, 1.5), (65, 0.5), (64, 2), (62, 1), (60, 1), (62, 2), (None, 2), (64, 1), (65, 1), (67, 2)]
    sc.line("celli", mel1, 0, dyn=70, art="solo", name="cello_solo", legato=True)
    sc.cc("cello_solo", "cc1", {"segments": [{"shape": "phrase", "from": 0, "to": 8, "lo": 55, "hi": 92, "end_drop": 18},
                                             {"shape": "phrase", "from": 8, "to": 16, "lo": 55, "hi": 88, "end_drop": 22}]})
    # violines retoman el motivo una 8.ª arriba (A4–D5), suben al clímax (C6) y caen
    mel2 = [(74, 2), (81, 2), (79, 1.5), (77, 0.5), (76, 2), (77, 1), (79, 1), (81, 3), (84, 1), (82, 2), (81, 2), (77, 2), (76, 2), (74, 4)]
    sc.line("violins1", mel2, 16, dyn=72, art="legato", name="violins_mel", legato=True)
    sc.cc("violins_mel", "cc1", {"segments": [{"shape": "phrase", "from": 16, "to": 28, "lo": 60, "hi": 108, "end_drop": 20},
                                              {"shape": "dim", "from": 28, "to": 36, "lo": 40, "hi": 80}]})
    # final: acorde de D sin 3.ª en violines agudos ppp (se retiran capas)
    sc.chord("violins1", [74, 81], 32, 5, 40, "sustain", name="violins_end")
    sc.cc("violins_end", "cc1", {"shape": "dim", "from": 32, "to": 37, "lo": 20, "hi": 50})
    for nm, g in (("cello_solo", 9), ("violas_pad", -2), ("violins2_pad", -3), ("basses_pizz", 5)):
        sc.tracks[nm]["gain_db"] = g
    return sc


def humor():
    """Humor (§5.5): mayor (Sol), pizzicato saltarín, fagot torpe, clarinete ágil, pausa antes del remate, glock."""
    g = Key("g", "major")
    sc = Score(tempo=116, seed=21, room={"rt60": 1.6, "er_db": -12, "tail_db": -17})
    prog = [1, 6, 2, 5, 1, 6, 2, 5]
    for bar, d in enumerate(prog):
        b = bar * 4
        if bar == 6:                                     # compás 7: todos se frenan… (pausa antes del remate)
            sc.note("celli", g.pitch(d, 3) if g.pitch(d, 3) <= 57 else g.pitch(d, 2), b, 1, 82, "pizz")
            continue
        if bar == 7:
            continue
        # chelos pizz en 1 y 3 (fundamental y quinta)
        r = g.pitch(d, 2) if g.pitch(d, 2) >= 40 else g.pitch(d, 3)
        sc.note("celli", r, b, 0.5, 80, "pizz"); sc.note("celli", r + 7, b + 2, 0.5, 72, "pizz")
        # violines pizz saltando en corcheas: tónica, 5.ª arriba, 3.ª, 5.ª
        ch = sorted(p for p in voice(g.chord(d), 62, 79, 3))
        jump = [ch[0], ch[2] + 5 if ch[2] + 5 <= 84 else ch[2], ch[1], ch[2]]
        for i, p in enumerate(jump * 2):
            if (bar % 2 == 1 and i in (5,)):            # un hueco "de puntillas"
                continue
            sc.note("violins1", p, b + i * 0.5, 0.5, 78 + (8 if i % 2 == 0 else 0), "pizz")
    # fagot torpe: escala cromática de puntillas en el grave (compases 3–4), en staccato
    fag = [(43, .5), (None, .5), (45, .5), (None, .5), (46, .5), (47, .5), (None, 1), (48, .5), (None, .5), (50, .5), (None, .5), (43, 1), (None, 1)]
    sc.line("bassoon", fag, 8.5, dyn=80, art="staccato")              # contesta a contratiempo del pizz
    # clarinete ágil respondiendo arriba (compases 5–6)
    cla = [(74, .25), (76, .25), (78, .25), (79, .25), (81, .5), (None, .5), (79, .25), (78, .25), (76, .5), (None, 1),
           (83, .25), (81, .25), (79, .5), (None, .5), (74, .5), (None, 1), (79, 1)]
    sc.line("clarinet", cla, 16, dyn=75, art="staccato")
    # ...silencio de 1 tiempo y medio → remate: tutti pizz en G + glock + fagot grave
    end = 27.5
    sc.chord("violins1", [67, 74, 79], end, 1, 100, "pizz", name="violins1_end")
    sc.note("celli", 43, end, 1, 100, "pizz", name="celli_end")
    sc.note("bassoon", 43, end, 0.5, 95, "staccato", name="fag_end")
    sc.note("glock", 86, end, 2, 90, "hit"); sc.note("glock", 91, end + 0.5, 2, 80, "hit")
    for nm, g in (("bassoon_staccato", 9), ("clarinet_staccato", 9), ("fag_end", 9), ("glock_hit", 14), ("celli_pizz", 3)):
        sc.tracks[nm]["gain_db"] = g
    return sc


if __name__ == "__main__":
    which = sys.argv[1:] or ["tension", "epica", "emocion", "humor"]
    for w in which:
        sc = globals()[w]()
        p, rep = sc.render(OUT / w, name=w)
        print(w, "→", p, rep["_mix"])
