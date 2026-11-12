# Netflix Doc — Drive to Survive y familia

Investigación del 11-nov-2026. Convención: **[C]** = confirmado por una fuente (enlace en §13); **[I]** = inferencia mía
(observación de la serie o deducción razonada, no publicada por la producción). Lo marcado **[aplicar]** se traduce en una
decisión concreta para el pipeline del estudio.

---

## 1. Resumen en 5 líneas

1. Docuserie de **personajes con algo en juego**, no de resultados: cada historia responde "¿qué quiere esta persona y qué se lo impide?" [C].
2. Se arma en la sala de edición con proporciones de **20:1 a 40:1**: entrevistas sentadas + verité + material ajeno (transmisión, radio, archivo), reordenados para que haya conflicto, giro y gancho [C].
3. Sin narrador en off: las entrevistas y "narradores prestados" (comentaristas, periodistas, radio) cuentan la historia [C].
4. **Úsalo** para perfiles de fundadores o equipos, lanzamientos, competencias, "la semana en que todo se jugó", testimonios con tensión real.
5. **No lo uses** para tutoriales, contenido de humor, piezas sin conflicto ni para cifras que deben ser exactas: el estilo empuja a dramatizar y eso, sin cuidado, se vuelve manipulación.

---

## 2. Referencias

| Título | Qué mirar |
|---|---|
| **Formula 1: Drive to Survive** (Box to Box Films + FOM, Netflix, 2019–) | Cold opens, cómo se arma una rivalidad con cortes de reacción, team radio sobre imagen, comentaristas como narradores, cámara lenta + golpes graves. T3 E9 (Grosjean/Pérez) para estirar el tiempo; T4 E9 "Gloves Are Off" (premio CAS de mezcla) para el sonido. |
| **The Last Dance** (ESPN/Netflix, 2020) | Estructura de dos líneas de tiempo: una "columna" en presente (1997–98) con flashbacks como salidas de una autopista. Entrevistas muy cerradas, fotos fijas largas, sin narrador. |
| **Tour de France: Unchained** (Quadbox + Box to Box, 2023–) | Grado saturado y cálido en aéreos; foley de cadenas y respiraciones; cronología sacrificada al relato. |
| **Full Swing** / **Break Point** / **Sprint** (Box to Box) | La misma plantilla aplicada a otros deportes; *Sprint* muestra el grado "hora mágica" y la mezcla de estadio. |
| **Quarterback** (Omaha + NFL Films, 2023–) | Lentes viejos de largo alcance, *rack focus* narrativo, micrófono dentro de las hombreras, planos largos de reacción sin cortar (uno de más de 90 s). |
| **Senna** (2010, producida por James Gay-Rees) | El antecedente: todo con archivo, sin cabezas parlantes ni narrador. Útil para un video hecho solo con material existente. |

Mirar con sonido completo y en una pantalla grande; luego volver a verlo en el celular para notar qué sobrevive (voz, golpes medios, texto).

---

## 3. Ritmo

**Cifras confirmadas.** No encontré mediciones publicadas de duración media de plano (ASL) para ninguna de estas series: Cinemetrics no tiene entradas útiles de docuseries de Netflix. Lo confirmado es de proceso:
- DTS T8: ~1 500 h grabadas, 25 editores + 9 *edit producers* + 5 asistentes, más de 1 200 días-persona de edición, de verano a fines de enero [C].
- Gay-Rees habla de una proporción de "20 a 1" y en otra entrevista de grabar "20, 30, 40 veces" lo que se usa [C].
- The Last Dance: las fotos fijas duran **~10 s** en pantalla, con una deriva mínima o ninguna [C]; Quarterback deja un plano de reacción de **más de 90 s** sin cortar [C].

**Estimación razonada [I]** (de ver episodios de DTS; mídela en tu referencia con `ffmpeg -vf "select='gt(scene,0.3)',showinfo"` si necesitas precisión):

| Tipo de tramo | Duración de plano | Cortes/min |
|---|---|---|
| Entrevista sentada (con insertos encima) | bite de 4–12 s; plano de cara visible 2–6 s | 10–15 |
| Verité (garaje, reunión, pasillo) | 2.5–6 s | 12–20 |
| Montaje de carrera / acción | 0.6–1.5 s | 40–80 |
| Cámara lenta / clímax | 2–5 s | 12–25 |
| Respiro emocional (foto fija, cara en silencio) | 5–12 s | 5–10 |

**ASL global estimada: 3–4 s** (mediana ~2.5 s), con oscilación fuerte: el estilo **alterna** montajes muy cortos con planos sostenidos de cara. La cadencia sube hacia el clímax de cada acto y se frena de golpe justo antes de la revelación.

**Silencios.** Antes de cada impacto: 0.4–1.2 s de vacío (sale la música, queda un tono de sala o un pitido). En The Last Dance, el clímax del E10 se resolvió **quitando** sonido, no sumando [C].

**Jump cuts.** En entrevistas, sí, pero casi siempre tapados con un inserto (B-roll o reacción). The Last Dance usó jump cuts visibles a propósito para mostrar la personalidad de un entrevistado (Rodman) [C]. **[aplicar]** jump cut visible solo cuando la torpeza o el titubeo cuentan algo; si no, inserto encima.

---

## 4. Estructura

