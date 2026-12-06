# Estudio de video con Claude

Estudio de edición de video conversacional: dejas un video crudo y Claude lo edita de punta a punta —corte limpio,
motion graphics, estilo de edición a elección y música (incluida orquesta compuesta a la medida, sin Content ID).

**Idioma:** conversa con el usuario en español (salvo que pida otro). Las skills están en inglés; eso no cambia el idioma.
**Preferencias del usuario:** lee `preferencias.md` al empezar. Manda sobre los valores por defecto de este archivo.

## Qué hace

1. **Corte** (`video-use`): transcribe palabra por palabra, quita muletillas, falsos arranques, retomas y silencios muertos,
   y renderiza un corte limpio.
2. **Estilo** (`styles/`): Grand Tour, Netflix Doc, Hormozi, Marvel o el estilo del estudio; se pueden mezclar.
3. **Motion graphics** (HyperFrames): títulos, lower-thirds, datos, citas, subtítulos — HTML renderizado a MP4.
4. **Música y sonido**: mezcla con ducking bajo la voz, efectos ubicados por muestra, y orquesta propia
   (`scripts/compose_kit.py` + `scripts/orch.py`).

## Estructura

```
├── CLAUDE.md                ← este archivo (método del estudio)
├── preferencias.md          ← gustos del usuario (estilo, música, subtítulos…). Lo llena cada usuario
├── brand/BRAND.md           ← paleta, tipografías, logo
├── styles/                  ← catálogo de estilos de edición (README.md = menú)
├── sound-design/            ← guías: ORQUESTA, COMPOSICION-CINE, ORQUESTACION, MOCKUP-MIDI, GENEROS, GRAVES-INVESTIGACION
├── planeacion/claude-ai/    ← instrucciones y pasos para planear videos en claude.ai (skill planear-video)
├── projects/<nombre>/       ← un proyecto por video (no va a git)
│   ├── raw/                 ← fuentes crudas, NUNCA se modifican
│   ├── plan.md              ← plan del video (skill planear-video); si existe, manda
│   ├── edit/                ← etapa 1: transcripts/, takes_packed.md, edl.json, cut.mp4, project.md
│   ├── motion/              ← etapa 2: transcript.json, build.py, public/index.html
│   └── final/               ← entregables
├── scripts/                 ← herramientas del estudio (ver abajo)
├── examples/musica/         ← ejemplos de composición (cuatro piezas: tensión, épica, emoción, humor)
├── examples/fisica/         ← escena de ejemplo para physics_bake.mjs (letras que caen en corcheas)
├── examples/generos/        ← muestrario del kit de géneros (seis piezas) + medir.py + probar_librerias.py
├── tools/                   ← lo instala install.sh (no va a git): video-use, entornos Python, modelos, samples,
│                              lemo-opuscar (99 estilos), video-shotcraft (recetas), physics (Rapier), tts (edge-tts),
│                              samples/generos (géneros), samples/graves (graves de cine), plugins/Surge XT.vst3
└── .claude/skills/          ← skills: HyperFrames 0.9, GSAP, anatomy y video-use (las trae install.sh)
                               + estilos-de-edicion, compositor-orquestal y planear-video (del estudio)
```

**Scripts:** `transcribe_local.py` (WhisperX local) · `clean_cut.py` (decisiones → EDL seguro) · `render_cut.py`
(EDL → corte exacto) · `verify_cuts.py` (revisa cada corte de oído) · `edl_audio.py` · `edl_to_words.py` (puente a
motion) · `av_sync_check.py` / `audio_offset.py` (sincronía, multicámara) · `render_multicam.py` · `music_mix.py`
(mezcla) · `compose_kit.py` + `orch.py` (orquesta) · `qr_check.py` · `loop_check.py` · `sync-skills.sh` ·
`physics_bake.mjs` (física precalculada) · `tts_words.py` (voz de borrador con tiempos por palabra) · `hf` (CLI de
HyperFrames fijado, sin telemetría) · `genre_kit.py` (componer por género) · `surge.py` (Surge XT desde Python) ·
`fx_catalog.py` (catálogo medido de graves de cine) · `install_musica.sh` (librerías de géneros, graves, Surge XT) ·
`build_planning_pack.sh` (paquete de planeación para claude.ai).

