#!/usr/bin/env python3
"""Voz neural de borrador con tiempos por palabra (edge-tts), para anclar gráficos a la sílaba exacta.

    tools/tts/.venv/bin/python scripts/tts_words.py guion.json carpeta/ [--voice en-GB-RyanNeural] [--rate -4%]

guion.json = [{"id": "intro", "text": "..."}, ...]  →  carpeta/<id>.mp3 + carpeta/<id>.words.json ([{text, start, end}] en s)
Solo para borradores y uso interno: edge-tts usa el servicio en línea de Microsoft y no es una API oficial.
Para videos de clientes, usa un TTS con licencia comercial.  Voces: tools/tts/.venv/bin/edge-tts --list-voices
"""
import argparse
import asyncio
import json
from pathlib import Path

import edge_tts

ap = argparse.ArgumentParser()
ap.add_argument("script")
ap.add_argument("out")
ap.add_argument("--voice", default="en-GB-RyanNeural")
ap.add_argument("--rate", default="+0%")
ap.add_argument("--only", nargs="*")
a = ap.parse_args()
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)


async def one(line):
    c = edge_tts.Communicate(line["text"], a.voice, rate=a.rate, boundary="WordBoundary")
    audio, words = bytearray(), []
    async for ch in c.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            words.append({"text": ch["text"], "start": ch["offset"] / 1e7, "end": (ch["offset"] + ch["duration"]) / 1e7})
    (out / f"{line['id']}.mp3").write_bytes(audio)
    (out / f"{line['id']}.words.json").write_text(json.dumps(words, ensure_ascii=False))
    print(line["id"], len(words), "palabras")


async def main():
    for line in json.loads(Path(a.script).read_text()):
        if not a.only or line["id"] in a.only:
            await one(line)

asyncio.run(main())
