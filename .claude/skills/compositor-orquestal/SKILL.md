---
name: compositor-orquestal
description: Compone música orquestal propia para un video (cuerdas, metales, timbales, piano, coro) como código y la toca con librerías de samples libres, sin Content ID. Úsala cuando el usuario pida música de tensión, épica, emoción, humor o "como de película", un golpe sincronizado con un corte, cuerdas sobre una pista electrónica, o música clásica reconocible sin problemas de derechos.
---

# Compositor orquestal

Herramientas: `scripts/compose_kit.py` (escribir) y `scripts/orch.py` (tocar). Corre con `tools/media/.venv/bin/python`.
Librerías: `tools/samples/vsco2ce` (VSCO 2 CE, CC0) y `tools/samples/sso` (Sonatina 4.0); las instala `install.sh`.
Ejemplo completo: `examples/musica/cuatro_piezas.py` (tensión, épica, emoción, humor con un motivo común).

## Antes de escribir una nota

Lee, según haga falta:
- `sound-design/COMPOSICION-CINE.md` — spotting (dónde va música y dónde no), sincronía con cortes, forma de un cue,
  motivos, **armonía por emoción (§5.5)**, tabla "comentario del cliente → parámetros" (§8.2) y 36 reglas (§9).
- `sound-design/ORQUESTACION.md` — **rangos reales de cada `.sfz`** (§0 y §1), voicing y límite de intervalo grave,
  doblajes, texturas con notas MIDI (§5), percusión con mapas de teclas (§6).
- `sound-design/MOCKUP-MIDI.md` — realismo (humanización, CC1/CC11, legato).
- `sound-design/ORQUESTA.md` — técnicas de cuerda, música de trailer, cuerdas + house, dominio público, mezcla bajo voz.

## Flujo

1. **Spotting con el video:** momentos (segundos) de cortes, clímax, huecos de voz; emoción de cada tramo.
2. **Tempo:** `tempo_for_hits([t1, t2, …])` devuelve los BPM que ponen cada golpe en un pulso o subdivisión. Sobre
   una pista electrónica el tempo es el de la pista (mide BPM, fase y **tonalidad** antes).
3. **Escribe** con `Score`, `Key`, `voice()`, `ostinato()`, `line()`, `chord()`, `perc()`, `swell()` y curvas de CC
   (`swell`, `cresc`, `dim`, `phrase`). Bajo voz: nivel de textura ≤ 2, ≤ 4 ataques/s, nada activo en C3–C5 con voz
   masculina (G3–G5 femenina).
4. **Renderiza:** `sc.render(out_dir, name)` valida (rango de cada muestra, límite de intervalo grave) y escribe stems,
   `mix.wav` y `*_report.json`.
5. **Verifica midiendo** (Claude no oye): afinación de melodías (librosa pyin), nivel por pista en el reporte (melodía al
   frente), curva de nivel (que los crescendos crezcan), onset de cada golpe contra el cuadro objetivo (±1 cuadro),
   clics = 0.
6. **Entrega** normalizada (−16 LUFS para escuchar suelta; en el video la mezcla va con `music_mix.py`) y pide el
   juicio de oído del usuario. Traduce su comentario con la tabla §8.2 a ≤ 3 cambios y vuelve a renderizar.

## Trampas conocidas

- Notas largas de más de 3 s: usa VSCO (Sonatina dura 3–5 s sin loop; `orch.py` genera loops, pero VSCO suena mejor).
- Los nombres de archivo de VSCO usan otra numeración de octava (E3 = MIDI 64); los `.sfz` mapean bien.
- Rango de cada instrumento: usa `INSTR[...]["sample"]` en `compose_kit.py`; el validador da ERROR fuera de rango.
- Bajo una conclusión, no termines en V–I salvo el final del video; usa cadencias eólicas o finales suspendidos.