**Entornos:** `tools/stt/.venv` (WhisperX, transcripción y corte) · `tools/media/.venv` (OpenCV, PyMuPDF,
soundfile/soxr/scipy, librosa, pretty_midi, mido, pedalboard, pyloudnorm: imagen, orquesta y géneros) · `tools/video-use/.venv` (helpers de video-use).
El Python del sistema de macOS es 3.9: no lo uses para estas herramientas.

## Pipeline completo

Al recibir un video crudo, sigue estas etapas en orden. Carga cada skill cuando llegues a su etapa.

### 0. Planeación (opcional) e ingesta
- **Planear un video** (antes o después de grabarlo): skill `planear-video` → `projects/<nombre>/plan.md`. El usuario
  también puede planear en claude.ai con la misma skill (guía: `planeacion/claude-ai/PASOS.md`; paquete:
  `scripts/build_planning_pack.sh`) y traer el `plan.md`: guárdalo en `projects/<nombre>/plan.md` sin cambiar su formato.
- **Si existe `projects/<nombre>/plan.md`, es el punto de partida:** léelo y resúmelo en una frase; toma de ahí estilo,
  formato, duración, guion por bloques, música y entregables, y **no vuelvas a preguntar lo que ya responde**. Pregunta
  solo lo marcado `PENDIENTE` o `[DATO: …]`. Si el material grabado no coincide con el guion, dilo y propón cómo ajustar.
  La estrategia de corte y el plan de gráficos se siguen confirmando ("lo que dice el plan + mis ajustes").
- Crea `projects/<nombre>/raw/` y copia ahí la fuente (pregunta antes de mover algo que no esté en este repo).
- Si existe `projects/<nombre>/edit/project.md`, léelo y resume la última sesión en una frase antes de seguir.
- **Estilo de edición:** si no hay `plan.md`, en un proyecto nuevo muestra el menú de `styles/README.md` y pregunta cuál usar (o la
  mezcla). Lee el `STYLE.md` elegido —sobre todo la sección 11, "Receta para este estudio"— antes de planear el corte
  y los gráficos, y anota el estilo en `project.md`.

### 1. Corte — skill `video-use`
Sigue `video-use/SKILL.md` al pie de la letra (sus Hard Rules son obligatorias). Adaptaciones del estudio:
- Helpers: `tools/video-use/.venv/bin/python tools/video-use/helpers/<script>.py`.
- **Transcripción: usa `scripts/transcribe_local.py`** (ver Transcripción), no los helpers de Scribe. Luego
  `pack_transcripts.py --edit-dir projects/<nombre>/edit`.
- Idioma: en español pasa `--language es`. Muletillas típicas: `eh`, `em`, `este`, `o sea`, `pues`, `bueno` (al inicio),
  `digamos`, `¿no?` de relleno, repeticiones y frases reiniciadas.
- Proceso: inventario → pre-scan → preguntas → **estrategia en lenguaje natural y esperar confirmación** → EDL →
  render → self-eval → presentar.
- **EDL de corte limpio:** decide qué quitar leyendo `takes_packed.md` y genera el EDL con `scripts/clean_cut.py`:
  ```bash
  tools/stt/.venv/bin/python scripts/clean_cut.py projects/<n>/edit/transcripts/raw.json \
      --source projects/<n>/raw/raw.mp4 --remove <t_inicio muletillas…> \
      --keep-event <t de (sonido?) que resultaron ser habla…> --cut <a-b retomas…> -o projects/<n>/edit/edl.json
  ```
  Alinea los bordes a frames, ajusta cada borde a donde termina la voz y nunca entra en tramos eliminados.
- **Antes de cortar un `(sonido?)`, verifícalo**: transcribe solo ese pedazo con whisper.cpp, y también junto con la
  palabra siguiente. Si solo se oye "Eh" → cortar. Si se funde con la palabra siguiente ("eeexplicar") → conservar.
  Si repite lo que viene después → es una retoma: cortar el primer intento.
- **Muletillas pegadas a la palabra siguiente** (sin pausa): prueba varios puntos de corte con `atrim` + whisper. Si
  ninguno suena limpio, consérvala. Una muletilla leve es mejor que una palabra mochada.
- Whisper "limpia" repeticiones y a veces se salta tramos en un video largo. **No verifiques el corte transcribiendo
  todo el video**: verifica cada corte en ventanas de ±2.3 s (`scripts/verify_cuts.py`).