**Episodio tipo DTS [C+I].** Episodios de 27–51 min, casi siempre centrados en uno o dos personajes [C]. Combinan una historia "macro" de la temporada y "micro" del personaje [C]. Patrón observado [I]:

1. **Cold open (0:00–1:30).** Empieza *in medias res*: el momento de máxima tensión del episodio (choque, discusión, la llamada que cambia todo), cortado antes de resolverse. Un par de bites ambiguos ("no sé si voy a seguir aquí el año que viene"). En The Last Dance los cold opens presentan a un personaje en tensión antes del título [C].
2. **Cortinilla/título** (3–8 s): logo sobre negro con el tema; luego el título del episodio.
3. **Acto 1 — el deseo (≈25 %).** Quién es, qué quiere, qué arriesga. Mucho off-track: casa, familia, comida, entrenamiento. Location card del lugar.
4. **Acto 2 — la complicación (≈35 %).** Aparece el obstáculo: rival (a menudo el compañero de equipo), jefe, contrato, auto lento. Aquí se "fabrica" la rivalidad: bite de A sobre B → corte a cara de B → bite de B que parece respuesta.
5. **Acto 3 — la carrera/el clímax (≈30 %).** Montaje de acción con radio, comentarista, cámara lenta, silencio, impacto. Se vuelve al momento del cold open y se resuelve.
6. **Cierre (≈10 %).** Reflexión en entrevista (bite lento, música abierta) y **gancho**: un dato, una llamada o una frase que abre la historia siguiente. The Last Dance cerró un episodio con un bite que pregunta si es el fin del equipo [C].

**The Last Dance [C].** Una "columna" en presente (la última temporada) y flashbacks como salidas: se entra, se cuenta y hay que volver a la columna. Fichas en un corcho: verde = presente, blanco = flashback. Gráficos animados de línea de tiempo para avisar los saltos de época. Episodios de ~50 min.

**Cronología.** Para *Unchained*, Gay-Rees dijo que la cronología "importaba menos" que la inmersión [C]. DTS reordena carreras y fines de semana; los críticos lo señalan cuando rompe el suspenso o el sentido (p. ej., mostrar el abandono antes de la pole) [C].

**[aplicar] Estructura para videos del estudio:**

| Duración | Cold open | Título | Actos | Gancho final |
|---|---|---|---|---|
| 1–3 min | 8–15 s | sting 2–3 s | deseo → obstáculo → resolución | 1 frase |
| 4–10 min | 20–45 s | 4–6 s | 3 actos + location cards | 10–20 s |
| 10–30 min (o serie) | 45–90 s | 6–8 s | 3–4 actos; capítulos | cliffhanger por episodio |

---

## 5. Imagen

**Entrevistas sentadas.**
- The Last Dance [C]: tres cámaras RED; ópticas Zeiss Otus abiertas por su caída de foco; un softbox grande con grilla como luz principal + bandera negra (negative fill) del lado opuesto. Encuadre muy cerrado: **de justo encima de las cejas a justo debajo del mentón**. Misma óptica, encuadre y calidad de luz en todas las locaciones (hoteles, restaurantes, casas).
- DTS [I]: mirada **fuera de eje** (el entrevistado mira al entrevistador, al lado de la lente; no es interrotron, no mira a cámara). Dos cámaras: plano medio-corto y primer plano lateral. Fondo oscuro y desenfocado con prácticos (lámparas, luces del garaje, colores del equipo). Sujeto a un tercio, mirando hacia el espacio vacío. Luz lateral suave, lado de sombra profundo.
- La pregunta del entrevistador casi nunca se oye; The Last Dance la dejó solo cuando la reacción la necesitaba [C].

**Verité.** DTS llega a seis cámaras principales por gran premio, cámaras fijas (GoPro en el muro de boxes), drones y helicópteros fuera de pista, y hasta 20 micrófonos inalámbricos por fin de semana [C]. Cámara en mano estable, teleobjetivo para "robar" momentos a distancia [I]. Quarterback: lentes de ~40 años con alcance para que una cámara a 30 yardas parezca cerca, y *rack focus* entre sujeto y pantalla para contar [C].

**Material ajeno.** DTS recibe más de 100 señales de F1 (24+ cámaras de pista, hasta 80 a bordo) días después de cada carrera [C]. Se mezcla sin pudor con lo propio y se iguala en color (ver §6).

**Archivo y fotos.** Fotos fijas largas (~10 s) con deriva mínima: Beck (editor de The Last Dance) prefiere casi no moverlas [C]. Nada de Ken Burns exagerado.

**[aplicar]**
- Entrevista: recorte a 2 tamaños desde la misma toma 4K/1080 (plano medio ↔ primer plano al 130–150 %) para simular la segunda cámara en cada corte de frase.
- Siempre que se corte dentro de una frase, tapar con B-roll o con una reacción.
- Fotos: 6–10 s, `scale` de 1.00 → 1.03 como máximo.

---

## 6. Color

