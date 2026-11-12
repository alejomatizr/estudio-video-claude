# Catálogo de estilos de edición

Cada estilo es una carpeta con `STYLE.md` (la receta) y, cuando exista, piezas reutilizables (plantilla de
`build.py`, gráficos, perfil de mezcla). Al empezar un proyecto, Claude muestra este menú; el estilo elegido
(o la mezcla) se anota en `projects/<n>/edit/project.md`.

| # | Estilo | Carpeta | Úsalo para | Evítalo en |
|---|---|---|---|---|
| 1 | **The Grand Tour / Top Gear** | `grand-tour/` | Documental con humor, tarjetas de sección, silencios dramáticos, golpes que responden con un corte | Tutoriales, shorts |
| 2 | **Netflix Doc** (Drive to Survive, The Last Dance) | `netflix-doc/` | Perfiles de fundadores o equipos, competencias, "la semana en que todo se jugó": entrevistas + tensión | Humor, tutoriales, piezas sin conflicto |
| 3 | **Hormozi** | `hormozi/` | Shorts/reels de 20–60 s con una idea; cortes de charlas o podcasts. Versión sobria para 16:9 | Piezas emocionales, de marca premium o documentales |
| 4 | **Marvel** | `marvel/` | Intros de eventos, trailers de proyectos, lanzamientos, presentar un equipo como "elenco" | Testimonios largos, temas serios, clases largas |
| 5 | **Estudio** | `CLAUDE.md` → "Estilo por defecto" | Por defecto: tres modos alternados, vidrio, música electrónica | — |

Se pueden mezclar ("Netflix Doc con subtítulos Hormozi sobrios", "Marvel solo para la intro"). Lo que manda en una
mezcla: la estructura y el ritmo del estilo principal; del secundario solo lo que se pidió.

**Nota:** `grand-tour/STYLE.md` es una investigación previa: aún no tiene el formato de 13 secciones.

## Paleta de sonido transversal

- `../sound-design/ORQUESTA.md` — cuerdas (ostinato de chelo, tremolo, pizzicato, swells), trailer music híbrida,
  cómo combinarla con el deep house a 124 BPM, dominio público vs. grabación (Content ID), samples libres, síntesis en
  numpy de impactos/risers/braams y mezcla bajo voz. Aplica a cualquier estilo.

## Plantilla de STYLE.md (mismas secciones en todos, para poder compararlos)

1. **Resumen en 5 líneas** — qué es, cuándo usarlo, cuándo NO.
2. **Referencias** — títulos/videos concretos con enlace y qué mirar en cada uno.
3. **Ritmo** — duración media de plano (ASL) con cifras y fuente; cortes por minuto; silencios; jump cuts.
4. **Estructura** — gancho (primeros 3/10/30 s), actos, transiciones de sección, cierre.
5. **Imagen** — encuadres, movimiento de cámara, B-roll, uso de archivo.
6. **Color** — look, LUT/curvas, tratamiento de piel. Parámetros aplicables con ffmpeg/numpy.
7. **Texto y gráficos** — títulos, lower thirds, datos, tipografías (o equivalentes libres en Google Fonts).
8. **Subtítulos** — estilo exacto (tamaño, posición, palabras por bloque, animación, colores).
9. **Música** — géneros, cuándo entra/sale, cómo se corta a la música, fuentes libres de derechos.
10. **Diseño de sonido** — efectos, silencios, mezcla (LUFS, ducking).
11. **Receta para este estudio** — cómo aplicarlo con nuestro pipeline (video-use + HyperFrames + mix en numpy/ffmpeg):
    parámetros concretos, qué cambia en `build.py`/`plan.py`/mezcla.
12. **Qué NO hacer** — errores típicos que delatan una imitación barata.
13. **Fuentes** — enlaces.