- **Whisper alucina en bucle** en grabaciones largas (repite una frase decenas de veces). Re-transcribe esas ventanas
  por separado (`transcribe_local.py` sobre WAVs recortados) e intégralas en el JSON, guardando el original como
  `edit/raw.orig.json`, **fuera** de `transcripts/` (porque `pack_transcripts` lee todo lo que hay ahí).
- **Tomas con muchas retomas (una sola toma larga):** usa `clean_cut.py --keep a-b c-d …`, con los tramos a conservar
  **en el orden de salida**. Así puedes armar una frase con pedazos de varias tomas. `render_cut.py` detecta el
  reordenamiento y renderiza por corridas cronológicas.
  - El alineador a veces **inventa o mueve palabras**. Antes del render de video, genera **solo el audio del EDL** y
    transcribe cada corte (±2.3 s). Si algo falta, revisa la forma de onda con `timeline_view.py`.
  - Video 4K: `render_cut.py` baja a 1080p en la misma pasada. Usa el fps de la fuente (29.97 → `30000/1001`, automático).
- **Un `(sonido?)` pegado a una palabra que se conserva (empieza < 0.25 s después) suele ser el FINAL de esa palabra**:
  el alineador la cierra antes de tiempo. Compara con whisper la ventana cortada antes y después del sonido; si la
  palabra se completa → `--keep-event`.
- **Bordes de voz:** mídelos con la energía (ventanas de 10 ms) hasta que vuelve al piso de ruido (≈ piso + 8 dB).
  Un umbral más alto corta las colas de las palabras. En cortes **internos** de habla continua, el ajuste por energía
  invade la palabra vecina: ahí pon los bordes a mano por palabra y verifica con whisper.
- **Retomas que el alineador aplana** (dos intentos casi iguales transcritos como uno): aparecen en la verificación
  como palabras repetidas o faltantes. Re-transcribe la ventana (±6 s); si sale mal alineada, mide los bordes con
  sondeos cortos de whisper.cpp y escribe los tiempos a mano.
- **El audio del EDL se arma con `scripts/edl_audio.py`** (decodifica cada fuente una vez + numpy): 400 cortes en
  ~2 s. Un filtergraph de ffmpeg con un `atrim` por tramo tarda 20+ min.
- **Renderiza el corte con `scripts/render_cut.py`, NO con `render.py` de video-use** (EDLs de una fuente):
  ```bash
  python3 scripts/render_cut.py projects/<n>/edit/edl.json -o projects/<n>/edit/cut.mp4 [--fps 30] [--grade '<filtro>']
  ```
  render.py extrae cada tramo por separado y los pega sin re-codificar, y eso produce dos errores de sincronía en
  video de celular: el relleno AAC de cada tramo se acumula (+1.7 s con 54 cortes) y el `-ss` por tramo sobre frame
  rate variable cae 1–2 frames tarde. render_cut.py hace una sola pasada desde la fuente y verifica el número de frames.
- **Verifica la sincronía** con la duración del audio **decodificado** (no la del contenedor) y con
  `scripts/av_sync_check.py`.
- **Multicámara + grabación de pantalla:** el audio maestro es el que elija el usuario. Sincroniza cada cámara con
  `scripts/audio_offset.py` (offset + chequeo de deriva), corta sobre la fuente maestra y renderiza cada cámara con
  el mismo EDL desplazado por su offset. Si una cámara tiene audio muy corto o dañado, el offset sale mal: usa el
  archivo completo.
- **Archivo de cámara truncado** (tarjeta exFAT que expone menos bytes de los que declara el `mdat`): no se puede
  arreglar en el estudio; pide recuperarlo de la tarjeta o regrabar.
- **Videos que llegan "raros"** (grabación de pantalla del celular, video de lado dentro de un editor, WhatsApp de baja
  resolución): recorta el área útil (`crop`), endereza (`transpose`), pasa a 30 fps CFR y escala con lanczos. Si queda
  en baja resolución, ponlo en una **ventana sobre una copia ampliada y difuminada de sí mismo**; nunca lo estires.
- **Color:**
  - Grade general: `render_cut.py --grade` si el usuario lo pide.
  - **Cara oscura a contraluz, fondo intacto:** ventana elíptica que sigue la piel (YCrCb) cuadro a cuadro, exposición
    en lineal (+1.1–1.6 stops) con hombro, −10–15 % de saturación (la piel a contraluz viene rojiza) y protección por
    luminancia para el fondo claro. Suaviza la trayectoria de la ventana (±9 cuadros) para que no tiemble.
