# Orquestación y escritura para orquesta con samples: guía para componer con código (11-nov-2026)

Esta guía es la segunda parte de `ORQUESTA.md`. Aquella cubre **qué técnica produce qué emoción**, licencias, síntesis en numpy y mezcla bajo voz. Esta cubre **cómo escribir las notas**: qué instrumento toca qué registro, cómo repartir un acorde, qué doblar, cómo construir un crescendo. Todo pensado para un programa que genera MIDI con `pretty_midi` y lo toca con **VSCO 2 CE** y **Sonatina Symphonic Orchestra 4.0 (SSO)** a través de `scripts/sfz_render.py`.

Convenciones (las mismas de `ORQUESTA.md`):
- **[aplicar]** = una regla que el programa debe aplicar.
- **(confirmado)** = lo dice una fuente enlazada, o lo leí directamente en los `.sfz` o en el código local.
- **(inferido)** = criterio propio o práctica común no verificada en una fuente. Hay que probarlo de oído.
- Notas: **C4 = MIDI 60** (Do central). Siempre altura **real (sonando)**, salvo que se diga "escrito".

No se descargó nada. Los `.sfz` se leyeron en modo solo lectura (script en el scratchpad de la sesión).

---

## 0. Lo primero: cinco trampas de nuestro sampler con estas librerías

Antes de escribir una sola nota, esto cambia qué archivo usar. Todo es **(confirmado, lectura de los `.sfz` y de `scripts/sfz_render.py`)**.

1. **SSO "Performance" ignora la velocidad en las notas largas.** Sus sustain y legato traen `amp_veltrack=0`, `group_volume=-29` y `gain_cc1=29`: el volumen lo da el CC1 (rueda de modulación), y la velocidad solo acorta el ataque. `sfz_render.py` no lee CC1, ni `group_volume`, ni filtros. Resultado: toda nota larga de SSO Performance sale al mismo volumen. La página del proyecto lo confirma: en las versiones Notation "la velocidad controla el volumen en todos los instrumentos" (confirmado, GitHub peastman/sso).
   **[aplicar]** Con nuestro sampler, usa **`Strings - Notation/`, `Brass - Notation/`, `Woodwinds - Notation/`, `Chorus - Notation/`** de SSO. Performance solo si algún día el sampler soporta CC1.
2. **Los archivos `KS` (keyswitch) no funcionan.** `sfz_render.py` no lee `sw_last`/`sw_lokey`; tocaría siempre la primera articulación y además sonarían las notas de cambio. **[aplicar]** Un archivo `.sfz` por articulación (p. ej. `CelloEnsSpic.sfz`, `Celli Staccato.sfz`), un instrumento de `pretty_midi` por articulación.
3. **Los archivos `Legato` de SSO quedan mudos o incompletos.** Sus regiones usan `trigger=first` y `trigger=legato`, y el sampler solo toca `trigger=attack`. **[aplicar]** Para líneas ligadas usa Sustain con notas que se solapen 30–60 ms (ver §3.4).
4. **No hay loops.** Las sustain de SSO duran **3–5 s** (chelos 2.9 s, violines I 4.2 s, contrabajos 4.7 s, trompas hasta 6.6 s) porque están hechas para repetirse con `loop_start/loop_end`. Las de VSCO duran **6–13 s** (chelos 6.4–12.7 s, violines hasta 15 s). **[aplicar]** Notas de más de 3 s → VSCO. Si hace falta SSO larga, re-articula cada 2.5 s con un solape de 0.3 s, o agrega soporte de loops al sampler (las regiones ya traen los puntos).
5. **Capas por crossfade.** El timbal, el bombo y el coro de SSO usan `xfin_lovel/xfout_lovel` (o `xfin_locc1`), sin `lovel/hivel`. El sampler elige la **primera** región que encaja: el timbal de SSO suena siempre *forte* y el bombo de SSO siempre *piano*. **[aplicar]** Para golpes con dinámica usa VSCO (`Timpani.sfz` trae 4 capas de velocidad y 2 round-robins), o ajusta solo con ganancia.

Una sexta, menor: las velocidades por debajo de ~63 caen en la capa suave de VSCO (p. ej. `CelloEnsSusVib`: primera capa `hivel=62`). Cruzar ese umbral cambia el timbre, no solo el volumen. Úsalo a propósito.

---

## 1. Tabla de instrumentos

Columnas:
- **Total:** rango real del instrumento (tratados: Adler, Blatter; **inferido**, de referencia estándar, no re-verificado en línea).
- **Sample:** rango mapeado en el `.sfz` local (**confirmado**). Si el rango mapeado es más amplio que los samples reales, se indica (`kc` = centros de muestra reales).
- **Cómodo/sonoro:** donde suena bien en cualquier dinámica (inferido).
- **Expresivo:** donde va una melodía protagonista (inferido).

### 1.1 Cuerdas

| Instrumento | Total | Cómodo | Expresivo / carácter | Dinámica por registro |
|---|---|---|---|---|
| Violines I/II | G3 (55) – A7 (105); práctico hasta E7 (100) | G3–E6 (55–88) | Cuerda Sol G3–D5 (55–74): cálida, "oscura". Cuerda Mi A5–E6 (81–88): brillante, canta por encima de todo | Grave: pp–f, sin gran potencia. Medio: todo. Sobre C7 (96): delgado y tenso |
| Viola | C3 (48) – E6 (88) | C3–C5 (48–72) | Cuerda Do C3–G3: velada, sombría. Cuerda La A4–D5: nasal, melancólica | Débil frente a violines y chelos; casi nunca lleva sola la melodía en tutti |
| Violonchelo | C2 (36) – A5 (81) | C2–A4 (36–69) | Cuerda La A3–A4 (57–69): la "voz de tenor", el registro más emotivo de la orquesta | Grave potente; agudo intenso pero con esfuerzo |
| Contrabajo | E1 (28) – G3 (55) práctico; escrito una 8ª arriba | E1–D3 (28–50) | Casi nunca melódico; pedal, pizz, refuerzo de chelos | Grave muy lento en el ataque: notas cortas rápidas se emborronan |

Archivos y rangos de sample **(confirmado)**:

| Instrumento | VSCO 2 CE | SSO 4.0 (usar Notation) |
|---|---|---|
| Violines (sección) | `ViolinEnsSusVib`, `-Quiet`, `Spic`, `Pizz`, `Trem`: **G3–D6 (55–86)** solo | `1st Violins` / `2nd Violins`: Sustain, Legato, Marcato, Staccato, Pizzicato, Tremolo, Col Legno, Harmonics: **G3–C7 (55–96)** |
| Violín solista | `SViolinVib`, `-Quiet`, `Spic`, `Pizz`, `Trem`: G3–C7 | `Violin Solo 1` y `2` (Spiccato, Non-Vibrato en el 2) |
| Violas | `ViolaEnsSusVib`, `Spic`, `Pizz`, `Trem`: C3–D6 (48–86) | `Violas …`: C3–C6 (48–84), mismas 8 articulaciones |
| Chelos | `CelloEnsSusVib`, `-Quiet`, `Spic`, `Pizz`, `Trem`: C2–F5 (36–77), 3 capas en sustain | `Celli …`: C2–C#5 (36–73); `Cello Solo …`: C2–C6 |
| Contrabajos | `ContrabassSusVB`, `SusNV`, `-Quiet`, `Spic`, `Pizz`, `Trem`: mapeado C1–C4, samples reales F#1–B3 | `Basses …`: C1–C4 (24–60), Col Legno hasta A3; `Bass Solo …` hasta G4 |

**[aplicar]** Hay un hueco que el programa debe conocer: **los violines de sección de VSCO no pasan de D6 (86)**. Para melodías altas (E6–C7) en violines usa SSO `1st Violins Sustain`.

**[aplicar]** Spiccato solo existe en VSCO (secciones) y en los violines solistas de SSO. Para ostinatos de sección en SSO, usa `Staccato` (2 round-robins). Marcato (ataque acentuado y nota sostenida) solo existe en SSO.

### 1.2 Maderas

