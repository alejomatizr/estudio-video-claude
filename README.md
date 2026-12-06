# Estudio de video con Claude 🎬🎻

> **English summary:** a conversational video-editing studio for [Claude Code](https://claude.com/claude-code) on macOS.
> Drop a raw video and Claude cuts it (filler words, retakes, dead air), animates it with
> [HyperFrames](https://github.com/heygen-com/hyperframes), edits it in a chosen style (The Grand Tour, Netflix docs,
> Hormozi, Marvel…) and scores it with **original orchestral music composed as code** on free sample libraries — no
> Content ID claims. Built on top of [video-use](https://github.com/browser-use/video-use). Docs are in Spanish.

Un estudio de edición de video que funciona conversando con Claude. Le dejas un video crudo y él:

1. **Lo corta** — transcribe palabra por palabra (local y gratis, en español o inglés), quita muletillas ("eh",
   "este", "o sea"), arranques en falso, retomas y silencios muertos, y verifica **de oído** cada corte.
2. **Lo edita en un estilo** — elige del catálogo: *The Grand Tour*, *Netflix Doc* (Drive to Survive), *Hormozi*,
   *Marvel* o el estilo del estudio. Cada estilo es una receta investigada con números concretos.
3. **Lo anima** — títulos, lower thirds, datos, subtítulos, transiciones, con HyperFrames (HTML → MP4).
4. **Le pone música** — mezcla con la voz siempre al frente y, si quieres, **orquesta compuesta a la medida**
   (cuerdas, metales, timbales y piano que caen justo en tus cortes) o una pieza propia **por género**: house,
   reggaetón, cumbia, salsa, lo-fi, funk, synthwave, trap… con baterías, bajos, guitarras y saxos reales y Surge XT.

## Escucha lo que compone

Cuatro piezas de prueba, todas con el mismo motivo de cuatro notas transformado según la emoción
(hechas 100 % con código y samples libres):

| | |
|---|---|
| [01 · Tensión](docs/demo/01_tension.mp3) | pedal grave, ostinato de chelos, cluster de violines en trémolo y golpe final |
| [02 · Épica](docs/demo/02_epica.mp3) | ostinato en octavas, trompas al unísono, timbales y platillo al clímax |
| [03 · Emoción](docs/demo/03_emocion.mp3) | chelo solista con suspensiones; los violines retoman el tema |
| [04 · Humor](docs/demo/04_humor.mp3) | pizzicatos, fagot torpe, clarinete ágil, pausa y remate |

## Requisitos

- Una **Mac** (Apple Silicon recomendado; en Intel la transcripción es lenta).
- [Claude Code](https://claude.com/claude-code) (terminal o app de escritorio) con una cuenta de Claude.
- [Homebrew](https://brew.sh).
- ~16 GB libres (~5 GB sin las librerías de orquesta ni las de géneros).

## Instalación

```bash
git clone https://github.com/alejomatizr/estudio-video-claude.git
cd estudio-video-claude
./install.sh
```

El instalador pregunta antes de cada descarga grande y deja todo dentro de la carpeta `tools/` (no toca el resto de
tu Mac, salvo los programas de Homebrew —ffmpeg, whisper.cpp, node, uv, zbar, fluidsynth— y los patches de Surge XT,
que van en `~/Library/Application Support/Surge XT`). Opciones: `--si` (sin preguntas), `--sin-orquesta` y
`--sin-generos` (las librerías de géneros se pueden instalar después con `scripts/install_musica.sh`).

## Uso

0. (Opcional) **Planea el video** antes de grabarlo: dile a Claude *"planeemos un video"* (skill `planear-video`)
   y te entrega un `plan.md` con guion por bloques, tomas, gráficos y música. También funciona en claude.ai, incluso
   desde el celular: guía en `planeacion/claude-ai/PASOS.md`.
1. (Opcional) Llena `preferencias.md` con tus gustos: estilo, música, subtítulos, lo que no quieres.
2. Abre la carpeta con Claude Code y pídele algo como:
   - *"Te dejo mi video en `projects/charla/raw/`. Quítale las muletillas y ponle subtítulos."*
   - *"Edítalo estilo Netflix Doc, con música de tensión antes del anuncio."*
   - *"Hazme 30 segundos de música épica que golpee a los 12.4 s y a los 25 s."*
3. Claude te propone la estrategia, espera tu confirmación, edita, verifica y te entrega en `projects/<nombre>/final/`.

## Qué hay adentro

| Carpeta | Qué es |
|---|---|
| `CLAUDE.md` | El método del estudio: todo lo aprendido editando videos reales (cortes, sincronía, render, mezcla) |
| `styles/` | Catálogo de estilos de edición (`README.md` es el menú) |
| `sound-design/` | Guías de composición para imagen, orquestación, realismo MIDI, géneros y graves de cine |
| `scripts/` | Herramientas: transcripción, corte exacto, verificación, sincronía multicámara, mezcla, orquesta |
| `examples/musica/` | Las cuatro piezas de demo como código |
| `examples/fisica/` | Escena de física de ejemplo: letras que caen exactamente en las corcheas del beat |
| `examples/generos/` | Muestrario del kit de géneros (reggaetón, lo-fi, cumbia, funk, synthwave, trap) y cómo medirlo |
| `planeacion/` | Cómo planear videos en claude.ai con la misma skill y pasarle el `plan.md` al estudio |
| `tools/` (lo instala `install.sh`) | 99 estilos de película (lemo-opuscar), 124 recetas de tomas (video-shotcraft), física con Rapier, voz de borrador con tiempos por palabra, librerías de géneros y graves de cine, Surge XT |
| `.claude/skills/` | Skills del estudio (estilos, compositor, planear-video). Las de HyperFrames 0.9, GSAP, anatomy y video-use las trae el instalador |

## Lo que conviene saber

- **Es una herramienta joven.** Las fichas de estilo y las guías marcan qué dato está **confirmado** por una fuente y
  cuál es **inferido**. Los valores inferidos son puntos de partida.
- **Claude no puede oír.** Verifica midiendo (afinación, volumen, sincronía, clics); el juicio final de la música es tuyo.
- **Derechos:** los estilos imitan la gramática de edición, no los materiales (nada de logos, música ni metraje
  ajenos). La música de fondo libre debe revisarse contra Content ID; la orquesta compuesta aquí es tuya.
- **Estilos de lemo-opuscar:** sus guías (STYLE.md) son CC BY-NC. Para trabajo comercial, confirma antes la licencia
  con sus autores. La voz de edge-tts es solo para borradores.
- **Créditos de música:** si una pieza usa los E-pianos de Greg Sullivan o el Groove MIDI Dataset, pon el crédito en
  la descripción del video (ver `CREDITS.md`).
- **Privacidad:** todo corre en tu Mac. Tus videos se quedan en `projects/`, que nunca se sube a git.

## Créditos

Construido sobre [video-use](https://github.com/browser-use/video-use) (MIT) y
[HyperFrames](https://github.com/heygen-com/hyperframes) (Apache 2.0). Detalle de licencias en [CREDITS.md](CREDITS.md).

Licencia del código de este repositorio: [MIT](LICENSE).