- **Cifras dichas mal** (en videos con datos): si el presentador dice una cifra equivocada y no puede regrabar, corta
  la cifra y deja que el gráfico la dé; nunca dejes una cifra falsa en voz ni en subtítulo.

### 2. Puente
```bash
python3 scripts/edl_to_words.py projects/<nombre>/edit/edl.json -o projects/<nombre>/motion/transcript.json
```
Genera el array plano `[{text, start, end}]` en el timeline del corte. **No re-transcribas el corte.** Revisa el JSON y
corrige nombres propios / términos técnicos conservando los tiempos.

### 3. Motion graphics — skills de HyperFrames
Punto de entrada: skill `hyperframes` (HyperFrames 0.9: contrato, flujo de trabajo y tabla "What to read"). En la 0.9,
upstream juntó en ella lo que antes eran 10 skills.

| Pedido | Dónde |
|---|---|
| Gráficos sobre el talking-head: títulos, lower-thirds, datos, citas, PiP | `hyperframes/references/overlays.md` |
| Subtítulos con estilo (rail, texto detrás del sujeto) | `hyperframes/references/captions.md` + `captions-overlay`; estilos listos: `scripts/hf catalog --tag caption-style --json` |
| Pieza corta independiente (logo sting, intro, stat hit), gráficos de datos | `hyperframes/references/types/` + `hyperframes-registry` |
| Zoom/punch-in, reencuadre, eases, cortes | `hyperframes/references/motion.md` + `cut-the-curve` |
| Música, efectos, imágenes, logos, TTS, fondo removido, gradación | `media-use` (ver licencias abajo) |
| Estudiar el ritmo de un video de referencia | `reverse-any-video` (de pago, ver abajo) |
| API de GSAP (eases, timelines, plugins, utils) | `gsap-core`, `gsap-timeline`, `gsap-plugins`, `gsap-utils`, `gsap-performance`. Si chocan con el contrato de HyperFrames (nada de `repeat:-1`, timers ni RAF), manda HyperFrames |
| Máquina explicativa en isométrico (corte, despiece, "cómo funciona") | `anatomy` (ver abajo) |

Adaptaciones:
- Work dir = `projects/<nombre>/motion/`. Video de entrada = `edit/cut.mp4`. Ya existe `transcript.json` del paso 2:
  sáltate la transcripción de la skill (y nunca uses `hyperframes transcribe`: su modelo por defecto `small.en`
  **traduce** el español al inglés).
- **CLI: usa siempre `scripts/hf <comando>`** (desde la carpeta del proyecto). Fija la versión (`0.9.59`), desactiva la
  telemetría y los avisos de actualización, y activa la GPU por hardware. Ignora las instrucciones de las skills de
  correr `node …/plugin-cli.mjs`, `npx hyperframes events`, `usage`, `auth`, `update` o `skills update`: el launcher de
  las skills corre la última versión sin fijar, y `update` instala en `~/.claude/skills` (global).
- Las skills se instalan en `.claude/skills/` con `install.sh`; para actualizarlas: `scripts/sync-skills.sh`
  (versiones fijadas) o `--latest` (si upstream cambió algo, se detiene sin tocar nada). Si subes las skills, prueba
  un tramo y sube `HF_VERSION` en `scripts/hf`.
- Las skills de la 0.9 empujan hacia la app de escritorio, `SPEC.md`/`story.md`, sub-composiciones y Framey. Aquí
  **manda el flujo del estudio**: plan + `build.py` → `public/`. Toma de ellas el contrato, `check` y las referencias.
- Antes de animar, lee `motion-doctrine` (y `cut-the-curve` para transiciones / texto cinético).
- Estilo visual: `brand/BRAND.md`. Si está vacío, propone paleta + tipografía y confirma antes de construir.
- Render: `scripts/hf render --output out.mp4 --quality high` (requiere Node ≥ 22). Validación: `scripts/hf check`
  (lint + runtime + layout + contraste). Revisa **siempre** sus `console_warning`: un shader que no compila hace que la
  página caiga sola a su respaldo sin que se note. `check`, `snapshot` y `render` escriben en `<proyecto>/.hyperframes/`.
  - El MP4 sale en H.264 High nivel 4.0. Para televisores o USB re-codifica a `-profile:v high -level:v 4.1
    -pix_fmt yuv420p -r 30 -movflags +faststart`.
  - `scripts/hf measure cuts <video>` mide los cortes cuadro a cuadro (incluidos jump cuts y punch-ins), sin cuenta.