**Confirmado.**
- DTS: el colorista Alex Chernoff (Picture Shop, Nucoda) limpia material de muchos formatos, con **reducción de ruido** en cámaras a bordo; para momentos emotivos **oscurece y agrega viñeta**, y en lugares vistosos (Mónaco) empuja un look "hiperreal" [C]. Entrega en Dolby Vision HDR [C].
- *Unchained*: grado "emocionante, dinámico" pero con paleta aterrizada; **saturación subida en aéreos**; a la señal de TV se le **suavizan altas y bajas** (menos rango) y se "tuercen" los colores para igualarla al material propio [C].
- *Sprint*: referencias iniciales de Michael Bay; look final **cálido**, amarillos y verdes empujados, hora mágica reforzada [C].
- The Last Dance: look de entrevista idéntico en todas las locaciones; color en SIM (Rob Sciarratta) [C].

**Look observado [I].** No es teal & orange de tráiler. Es contraste medio-alto con **negros densos pero no aplastados**, saturación general algo contenida en entrevistas (pieles naturales, levemente cálidas) y **más saturada en acción y paisaje**. Sombras con un leve tinte frío/verde azulado, altas cálidas. Viñeta suave en entrevistas. Grano fino casi imperceptible (el material es digital limpio; el "grano" viene del archivo).

**[aplicar] Cadenas ffmpeg** (probadas en sintaxis; ajustar por toma y validar con `timeline_view.py`):

Entrevista (moody, piel natural):
```
eq=contrast=1.08:saturation=0.82:gamma=0.97,
curves=master='0/0.025 0.25/0.20 0.5/0.49 0.78/0.80 1/0.96',
colorbalance=rs=-0.04:bs=0.05:rh=0.04:bh=-0.03,
vignette=angle=PI/5,
noise=alls=5:allf=t+u
```
- La curva baja las sombras, deja el medio casi igual y comprime las altas a 0.96, con un negro levantado a 0.025: denso sin perder detalle.
- El `colorbalance` enfría sombras y calienta altas.
- Usa la viñeta de 0.6–0.8 rad: PI/5 ≈ 0.63.
- El grano `alls=5` va temporal; súbelo a 8 solo en archivo.

B-roll / acción (más punch):
```
eq=contrast=1.12:saturation=1.12:gamma=0.98,
curves=master='0/0.02 0.3/0.26 0.7/0.74 1/0.97',
colorbalance=rs=-0.03:bs=0.04:rm=0.02:rh=0.05:bh=-0.04,
unsharp=5:5:0.4
```
Material de TV / celular dentro del corte (igualarlo): `curves=master='0/0.04 1/0.93',eq=saturation=0.9` + `hqdn3d=2:1:3:3` si hay ruido.

Momento emotivo (Chernoff): sobre la cadena de entrevista, `eq=brightness=-0.03` + `vignette=angle=PI/4`.

- En el pipeline: `render_cut.py --grade '<cadena de entrevista>'`.
- Si la fuente mezcla entrevista y B-roll, aplica el grado de acción **en HyperFrames** como `filter` CSS sobre la capa de B-roll (`contrast(1.06) saturate(1.15)`), no en el corte, para no tocar la piel.

---

## 7. Texto y gráficos

**Confirmado.**
- The Last Dance evitó el narrador: las tarjetas de texto solo **reorientan** al espectador (año, lugar), y los gráficos animados de línea de tiempo marcan los saltos de época [C].
- Los títulos de The Last Dance los hizo el estudio Elastic, con archivo y recortes de noticias [C].
- La tipografía de F1 es propietaria (Formula1 Display) y la de ESPN también (Playoff Pro); la de los créditos de DTS no está documentada [C, búsqueda negativa].

**Observado [I].** Gráficos **escasos y sobrios**: el estilo presume de "realidad", así que el texto en pantalla es casi infraestructura.
- **Lower third:** nombre en mayúsculas, sans geométrica/grotesca, blanco; debajo, cargo/equipo más pequeño y más tenue. Abajo a la izquierda, sin caja o con un filo mínimo. Fundido + deslizamiento corto (≈0.4 s). Aparece **una sola vez** por persona y por episodio.
- **Location card:** ciudad y país en mayúsculas espaciadas, a veces con la fecha o "X días antes de…". Abajo a la izquierda o centrada sobre un aéreo.
- **Datos:** prestados de la transmisión (posiciones, tiempos) o tarjetas mínimas. Nada de infografía decorativa.
- **Título de episodio:** blanco sobre negro o sobre una imagen oscurecida, centrado, tras el cold open.

**[aplicar] Especificación para 1920×1080** (zona segura 5 %: márgenes 96 px laterales y 54 px vertical):

| Elemento | Fuente (Google Fonts) | Tamaño | Peso / espaciado | Posición |
|---|---|---|---|---|
| Lower third, nombre | **Inter** (o Barlow Semi Condensed) | 40 px, MAYÚSCULAS | 600 / 0.06em | x=96, línea base y=948 |
| Lower third, cargo | Inter | 26 px | 400 / 0.02em, blanco al 70 % | 8 px debajo del nombre |
| Filo del lower third | — | 3×64 px | color de acento | a la izquierda, x=80 |
| Location card | **Barlow Condensed** | 34 px, MAYÚSCULAS | 500 / 0.28em | x=96, y=96 (arriba izq.) o centrado |
| Fecha/contador | **JetBrains Mono** o Barlow Condensed | 24 px | 400 / 0.12em, 70 % | bajo la location card |
| Título de episodio | **Oswald** o Barlow Condensed | 96–128 px | 600 / 0.04em | centrado |
| Número hero (dato) | **Titillium Web** (aire F1) o Barlow Condensed | 160–220 px | 700 | centro o tercio izquierdo |
| Rótulo "RADIO" | Barlow Condensed | 22 px | 600 / 0.2em | dentro de la píldora de radio (§11) |

