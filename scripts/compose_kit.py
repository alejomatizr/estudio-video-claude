#!/usr/bin/env python3
"""Kit de compositor del estudio: herramientas para escribir música para imagen como código.

Se apoya en sound-design/COMPOSICION-CINE.md (oficio, sincronía, armonía por emoción), ORQUESTACION.md (rangos,
voicing, doblajes) y MOCKUP-MIDI.md (realismo). Produce partituras que toca scripts/orch.py.

Uso típico (ver examples/musica/cuatro_piezas.py):
    from compose_kit import *
    k = Key("d", "minor")
    sc = Score(tempo=124, seed=3)
    for bar, deg in enumerate([1, 6, 3, 7]):
        sc.pad("violins1", k.voice(deg, lo=62, hi=86, n=2), bar*4, 4, dyn="mp")
    sc.ostinato("celli", k.chord_tones(1, octave=2), pattern="3+3+2", start=0, bars=4)
    sc.render("projects/musica/out/cue")
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import orch  # noqa: E402

VSCO = "tools/samples/vsco2ce/"
SSO = "tools/samples/sso/Sonatina Symphonic Orchestra/"

# ───────────────────────────────────────────── instrumentos (ORQUESTACION.md §8.1, rangos MIDI con C4 = 60)
INSTR = {
    "violins1": dict(fam="strings", pan=-0.45, sample=(55, 96), comfy=(55, 88), expr=(67, 88), arts={
        "sustain": VSCO + "ViolinEnsSusVib.sfz", "legato": SSO + "Strings - Performance/1st Violins Legato.sfz",
        "spiccato": VSCO + "ViolinEnsSpic.sfz", "pizz": VSCO + "ViolinEnsPizz.sfz", "tremolo": VSCO + "ViolinEnsTrem.sfz",
        "staccato": SSO + "Strings - Notation/1st Violins Staccato.sfz", "sustain_hi": SSO + "Strings - Notation/1st Violins Sustain.sfz",
        "col_legno": SSO + "Strings - Notation/1st Violins Col Legno.sfz", "harmonics": SSO + "Strings - Notation/1st Violins Harmonics.sfz"}),
    "violins2": dict(fam="strings", pan=-0.2, sample=(55, 96), comfy=(55, 84), expr=(62, 81), arts={
        "sustain": SSO + "Strings - Performance/2nd Violins Sustain.sfz", "legato": SSO + "Strings - Performance/2nd Violins Legato.sfz",
        "spiccato": VSCO + "ViolinEnsSpic.sfz", "pizz": SSO + "Strings - Notation/2nd Violins Pizzicato.sfz",
        "tremolo": SSO + "Strings - Notation/2nd Violins Tremolo.sfz"}),
    "violas": dict(fam="strings", pan=0.15, sample=(48, 86), comfy=(48, 72), expr=(57, 74), arts={
        "sustain": VSCO + "ViolaEnsSusVib.sfz", "spiccato": VSCO + "ViolaEnsSpic.sfz", "pizz": VSCO + "ViolaEnsPizz.sfz",
        "tremolo": VSCO + "ViolaEnsTrem.sfz"}),
    "celli": dict(fam="strings", pan=0.35, sample=(36, 77), comfy=(36, 69), expr=(57, 69), arts={
        "sustain": VSCO + "CelloEnsSusVib.sfz", "legato": SSO + "Strings - Performance/Celli Legato.sfz",
        "spiccato": VSCO + "CelloEnsSpic.sfz", "pizz": VSCO + "CelloEnsPizz.sfz", "tremolo": VSCO + "CelloEnsTrem.sfz",
        "staccato": SSO + "Strings - Notation/Celli Staccato.sfz", "solo": SSO + "Strings - Performance/Cello Solo Legato.sfz"}),
    "basses": dict(fam="strings", pan=0.25, mono_low=True, sample=(24, 60), comfy=(28, 50), expr=None, arts={
        "sustain": VSCO + "ContrabassSusVB.sfz", "spiccato": VSCO + "ContrabassSpic.sfz", "pizz": VSCO + "ContrabassPizz.sfz",
        "tremolo": VSCO + "ContrabassTrem.sfz"}),
    "horns": dict(fam="brass", pan=-0.25, sample=(33, 77), comfy=(41, 72), expr=(48, 77), vel_off=10, arts={
        "sustain": VSCO + "FHornSus.sfz", "staccato": VSCO + "FHornStac.sfz", "section": SSO + "Brass - Notation/Horns Sustain.sfz",
        "muted": VSCO + "FHornMute.sfz"}),
    "trombones": dict(fam="brass", pan=0.35, sample=(40, 77), comfy=(45, 65), expr=(53, 65), arts={
        "sustain": SSO + "Brass - Notation/Trombones Sustain.sfz"}),
    "trumpets": dict(fam="brass", pan=0.2, sample=(52, 88), comfy=(55, 79), expr=(67, 84), arts={
        "sustain": SSO + "Brass - Notation/Trumpets Sustain.sfz"}),
    "tuba": dict(fam="brass", pan=0.4, mono_low=True, sample=(28, 62), comfy=(29, 53), expr=None, arts={
        "sustain": VSCO + "TubaSus.sfz"}),
    "flute": dict(fam="woodwinds", pan=-0.1, sample=(60, 96), comfy=(67, 91), expr=(72, 91), arts={
        "sustain": VSCO + "FluteSusVib.sfz", "staccato": VSCO + "FluteStac.sfz"}),
    "oboe": dict(fam="woodwinds", pan=0.05, sample=(58, 89), comfy=(64, 86), expr=(67, 84), arts={
        "sustain": VSCO + "OboeSusVib.sfz", "staccato": VSCO + "OboeStac.sfz"}),
    "clarinet": dict(fam="woodwinds", pan=-0.05, sample=(50, 90), comfy=(50, 84), expr=(59, 84), arts={
        "sustain": VSCO + "ClarinetSus.sfz", "staccato": VSCO + "ClarinetStac.sfz"}),
    "bassoon": dict(fam="woodwinds", pan=0.1, sample=(34, 75), comfy=(34, 67), expr=(55, 62), arts={
        "sustain": VSCO + "BassoonSus.sfz", "staccato": VSCO + "BassoonStac.sfz"}),
    "piano": dict(fam="keys", pan=-0.1, sample=(21, 108), comfy=(36, 96), expr=(55, 84), arts={
        "hit": SSO + "Grand Piano/Grand Piano.sfz", "upright": VSCO + "UprightPiano.sfz"}),
    "harp": dict(fam="plucked", pan=-0.55, sample=(28, 101), comfy=(36, 96), expr=None, arts={"hit": VSCO + "Harp.sfz"}),
    "glock": dict(fam="perc", pan=-0.2, sample=(67, 96), comfy=(67, 96), expr=None, arts={"hit": VSCO + "Glockenspiel.sfz"}),
    "timpani": dict(fam="perc", pan=-0.15, sample=(36, 60), comfy=(38, 55), expr=None, arts={
        "hit": VSCO + "Timpani.sfz", "roll": VSCO + "TimpaniRolls.sfz"}),
    "perc": dict(fam="perc", pan=0.0, sample=(0, 127), comfy=(0, 127), expr=None, arts={
        "hit": VSCO + "GM-StylePerc.sfz", "cymbals": SSO + "Percussion/Cymbals & Tamtam.sfz"}),
    "choir": dict(fam="voices", pan=0.0, sample=(43, 84), comfy=(43, 79), expr=None, arts={
        "sustain": SSO + "Chorus - Notation/Mixed Chorus.sfz"}),
}
INSTR["violin_solo"] = dict(fam="strings", pan=-0.15, sample=(55, 96), comfy=(55, 91), expr=(67, 88), arts={
    "sustain": VSCO + "SViolinVib.sfz", "quiet": VSCO + "SViolinVib-Quiet.sfz", "spiccato": VSCO + "SViolinSpic.sfz",
    "pizz": VSCO + "SViolinPizz.sfz", "trem": VSCO + "SViolinTrem.sfz",
    "nonvib": SSO + "Strings - Notation/Violin Solo 2 Sustain Non-Vibrato.sfz"})
GRAVES = "tools/samples/graves/bajos/"
INSTR.update({
    "bass_electric": dict(fam="keys", pan=0.0, mono_low=True, key_offset=12,  # suena 8va abajo de la tecla
                      sample=(33, 84), comfy=(33, 60), expr=None, arts={
        "clean": GRAVES + "growlybass/Growlybass/growlybass_clean.sfz", "dirty": GRAVES + "growlybass/Growlybass/growlybass_dirty.sfz",
        "angry": GRAVES + "growlybass/Growlybass/growlybass_angry.sfz", "vicious": GRAVES + "growlybass/Growlybass/growlybass_vicious.sfz",
        "excessive": GRAVES + "growlybass/Growlybass/growlybass_excessive.sfz", "strange": GRAVES + "growlybass/Growlybass/growlybass_strange.sfz",
        "shifty": GRAVES + "growlybass/Growlybass/growlybass_shifty.sfz"}),
    "bass_jazz": dict(fam="keys", pan=0.05, mono_low=True, key_offset=12,  # suena 8va abajo de la tecla
                      sample=(33, 72), comfy=(33, 60), expr=None, arts={
        "pluck": GRAVES + "sneakybass/Sneakybass/Programs/02-sneakybass_pluck.sfz",
        "ghost": GRAVES + "sneakybass/Sneakybass/Programs/03-sneakybass_ghost.sfz",
        "mute": GRAVES + "sneakybass/Sneakybass/Programs/04-sneakybass_mute.sfz"}),
    "synth_bass": dict(fam="keys", pan=0.0, mono_low=True, key_offset=12,  # suena 8va abajo de la tecla
                      sample=(24, 60), comfy=(24, 48), expr=None, arts={
        "16ft": GRAVES + "caveman/Caveman_Cosmonaut/Programs/mappings/unitra_bass_16_1.sfz",
        "16ft_b": GRAVES + "caveman/Caveman_Cosmonaut/Programs/mappings/unitra_bass_16_2.sfz",
        "8ft": GRAVES + "caveman/Caveman_Cosmonaut/Programs/mappings/unitra_bass_8.sfz"}),
})
PERC = {"bass_drum": 36, "crash": 49, "swell_short": 47, "swell_med": 48, "swell_long": 50, "gong": 46,
        "snare_roll": 39, "triangle": 79}
DYN = {"pp": 30, "p": 45, "mp": 60, "mf": 75, "f": 95, "ff": 112, "fff": 127}
CCDYN = {"pp": 30, "p": 45, "mp": 62, "mf": 78, "f": 98, "ff": 115, "fff": 127}
# límite de intervalo grave (ORQUESTACION.md §2.2): intervalo en semitonos → nota inferior mínima
LIL = {1: 52, 2: 51, 3: 48, 4: 46, 5: 45, 6: 47, 7: 34, 8: 43, 9: 41, 10: 41, 11: 41, 13: 40, 14: 39, 15: 31, 16: 34}

# ───────────────────────────────────────────── teoría
MODES = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10], "dorian": [0, 2, 3, 5, 7, 9, 10],
         "phrygian": [0, 1, 3, 5, 7, 8, 10], "lydian": [0, 2, 4, 6, 7, 9, 11], "mixolydian": [0, 2, 4, 5, 7, 9, 10],
         "harmonic_minor": [0, 2, 3, 5, 7, 8, 11]}
PC = {"c": 0, "c#": 1, "db": 1, "d": 2, "d#": 3, "eb": 3, "e": 4, "f": 5, "f#": 6, "gb": 6, "g": 7, "g#": 8,
      "ab": 8, "a": 9, "a#": 10, "bb": 10, "b": 11}


class Key:
    def __init__(self, tonic="d", mode="minor"):
        self.t = PC[tonic.lower()]; self.mode = mode; self.sc = MODES[mode]

    def degree_pc(self, deg):
        """Grado 1..7 (admite 'b6', 'b7', '#4' y negativos/mayores de 7)."""
        acc = 0
        if isinstance(deg, str):
            acc = deg.count("#") - deg.count("b"); deg = int(deg.strip("#b"))
        o, i = divmod(deg - 1, 7)
        return (self.t + self.sc[i] + acc + 12 * o) % 12

    def chord(self, deg, kind=None, add=()):
        """Clases de nota del acorde: triada diatónica, o kind = 'maj','min','sus2','sus4','5','dim','maj7','min7','7','add9'."""
        root = self.degree_pc(deg)
        if kind is None:
            i = (int(str(deg).strip("#b")) - 1) % 7
            third = (self.sc[(i + 2) % 7] - self.sc[i]) % 12
            fifth = (self.sc[(i + 4) % 7] - self.sc[i]) % 12
            iv = [0, third, fifth]
        else:
            iv = {"maj": [0, 4, 7], "min": [0, 3, 7], "sus2": [0, 2, 7], "sus4": [0, 5, 7], "5": [0, 7], "dim": [0, 3, 6],
                  "maj7": [0, 4, 7, 11], "min7": [0, 3, 7, 10], "7": [0, 4, 7, 10], "add9": [0, 4, 7, 2],
                  "madd9": [0, 3, 7, 2], "aug": [0, 4, 8]}[kind]
        return [root] + [(root + i) % 12 for i in iv[1:]] + [(root + a) % 12 for a in add]

    def pitch(self, deg, octave):
        """Nota MIDI del grado en la octava dada (C4 = 60 → octava 4)."""
        return 12 * (octave + 1) + self.degree_pc(deg)


def in_range(pc, lo, hi):
    return [p for p in range(lo, hi + 1) if p % 12 == pc]


def lil_ok(pitches):
    s = sorted(pitches)
    for a, b in zip(s, s[1:]):
        iv = b - a
        if a < 60 and iv in LIL and a < LIL[iv]:
            return False
    return True


def voice(chord_pcs, lo, hi, n=4, prev=None, bass_pc=None, spread="harmonic"):
    """Reparte un acorde en n voces dentro de [lo, hi] respetando el límite de intervalo grave.
    Con prev, elige el voicing que minimiza el movimiento (conducción de voces suave para pads).
    spread='harmonic': intervalos abiertos abajo y cerrados arriba (serie armónica)."""
    pcs = list(dict.fromkeys(chord_pcs))
    best, bscore = None, 1e9
    pool = sorted(p for pc in pcs for p in in_range(pc, lo, hi))
    for combo in itertools.combinations(pool, n):
        cs = {p % 12 for p in combo}
        if not set(pcs[:min(3, len(pcs))]) <= cs and len(pcs) <= n:
            continue
        if pcs[0] not in cs:
            continue
        if bass_pc is not None and combo[0] % 12 != bass_pc:
            continue
        if not lil_ok(combo):
            continue
        gaps = [b - a for a, b in zip(combo, combo[1:])]
        if any(g > 12 for g in gaps[1:]) or any(g < 2 for g in gaps):
            continue
        sc = 0.0
        if spread == "harmonic":                       # abiertos abajo, cerrados arriba
            sc += sum(max(0, gaps[i + 1] - gaps[i]) for i in range(len(gaps) - 1)) * 0.6
        if prev:
            sc += sum(abs(a - b) for a, b in zip(sorted(prev), combo)) * 1.0
        else:
            sc += abs((combo[0] + combo[-1]) / 2 - (lo + hi) / 2) * 0.3
        if sc < bscore:
            best, bscore = list(combo), sc
    if best is None:
        raise ValueError(f"no hay voicing para {pcs} en {lo}-{hi} con {n} voces")
    return best


def tempo_for_hits(hits, bpm_lo=60, bpm_hi=140, subdivs=(1, 2), max_err=0.035):
    """COMPOSICION-CINE.md §2: busca el BPM que pone cada hit (segundos, el primero = 0) en un pulso o subdivisión.
    Devuelve [(bpm, sub, err_max_s, beats_de_cada_hit), ...] ordenado por error."""
    base = hits[0]
    rel = [h - base for h in hits]
    res = []
    for sub in subdivs:
        for b10 in range(int(bpm_lo * 10), int(bpm_hi * 10) + 1):
            bpm = b10 / 10
            u = 60 / bpm / sub
            k = [round(r / u) for r in rel]
            err = max(abs(r - kk * u) for r, kk in zip(rel, k))
            if err <= max_err:
                res.append((bpm, sub, round(err, 4), [kk / sub for kk in k]))
    res.sort(key=lambda x: (x[2], x[1], abs(x[0] - 100)))
    return res


# ───────────────────────────────────────────── partitura
class Score:
    def __init__(self, tempo=120, seed=7, room=None, ramp=False):
        self.tempo, self.seed, self.ramp = tempo, seed, ramp
        self.room = room or {"rt60": 2.2, "er_db": -12, "tail_db": -15}
        self.tracks = {}
        self.audio = []                                  # efectos grabados (graves de cine) y 808 sintetizados

    def track(self, inst, art="sustain", name=None, **kw):
        I = INSTR[inst]
        name = name or f"{inst}_{art}"
        if name not in self.tracks:
            self.tracks[name] = dict(name=name, sfz=I["arts"][art], family=I["fam"], pan=I["pan"], art=art,
                                     notes=[], mono_low=I.get("mono_low", False), _inst=inst, **kw)
        else:
            self.tracks[name].update(kw)
        return self.tracks[name]

    def note(self, inst, p, b, d, v=90, art="sustain", name=None, **kw):
        tr = self.track(inst, art, name, **kw)
        v = int(min(127, v + INSTR[inst].get("vel_off", 0)))
        p = int(p) + INSTR[inst].get("key_offset", 0)      # se escribe la nota que SUENA; la librería usa otra octava
        tr["notes"].append({"p": int(p), "b": float(b), "d": float(d), "v": int(v)})
        return tr

    def chord(self, inst, pitches, b, d, dyn="mf", art="sustain", name=None, **kw):
        for p in pitches:
            self.note(inst, p, b, d, DYN.get(dyn, dyn) if isinstance(dyn, str) else dyn, art, name, **kw)

    def line(self, inst, notes, start=0.0, dyn="mf", art="sustain", name=None, legato=False, **kw):
        """notes = [(pitch, dur_beats), ...]; pitch None = silencio."""
        b = start
        for p, d in notes:
            if p is not None:
                self.note(inst, p, b, d, DYN[dyn] if isinstance(dyn, str) else dyn, art, name, legato=legato, **kw)
            b += d
        return b

    def ostinato(self, inst, pitches, start, bars, pattern="16", art="spiccato", dyn="mf", accent=12,
                 beats_per_bar=4, name=None, cresc=0, **kw):
        """Ostinato en semicorcheas. pattern: '16' (todas), '3+3+2' (acentos por grupos), '8' (corcheas),
        'gallop' (corchea + 2 semicorcheas). pitches = lista que se recorre en orden."""
        v0 = DYN[dyn] if isinstance(dyn, str) else dyn
        steps = {"16": [1] * 16, "8": [2] * 8, "3+3+2": [1] * 16, "gallop": [2, 1, 1] * 4 + [2, 1, 1]}[pattern]
        acc = {"3+3+2": {0, 3, 6, 8, 11, 14}, "16": {0, 4, 8, 12}, "8": {0, 4, 8, 12}, "gallop": {0, 4, 8, 12}}[pattern]
        i = 0
        for bar in range(bars):
            pos = 0
            for st in steps:
                if pos >= 16:
                    break
                b = start + bar * beats_per_bar + pos / 4
                v = v0 + (accent if pos in acc else -4) + int(cresc * (bar * 16 + pos) / (bars * 16))
                self.note(inst, pitches[i % len(pitches)], b, st / 4, max(1, min(127, v)), art, name, **kw)
                i += 1; pos += st
        return start + bars * beats_per_bar

    def cc(self, name, which, spec):
        self.tracks[name][which] = spec

    def perc(self, key, b, v=100, d=2.0, name="perc"):
        self.note("perc", PERC.get(key, key), b, d, v, "hit", name)

    def swell(self, end_beat, kind="swell_med", v=90, name="perc"):
        """Platillo suspendido que TERMINA en el tiempo indicado (ORQUESTACION.md §8.2.11)."""
        x, sr = orch.sample(next(r for r in orch.load_instrument(INSTR["perc"]["arts"]["hit"]).regions
                                 if r["_lo"] <= PERC[kind] <= r["_hi"])["_path"])
        e = orch.rms_env(x, sr, 0.02); peak_t = int(e.argmax()) / sr
        sec_per_beat = 60 / (self.tempo if isinstance(self.tempo, (int, float)) else self.tempo[0][1])
        self.perc(kind, end_beat - peak_t / sec_per_beat, v, 6.0, name)

    def sec(self, beat):
        return orch.TempoMap(self.tempo, self.ramp).sec(beat)

    def fx(self, kind, at, align=None, pick=0, key=None, name=None, gain_db=0.0, phone=True, **kw):
        """Efecto de graves de cine del catálogo (scripts/fx_catalog.py). kind: boom, sub_drop, braam, drone, riser,
        downer, hit, whoosh, rumble, reverse, stinger, texture. at = beat del evento.
        align: 'peak' (el golpe cae en el beat; por defecto en boom/hit/braam/sub_drop/stinger),
               'end' (el efecto TERMINA en el beat; por defecto en riser/reverse/whoosh), 'start'.
        key: tonalidad (braams/drones la traen en el nombre: 'D', 'G#'); si no hay exacta, transpone la más cercana.
        pick: índice entre los candidatos (ordenados por grave), o name: parte del nombre del archivo."""
        import fx_catalog
        cat = [c for c in fx_catalog.load() if c["kind"] == kind]
        if name:
            cat = [c for c in cat if name.lower() in c["name"].lower()] or cat
        if not cat:
            raise ValueError(f"no hay efectos de tipo {kind}")
        cents = 0.0
        if key:
            want = PC[key.lower()]
            keyed = [c for c in cat if c.get("key")]
            if keyed:
                def dist(c):
                    d = (want - PC[c["key"].lower()]) % 12
                    return min(d, 12 - d)
                c = sorted(keyed, key=dist)[0]
                d = (want - PC[c["key"].lower()]) % 12
                cents = 100.0 * (d if d <= 6 else d - 12)
            else:
                c = sorted(cat, key=lambda c: -c["low_frac"])[pick % len(cat)]
        else:
            c = sorted(cat, key=lambda c: -c["low_frac"])[pick % len(cat)]
        # braam: llega casi al máximo en ms y su "pico" es la parte sostenida → se alinea por el ataque
        align = align or ("end" if kind in ("riser", "reverse", "whoosh") else "peak" if kind in
                          ("boom", "hit", "sub_drop", "stinger", "downer") else "start")
        ratio = 2 ** (cents / 1200)
        ref = {"peak": c["peak_t"], "end": c["dur"], "start": c["onset_t"]}[align] / ratio
        t = self.sec(at) - ref
        self.audio.append(dict(file=c["file"], t=t, gain_db=gain_db, cents=cents, phone=phone, **kw))
        return c

    def sub808(self, pitch, at, dur_beats=2.0, v=100, glide=0.0, gain_db=0.0, drive=2.0):
        """808 sintetizado (seno con caída de tono inicial + saturación suave). Se guarda en caché como WAV."""
        import hashlib
        import soundfile as sf
        f0 = 440 * 2 ** ((pitch - 69) / 12)
        dur = self.sec(at + dur_beats) - self.sec(at)
        key = hashlib.md5(f"{pitch}{dur:.3f}{v}{glide}{drive}".encode()).hexdigest()[:10]
        out = Path(orch.CACHE_DIR) / "808" / f"808_{pitch}_{key}.wav"
        if not out.exists():
            sr = orch.SR; n = int((dur + 0.4) * sr); t = np.arange(n) / sr
            f = f0 * (1 + 1.5 * np.exp(-t / 0.035))                     # "click" de tono al inicio
            if glide:
                f = f * 2 ** (glide * np.clip((t - dur * 0.6) / (dur * 0.4), 0, 1) / 12)
            ph = 2 * np.pi * np.cumsum(f) / sr
            env = np.minimum(1, t / 0.003) * np.exp(-t / max(dur * 0.9, 0.2))
            env[t > dur] *= np.exp(-(t[t > dur] - dur) / 0.06)
            y = np.tanh(drive * np.sin(ph)) / np.tanh(drive) * env * (v / 127)
            out.parent.mkdir(parents=True, exist_ok=True)
            sf.write(out, np.stack([y, y], 1).astype(np.float32), sr)
        self.audio.append(dict(file=str(out), t=self.sec(at), gain_db=gain_db - 6, phone=True, depth=0.15, send_db=-18))

    def stopdown(self, start, end, fade=0.012):
        """Silencio total (incluida la reverb) entre dos beats: el 'stopdown' antes de un golpe."""
        self.stops = getattr(self, "stops", []) + [[self.sec(start), self.sec(end), fade]]

    def validate(self):
        warn = []
        for t in self.tracks.values():
            I = INSTR[t["_inst"]]
            for n in t["notes"]:
                if not (I["sample"][0] <= n["p"] <= I["sample"][1]) and t["_inst"] != "perc":
                    warn.append(f"ERROR {t['name']}: nota {n['p']} fuera del rango de la muestra {I['sample']}")
                elif t["_inst"] not in ("perc", "timpani") and not (I["comfy"][0] <= n["p"] <= I["comfy"][1]):
                    warn.append(f"aviso {t['name']}: nota {n['p']} fuera del rango cómodo {I['comfy']}")
        # LIL por instante (beats enteros)
        by_beat = {}
        for t in self.tracks.values():
            if t["family"] in ("perc",):
                continue
            off = INSTR[t["_inst"]].get("key_offset", 0)       # validar la altura que SUENA
            for n in t["notes"]:
                for k in range(int(n["b"] * 4), int((n["b"] + n["d"]) * 4)):
                    by_beat.setdefault(k, set()).add(n["p"] - off)
        bad = sorted({k / 4 for k, ps in by_beat.items() if not lil_ok(list(ps))})
        if bad:
            warn.append(f"aviso LIL (barro en el grave) en beats {bad[:8]}{'…' if len(bad) > 8 else ''}")
        return warn

    def to_dict(self):
        trs = [{k: v for k, v in t.items() if not k.startswith("_")} for t in self.tracks.values()]
        return {"tempo": self.tempo, "seed": self.seed, "room": self.room, "ramp": self.ramp, "tracks": trs,
                "audio": self.audio, "stops": getattr(self, "stops", []), "mono_below": 120}

    def render(self, out_dir, name="mix", stems=True):
        for w in self.validate():
            print(w)
        if any(w.startswith("ERROR") for w in self.validate()):
            raise SystemExit("hay errores de rango")
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        (Path(out_dir) / f"{name}_score.json").write_text(json.dumps(self.to_dict()))
        return orch.render_score(self.to_dict(), out_dir, stems, name)