- **`media-use`** (catálogo de HeyGen) requiere una cuenta de HeyGen (`scripts/hf auth login`, lo corre el usuario) y
  manda los pedidos a HeyGen. **Las licencias de su música no están documentadas** (no dice si están liberadas para
  Content ID): úsala solo para borradores o confirma la licencia pista por pista. No uses su TTS ni sus avatares sin
  pedirlo. **`reverse-any-video`** es de pago y "vuelve a filmar" a las personas con avatares: solo con videos sobre los
  que el usuario tiene derechos, para estudiar el ritmo (nunca para copiar una pieza ajena), y el usuario decide antes
  de pagar nada.
- **Máquinas explicativas con `anatomy` en video:** la skill está hecha para páginas interactivas (bucle con
  `requestAnimationFrame` y mouse); en video se reemplaza así:
  - Un `model.mjs` con la física como funciones puras del ángulo o del tiempo, y un `geom.mjs` con `staticItems(P)`
    (se dibujan una vez en Node) y `movingItems(P, θ)`, cada pieza con su orden de pintado y su posición de despiece.
  - Un `build.mjs` empaqueta el kit + modelo + geometría **cada uno en su espacio de nombres** (los módulos repiten
    nombres) y escapa `</script>`. Un proxy de GSAP llama `draw(t)` en cada cuadro: todo es función del tiempo, así
    que se puede saltar a cualquier cuadro. La cámara es un `transform` del `<g>` raíz.
  - Revisa una hoja de poses armada en Node antes de animar, y audita el orden de pintado en varios ángulos (piezas
    que se meten unas en otras). Los contactos reales van en una lista de permitidos, con su motivo.
  - **Pregunta si la quiere en color:** anatomy es gris por diseño; se colorea por material redefiniendo los tokens
    del kit por clase. Las piezas que tapan el corte (una correa, una tapa) van en un momento propio.
  - WebGL dentro de la figura (llama, agua): dos SVG con la misma cámara y un `<canvas>` entre ambos, dibujado en
    `draw(t)` con `preserveDrawingBuffer` y ruido sin aleatoriedad. GLSL ES 1.0 no indexa arreglos con variables.
  - Sonido sincronizado desde una línea de tiempo exportada por la página (golpes, soplidos que siguen una curva).
- **Patrón `motion/build.py`:** un generador que ancla cada revelado a la palabra que se dice (`T("2,99%")` = inicio
  de esa palabra) y escribe `public/index.html` + tarjetas + `storyboard.json`. Si cambia el corte, se regenera la
  transcripción, se re-ejecuta el script y todo queda sincronizado.
- **Estilo por defecto del estudio** (si `preferencias.md` no dice otra cosa): alternar 3 modos, nunca la misma toma
  por mucho tiempo, cambiando cada ~6–15 s según el guion:
  - **Video completo** + zoom lento de énfasis + etiqueta de vidrio;
  - **Split:** el video se corre a una ventana redondeada a la derecha y un panel de vidrio se arma a la izquierda;
  - **Escena completa:** gráfico a pantalla completa mientras sigue la voz.
  - Costuras (`cut-the-curve`): zoom-through hacia/desde escenas (1→1.2 / 0.75→1, blur 18 px, `expo.out`),
    cut-the-curve entre escenas seguidas (±230 px, `power4`), nudge curve en 3 fases para video ↔ split.
- **Geometría del video:** anímala solo con `clip-path: inset(... round R)` + `x` sobre una capa interna. Nunca
  `left/top/width/height` (el lint lo marca: `gsap_non_transform_motion`).
- **Clips de escena:** `data-start` = el tiempo exacto del corte (si empiezan antes, se ve un "fantasma").
- **Gráficos estilizados** (no son datos reales): curvas suavizadas y la etiqueta "Ilustrativo". Nunca inventes cifras.
- **Límite de efectos pesados:** a partir de ~40 elementos con `backdrop-filter`/blur/`clip-path`, el render puede
  salir en negro. Usa **una sola píldora de vidrio para los subtítulos**. Revisa `composition_heavy_overlay_count_high`.