- Color: blanco `#F4F4F2` sobre todo; acento **uno solo** por video (rojo F1 `#E10600` o el color de marca/equipo). Sombra de texto `0 2px 14px rgba(0,0,0,.45)`, sin cajas.
- Movimiento: entradas de 0.35–0.5 s, `power3.out`, desplazamiento de 12–20 px + opacidad. Salidas de 0.3 s. Nada de rebotes, `back.out` ni vidrio.

---

## 8. Subtítulos

**Confirmado.**
- Netflix **no quema** subtítulos: son pistas opcionales (CC/SDH) con su guía de estilo [C].
- Límites: **2 líneas, 42 caracteres** por línea, **17 car/s** en adultos para idiomas latinos (la guía de portugués de Brasil y la de español de Latinoamérica usan los mismos límites).
- Duración de 5/6 s a 7 s por evento y **2 cuadros mínimos** entre subtítulos [C].
- Reglas de cortes de plano a 30 fps [C]:
  - si el subtítulo termina a menos de 15 cuadros de un corte, se extiende hasta 2 cuadros antes del corte;
  - si entra cerca de un corte, se pega al primer cuadro del plano nuevo.
- Las voces por medios electrónicos (radio, teléfono, TV), cuando quien habla no está en escena, van en *cursiva* [C].
- El texto en pantalla traducido ("forced narrative") va en MAYÚSCULAS [C].
- Centrados, abajo; arriba solo si tapan texto en pantalla [C].

**[aplicar] Para entregables del estudio con subtítulos quemados** (redes): estilo "Netflix CC", no Hormozi.
- Inter 600, **46 px** a 1080p, blanco, contorno/sombra negra (`text-shadow: 0 0 6px #000, 0 2px 3px #000`), centrado, línea base a y=1000.
- Bloques por frase, ≤42 car/línea, ≤2 líneas, ≤17 car/s. Sin karaoke, sin palabras coloreadas, sin animación (corte seco de entrada/salida).
- Radio y llamadas en *cursiva*.
- Si hay un lower third abajo a la izquierda, sube el subtítulo a y=880 mientras dure.
- **Sin la píldora de vidrio del estudio** (rompe el registro "documental").

---

## 9. Música

**Confirmado.**
- **Compositor de DTS:** Walter Mair dice que le pidieron el tema principal de la serie. Lo compuso con un sintetizador analógico Arturia MatrixBrute y el sintetizador de software Pigments (bajos, synths, leads) [C].
- **Brian Tyler:** compuso el *tema oficial de F1* de la transmisión (2018, con Drive Studio); una nota de prensa dice que también aportó a DTS sin precisar qué. **No es el compositor acreditado de la serie** [C]. Una reseña de 2019 menciona además a Kevin Lax; los créditos no están del todo claros.
- Música de *Unchained*: Simon Begg (We Are Golden) [C]. En *Sprint*, sobre todo **música de librería** [C].
- The Last Dance:
  - score de Tom Caffey con stems y temas recurrentes;
  - hip-hop de época licenciado (supervisor Randy Chung), cuyos montajes armaba el propio director;
  - Hehir quería música **casi constante** en la acción [C].

**Gramática observada [I].**
- **Colchón de tensión** bajo casi toda la entrevista: drones de sintetizador, pulsos de bajo en semicorcheas (ostinato), percusión híbrida baja, cuerdas largas (*cellos* en notas tenidas, *spiccato* en los clímax). Rango típico de 90–130 BPM, pero a menudo sin pulso marcado bajo el diálogo.
- **Crece por capas** hacia el clímax (riser + percusión) y **se corta en seco** antes del impacto o de la frase clave; vuelve después con algo más abierto (piano, pad) para la reflexión.
- **Temas por personaje/equipo** (motivo que regresa) y canciones licenciadas puntuales para montajes de lujo (Mónaco, celebraciones).
- La música rara vez pelea con el motor: en pista suele bajar o quedarse en graves y pulsos.

**[aplicar] Fuentes libres de derechos** (descartar en Pixabay las marcadas "Content ID Registered", como en todo el estudio):
- **Pixabay**: "cinematic tension", "documentary dark", "hybrid pulse", "suspense synth", "dramatic strings ostinato", "ticking tension", "emotional piano documentary".
- **YouTube Audio Library**: género *Cinematic* / *Ambient*, mood *Dark* o *Dramatic*, filtro *Attribution not required*.
- Por video, 3 piezas: (a) colchón/drone de tensión largo y sin melodía, (b) pista de pulso con build para el clímax, (c) pieza emocional abierta (piano/pad) para cierre y reflexión. Opcional: (d) una pista con energía (electrónica oscura) para el montaje de acción.
- Antes de usar cualquiera: BPM y grilla real (bajo <120 Hz), drops y comprobar que no tenga voz (Whisper), como pide CLAUDE.md.

---

## 10. Diseño de sonido

