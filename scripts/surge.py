#!/usr/bin/env python3
"""Surge XT (GPL-3, tools/plugins/Surge XT.vst3) desde Python con pedalboard: cargar un patch .fxp y renderizar notas.

pedalboard no sabe leer .fxp. El estado VST3 de Surge viene envuelto por JUCE ("VC2!" + XML <VST3PluginState>
<IComponent>…</IComponent>), con el bloque del componente en el base64 propio de JUCE (longitud + "." + alfabeto
".A-Za-z0-9+", bits en orden little-endian). Ese bloque es el mismo chunk que traen los .fxp desde el byte 60
("sub3" + XML del patch). load_patch() decodifica, reemplaza el chunk y vuelve a codificar.

Uso:
    from surge import Surge
    s = Surge("Basses/Bass 1")                        # ruta relativa a patches_factory (o patches_3rdparty/…)
    y = s.render([(36, 0.0, 0.5, 110), ...], seconds=4)  # (nota, t0 s, dur s, vel) → estéreo (2, n) a 48 kHz
"""
from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "tools/plugins/Surge XT.vst3"
DATA = Path(os.path.expanduser("~/Library/Application Support/Surge XT"))
SR = 48000
_B64 = ".ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+"
_IDX = {c: i for i, c in enumerate(_B64)}


def juce_b64_decode(s: str) -> bytes:
    n, body = s.split(".", 1)
    n = int(n)
    v = 0
    for k, c in enumerate(body):
        v |= _IDX[c] << (6 * k)
    return v.to_bytes(n, "little")[:n] if n else b""


def juce_b64_encode(b: bytes) -> str:
    v = int.from_bytes(b, "little")
    nch = (len(b) * 8 + 5) // 6
    return f"{len(b)}." + "".join(_B64[(v >> (6 * k)) & 63] for k in range(nch))


def patch_path(name: str) -> Path:
    for base in ("patches_factory", "patches_3rdparty"):
        for cand in (DATA / base / name, DATA / base / f"{name}.fxp"):
            if cand.exists():
                return cand
    hits = list(DATA.rglob(f"{Path(name).name}.fxp"))
    if not hits:
        raise FileNotFoundError(name)
    return hits[0]


def list_patches(category: str | None = None):
    base = DATA / "patches_factory"
    pats = sorted(base.rglob("*.fxp"))
    return [str(p.relative_to(base))[:-4] for p in pats if category is None or p.parent.name == category]


class Surge:
    def __init__(self, patch: str | None = None):
        from pedalboard import load_plugin
        self.p = load_plugin(str(PLUGIN))
        if patch:
            self.load_patch(patch)

    def load_patch(self, name: str):
        chunk = patch_path(name).read_bytes()[60:]
        st = self.p.raw_state
        n = int.from_bytes(st[4:8], "little")
        xml = st[8:8 + n].decode("utf-8")
        m = re.search(r"<IComponent>(.*?)</IComponent>", xml, re.S)
        comp = juce_b64_decode(m[1])
        assert comp[:4] == chunk[:4] == b"sub3", (comp[:8], chunk[:8])
        xml2 = xml[:m.start(1)] + juce_b64_encode(chunk) + xml[m.end(1):]
        x2 = xml2.encode("utf-8")
        self.p.raw_state = st[:4] + len(x2).to_bytes(4, "little") + x2 + b"\x00"
        self.p([], duration=0.25, sample_rate=SR, reset=False)      # Surge aplica el patch en el hilo de audio
        self.patch = name
        return self

    def render(self, notes, seconds: float, sr: int = SR):
        """notes: [(midi, t0_s, dur_s, vel)]. Devuelve np.ndarray (2, n)."""
        from mido import Message
        ev = []
        for p, t0, d, v in notes:
            ev.append((t0, Message("note_on", note=int(p), velocity=int(max(1, min(127, v))))))
            ev.append((t0 + d, Message("note_off", note=int(p), velocity=0)))
        ev.sort(key=lambda e: e[0])
        msgs = [m.copy(time=t) for t, m in ev]
        self.p([], duration=0.5, sample_rate=sr, reset=False)        # vacía colas de la nota anterior
        return self.p(msgs, duration=seconds, sample_rate=sr, reset=False)