- **Subtítulos:** por frases (puntuación o pausa > 0.35 s), luego bloques de ≤5 palabras/≤28 caracteres, sin palabras
  sueltas. Corrige lapsus y errores de acento **solo en el texto del subtítulo**.
- **Jump cuts:** punch-in alternado 1.00 ↔ 1.10 en cada corte (transform-origin en la cara, ≥1 s entre cambios), en un
  wrapper interno, nunca en el `<video>`.
- **Video vertical de celular en un video horizontal:** nunca a pantalla completa; ventana vertical sobre una copia
  difuminada de sí mismo (fuente aparte y liviana: dos `<video>` con la misma fuente disparan
  `duplicate_media_discovery_risk`).
- **Las tarjetas crecen con su contenido** (`.ex`: `grid-template-rows: 0fr → 1fr`). Revisa las capturas al inicio de
  cada tarjeta, no solo completas.
- **Videos largos (>2 min): renderiza en tramos de ~20 s** con un `render_all.py` reanudable (las sesiones largas de
  captura se cuelgan a los 1–2 min). Al unir, recorta cada tramo a su conteo exacto de cuadros o se acumula desfase.
  El audio va aparte y se muxea al final. **Borra `$TMPDIR/hyperframes-extract-cache-<uid>` después de cada tramo**.
  Un renderer que salta tramos ya existentes **no re-renderiza** si cambiaste algo: borra el tramo antes.
- **Precisión de cuadro con placa + tramos:** re-codifica la placa en una sola pasada (CFR, `-g 15`); escribe
  `data-media-start` con 6 decimales + 0.5 ms; cuantiza los `tl.set` a la grilla (`round(t·30)/30 − 1 ms`); verifica cada
  corte buscando el salto de imagen en ±6 cuadros; para sacar cuadros usa `-ss cuadro/30 − 3 ms`.
- Un clip de video termina un cuadro antes del corte (`data-duration` = t1 − t0 − 1/fps) si va dentro de un contenedor
  que se oculta en t1.
- No muestres en pantalla chats privados u otros datos de terceros: reemplázalos por una tarjeta ilustrativa.
- Tarjetas sobre talking-head: columna izquierda (x = 88, ancho 720), lejos de la cara; tamaños para celular (título
  64 px, cuerpo 30 px, números 44–180 px). Revisa con `scripts/hf snapshot public --at t1,t2,… --no-end`.

### 3a. Estilos de película, recetas de tomas, física y voz

Instalados por `install.sh` (clones fijados a un commit, solo de consulta: no corras sus scripts de instalación).
- **`tools/lemo-opuscar`: 99 estilos de película** (`styles/<slug>/STYLE.md` + póster + demo; método en `DIRECTOR.md`
  y `TECHNIQUE.md`): papel recortado, vitral, xilografía, risografía, serigrafía, osciloscopio, ASCII… Para usar uno,
  lee su STYLE.md (paleta, tipografía, gramática de movimiento, lo que nunca hace) y llévalo a HyperFrames con un
  `build.py`. Mezclar varios en un video (un estilo por capítulo, con una etiqueta "STYLE n/6") funciona bien para
  lanzamientos. **Licencia:** el código es MIT, pero los STYLE.md son **CC BY-NC**; para trabajos comerciales,
  confirma antes la licencia con LemoLab. Los pósters son CC BY 4.0 (con crédito). No instales su plugin (se instala
  fuera de esta carpeta y se actualiza solo).
- **`tools/video-shotcraft`: 124 recetas de tomas** para promos de producto (`references/shots/<familia>/`,
  `sequences/`, `aesthetic-rules.md`, `music-beat-sync.md`), Apache-2.0. Están escritas para Remotion: **porta la
  receta a HyperFrames** con sus parámetros (cuadros, eases, perspectiva); no agregues Remotion como segundo motor.
- **Física precalculada (Rapier, `tools/physics`):**
  `node scripts/physics_bake.mjs <escena.mjs> -o motion/physics.json [--fps 30 --seconds N]`. La escena exporta
  `build(R, world)` y devuelve `[{name, body}]`; sale una tabla por cuadro (posición + cuaternión) que la página lee en
  `draw(t)`. Nunca simules en vivo en la página: así se puede saltar a cualquier cuadro y cada render es idéntico
  (mismo sha1 en dos corridas). Para que los golpes caigan en el beat, suelta cada cuerpo desde la altura de caída
  libre `y0 = s/2 + g·t²/2` (ver `examples/fisica/letras_en_corcheas.mjs`) y lee los impactos de la tabla para
  ubicar los sonidos.