**Confirmado.**
- DTS se mezcla en Dolby Atmos en Picture Shop (Steve Speed y Nick Fry). T4 E9 ganó el premio CAS de mezcla no ficción; la crónica destaca los **pases por encima y los golpes grandes de LFE**, y un calendario de entrega muy apretado [C].
- *Sprint*:
  - las capas de efectos puntuales y ambientes se arman en la edición de efectos;
  - reverb en los anuncios del estadio;
  - la música se recorta para dejar lugar al diseño sonoro;
  - en la salida de carrera se oyen bloques crujiendo, respiración, disparo y rugido del público [C].
- *Unchained*: foley grabado de cambios, cadenas y ruedas; respiraciones y gritos de corredores; el mezclador buscó que cada efecto quedara "pegado a la imagen" [C].
- The Last Dance [C]:
  - restauración de archivo con iZotope RX; a los clips limpios se les **ensucia** para que todo suene a una misma época;
  - multitud como "whitewash" en los envolventes;
  - EQ de medios en la multitud para que pase la música;
  - foley solo donde suma;
  - nada de sonidos falsos salvo estilización;
  - el clímax del E10 por **sustracción**.
- Críticas a DTS [C]:
  - cámara lenta con efectos "de ciencia ficción";
  - autos que **reducen marcha en plena recta** por montaje de sonido;
  - comentario "en vivo" grabado especialmente para la serie;
  - radios insertadas "en momentos absurdos".

**Capas típicas de una secuencia de carrera [I]:**
1. Comentarista (transmisión real o grabado para la serie), con EQ de TV.
2. Team radio con filtro de banda estrecha, ruido y squelch.
3. Motor por perspectiva de plano (a bordo / pase / grúa).
4. Multitud y ambiente de circuito.
5. Música de pulso.
6. Golpes LFE, whooshes y "slow-mo design" (motor una octava abajo + reverb + sub).
7. Silencio antes del impacto.

Nunca más de 2–3 capas protagonistas a la vez (regla de Murch, ya en `grand-tour/STYLE.md`).

**[aplicar] Niveles para `music_mix.py`** (después, loudnorm a −14 LUFS, pico real ≤ −1 dBTP):

| Capa | `gain_db` | Duck | Nota |
|---|---|---|---|
| Voz de entrevista | 0 (referencia) | — | `afilter` de render_cut: `highpass=f=80` + de-ess si hace falta |
| Colchón de tensión bajo voz | −10 a −12 | sí, `ratio 6`, `threshold 0.02`, `attack 15`, `release 500`, `eq bass=g=-3:f=120` | la voz debe quedar ~18–22 dB por encima (mediana) |
| Música de montaje sin voz | −3 a −5 | no | lidera; entra en un downbeat |
| Team radio | −2 a −4 | — | filtrada (§11); la música baja 6 dB extra bajo ella |
| Comentarista (futz TV) | −4 | — | `highpass=f=200,lowpass=f=6000` + compresión |
| Impacto LFE / braam | −6 a −8 | — | precedido por 0.4–1.2 s de silencio |
| Whoosh / pase | −14 a −18 | — | en cambios de plano de acción |
| Ambiente / multitud | −18 a −22 | sí | quitarle medios (`equalizer=f=2500:t=q:w=1:g=-5`) bajo la voz |

---

## 11. Receta para este estudio

### 11.1 Etapa 1 (video-use): de transcripción a historia
1. **Mapa de personajes y deseo.** Tras `pack_transcripts.py`, escribe en `edit/project.md` una tabla con personaje, qué quiere, qué arriesga, obstáculo y frase-gancho (con tiempos del transcript). Es el equivalente al corcho de The Last Dance: `story.json` con `acts[]`, cada uno con bites `{src, a, b, rol: "deseo|obstáculo|clímax|reflexión|gancho"}`.
2. **Selección de bites.** Prioriza frases con conflicto, emoción o una decisión ("me dijeron que no", "era ahora o nunca"). Corta antes de que la frase se resuelva cuando el resto lo puede decir la imagen.
3. **Cold open con `clean_cut.py --keep` reordenado.**
   - Los tramos van en orden de salida, así que el cold open puede tomar el clímax del minuto 7 y ponerlo primero.
   - Estructura: 2–4 bites de tensión (5–12 s cada uno) intercalados con 1–2 s de imagen del clímax.
   - Corte justo antes de la resolución, luego **0.6 s de negro y silencio**, luego el título.
   - `render_cut.py` detecta el reordenamiento y renderiza por corridas cronológicas.
4. **Frankenbites: reglas éticas.**
   - Solo para quitar muletillas y redundancias, o para unir dos partes de la **misma idea** dicha en la misma entrevista.
   - **Nunca** cambiar el sentido, juntar respuestas a preguntas distintas ni insertar una reacción de otro momento como si respondiera a algo.
   - Un "frankenbite" siempre se tapa con B-roll en la unión (el corte no se ve) y se verifica de oído con `verify_cuts.py`.
   - Anota cada uno en `project.md`.
   - El estilo DTS cruzó esa línea (radio de otra carrera, dos ingenieros empalmados) y le costó credibilidad.
5. **Ritmo objetivo por tramo**:
   - entrevista con insertos: ASL 4–6 s;
   - verité: 3–4 s;
   - montaje de acción: 0.7–1.2 s (corte en golpes de la pista);
   - respiros: 6–10 s.

   Verifica con un conteo de cortes del EDL por ventana de 30 s.