| Instrumento | Total (sonando) | Cómodo | Expresivo / carácter | Transposición | Sample (confirmado) |
|---|---|---|---|---|---|
| Flautín | D5 (74) – C8 (108) | G5–G7 | Agudo: penetrante, militar, "chispa" sobre el tutti | Suena 8ª arriba de lo escrito | SSO `Piccolo Solo`: C5–G7 (72–103). VSCO `PiccoloSus/Stac`: mapeado G4–G6 (67–91), **una 8ª más grave que el real: verificar de oído** (inferido) |
| Flauta | C4 (60) – C7 (96) | G4–G6 (67–91) | Grave C4–G4: aireado, íntimo, **muy débil** (se tapa con nada). Agudo C6+: brillante | No | VSCO `FluteSusNV`, `SusVib`, `ExpVib`, `Stac`: C4–C7. SSO `Flute Solo 1/2`, `Flutes`: C4–C7 |
| Oboe | Bb3 (58) – A6 (93); práctico F6 (89) | E4–D6 (64–86) | G4–C6 (67–84): el registro "pastoral" y lastimero; corta a través de las cuerdas | No | VSCO `OboeSusVib`, `SusNV`, `Stac`: Bb3–F6. SSO `Oboe Solo` (hasta D#6), `Oboes` (hasta G6) |
| Corno inglés | E3 (52) – C6 (84) | A3–A5 | Melancolía, soledad | Suena 5ª J abajo | SSO `Cor Anglais Solo`: F3–F5 |
| Clarinete (Sib) | D3 (50) – Bb6 (94); práctico G6 | D3–C6 | Chalumeau D3–F#4: oscuro, cálido. Garganta G4–Bb4: pálido. Clarín B4–C6: claro, cantabile | Suena 2ª M abajo | VSCO `ClarinetSus`, `Stac`: D3–F#6. SSO `Clarinet Solo` (D3–D6), `Clarinets` (hasta F6) |
| Clarinete bajo | Bb1 (34) – G5 | D2–D4 | Grave aterciopelado, misterioso | Suena 9ª M abajo (en clave de sol) | SSO: D2–D5 |
| Fagot | Bb1 (34) – E5 (76) | Bb1–G4 | Tenor G3–D4 (55–62): quejumbroso. Grave: cómico en staccato, solemne en largo | No | VSCO `BassoonSus`, `Vib`, `Stac`: Bb1–D#5. SSO `Bassoon Solo`, `Bassoons` |
| Contrafagot | Bb0 (22) – Bb3 (58) | Bb0–F3 | Fundamento grave sin el ataque blando del contrabajo | Suena 8ª abajo | SSO: Bb0–Bb3 |

Dinámica por registro **(inferido, consenso de tratados)**:
- La flauta es la inversa del oboe: **flauta fuerte arriba y débil abajo**; **oboe y fagot difíciles de tocar suave en el extremo grave**.
- El clarinete es la madera con el rango dinámico más amplio: puede salir de la nada (*niente*) en el chalumeau.

### 1.3 Metales

| Instrumento | Total (sonando) | Cómodo | Expresivo / carácter | Transposición | Sample (confirmado) |
|---|---|---|---|---|---|
| Trompa (Fa) | B1 (35) – F5 (77) | F2–C5 (41–72) | C3–C5: el centro noble, mezcla con todo. F4–F5 (65–77): heroico, "llamada". Bajo F2: grueso y opaco | Suena 5ª J abajo | VSCO `FHornSus` (6 capas), `Stac`, `Mute`: A1–F5. SSO `Horn Solo`, `Horns` (Sustain, Marcato, Staccato): E2–F5 |
| Trompeta (Sib/Do) | E3 (52) – C6 (84); D6 con buen solista | G3–G5 (55–79) | C5–C6: brillo, fanfarria. Grave E3–C4: velado, poco útil | Sib: suena 2ª M abajo | VSCO `TrumpetSus`, `SusVib`, `Stac`, sordinas `StraightMute`/`HarmonMute`: E3–C6. SSO `Trumpet Solo`, `Trumpets`: E3–E6 |
| Trombón tenor | E2 (40) – F5 (77); práctico Bb4 (70) | A2–F4 (45–65) | F3–F4: canto noble y solemne. Grave: amenaza | No | VSCO `TromboneSus`, `Vib`, `Stac`: Bb1–F4. SSO `Trombones`: E2–F5; `Tenor Trombone Solo`: E2–B4 |
| Trombón bajo | Bb1 (34) / pedales hasta C1 – Bb4 | Bb1–C4 | Fundamento metálico del "braam" | No | SSO `Bass Trombone Solo`: E1–G4 |
| Tuba | D1 (26) – F4 (65) | F1–F3 (29–53) | Bb1–Bb2: fundamento de todo el metal | No | VSCO `TubaSus`, `Stac` (4 round-robins): F1–D4. SSO `Tuba`: E1–D4 |

Dinámica por registro **(inferido)**:
- Los metales **ganan potencia y brillo al subir**.
- Trompa y trompeta en su extremo agudo solo suenan bien de *mf* hacia arriba.
- La trompa en *pp* grave casi no se oye.

**[aplicar]** Las notas de esfuerzo (trompa > E5, trompeta > A5, trombón > F4) se programan con velocidad ≥ 90. Un agudo suave suena falso.

### 1.4 Teclados, arpa, percusión afinada

| Instrumento | Total | Cómodo | Notas | Sample (confirmado) |
|---|---|---|---|---|
| Arpa | Cb1 (23) – G#7 (104) | C2–C7 | Siete pedales: **cada nota tiene una sola alteración a la vez** → escribe arpegios y glissandos **diatónicos**. Lo más resonante: C3–C6. Graves, campanas; agudos, cristal | VSCO `Harp`: E1–F7, **1 capa de velocidad**. SSO `Concert Harp`: C2–C7 |
| Piano | A0 (21) – C8 (108) | C2–C7 | Documental: corcheas en C4–C6 con la mano izquierda en octavas abiertas | VSCO `UprightPiano` (A0–C8, 3 capas) y `VSUpright1`. SSO `Grand Piano` (Splendid Grand, dominio público según su README, 5 capas por velocidad) |
| Celesta | C4 – C8 | C5–C7 | Magia, infancia | SSO `Celeste`: C4–C8 |
| Glockenspiel | G5 – C8 real (escrito 2 8as abajo) | — | Brillo, humor, "polvo de hadas". Dobla la melodía de flauta o violín 1–2 8as arriba | VSCO `Glockenspiel`: mapeado G4–C7. SSO `Glockenspiel`: C3–C6 (**ambos mapeados por debajo de la altura real**: el glock suena 2 8as sobre lo escrito; en estos `.sfz` la tecla sería la nota escrita. Verificar de oído, inferido) |
| Xilófono, marimba, vibráfono | — | — | Xilo: seco, cómico. Marimba: cálida, ostinatos suaves | VSCO `Xylophone` G3–C7, `Marimba` F2–C7. SSO `Xylophone`, `Marimba Hits/Rolls`, `Vibraphone` |
| Campanas tubulares | C4 – F5 | — | Solemnidad, hora, funeral, victoria | VSCO `TubularBells` C4–G5. SSO `Chimes` C3–C6 |
| Órgano | C2 – C7 (manual), pedal | — | Sublime, sacro, "Interstellar" | VSCO `OrganLoud/Quiet` (+ `Pedal`). SSO `Organ/` (registros sueltos y combinaciones) |

### 1.5 Timbales y coro

**Timbales.** Cuatro tambores; cada uno cubre ~una 5ª (inferido, Adler/Blatter):
- 32": D2–A2 (38–45)
- 29": F2–C3 (41–48)
- 26": Bb2–F3 (46–53)
- 23": D3–A3 (50–57)

Rango útil D2–A3 (38–57). Lo más resonante es F2–D3.

Samples **(confirmado)**:
- VSCO `Timpani` mapea C2–C4, con samples reales F#2–F#3, 4 capas y 2 RR. `TimpaniRolls` mapea C2–C4, con 2 capas.
- SSO `Percussion/Timpani.sfz` divide el teclado:
  - golpes en **C2–C3 (36–48)**;
  - redobles sostenidos en **C4–C5 (60–72)** = el mismo tambor +24;
  - redobles en crescendo en **C6–C7 (84–96)** = +48.

  Para un redoble de SSO en D2 se envía la tecla 62 (sostenido) o 86 (crescendo).

**Coro** (tesituras de tratado, inferido):

| Voz | Rango | Cómodo |
|---|---|---|
| Soprano | C4–A5 (60–81) | hasta G5 (79) |
| Contralto | G3–D5 (55–74) | — |
| Tenor | C3–G4 (48–67) | — |
| Bajo | E2–D4 (40–62) | — |

SSO `Large Chorus` / `Mixed Chorus` va de G2 a C6 (43–84), con 24 muestras masculinas (graves) y 18 femeninas (desde ~A4). Es una sola vocal sostenida, sin texto, y la versión Notation usa samples con loop (confirmado por nombres de archivo; la vocal exacta, inferida "ah"). Cada muestra dura ~8.8 s.

---

## 2. Voicing y distribución de acordes

### 2.1 La serie armónica como plantilla

Una nota grave produce armónicos en este orden: 8ª, 5ª, 4ª, 3ª mayor, 3ª menor, 3ª menor… Los intervalos se van cerrando hacia arriba. La orquesta "suena" cuando el acorde imita esa forma: **intervalos abiertos abajo (8ª, 5ª), cerrados arriba (3ª, 2ª)**. Rimsky-Korsakov lo formula así en *Principios de orquestación*, cap. III: distribuir según la serie natural, y que el bajo rara vez quede a más de una 8ª de la voz de arriba **(confirmado)**.

**[aplicar]** Plantilla de acorde mayor en Re (de abajo arriba), a partir de la serie:

| Capa | Notas (MIDI) | Intervalo |
|---|---|---|
| Fundamental | D2 (38) | — |
| Octava | D3 (50) | 8ª |
| Quinta | A3 (57) | 5ª |
| Octava | D4 (62) | 4ª |
| Tercera | F#4 (66) | 3ª M |
| Quinta | A4 (69) | 3ª m |
| Octava | D5 (74) | 4ª |

La tercera **no aparece hasta la cuarta octava**: si se la mete abajo (F#2, F#3), el acorde se embarra.

### 2.2 Límites de intervalo grave (low interval limits)

Por debajo de cierta altura, dos notas juntas producen batimientos y suenan turbias. La regla: **la nota inferior del intervalo no debe estar por debajo del límite**.

Fuente: tabla de Sweetwater (que llama C3 al Do central; aquí ya convertida a C4 = 60) para los cinco primeros intervalos **(confirmado)**; el resto según la tabla de uso común en arreglo (Berklee), con variantes de ±1 semitono entre autores **(inferido)**. Robin Hoffmann agrega dos matices: hay que asumir que la fundamental está presente aunque no esté en el bajo, y las voces suaves (cuerdas) toleran ir más abajo que las fuertes (metales) **(confirmado)**.

| Intervalo | Semitonos | Nota inferior mínima | MIDI |
|---|---|---|---|
| 2ª menor | 1 | E3 | 52 |
| 2ª mayor | 2 | Eb3 | 51 |
| 3ª menor | 3 | C3 | 48 |
| 3ª mayor | 4 | Bb2 (algunas tablas B2) | 46 |
| 4ª justa | 5 | A2 | 45 |
| Tritono | 6 | B2 | 47 |
| 5ª justa | 7 | Bb1 | 34 |
| 6ª menor | 8 | G2 | 43 |
| 6ª mayor | 9 | F2 | 41 |
| 7ª menor | 10 | F2 | 41 |
| 7ª mayor | 11 | F2 | 41 |
| 9ª menor | 13 | E2 | 40 |
| 9ª mayor | 14 | Eb2 | 39 |
| 10ª menor | 15 | G1 | 31 |
| 10ª mayor | 16 | Bb1 | 34 |
| Octava | 12 | sin límite práctico | — |

**[aplicar]**
- **Validador:** para cada par de voces simultáneas con la inferior por debajo de C4, si `lower < LIL[intervalo]`, se marca un error.
- **Corrección automática**, en este orden:
  1. subir la voz superior una octava (convierte 3ª en 10ª);
  2. si no, subir ambas;
  3. si no, quitar la voz.
- **Con metales**, suma 2 semitonos al límite (inferido, siguiendo el matiz de Hoffmann).

### 2.3 Duplicaciones

Reglas de Rimsky-Korsakov (cap. III, **confirmado**):
- La mayoría de la armonía es a 4 partes; las voces extra suelen ser **duplicaciones a la 8ª de las voces superiores**.
- El bajo se dobla solo hacia abajo.
- **No dupliques la nota del bajo de una inversión de dominante o de un acorde de séptima en las voces altas.**
- **Evita huecos en el medio**, sobre todo en *forte*.

Prioridades para el programa **(inferido, armonía tradicional + práctica de cine)**:
1. **Fundamental:** dóblala libremente (bajo, octavas).
2. **Quinta:** la segunda más doblable. En registro grave, la quinta es la que da "poder" (§2.5).
3. **Tercera:** **una sola vez**, en el registro medio o agudo (≥ C4). En un acorde mayor en *ff* con metales, una tercera doblada en trompetas suena estridente.
4. **Sensible** (7º grado en dominante): **nunca doblada**, porque las dos voces querrían resolver a la tónica y producen octavas paralelas.
5. **Séptima y novena:** una vez, y en una sola familia (p. ej. solo en violas).

En cine se suele **omitir la tercera en el registro grave y medio** y dejarla solo arriba (o en ninguna parte: "power chord"). Eso permite la ambigüedad mayor/menor típica de Zimmer **(inferido)**.

### 2.4 Voicings de cuerdas típicos de cine

Todos **(inferido, práctica común; Rimsky-Korsakov confirma la base: violines I+II en 8as para melodías agudas, chelos+bajos en 8as en el grave)**.

| Voicing | Distribución (Re menor) | Uso |
|---|---|---|
| **Pad "abierto" 5 partes** | Cb D2 (38) · Vc D3 (50)+A3 (57) div. · Va F4 (65) · Vn2 A4 (69) · Vn1 D5 (74) | Cama bajo voz, documental |
| **Melodía en 8as** | Vn1 melodía en 5ª octava (72–86) · Vn2 la misma 8ª abajo · Va+Vc relleno · Cb raíz | Clímax lírico; la melodía corta todo |
| **Chelos + contrabajos a la 8ª** | Vc D3 / Cb D2 (suena D2+D3; el bajo escrito suena 8ª abajo) | Bajo de cualquier textura épica |
| **Divisi agudo "etéreo"** | Vn1 div. a 3 en A5-D6-F6, Vn2 div. en D5-A5, sin graves | Asombro, espacio, suspensión |
| **Cuerdas "bajas" oscuras** | Va C3–G3 + Vc C2–G2 en 5as, sin violines | Amenaza, documental grave |

**[aplicar]** Divisi con samples de sección significa **notas simultáneas en el mismo instrumento**. Una sección dividida suena con la mitad de músicos. Al hacer divisi, baja ~3 dB cada nota respecto a la sección en unísono (inferido: la mitad de músicos ≈ −3 dB). El sample, en cambio, ya es la sección completa: dos notas en `ViolinEnsSusVib` suenan como **dos secciones** (más densidad, no la misma).

### 2.5 Voicings de metales

- **Posición cerrada:** la guía de Beat Kitchen recomienda voces vecinas a 3ª o 2ª, con un ámbito total de ~octava y media; los voicings abiertos de cuerdas suenan desconectados en metales **(confirmado)**. Rimsky-Korsakov también pide metales en posición cerrada, sin intervalos vacíos **(confirmado)**.
- **Trompas a 4:** acorde cerrado en C3–C5. En los pasajes fuertes, las trompas 1 y 3 en una nota y las 2 y 4 en otra; las cuatro en unísono solo en lo más fuerte **(confirmado, guía de youngcomposers)**.
- **Trompas en 4as y 5as** (sonido "abierto", americano, Copland/Williams): Re-Sol-Do-Fa o Re-La-Re-La en F3–D5 **(inferido)**.
- **Trombones + tuba:** el fundamento. La tuba dobla al trombón bajo una 8ª abajo **(confirmado, Beat Kitchen)**. Por debajo de A2 solo 8as y 5as (§2.2).

**Power chord orquestal (inferido, lenguaje trailer).** Fundamental + 5ª + 8ª, **sin tercera**, apilado en 8as:

| Capa | Notas |
|---|---|
| Tuba / Cb / contrafagot | D1–D2 (26–38) |
| Trombones | D2-A2-D3 (38-45-50) |
| Trompas | D3-A3-D4 (50-57-62), o unísono en D4 |
| Trompetas | A4-D5 (69-74) |
| Cuerdas | las mismas 5as y 8as |
| Tercera (opcional) | solo en violines o trompeta 1, ≥ F4 |

---

## 3. Conducción de voces

### 3.1 Reglas útiles (y cuándo romperlas)

**[aplicar]** Reglas para pads y acordes que el programa encadena (tradición coral, inferido; Rimsky-Korsakov insiste en que muchos problemas de orquestación vienen de una mala conducción de partes, confirmado):

1. **Nota común se mantiene** en la misma voz (y no se re-ataca: la nota continúa).
2. **Movimiento mínimo:** cada voz va a la nota más cercana del acorde siguiente (máx. 2 semitonos ideal, ≤ 5 aceptable en voces internas).
3. **Movimiento contrario** entre el bajo y la voz superior siempre que se pueda.
4. **Sin cruces** entre secciones vecinas (las violas no pasan sobre los violines II).
5. **Distancia entre voces vecinas** ≤ 8ª en las tres voces superiores; el bajo puede estar a 12ª de la siguiente.
6. **Saltos melódicos:** después de un salto ≥ 6ª, vuelve por grado en la dirección contraria.
7. **Quintas y octavas paralelas:**
   - **Evítalas** entre voces independientes en texturas transparentes: cuarteto, coral, pad pp bajo voz.
   - **Permitidas** cuando son **doblajes** (octavas de color: Vn1/Vn2, Vc/Cb) y en el lenguaje de cine: power chords en paralelo, metales épicos en 5as paralelas, planing.

   En la práctica de cine se usan sin problema; lo que delata a un aficionado es la **octava paralela "accidental" entre el bajo y la melodía** en un pasaje a 4 voces (inferido).

### 3.2 Algoritmo para pads de cuerdas que se mueven suave

**[aplicar]** (inferido):
```
voces = [Cb, Vc, Va, Vn2, Vn1]
para cada acorde nuevo:
    bajo = raíz (o la nota del bajo pedida) en Cb (28–50) y Vc a la 8ª (o la 5ª si el bajo < D2)
    para Va, Vn2, Vn1:
        candidatas = notas del acorde dentro del rango cómodo de la sección
        elegir la combinación que minimiza Σ|nota_nueva − nota_anterior|
        con restricciones: sin cruces, tercera presente 1 vez, LIL (§2.2) válido,
        sin 5as/8as paralelas entre voces externas (Cb–Vn1)
    si una voz conserva su nota → extiende la nota (no la re-ataca)
```
- Cambios de acorde **en el tiempo 1**, o anticipados una corchea en el estilo épico.
- Duración mínima de un acorde de pad: 2 s. Menos que eso, el ataque lento de las sustain (SSO `ampeg_attack` 0.3 s) no alcanza a sonar.

### 3.3 Progresiones de cine (en Re menor, para el programa)

Inferido, lenguaje armónico de cine moderno:

| Nombre | Acordes | Efecto |
|---|---|---|
| "Épica" (i–VI–III–VII) | Dm – Bb – F – C | Épica, el "Pirates/Zimmer" |
| "Esperanza" (VI–VII–i) | Bb – C – Dm | Subida |
| "Mediante cromática" | Dm → Bm, o D → F | Asombro, misterio (Williams) |
| "Lamento" | Dm – Dm/C – Bm7b5 (o Gm/Bb) – A | Tristeza; bajo descendente por grado |
| "Pedal dramático" | Dm – Eb/D – Dm – C#dim/D sobre D pedal | Tensión (§5.4) |
| "Picardía" | final en D mayor | Resolución luminosa |

### 3.4 Legato con nuestro sampler

Como los legato de SSO no funcionan (§0), **[aplicar]**:
- Melodía con Sustain: cada nota termina **40 ms después** de que empieza la siguiente.
- Velocidad de la siguiente nota **8–12 puntos menor** si es ligada, para que el ataque no se marque.
- Usa `-Quiet` (VSCO) o la capa suave (vel < 63) para melodías *p*: tiene ataques más blandos.

---

## 4. Doblajes, colores y balance

### 4.1 Doblajes clásicos

Fuentes: Rimsky-Korsakov (cap. I–II) y Garritan (*Principles of Orchestration*, lección 4) **(confirmado)**; Beat Kitchen; el resto, inferido.

| Combinación | Cómo | Resultado | Fuente |
|---|---|---|---|
| Violines I + II al unísono | igual nota | Más potencia y riqueza, sin cambio de color | Garritan (confirmado) |
| Violines I + II en 8as | Vn2 una 8ª abajo | Refuerza melodías muy agudas, que solas suenan delgadas | Rimsky (confirmado) |
| Violas + chelos al unísono | — | Rico, domina el color del chelo | Garritan (confirmado) |
| Violines + chelos (a 2 8as) | — | Melodía de cine "gran canción" | Inferido |
| Chelos + contrabajos en 8as | Cb 8ª abajo | El bajo estándar | Rimsky, Garritan (confirmado) |
| Flauta + violín 8ª arriba | Fl = Vn1 + 12 | Brillo y aire sobre la melodía | Inferido (práctica estándar) |
| Oboe + violines unísono | — | Agrega "nariz", definición | Inferido |
| Clarinete + violas o chelos | — | Redondea, calienta | Rimsky: Va + Vc + un clarinete (confirmado) |
| Fagot + chelos / contrabajos | unísono con Vc o con Cb | Define el ataque del grave | Rimsky: Vc + Cb + un fagot (confirmado) |
| Fagot + trompa | — | Se funden: sus registros medios se parecen | Rimsky (confirmado) |
| Trompas + chelos unísono (+ violas) | melodía en C3–C5 | El "unísono épico" de cine | Inferido (práctica Zimmer/Williams) |
| Tuba 8ª abajo del trombón bajo | — | Peso | Beat Kitchen (confirmado) |
| Trompeta 8ª arriba de trompas | — | Brillo heroico | Beat Kitchen (confirmado) |
| Glockenspiel + flauta / violín 1–2 8as arriba | — | Destello, ligereza | Inferido |
| Arpa + pizzicato | mismas notas | Ataque más definido y largo | Inferido |
| Piano grave + contrabajo pizz + timbal | — | Golpe de trailer "pesado" | Inferido |

Rimsky-Korsakov también observa que **una sola madera añadida a una sección de cuerdas completa la engorda y pierde su propio color**, y que cuerdas y metales rara vez se funden: se usan en contraste **(confirmado)**. Alan Belkin advierte que el exceso de unísonos suena gris, y que las 8as dan más transparencia **(confirmado)**.

### 4.2 Balance (cuántos equivalen a cuántos)

Rimsky-Korsakov, cap. I **(confirmado)**:
- En *forte*: **1 trompeta = 1 trombón = 1 tuba = 2 trompas**.
- En *forte*: **1 trompa = 2 clarinetes = 2 oboes = 2 flautas = 2 fagotes**.
- En *piano*, todas las maderas y metales están aproximadamente equilibrados.
- Una sección completa de cuerdas (p. ej. todos los violines I) equivale a **1 instrumento de viento en *piano*** y a **2 en *forte***.
- Por eso: dale a las trompas **un grado más de dinámica** que al resto de los metales.

Beat Kitchen agrega que las trompetas superan a los trombones con la misma indicación, y que las trompas necesitan una dinámica al menos igual a la de los trombones, probablemente un grado más **(confirmado)**.

**[aplicar]** Traducido a velocidades MIDI y ganancia (inferido, punto de partida; ajusta con mediciones):
- Escala de dinámicas (velocidades): *pp* 30 · *p* 45 · *mp* 60 · *mf* 75 · *f* 95 · *ff* 112 · *fff* 127.
- Las trompas tocan **+15 de velocidad** respecto a trombones y trompetas en el mismo pasaje.
- Una melodía de maderas sobre cuerdas en *forte* necesita 2 maderas al unísono o +4 dB.
- En samples todo está normalizado: **el balance real lo da la ganancia de mezcla, no el sample**. Calibra cada patch (§8.3).

### 4.3 Orquestación por intensidad (escalera pp → ff)

Rimsky-Korsakov describe el crescendo orquestal como **sumar instrumentos**, y el diminuendo como quitarlos (cap. IV, confirmado). Escalera **(inferido, práctica de cine)**:

| Nivel | Dinámica | Capas activas |
|---|---|---|
| 1 | *pp* | Cuerdas `-Quiet` o trémolo *pp*: pad de 3–4 notas en registro medio; o piano solo |
| 2 | *p* | + contrabajo (pedal) + 1 madera (clarinete o flauta grave) con línea |
| 3 | *mp* | + pulso: ostinato de violas/chelos en spiccato o pizz; arpa |
| 4 | *mf* | + 2 trompas (sostenidas, posición cerrada); melodía en chelos o violines |
| 5 | *f* | + 4 trompas, trombones sostenidos; violines en 8as; timbales en tiempos fuertes |
| 6 | *ff* | + trompetas, tuba, platillos, bombo; maderas agudas doblando a los violines (Fl/Pic 8ª arriba) |
| 7 | *fff* | + coro, órgano o timbal redoblando; todo el metal en power chord; percusión en semicorcheas |

**[aplicar]** Los cambios de nivel van en el **"1" de una frase** (cada 4 u 8 compases). Nunca subas dos niveles de golpe, salvo en un *subito* buscado (impacto). Para un *subito piano* después de un *ff*, quédate en el nivel 1–2 (ver §6.4).

### 4.4 Receta: crescendo orquestal de 8 compases (Re menor, 4/4, ~90–124 BPM)

Inferido, construcción típica de cine/trailer:

| Compás | Cuerdas | Vientos | Percusión | Armonía |
|---|---|---|---|---|
| 1–2 | Vc+Cb pedal D2/D3 en semicorcheas spiccato, vel 50; Va trémolo A3 vel 40 | — | — | Dm |
| 3–4 | + Vn2 corcheas D4–F4; spiccato vel 60→70 | + 2 trompas D3+A3 sostenidas, vel 60 | Timbal D2 en el tiempo 1 de cada compás | Dm – Bb/D |
| 5–6 | + Vn1 trémolo A4→D5; todo vel 75→90 | 4 trompas unísono con chelos en un motivo de 2 notas; trombones D3-A3 | Timbal en corcheas los tiempos 3–4; redoble de platillo (VSCO 47/48/50) arrancando en el 5 | Bb – C |
| 7 | Vn1/Vn2 en 8as subiendo por escala (D5→D6); vel 100 | + trompetas A4-D5; tuba D2 | Redoble de timbal (SSO 62 o VSCO roll) crescendo; redoble de redoblante | C (o A, dominante) |
| 8 (tiempo 4) | silencio o corte (0.3–0.5 s, ver `ORQUESTA.md` §9) | — | — | — |
| **1 siguiente** | Tutti power chord D | Todo el metal | Bombo + plato *crash* + timbal D2 *ff* | **Dm/D** |

**[aplicar]** Curva de velocidad: lineal de 50 a 110 a lo largo de los 7 compases, con una meseta de +5 en el tiempo 1 de cada compás. Los platillos con roll arrancan 1–2 compases antes del clímax, de modo que su pico caiga **exactamente** en el downbeat (mide la duración de la muestra: VSCO 47 = corto, 48 = medio, 50 = largo; alinea el **final** de la muestra con el downbeat).

---

## 5. Texturas típicas de cine con receta

Notación: `instr: notas (MIDI) · articulación · ritmo · velocidad`. Tonalidad de ejemplo: Re menor, la del demo `projects/musica/orquesta/demo_cuerdas.py`. Todas inferidas como recetas de práctica común, salvo lo indicado.

### 5.1 Motor: ostinato de cuerdas + pedal + pads de metales

- **Chelos** (`CelloEnsSpic`): D3 D3 A2 D3 | D3 D3 F3 D3 (50,50,45,50 | 50,50,53,50) · spiccato · semicorcheas · acento 3+3+2 (vel 85/60/60/85/60/60/85/60).
- **Violas** (`ViolaEnsSpic`): la misma figura una 8ª arriba, o en 3ª (F3–A3), vel −10.
- **Contrabajos** (`ContrabassSusVB`): D2 (38) sostenida, re-atacada cada 2 compases (las muestras duran ~10 s).
- **Trompas** (`FHornSus`): pad cerrado D3-F3-A3 (50-53-57), vel 55, cambia cada 2–4 compases siguiendo §3.2.
- **Opcional:** violines I trémolo A5 (81) *pp*, "aire".

### 5.2 "Zimmer épico"

- **Chelos + contrabajos:** ostinato de corcheas en octavas, D2/D3, con acentos sincopados, vel 95–110 (`CelloEnsSpic` + `ContrabassSpic`).
- **Trompas unísono** (4 = una nota, SSO `Horns Sustain` Notation o `FHornSus` a vel 110): un motivo de 2–4 notas en D3–D4 (50–62). Doblado por chelos (`CelloEnsSusVib`) y trombones una 8ª abajo (D2–D3).
- **Armonía:** i–VI–III–VII (§3.3) con power chords (§2.5), sin tercera abajo.
- **Percusión:** no hay taikos en estas librerías.
  - **Timbales** (VSCO `Timpani`): D2 y A2 en un patrón 1 · 2+ · 3 · 4a (corchea con puntillo).
  - **Bombo:** VSCO GM 36, en 1 y 3.
  - **Crash** (VSCO 49 o SSO `Cymbals & Tamtam` G3 = 55, piatti) solo en el inicio de las secciones.
  - **"Taiko" de reemplazo** (inferido): bombo VSCO 36 + timbal D2 + piano A0–D1 (`UprightPiano`) a vel 120, juntos, con reverb larga.
- **Arriba:** violines en trémolo o en 8as con el tema solo en la última sección.

### 5.3 "Inspiración documental"

- **Piano** (SSO `Grand Piano` o `UprightPiano`): corcheas arpegiadas en la mano derecha, en el registro C4–C6 (60–84). Patrón 1-5-8-10 o 1-5-9-10 del acorde (p. ej. Bb: Bb3-F4-C5-D5). Vel 55–70 con ±6 aleatorio. La mano izquierda en 8ª o 5ª, en el tiempo 1 (Bb1+Bb2 o Bb2+F3).
- **Cuerdas sostenidas** (`ViolinEnsSusVib-Quiet`, `ViolaEnsSusVib-Quiet`, `CelloEnsSusVib-Quiet`): pad de §3.2 en *p* (vel 40–55), entrando **8 compases después** del piano.
- **Progresión:** I–V–vi–IV en mayor (Bb–F–Gm–Eb), o VI–VII–i.
- **Clímax:** chelos con la melodía en A3–A4, después violines en 8as + glockenspiel 2 8as arriba en las notas largas.
- **Tempo:** 80–100 BPM, o 124 en half-time.

### 5.4 Tensión

- **Trémolo sul ponticello:** no existe como muestra en estas librerías. Aproximación (inferido): `ViolinEnsTrem`/SSO `Tremolo` + EQ con pasa-altos ~800 Hz y realce de 3–6 kHz + vel baja. O SSO `Harmonics` en trémolo manual (re-ataques de semicorcheas).
- **Clusters:** violines div. en 2ªs menores en C5–F5 (72-73-74-75), violas en Ab3-A3-Bb3. **Respeta el LIL**: clusters de 2ª solo ≥ E3 (52).
- **Pedal disonante:** contrabajos D2 (38) sostenido + chelos o violas en **Eb4 (63)**. La 9ª menor directa (D2–Eb3) viola el LIL (m9 exige ≥ E2), así que el Eb sube una 8ª más. Encima, acordes que cambian: Dm – Eb – Dm – C#°.
- **Col legno** (SSO `Col Legno`): tic-tac en corcheas.
- **Contrabajo** `ContrabassPizz` D1–D2 cada 2 tiempos.
- **Metales:** trompas con sordina (VSCO `FHornMute`) *pp* en 2ª menor (D4–Eb4).
- **Tam-tam:** SSO A3–C4 (57–60) o gong VSCO 46; scrape 42 para efecto.

### 5.5 Humor / ligereza

- **Pizzicato:** violines (`ViolinEnsPizz`) en corcheas saltando D4-A4-F4-A4, chelos pizz en tiempos 1 y 3 (D3, A2). Vel 70–85. Tempo 110–130.
- **Staccato de maderas:** fagot (`BassoonStac`) en el grave (D2–D3) para lo "torpe"; clarinete (`ClarinetStac`) y flauta (`FluteStac`) en C5–C6 para lo "ágil". Oboe staccato para lo "pícaro".
- **Glockenspiel/xilófono:** en los finales de frase, 1–2 notas.
- **Armonía:** mayor, con cromatismo en paso; dominantes secundarias.

### 5.6 Tristeza / emoción

- **Melodía en chelo solo** (SSO `Cello Solo Sustain`, Notation) en A3–A4 (57–69), o violines (sección) en G4–D5 (67–74), con la técnica de legato de §3.4.
- **Acompañamiento:** pad de cuerdas `-Quiet` en *pp*, sin contrabajos al principio (más frágil), o con Cb en pizz suave.
- **Evita las trompas** en *f*; se permite una trompa sola *p* contestando (F3–C4).
- **Ritmo armónico lento:** 1 acorde cada 1–2 compases; suspensiones 4-3 y 9-8 en violas.
- **Final:** retira capas una a una (Rimsky: "cuando las voces convergen, quita las internas", confirmado). Último acorde en violines div. agudos *ppp*.

---

## 6. Percusión orquestal

### 6.1 Timbales

- **Afinación (inferido, práctica clásica):** tónica y dominante. En Re: **D2 (38) y A2 (45)** (la dominante va arriba: A1 está fuera de rango). Con un tercer tambor, F2 o C3 (relativo mayor, VII). Cambia de afinación solo en pasajes sin timbal (≥ 2 compases).
- **Golpes:** en los tiempos fuertes, en las anacrusas a clímax y doblando el ritmo del bajo. Un golpe de timbal + contrabajo pizz + bombo = el "boom" de trailer.
- **Redobles:**
  - VSCO `TimpaniRolls` (36–60, 2 capas).
  - SSO: tecla +24 = redoble sostenido; tecla +48 = redoble con crescendo incorporado (confirmado). El crescendo SSO dura lo que la muestra: **alinea su final al downbeat**.
- **Dinámica:** VSCO `Timpani` tiene 4 capas de velocidad (confirmado); úsalas (vel 40 / 70 / 95 / 120). En SSO siempre suena el golpe *f* (§0).
- **[aplicar]** No escribas golpes de timbal más rápidos que semicorcheas a 124 BPM (0.12 s) sobre la misma nota: la cola se acumula y embarra el grave. Alterna D2/A2.

### 6.2 Bombo, platillos, otros (mapas de teclas, confirmado)

VSCO `GM-StylePerc.sfz`:

| Tecla | Sonido | Uso |
|---|---|---|
| 32–35 | Bombo frotado ("rub") | Ruido sordo, tensión |
| 36 | Bombo golpe | Impactos |
| 37–41 | Redoblante: toques, golpes, redobles | Marcha, crescendo (39/41 = rolls) |
| 42 | Gong raspado | Efecto |
| 46 | Gong golpe | Final, revelación |
| 47 / 48 / 50 | Platillo suspendido crescendo corto / medio / largo | Swell hacia el clímax |
| 49 | Crash | Clímax |
| 51 / 59 | Platillo suspendido golpe (baqueta suave / de madera) | Acento ligero |
| 53–55 | Pandereta (sacudir, golpe, redoble) | Fiesta, brillo |
| 67 / 68 | Yunque, freno de auto | Golpe metálico, industria |
| 69–72 | Matraca, güiro | Humor |
| 76 / 77 | Log drum agudo / grave | Pulso de madera |
| 78–81 | Triángulo | Brillo |
| 101–104 | Platillo con arco | Tensión etérea |

SSO `Percussion/`:
- `Bass Drum & Snare.sfz`: bombo C3 (48), redoblante C#3 (49), redoble D3 (50).
- `Cymbals & Tamtam.sfz`:
  - redoble de platillo *f*/*mf*/*p* C3/D3/E3 (48/50/52) y otro redoble en F3 (53);
  - **piatti (choque de platos) G3 (55)**;
  - tam-tam A3/B3/C4 (57/59/60).
- `All Unpitched Percussion.sfz` reúne todo en otras teclas (bombo D2 = 38, etc.).

### 6.3 Uso en trailers

Inferido; ver también `ORQUESTA.md` §2:
- **Swell + crash:** redoble de platillo que crece 1–2 compases y **termina** en el downbeat, con crash + bombo + timbal.
- **Golpe de clímax:** piatti/crash + bombo + timbal (tónica) + piano grave + contrabajo pizz, todos en el mismo instante; luego 0.5–1 s de cola con reverb.
- **Pulso de acción:** bombo en negras + timbal en corcheas con acentos 3+3+2 + redoblante en semicorcheas en la última frase.
- **Menos es más:** un crash cada sección (8–16 compases), no cada compás.

---

## 7. Errores típicos de orquestación con samples y cómo evitarlos

Inferidos de la práctica, salvo lo indicado.

| Error | Síntoma | Regla para el programa |
|---|---|---|
| **Barro en los graves** | Acordes cerrados bajo C3; terceras en Vc/Cb | Validar LIL (§2.2); bajo C3 solo 8as y 5as. Goss: una nota grave resonante de contrabajo refuerza armónicos y puede ayudar o estorbar, sobre todo una cuerda al aire tocada un poco fuerte (confirmado) |
| **Demasiadas capas al unísono** | Sonido gris, fase, volumen sin definición | Máx. 3 instrumentos por línea melódica; preferir 8as (Belkin, confirmado) |
| **Dos samples de sección en la misma nota** | VSCO Vn + SSO Vn al unísono = fase/chorus raro | No duplicar la misma sección de dos librerías en unísono exacto; si se mezclan, a la 8ª o con ±5–10 ms de desfase |
| **Melodía en registro débil** | Flauta grave, viola, trompeta grave tapadas | Melodía solo en el rango "expresivo" de §1; si no, doblar |
| **Articulación incorrecta** | Notas cortas con muestra sustain (ataque lento 0.3 s); notas largas con spiccato que se cortan | Duración < 0.25 s → staccato/spic/pizz; 0.25–0.6 s → staccato SSO o marcato; > 0.6 s → sustain |
| **Ataque lento ignorado** | La melodía suena "tarde" | Adelantar las notas sustain de cuerdas 30–60 ms (inferido; los ataques de SSO son de 0.2–0.3 s) |
| **Velocidad constante** | Sonido de máquina | ±5 de velocidad aleatoria, ±10 ms de timing (humanize; VSL usa valores de humanize por familia, confirmado) y una curva de frase (sube hacia el punto alto, baja al final) |
| **Notas sostenidas más largas que el sample** | La nota se apaga sola | §0.4: VSCO para > 3 s, o re-articular |
| **Fuera de rango** | El sampler estira la muestra (suena a chipmunk o muerto) | Clampear al rango de sample (§8), transponer por octavas |
| **Metales que tapan la voz** | 1–4 kHz saturado | Bajo voz: metales solo en sostenidas *p* o en huecos; trompetas fuera |
| **Percusión en todos los compases** | Fatiga, nada destaca | Crashes cada 8–16 compases; timbal en las frases que crecen |
| **Pads que no respiran** | Muro estático | Cada 4–8 compases cambia algo: una voz interna, una capa, el registro |
| **Coro con palabras inventadas** | — | SSO es una vocal; usar en sostenidas largas, no ritmos rápidos |

---

## 8. Reglas para un programa

### 8.1 Estructura de datos sugerida

Rutas relativas a `tools/samples/`. `vsco/` = `vsco2ce/` (los `.sfz` están en la raíz); `sso/` = `sso/Sonatina Symphonic Orchestra/`.

- `pan`: −1 izquierda … +1 derecha, disposición americana (coherente con `ORQUESTA.md` §7.4).
- `mix_db`: ganancia de partida respecto a las cuerdas = 0 (**inferido**; calibrar con §8.3).
- Rangos en MIDI. `sample` = mapeado en el `.sfz` (confirmado); `total`, `comfy` y `expressive` = tratado (inferido).

```python
VSCO = "tools/samples/vsco2ce/"
SSO  = "tools/samples/sso/Sonatina Symphonic Orchestra/"

INSTRUMENTS = {
  "violins1": {
    "total": (55, 100), "comfy": (55, 88), "expressive": (67, 88), "sample": (55, 96),
    "family": "strings", "pan": -0.45, "mix_db": 0.0,
    "sfz": {
      "sustain":   VSCO + "ViolinEnsSusVib.sfz",          # G3–D6 ¡solo hasta 86!
      "sustain_hi": SSO + "Strings - Notation/1st Violins Sustain.sfz",  # hasta C7
      "sustain_p": VSCO + "ViolinEnsSusVib-Quiet.sfz",
      "spiccato":  VSCO + "ViolinEnsSpic.sfz",
      "staccato":  SSO + "Strings - Notation/1st Violins Staccato.sfz",
      "marcato":   SSO + "Strings - Notation/1st Violins Marcato.sfz",
      "pizz":      VSCO + "ViolinEnsPizz.sfz",
      "tremolo":   VSCO + "ViolinEnsTrem.sfz",
      "col_legno": SSO + "Strings - Notation/1st Violins Col Legno.sfz",
      "harmonics": SSO + "Strings - Notation/1st Violins Harmonics.sfz",
    },
  },
  "violins2": {  # mismas fuentes; SSO tiene sección propia "2nd Violins"
    "total": (55, 100), "comfy": (55, 84), "expressive": (62, 81), "sample": (55, 96),
    "family": "strings", "pan": -0.2, "mix_db": -1.0,
    "sfz": {"sustain": SSO + "Strings - Notation/2nd Violins Sustain.sfz",
            "staccato": SSO + "Strings - Notation/2nd Violins Staccato.sfz",
            "pizz": SSO + "Strings - Notation/2nd Violins Pizzicato.sfz",
            "tremolo": SSO + "Strings - Notation/2nd Violins Tremolo.sfz",
            "spiccato": VSCO + "ViolinEnsSpic.sfz"},
  },
  "violas": {
    "total": (48, 88), "comfy": (48, 72), "expressive": (57, 74), "sample": (48, 86),
    "family": "strings", "pan": 0.15, "mix_db": -1.0,
    "sfz": {"sustain": VSCO + "ViolaEnsSusVib.sfz", "sustain_p": VSCO + "ViolaEnsSusVib-Quiet.sfz",
            "spiccato": VSCO + "ViolaEnsSpic.sfz", "pizz": VSCO + "ViolaEnsPizz.sfz",
            "tremolo": VSCO + "ViolaEnsTrem.sfz",
            "staccato": SSO + "Strings - Notation/Violas Staccato.sfz",
            "marcato": SSO + "Strings - Notation/Violas Marcato.sfz",
            "col_legno": SSO + "Strings - Notation/Violas Col Legno.sfz"},
  },
  "celli": {
    "total": (36, 81), "comfy": (36, 69), "expressive": (57, 69), "sample": (36, 77),
    "family": "strings", "pan": 0.35, "mix_db": 0.0,
    "sfz": {"sustain": VSCO + "CelloEnsSusVib.sfz", "sustain_p": VSCO + "CelloEnsSusVib-Quiet.sfz",
            "spiccato": VSCO + "CelloEnsSpic.sfz", "pizz": VSCO + "CelloEnsPizz.sfz",
            "tremolo": VSCO + "CelloEnsTrem.sfz",
            "staccato": SSO + "Strings - Notation/Celli Staccato.sfz",
            "marcato": SSO + "Strings - Notation/Celli Marcato.sfz",
            "col_legno": SSO + "Strings - Notation/Celli Col Legno.sfz",
            "solo": SSO + "Strings - Notation/Cello Solo Sustain.sfz"},
  },
  "basses": {
    "total": (28, 55), "comfy": (28, 50), "expressive": None, "sample": (24, 60),
    "family": "strings", "pan": 0.0, "mix_db": -2.0, "mono_below_hz": 150,
    "sfz": {"sustain": VSCO + "ContrabassSusVB.sfz", "sustain_nv": VSCO + "ContrabassSusNV.sfz",
            "spiccato": VSCO + "ContrabassSpic.sfz", "pizz": VSCO + "ContrabassPizz.sfz",
            "tremolo": VSCO + "ContrabassTrem.sfz",
            "staccato": SSO + "Strings - Notation/Basses Staccato.sfz",
            "marcato": SSO + "Strings - Notation/Basses Marcato.sfz"},
  },
  "harp":   {"total": (23, 104), "comfy": (36, 96), "sample": (28, 101), "family": "plucked",
             "pan": -0.55, "mix_db": -3.0, "diatonic_only": True,
             "sfz": {"pluck": VSCO + "Harp.sfz", "pluck_alt": SSO + "Concert Harp.sfz"}},
  "piano":  {"total": (21, 108), "comfy": (36, 96), "sample": (21, 108), "family": "keys",
             "pan": -0.1, "mix_db": -2.0,
             "sfz": {"grand": SSO + "Grand Piano/Grand Piano.sfz", "upright": VSCO + "UprightPiano.sfz"}},
  "flute":  {"total": (60, 96), "comfy": (67, 91), "expressive": (72, 91), "sample": (60, 96),
             "family": "woodwinds", "pan": -0.1, "mix_db": -3.0,
             "sfz": {"sustain": VSCO + "FluteSusVib.sfz", "sustain_nv": VSCO + "FluteSusNV.sfz",
                     "staccato": VSCO + "FluteStac.sfz",
                     "section": SSO + "Woodwinds - Notation/Flutes Sustain.sfz"}},
  "piccolo": {"total": (74, 108), "comfy": (79, 103), "sample": (72, 103), "family": "woodwinds",
              "pan": -0.15, "mix_db": -6.0,
              "sfz": {"sustain": SSO + "Woodwinds - Notation/Piccolo Solo Sustain.sfz",
                      "staccato": SSO + "Woodwinds - Notation/Piccolo Solo Staccato.sfz"}},
  "oboe":   {"total": (58, 93), "comfy": (64, 86), "expressive": (67, 84), "sample": (58, 89),
             "family": "woodwinds", "pan": 0.05, "mix_db": -4.0,
             "sfz": {"sustain": VSCO + "OboeSusVib.sfz", "staccato": VSCO + "OboeStac.sfz"}},
  "clarinet": {"total": (50, 94), "comfy": (50, 84), "expressive": (59, 84), "sample": (50, 90),
               "family": "woodwinds", "pan": -0.05, "mix_db": -3.0, "transpose_written": +2,
               "sfz": {"sustain": VSCO + "ClarinetSus.sfz", "staccato": VSCO + "ClarinetStac.sfz"}},
  "bassoon": {"total": (34, 76), "comfy": (34, 67), "expressive": (55, 62), "sample": (34, 75),
              "family": "woodwinds", "pan": 0.1, "mix_db": -3.0,
              "sfz": {"sustain": VSCO + "BassoonSus.sfz", "staccato": VSCO + "BassoonStac.sfz"}},
  "horns":  {"total": (35, 77), "comfy": (41, 72), "expressive": (48, 77), "sample": (33, 77),
             "family": "brass", "pan": -0.25, "mix_db": -2.0, "transpose_written": +7,
             "vel_offset": +15, "lil_extra": 2,
             "sfz": {"sustain": VSCO + "FHornSus.sfz", "staccato": VSCO + "FHornStac.sfz",
                     "muted": VSCO + "FHornMute.sfz",
                     "section": SSO + "Brass - Notation/Horns Sustain.sfz",
                     "marcato": SSO + "Brass - Notation/Horns Marcato.sfz"}},
  "trumpets": {"total": (52, 86), "comfy": (55, 79), "expressive": (67, 84), "sample": (52, 88),
               "family": "brass", "pan": 0.2, "mix_db": -5.0, "transpose_written": +2, "lil_extra": 2,
               "sfz": {"sustain": SSO + "Brass - Notation/Trumpets Sustain.sfz",
                       "marcato": SSO + "Brass - Notation/Trumpets Marcato.sfz",
                       "staccato": SSO + "Brass - Notation/Trumpets Staccato.sfz",
                       "solo": VSCO + "TrumpetSus.sfz",
                       "muted": VSCO + "TrumpetStraightMuteSus.sfz"}},
  "trombones": {"total": (40, 72), "comfy": (45, 65), "expressive": (53, 65), "sample": (40, 77),
                "family": "brass", "pan": 0.35, "mix_db": -4.0, "lil_extra": 2,
                "sfz": {"sustain": SSO + "Brass - Notation/Trombones Sustain.sfz",
                        "marcato": SSO + "Brass - Notation/Trombones Marcato.sfz",
                        "staccato": SSO + "Brass - Notation/Trombones Staccato.sfz",
                        "solo": VSCO + "TromboneSus.sfz",
                        "bass": SSO + "Brass - Notation/Bass Trombone Solo Sustain.sfz"}},
  "tuba":   {"total": (26, 65), "comfy": (29, 53), "sample": (28, 62), "family": "brass",
             "pan": 0.4, "mix_db": -4.0, "mono_below_hz": 150, "lil_extra": 2,
             "sfz": {"sustain": VSCO + "TubaSus.sfz", "staccato": VSCO + "TubaStac.sfz"}},
  "timpani": {"total": (38, 57), "comfy": (41, 50), "sample": (36, 60), "family": "perc",
              "pan": -0.15, "mix_db": -2.0,
              "sfz": {"hit": VSCO + "Timpani.sfz", "roll": VSCO + "TimpaniRolls.sfz",
                      "hit_f": SSO + "Percussion/Timpani.sfz"},     # SSO: golpe 36–48, roll +24, cresc +48
              "sso_roll_offset": 24, "sso_cresc_offset": 48},
  "perc":   {"family": "perc", "pan": 0.0, "mix_db": -4.0,
             "sfz": {"kit": VSCO + "GM-StylePerc.sfz",
                     "cymbals": SSO + "Percussion/Cymbals & Tamtam.sfz",
                     "bassdrum": SSO + "Percussion/Bass Drum & Snare.sfz"},
             "keys": {"bass_drum": 36, "crash": 49, "sus_cym_swell": {"short": 47, "med": 48, "long": 50},
                      "gong": 46, "snare_roll": 39, "triangle": 79, "anvil": 67, "bowed_cym": 101,
                      "sso_piatti": 55, "sso_tamtam": 57}},
  "glock":  {"family": "perc", "pan": -0.2, "mix_db": -8.0,
             "sfz": {"hit": VSCO + "Glockenspiel.sfz"}, "check_octave_by_ear": True},
  "choir":  {"total": (40, 81), "comfy": (43, 79), "sample": (43, 84), "family": "voices",
             "pan": 0.0, "width": 0.8, "mix_db": -4.0,
             "sfz": {"sustain": SSO + "Chorus - Notation/Mixed Chorus.sfz",
                     "large": SSO + "Chorus - Notation/Large Chrous.sfz"}},   # sic: así se llama el archivo
}

# Límite de intervalo grave: semitonos → nota inferior mínima (MIDI). §2.2
LIL = {1: 52, 2: 51, 3: 48, 4: 46, 5: 45, 6: 47, 7: 34, 8: 43, 9: 41,
       10: 41, 11: 41, 13: 40, 14: 39, 15: 31, 16: 34}

DYN_VEL = {"pp": 30, "p": 45, "mp": 60, "mf": 75, "f": 95, "ff": 112, "fff": 127}

def articulation_for(dur_s):
    """§7: elegir la articulación por duración."""
    if dur_s < 0.25: return "spiccato"     # o staccato/pizz según la textura
    if dur_s < 0.6:  return "staccato"     # o marcato (SSO)
    return "sustain"
```

### 8.2 Validaciones que el programa debe correr antes de renderizar

**[aplicar]** Cada regla devuelve un error (bloquea el render) o un aviso.

1. **Rango:** toda nota dentro de `sample`, si no → error. Fuera de `comfy` → aviso. Melodía fuera de `expressive` → aviso.
2. **Archivo:** ningún `*KS.sfz`, `*Legato.sfz` (SSO) ni `- Performance/` mientras el sampler no lea CC1, keyswitches ni triggers de legato (§0).
3. **Duración vs sample:** nota sustain de SSO > 3 s → aviso (re-articular o usar VSCO).
4. **LIL:** para cada instante, cada par de notas simultáneas con la inferior < C4 debe cumplir `lower >= LIL[intervalo % 24] + lil_extra`. Si no, error.
5. **Tercera:** acorde con la tercera por debajo de C3 (48) → error; tercera doblada en metales *ff* → aviso.
6. **Sensible doblada** en acordes de dominante → aviso.
7. **Huecos:** dos voces vecinas (sin contar el bajo) a más de una 8ª → aviso. Rimsky: evitar el vacío en el medio en *forte* (confirmado).
8. **Paralelas:** 5as/8as paralelas entre el bajo y la voz superior en texturas de nivel ≤ 3 (§4.3) → aviso.
9. **Balance:** cuando las trompas comparten pasaje con trompetas/trombones → `vel_offset` aplicado; una línea de madera sola contra ≥ 3 secciones de cuerda en *f* → aviso.
10. **Densidad:** ≤ 3 instrumentos al unísono por línea; ≤ 6 capas simultáneas bajo voz; en el grave (< C3), ≤ 3 instrumentos distintos tocando a la vez (barro).
11. **Percusión:** como máximo un crash/piatti por cada 8 compases; los swells de platillo deben **terminar** en un downbeat (±10 ms).
12. **Arpa:** en cada compás, cada clase de nota con una sola alteración (no C y C# a la vez).
13. **Bajo voz** (con `transcript.json`): nada en 1–4 kHz con velocidad > 75 mientras hay palabras. Trompetas y flautín, apagados.

### 8.3 Calibración de niveles (una vez por patch)

**[aplicar]** (inferido): renderiza con `sfz_render.py` una nota **mf (vel 75) de 2 s** en el centro del rango `comfy` de cada patch y mide LUFS de corto plazo.
- Guarda un `calib_db` por archivo para llevar cada patch a −23 LUFS.
- Después aplica `mix_db` (que es el balance musical, no la corrección de librería).
- VSCO y SSO no están normalizados entre sí.

### 8.4 Orden de generación recomendado

**[aplicar]**
1. Forma: secciones de 4/8 compases, nivel de intensidad por sección (§4.3) alineado con el guion y los huecos de voz.
2. Armonía: progresión por sección (§3.3).
3. Bajo (Cb+Vc) y pedal.
4. Voicing de pads con el algoritmo de §3.2, validado contra el LIL.
5. Ostinatos y ritmo (§5).
6. Melodía (si no hay voz encima) en el registro expresivo, con los doblajes de §4.1 según el nivel.
7. Percusión y swells, alineados al final de la frase.
8. Validaciones (§8.2) → render por instrumento y articulación → calibración → paneo → reverb → mezcla (`ORQUESTA.md` §7, §9).

---

## Fuentes

**Tratados y guías de orquestación**
- [Rimsky-Korsakov, *Principles of Orchestration* — Project Gutenberg (dominio público)](https://gutenberg.org/files/33900/33900-h/33900-h.htm): balance de metales, maderas y cuerdas (cap. I); doblajes al unísono y en 8as (cap. II); distribución según la serie armónica, duplicaciones, huecos, metales cerrados (cap. III); tutti y crescendo por adición (cap. IV).
- [Garritan — Principles of Orchestration, Melody: Lesson 4](https://www.garritan.com/principles-of-orchestration/melody-lessons-3-10/lesson-4/): combinaciones de cuerdas al unísono y en 8as.
- [Beat Kitchen — Writing for Brass](https://beatkitchen.io/guides/orchestral/08-writing-for-brass/): posición cerrada, 2 trompas = 1 trombón, doblajes de tuba y trompeta.
- [Young Composers — Orchestration part 2: brass](https://www.youngcomposers.com/t11705/orchestration-part-2-brass/): trompas 1+3 / 2+4, unísono a 4 solo en lo más fuerte.
- [Alan Belkin — Orchestration, Basic Notions pt. 2](https://alanbelkinmusic.com/orchestration-basic-notions-pt-2/): exceso de doblaje = sonido gris; 8as más transparentes.
- [Orchestration Online (Thomas Goss) — correcciones a *100 Orchestration Tips*](https://orchestrationonline.com/corrections-100-orchestration-tips/): resonancia de las cuerdas al aire graves del contrabajo.
- [VSL — Orchestration Recipe 13 (fanfarria de metales con maderas)](https://vsl.co.at/de/tutorials/guides/orchestration-recipes/recipe13): distribución de metales y humanize por familia.
- Adler, *The Study of Orchestration*; Blatter, *Instrumentation and Orchestration*: rangos y registros de la tabla §1 (de referencia, **no re-verificados en línea** en esta sesión).

**Límites de intervalo grave**
- [Sweetwater InSync — Low Interval Limit](https://www.sweetwater.com/insync/low-interval-limit/) (vía resultado de búsqueda; la página bloqueó la lectura directa).
- [Robin Hoffmann — Low Interval Limits](https://www.robin-hoffmann.com/dfsb/low-interval-limits): asumir la fundamental; las voces suaves toleran ir más abajo.

**Librerías**
- [Sonatina Symphonic Orchestra — GitHub (peastman/sso)](https://github.com/peastman/sso): Notation vs Performance, CC1, keyswitches, CC21 de vibrato, licencia CC Sampling Plus 1.0.
- [VSCO 2 CE — GitHub, rama SFZ](https://github.com/sgossner/VSCO-2-CE/tree/SFZ).
- Archivos locales (solo lectura): `tools/samples/vsco2ce/*.sfz`, `tools/samples/sso/Sonatina Symphonic Orchestra/**/*.sfz`, `Grand Piano/README.md`, `scripts/sfz_render.py`.