- **Voz de borrador (`tools/tts`, edge-tts):** `tools/tts/.venv/bin/python scripts/tts_words.py guion.json voz/`
  da el mp3 y el tiempo de cada palabra, para anclar gráficos y compases a la voz. Revisa la pronunciación con
  whisper.cpp; los nombres raros se escriben fonéticos. **No es una API oficial: solo para borradores y uso
  interno.**

### 3b. Música y diseño sonoro
- **Fuentes libres:** Pixabay Music / Sound Effects, YouTube Audio Library. Descarga solo con permiso del usuario y
  **descarta las pistas marcadas "Content ID Registered"**.
- **Análisis antes de elegir:** BPM, curva de energía y drop con librosa (**el drop es la entrada del bajo < 150 Hz**,
  no el ataque más fuerte). Letra con Whisper: las pistas con voz no van debajo de alguien hablando.
- **Grilla exacta:** el BPM de librosa sale cuantizado; ajusta periodo y fase contra el onset del bajo (< 120 Hz) en
  toda la pista.
- **La intro se corta a la música, no al revés.** Cada sección (o cada persona) entra con su pista justo en un drop.
- **Evita el outro de una pista bajo una conclusión:** empalma de vuelta a un compás en la misma posición de su frase.
- **Mezcla** con `scripts/music_mix.py`: ubicación exacta por muestra, colchones con recorte de graves y ducking por
  sidechain de la voz, loudnorm de dos pasadas a −14 LUFS. Punto de partida: colchón −7 dB, ratio 4, threshold 0.02
  (voz ~17 dB por encima de la música, mediana). Mide en bloques de 0.5 s.
- **Suavidad:** si la música "suena dura", baja 3 dB y aplica un estante de −4 dB sobre 4.5 kHz antes de tocar el resto.
- **Voz:** normaliza cada presentador a un RMS común (−18 dBFS) antes de mezclar; los celulares vienen 10–15 dB bajos.
  Limitador a −3.5 dBFS después de loudnorm: el AAC sube el pico.
- **Orquesta propia (sin Content ID):** se compone con `scripts/compose_kit.py` (tonalidad/modo, voicing con límite
  de intervalo grave, ostinatos, curvas de CC, `tempo_for_hits` para que los golpes caigan en los cortes,
  validaciones) y se toca con `scripts/orch.py` (motor SFZ: keyswitch, legato, capas por CC1, filtro dinámico, loops,
  soxr, humanización, sala) sobre `tools/samples/vsco2ce` (CC0) y `tools/samples/sso` (Sonatina). Corre con
  `tools/media/.venv/bin/python`. Ejemplos: `examples/musica/cuatro_piezas.py`.
  - Guías: `sound-design/COMPOSICION-CINE.md` (spotting, sincronía, armonía por emoción, tabla feedback→parámetros,
    36 reglas), `ORQUESTACION.md` (rangos reales de cada `.sfz`, voicing, doblajes, texturas), `MOCKUP-MIDI.md`
    (realismo), `ORQUESTA.md` (técnicas, dominio público vs. grabación, mezcla bajo voz).
  - **Claude no puede oír:** verifica cada pieza midiendo (afinación con pyin, nivel por pista en `*_report.json`,
    curva de nivel, onset del golpe vs. el cuadro objetivo, clics = 0). El usuario da el visto bueno de oído.
  - Música clásica: la **obra** puede ser de dominio público, pero la **grabación** casi nunca. Tocarla desde MIDI con
    estas librerías hace que la grabación sea propia.
  - **Graves de cine** (`tools/samples/graves/`, guía `sound-design/GRAVES-INVESTIGACION.md`): booms, sub drops,
    braams con tonalidad, drones, rumbles, risers, downers, impactos y whooshes de los bundles GDC de Sonniss
    (royalty-free, sin atribución, **no se redistribuyen**) + impactos CC0 de OpenGameArt. Catálogo medido (tipo,
    punto de golpe, tonalidad, % de grave): `scripts/fx_catalog.py`. En el kit: `sc.fx("boom"|"braam"|…, beat, key="D")`
    alinea el golpe (o el final de un riser) al beat; `sc.sub808(nota, beat)`; `sc.stopdown(b0, b1)` = silencio total
    antes del golpe. La mezcla deja los graves en mono < 120 Hz (M/S) y agrega armónicos para que se oigan en celular.
  - **Bajos** (CC0, Karoryfer): `bass_electric`, `bass_jazz`, `synth_bass`. **Suenan una 8va abajo de la tecla**: el
    kit lo compensa con `key_offset` (escribe la nota que quieres oír).