6. **Grado** en `render_cut.py --grade` con la cadena de entrevista de §6.

### 11.2 Etapa 2 (HyperFrames): `build.py` "netflix-doc"
Parte del generador `motion/build.py` del estudio (ver `CLAUDE.md`, patrón build.py), pero **reemplaza los 3 modos del estudio** (vidrio, split, aurora) por estos:

| Modo | Qué es | Duración típica |
|---|---|---|
| `interview` | cámara completa; punch-in alternado 1.00 ↔ **1.35** (simula la 2.ª cámara) en cortes de frase, `transform-origin` en la cara, corte seco (sin animar) | 4–12 s |
| `broll` | inserto a pantalla completa sobre la voz (L-cut: la voz sigue); grado de acción por CSS | 2–6 s |
| `montage` | ráfaga de insertos cortados a la grilla de la música | 0.6–1.5 s por plano |
| `photo` | foto fija 6–10 s, `scale` 1.00 → 1.03, viñeta | 6–10 s |
| `card` | negro/imagen oscurecida + texto (location card, título de episodio, dato) | 2–4 s |
| `radio` | imagen de acción + píldora "RADIO" + subtítulo en cursiva de la radio | 2–6 s |

- **Transiciones:** corte seco el 95 % del tiempo. Fundido a negro de 8–12 cuadros solo entre actos. **Dip a negro** de 0.5–0.8 s antes del título. Nada de zoom-through, cut-the-curve, nudges ni whooshes visuales; las costuras de `cut-the-curve` **no aplican** a este estilo.
- **L-cuts y J-cuts sistemáticos:** el audio del bite siguiente entra 0.3–0.8 s antes de su imagen (J). La voz sigue 0.5–1.5 s sobre el B-roll (L). En `build.py`: desplaza el `data-start` del clip visual respecto de `T(palabra)`.
- **Lower thirds:** primera aparición de cada persona, 3.5 s, a 1.0 s de que empiece a hablar. Location card al abrir cada acto.
- **Cámara lenta:**
  - con fuentes de 50/60 fps: `setpts=2.0*PTS` al renderizar el inserto a 30 fps;
  - con fuentes de 30 fps: `minterpolate=fps=60:mi_mode=mci` y luego `setpts=2*PTS` (revisar artefactos), o mejor un hold con un zoom lento 1.00 → 1.06.
- **Plantilla de cold open (4–10 min de video):**

| t | Imagen | Sonido |
|---|---|---|
| 0.0 | negro | tono de sala o drone que entra en 0.8 s |
| 0.8 | clímax (2 s, cámara lenta) | golpe grave suave + drone |
| 2.8 | bite de tensión 1 (cara, primer plano) | voz + drone |
| 9 | inserto de contexto | bite 2 en L-cut |
| 16 | radio/llamada/mensaje clave | radio filtrada, la música se suspende |
| 20 | montaje 4–6 planos de 0.8 s | pulso + riser |
| 24.5 | **negro** | **silencio total 0.6 s** |
| 25.1 | TÍTULO | impacto LFE + sting de 3 s |

### 11.3 Simular "team radio" (o llamadas/mensajes de voz)
Cadena ffmpeg (probada):
```
highpass=f=300,lowpass=f=3400,
acompressor=threshold=-24dB:ratio=6:attack=2:release=60:makeup=6,
acrusher=bits=10:mix=0.25,
aecho=0.8:0.3:12:0.15,
volume=-2dB
```
- **Squelch** al inicio y al final: ruido blanco de 150–180 ms, `highpass=f=1500`, fundidos de 5 ms / 100 ms, a −18 dB. Un clic corto (1 kHz, 20 ms) al abrir.
- **Ruido de fondo** de la radio: `anoisesrc=c=pink:a=0.02` con bandpass 300–3400 durante el mensaje.
- En `music_mix.py`, la radio va como `sfx` (ya procesada) con la música bajada 6 dB extra (cue de ganancia) mientras suena.
- **En imagen:** píldora sobria (no vidrio) abajo a la izquierda, con el rótulo "RADIO" o "LLAMADA" + nombre, y el texto del mensaje en **cursiva**, 40 px.
- **Ética:** solo audio real de la persona, en su contexto real. Nunca empalmar dos voces ni mover un mensaje a otro momento.

### 11.4 Narradores prestados
- Sin narrador en off. El contexto lo dan:
  - un "explicador" entrevistado (periodista, mentor, cliente), grabado como entrevista;
  - audio de noticias/TV/podcast con futz de TV (`highpass=f=200,lowpass=f=6000,acompressor`);
  - tarjetas de texto mínimas.
- Si el usuario graba voz de comentarista nueva, decláralo; no la presentes como transmisión en vivo.

### 11.5 Mezcla (cues para `music_mix.py`)
- Colchón de tensión: `gain_db −11`, `duck: true`, `ratio 6`, `release 500`. En montajes sin voz, una segunda entrada de música a `−4` sin duck, entrando en un downbeat.
- **Corte a silencio:** `fade_out` de 0.08 s exactamente 0.4–1.2 s antes del impacto; impacto LFE a `−7` (sub-drop sintetizado de 60 a 30 Hz, 1.2 s, con fade-in de 3 ms) + braam opcional.
- Diseño de cámara lenta: el motor/ambiente del inserto, una octava abajo (`asetrate=48000*0.5,aresample=48000,atempo=1.0`) + `aecho=0.8:0.6:120:0.3` + un sub suave.
- Objetivo medido con `--bed-only`: voz ~20 dB sobre el colchón (mediana), p10 ≥ 10 dB. Final a −14 LUFS, pico real −1 dBTP. Revisar en el parlante del celular.

### 11.6 Checklist de self-eval específico
- [ ] Cold open ≤ 10 % de la duración, termina sin resolverse y antes de un negro con silencio.
- [ ] Cada acto tiene un deseo, un obstáculo y un giro, y cada persona su lower third una sola vez.
- [ ] Ningún bite cambia de sentido por el montaje; frankenbites anotados y tapados.
- [ ] Toda radio o llamada es real y está en su contexto; subtítulo en cursiva.
- [ ] ASL medido por tramo dentro de los rangos de 11.1.
- [ ] 2–4 silencios "grandes" en todo el video, no más.
- [ ] Piel natural tras el grado (revisar en 3 cuadros por entrevistado).

---

## 12. Qué NO hacer

1. **Música épica de pared a pared.** El drama viene del contraste: colchón discreto, silencio, impacto. Si todo es tráiler, nada lo es.
2. **Fabricar** rivalidades, radios o respuestas. Es lo que más daño le ha hecho a DTS (Verstappen se negó a participar una temporada; la producción admitió "errores involuntarios" en T7). En un video de cliente es, además, un riesgo legal y reputacional.
3. **Estirar** un momento real hasta volverlo falso: el choque de Grosjean duró ~27 s y la serie lo alargó a más de 4 min; la crítica lo llamó de mal gusto. Estira con cámara lenta y sonido, no con repeticiones infinitas.
4. **Gráficos recargados**: cajas de color, vidrio, contadores animados en cada frase, emojis. Este estilo casi no tiene gráficos.
5. **Subtítulos tipo reel** (palabra a palabra, colores, rebotes). Los de Netflix son neutros y casi invisibles.
6. **Teal & orange extremo o LUT "cinematográfico" de tienda**: pieles naranjas y sombras cian delatan la imitación. Contraste sí, piel natural siempre.
7. **Letterbox 2.39:1 encima** de un 16:9 "para que se vea de cine": DTS se entrega en 16:9.
8. **Entrevistado mirando a cámara** (salvo una elección deliberada tipo Errol Morris), o con fondo plano y blanco: el look es fuera de eje, fondo oscuro con profundidad.
9. **Transiciones decorativas** (zoom-through, glitch, barridos): aquí manda el corte seco y el negro.
10. **Efectos de sonido incoherentes**: reducción de marcha en plena recta, whoosh en cada corte. El sonido debe seguir la física del plano.
11. **Cold open que lo cuenta todo** o que no se retoma después: hay que volver al momento del cold open y pagarlo en el clímax.
12. **Narrador en off explicativo** encima de todo. Si hace falta contexto, una tarjeta o un bite de alguien que sepa.

---

## 13. Fuentes