- **Componer por género** (salsa, cumbia, vallenato, champeta, reggaetón, bachata, merengue, trap, boom bap/lo-fi,
  house, techno, DnB, afro/amapiano, funk/disco, pop, rock, jazz, bossa, synthwave): guía `sound-design/GENEROS.md`
  (ficha de 7 líneas antes de escribir notas, patrones de 16 pasos, qué librería usar, licencias y créditos CC BY).
  Se compone con `scripts/genre_kit.py` (extiende compose_kit: baterías y percusión con patrones de 16 pasos, swing,
  empuje, efectos por pista con pedalboard, carriles de Surge XT con cualquier patch de fábrica, carriles GM con
  fluidsynth, generadores de acordes/bajo/arpegios/hi-hats de trap). Ejemplos: `examples/generos/muestrario.py`.
  **Mide grupos y groove con `examples/generos/medir.py` antes de entregar.** Librerías: `scripts/install_musica.sh`.
  - **GenreScore tiene dos `fx`:** `sc.fx("pista", ("lp", 900), …)` es la cadena de efectos de una pista; para los
    graves de cine llama `Score.fx(sc, "boom", beat)`.
  - **Créditos obligatorios** si una pieza usa los E-pianos de Greg Sullivan o el Groove MIDI Dataset (ver `CREDITS.md`).
  - Una batería electrónica (909, 808) suena mejor sintetizada en numpy con sidechain que con packs de terceros de
    licencia dudosa. Revisa el balance batería/partes por bloques: es fácil que la batería quede 10+ dB arriba.

### 4. Entrega
- Copia el resultado a `projects/<nombre>/final/<nombre>_v<N>.mp4`. Verifica duración, resolución y audio con `ffprobe`
  (y LUFS/pico con `ebur128`).
- Self-eval antes de mostrar: frames en cada corte y en la entrada/salida de cada gráfico; escucha de cada corte con
  whisper en la mezcla final.
- Para mandar al celular: una versión de vista previa 1280×720 de ~25 MB.
- Agrega la sesión a `projects/<nombre>/edit/project.md`.

## Transcripción

**Motor local y gratis** — `scripts/transcribe_local.py`:
- **Texto:** whisper.cpp `large-v3-turbo` (Metal). **Tiempos:** alineación forzada wav2vec2 de WhisperX (los números se
  convierten a palabras solo para alinear). **Control de huecos:** re-transcribe los tramos con voz sin palabras.

```bash
tools/stt/.venv/bin/python scripts/transcribe_local.py projects/<nombre>/raw \
    --edit-dir projects/<nombre>/edit --language es
```

- Escribe el mismo JSON que Scribe en `edit/transcripts/<stem>.json` → `pack_transcripts.py`, `timeline_view.py` y
  `edl_to_words.py` funcionan sin cambios. Cachea por fuente (`--force` para rehacer).
- Conserva muletillas gracias a un prompt inicial lleno de muletillas. Las palabras con baja confianza que caen en
  silencio se reubican sobre su audio real (`"repaired": true`). Zonas con voz sin palabra quedan como `(sonido?)`.
- Sin diarización (todo `speaker_0`).
- Velocidad (Mac M2, 8 GB): ~0.35× tiempo real, pico ~2.5 GB de RAM. Siempre `--language` explícito; nunca modelos `.en`.

## Reglas del estudio

- Nunca modificar `raw/`. Nunca escribir outputs dentro de `tools/` ni `.claude/skills/`.
- Confirmar la estrategia antes de cortar y el plan de gráficos antes de construirlos.
- Nunca mostrar un render sin haberlo verificado.
- En bucles de ffmpeg, siempre `-nostdin` (sin él, un bucle puede quedarse leyendo la entrada y llenar el disco).
- Los archivos de video pesados no van a git.
- **Rapidez:** al recibir material nuevo, encadena transcripción por ventanas → mapeo → render en segundo plano, y
  avisa cuánto falta.