**Drive to Survive — producción y edición**
- [F1.com — In numbers: Season 8 (cámaras, micrófonos, equipo de edición, horas)](https://www.formula1.com/en/latest/article/in-numbers-the-incredible-figures-behind-season-8-of-drive-to-survive.G3lrcwjsQWk9ISGaAU0oV)
- [F1.com — Season 6: "brutal edits", proporción 20:1](https://www.formula1.com/en/latest/article/exclusive-more-access-than-ever-brutal-edits-and-sub-plots-aplenty-how.4j68VqyPcNkbXF1VgolJx2)
- [F1.com — The inside story on the making of Drive to Survive](https://www.formula1.com/en/latest/article/the-inside-story-on-the-making-of-netflixs-formula-1-drive-to-survive.8yJOFAy3ySKL91P7anPkb)
- [Formula Rápida — Gay-Rees: macro/micro, "20, 30, 40 veces"](https://formularapida.net/en/drive-to-survive-producer-goes-in-depth-about-making-the-f1-show/)
- [InsideHook — Paul Martin, temporada 5](https://www.insidehook.com/television/paul-martin-drive-survive-5)
- [Boardroom — Paul Martin: qué quiere el personaje](https://boardroom.tv/box-to-box-paul-martin-interview/)
- [Yahoo Sports — Gay-Rees sobre predecir historias](https://sports.yahoo.com/drive-survive-made-f1-stars-190000430.html)
- [IndieWire — Editing Season 5 storylines (estructura editores/edit producers)](https://www.indiewire.com/features/general/formula-1-drive-to-survive-season-5-netflix-editing-storylines-1234812873/)
- [Wikipedia — Formula 1: Drive to Survive](https://en.wikipedia.org/wiki/Formula_1:_Drive_to_Survive)
- [The Profile — Martin Webb (director T1–T4)](https://www.readtheprofile.com/p/martin-webb-formula-one-netflix)

**Drive to Survive — críticas y manipulación**
- [The Race — ¿Es justa la queja de Verstappen?](https://www.the-race.com/formula-1/ruined-after-season-one-is-verstappens-netflix-ire-fair/)
- [GPFans — Radio de Norris empalmada (T8)](https://www.gpfans.com/us/f1-news/1077139/f1-fans-drive-to-survive-lando-norris-team-radio-manipulated-season-8/)
- [Motor1 — Lo que DTS hace mal](https://www.motor1.com/news/784385/drive-to-survive-wrong-f1/)
- [Eurosport — Verstappen: "faking rivalries"](https://www.eurosport.co.uk/formula-1/bahrain-grand-prix/2022/its-just-not-my-thing-faking-rivalries-max-verstappen-speaks-out-against-netflix-drive-to-survive-se_sto8847904/story.shtml)
- [Motorsport.com — ¿Demasiada licencia creativa?](https://www.motorsport.com/all/news/has-netflix-gone-too-far-with-creative-licence-in-formula-1/9010305/)
- [RaceFans — Reseña T3 (comentario grabado, Grosjean 4 min vs 27 s)](https://www.racefans.net/?p=447498)
- [Autosport — Cómo construyó la T3](https://www.autosport.com/f1/news/how-netflix-built-on-a-successful-formula-in-drive-to-survive-season-3/5848007/)
- [Motor Sport — Reseña T4 (cámara lenta, efectos "sci-fi", radios)](https://www.motorsportmagazine.com/articles/single-seaters/f1/f1-drive-to-survive-season-4-spoiler-free-review)
- [EssentiallySports — Grosjean, "no fue de buen gusto"](https://www.essentiallysports.com/f1-news-drive-to-survive-season-3-grosjeans-horror-f1-crash-portrayal-not-tasteful)

**Color, sonido y música**
- [Filmworkz — Alex Chernoff: Drive to Survive con Nucoda](https://filmworkz.com/?p=7385)
- [UK Screen Alliance — Picture Shop en Tour de France: Unchained](https://www.ukscreenalliance.co.uk/?p=10487)
- [Picture Shop — Sprint (grado y mezcla)](https://pictureshop.com/news/post-production-uncovered-picture-shop-on-sprint-netflix)
- [CAS Quarterly — Speed y Fry, T4 E9](https://digital.copcomm.com/i/1500716/57)
- [Arturia — Walter Mair](https://www.arturia.com/stories/walter-mair)
- [Film Music Reporter — créditos de música de DTS](https://filmmusicreporter.com/tag/formula-1-drive-to-survive/)
- [BroadwayWorld — Brian Tyler (tema oficial de F1)](https://broadwayworld.com/article/Are-We-Dreaming-AKA-Brian-Tyler-Premieres-New-Song-Rise-Higher-20250220)
- [NewscastStudio — Drive Studio, paquete de F1 2018 con música de Brian Tyler](https://www.newscaststudio.com/2018/11/02/formula-one-broadcast-design/)

**The Last Dance**
- [Art of the Cut — editores de The Last Dance (ProVideo Coalition)](https://www.provideocoalition.com/aotc-the-last-dance/)
- [/Film — Jason Hehir: 10 000 h, columna y salidas, corcho](https://www.slashfilm.com/573838/the-last-dance-interview/)
- [RED — cámaras, ópticas, luz y encuadre de las entrevistas](https://www.reddigitalcinema.com/news/the-last-dance)
- [SVG — The Last Dance sounds as good as it looks](https://www.sportsvideo.org/2020/05/18/espns-the-last-dance-sounds-as-good-as-it-looks/)
- [A Sound Effect — Keith Hodne, diseño sonoro](https://www.asoundeffect.com/the-last-dance-michael-jordan-sound/)
- [Promax — Elastic, títulos de The Last Dance](https://oldbrief.promax.org/article/elastic-turns-to-archival-footage-to-tell-story-of-espns-the-last-dance)

**Otras series**
- [SVG — Quarterback: Joe Zucco sobre cinematografía](https://www.sportsvideo.org/2026/07/16/svg-sit-down-quarterback-showrunner-joe-zucco-on-cinematography-building-trust-carrying-on-the-nfl-films-legacy/)
- [Outside — Q&A: making Tour de France: Unchained](https://www.outsideonline.com/culture/books-media/qa-the-challenge-of-making-tour-de-france-unchained?scope=anon)
- [Escape Collective — Q&A con un camarógrafo de Unchained](https://escapecollective.com/a-qa-with-a-netflix-unchained-camera-guy/)
- [The Cycling Podcast — "The Netflixification of the Tour"](https://thecyclingpodcast.substack.com/p/the-netflixification-of-the-tour)
- [Motor Sport — Senna: sin cabezas parlantes ni narrador](https://motorsportmagazine.com/special-article/racing-at-the-movies-1/38/senna-a-documentary-that-redefines-authenticity-and-emotional-storytelling)

**Subtítulos**
- [Netflix — Timed Text Style Guide: General Requirements](https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617-Timed-Text-Style-Guide-General-Requirements)
- [Netflix — Subtitle Timing Guidelines](https://partnerhelp.netflixstudios.com/hc/en-us/articles/360051554394-Timed-Text-Style-Guide-Subtitle-Timing-Guidelines)
- [Netflix — Guía de español de Latinoamérica](https://partnerhelp.netflixstudios.com/hc/en-us/articles/215600497-Spanish-Latin-American-Timed-Text-Style-Guide)
