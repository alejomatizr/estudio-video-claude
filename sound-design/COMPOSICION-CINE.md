# Composición de música para imagen: guía para un compositor que escribe en código (11-nov-2026)

Esta guía es la parte **compositiva** del diseño sonoro del estudio. [ORQUESTA.md](ORQUESTA.md) ya cubre las técnicas de cuerda (§1), la estructura de tráiler y el kit de efectos (§2), la convivencia con el house a 124 BPM (§3), los derechos (§4), los samples (§5), la síntesis en numpy (§6) y la **mezcla bajo voz** (§7). Aquí no se repite nada de eso: se enlaza. Esta guía responde otra pregunta: **qué notas escribir, dónde y cuándo**, para que un generador en Python (`pretty_midi` → VSCO 2 CE / Sonatina) componga cues a la medida de un video.

Convenciones (las mismas de ORQUESTA.md):
- **[aplicar]** = decisión concreta para el generador o el pipeline.
- **(confirmado)** = lo dice una fuente enlazada al final.
- **(inferido)** = práctica común o criterio propio, sin verificar en una fuente. Se prueba de oído.

Notación: notas en inglés con octava científica (C4 = Do central = MIDI 60). Grados en romanos: mayúscula = acorde mayor, minúscula = menor (i, iv, ♭VI). No se reproduce ninguna partitura con derechos; los ejemplos musicales son propios.

---

## 1. Spotting: dónde va música y dónde no

### 1.1 Qué es

El **spotting** es la sesión en la que director, compositor y editor musical miran el corte y deciden, con código de tiempo, dónde entra y sale cada cue y qué debe lograr (confirmado: Packt *Scoring to Picture in Logic Pro*, Soundbridge, Post-Super). El resultado son las **spotting notes**: una tabla de cues. Esas notas cambian durante la composición, el montaje y la mezcla final (confirmado, Film Scoring Tips). Algunos compositores marcan además **stingers opcionales** ("wild spots") que graban por si acaso (confirmado, Film Scoring Tips).

Dos principios que repiten todas las fuentes:
- **La música se usa con criterio.** Si una escena funciona sola, se deja sin música; si no, se le pone (confirmado, Film Scoring Tips).
- **Un video con música de principio a fin pierde impacto**: la música se convierte en papel tapiz (confirmado, CreativeLive *Modern Film Composing*). Thomas Newman lo plantea al revés: cuanto más silencio haya, más fresca suena la música cuando vuelve (confirmado, entrevista BFI).

### 1.2 Las cinco preguntas de cada cue (inferido, síntesis de las fuentes)

Para cada candidato a cue, responde:
1. **¿Qué le falta a la escena?** La música agrega lo que la imagen no dice: tiempo, emoción interior, escala, unidad. Si solo repite lo que ya se ve, sobra. Ryan Leach lo pone como primer principio del oficio: la música debe sumar una capa, no duplicar la imagen (confirmado).
2. **¿Dónde está el punto de entrada natural?** Un corte, un movimiento de cámara, un cambio de tema en la voz, una pausa, una mirada.
3. **¿Cuál es el clímax del cue?** Un solo momento por cue, ubicado en segundos.
4. **¿Hay voz encima?** Cambia todo: registro, densidad, melodía (§1.4).
5. **¿Cómo sale?** Ver §3.5.

### 1.3 Cuándo NO poner música (inferido, práctica de documental y corporativo)

- **Cuando la persona dice la frase más importante del video.** El silencio subraya más que cualquier cue. Corta la música 0.5–2 s antes y vuelve después.
- **Un testimonio muy emotivo y bien dicho.** La música bajo el llanto o la emoción real se siente manipuladora.
- **Humor verbal.** El chiste necesita silencio para el remate; la música solo entra después, como reacción (stinger).
- **Datos técnicos densos** (cifras, instrucciones). Si hay música, que sea un pad casi inmóvil.
- **Sonido diegético que cuenta la historia** (máquinas, aplausos, ciudad). Deja que suene.
- **Para "tapar" un ritmo lento del montaje.** La música no arregla un corte flojo: lo delata.

**[aplicar]** En un video de 1–5 minutos, la música cubre típicamente **60–85 %** del tiempo, con **2–4 huecos deliberados** de 1–4 s (inferido). Cada hueco va **antes o justo después** de una frase clave.

### 1.4 Música bajo diálogo: reglas de escritura

ORQUESTA.md §7 cubre la mezcla (niveles, EQ, ducking, paneo). Esto es lo que se resuelve **antes**, en la escritura:

- **Registro.** Thinkspace recomienda mantener los instrumentos fuera de la banda principal de la voz (lo sitúa en ~500 Hz–1 kHz); un chelo en ese rango termina tan bajo en la mezcla que casi desaparece (confirmado). La vieja regla de no escribir clarinetes bajo diálogo porque están en el rango de la voz la menciona Zimmer en su MasterClass, más como herencia que como dogma (confirmado). Las cifras exactas de frecuencia son reglas de práctica, no normas.
- **Melodía.** Nada de melodías grandes y expuestas bajo voz. Si aparece el tema, ningún instrumento lo lleva más de uno o dos compases: se reparte en fragmentos entre la orquesta (confirmado, Thinkspace).
- **Textura.** Lo que funciona: cuerdas sostenidas o un pulso sintético estable (confirmado, Thinkspace); contrapunto más lento detrás de la voz, y tratar la voz como si fuera una línea melódica más de la textura (confirmado, foro VSL).
- **Ritmo armónico.** Los cambios de acorde caen **en las pausas** de la voz, no en medio de una palabra acentuada (inferido).
- **Densidad.** Ver las cifras en §9.

**Rangos de la voz a esquivar (inferido; fundamentales típicas + formantes):**

| Voz | Fundamental hablada | Notas aproximadas | Zona a evitar para melodía/acordes densos |
|---|---|---|---|
| Masculina | ~85–180 Hz | E2–F#3 | C3–C5 (130–520 Hz) para líneas activas |
| Femenina | ~165–255 Hz | E3–C4 | G3–G5 (196–784 Hz) para líneas activas |

Por encima de la voz (C6+, violines en armónicos, celesta, campanas suaves) y por debajo (contrabajo < C2, pedal) queda espacio. **[aplicar]** Bajo voz masculina: pedal grave **≤ G2** + capa aguda **≥ C5**, con el centro (C3–B4) solo con notas largas y suaves. Bajo voz femenina: el centro-grave (C3–F4) tolera un poco más, y lo agudo (G4–G5) se despeja.

---

## 2. Sincronía con imagen (hit points)

### 2.1 Vocabulario

- **Hit point / sync point:** cuadro donde la música debe coincidir con algo (corte, gesto, palabra, aparición de un gráfico).
- **Catch (atrapar):** la música marca el hit con un acento, cambio de acorde, entrada o corte.
- **Play through (tocar a través):** la música ignora el evento y mantiene su línea. La continuidad une el montaje.
- **Mickey-mousing:** la música imita cada movimiento (confirmado, Wikipedia y StudioBinder). Hoy se usa sobre todo en animación y comedia, y con moderación en lo demás (confirmado).
- **Click track:** metrónomo que sigue el mapa de tempo. Tradicionalmente se medía en **cuadros por golpe**: a 24 fps, un click "12-0" = 12 cuadros por golpe = 120 BPM (confirmado, Phaedrus Audio).
- **Free timing:** sin click. Históricamente, el director de orquesta dirigía mirando la imagen con **streamers** (líneas que cruzan la pantalla hasta el hit) y **punches** (destellos), el sistema de Alfred Newman (confirmado, Harman, Sweetwater). Un cue puede combinar click, un tramo libre y la vuelta al click (confirmado).

### 2.2 Cuántos hits atrapar

Ryan Leach recomienda que los estudiantes atrapen **más** hits de lo que se atreven: es fácil quitar después, y una música sin sincronía parece pegada encima (confirmado). Además:
- **Los cortes son los hits más fáciles de atrapar sin que se note**, porque ya son un sobresalto (confirmado).
- **Un hit no tiene que ser un golpe**: basta un cambio de acorde puntual o una nota de la melodía que se mueve con la acción (confirmado, Leach; iZotope coincide en que un corte no necesita un "stab").

**[aplicar] Jerarquía de hits (inferido):**
1. **Hits duros** (1–3 por cue): revelación, cifra hero, logo. Golpe + silencio previo.
2. **Hits suaves** (cada 4–15 s): cambio de acorde, entrada de una capa, cambio de registro, en cortes importantes.
3. **Play-through**: todo lo demás. No atrapes cada corte de un montaje rápido: el montaje lo marca la grilla, no la música.

**Cuándo evitar el mickey-mousing:** en todo lo serio (documental, testimonio, corporativo). Úsalo en humor, explicadores ligeros y en el **gráfico animado** que cae justo con una nota (eso sí funciona: es "diseño de movimiento sonoro").

### 2.3 Tolerancias de sincronía

- Normas de broadcast: la cadena de A/V debe mantener el audio entre 5 ms antes y 15 ms después; la tolerancia percibida en sincronía de labios va de ~+40 ms (audio adelantado) a −60 ms (confirmado, EBU citada en un trabajo académico). No es una norma de música, pero sirve de piso.
- Una guía de diseño sonoro sugiere apuntar al cuadro exacto y, en impactos secos, probar **un cuadro antes**: suele sentirse más firme (confirmado, Morphic; no hay consenso en las fuentes de scoring).
- **[aplicar]**: hits duros en el cuadro exacto, con el **ataque** del sample (no el inicio de la nota MIDI) en ese cuadro. Los samples de VSCO/Sonatina tienen ataques de 10–80 ms según la articulación: mide el onset de cada sample una vez y adelanta la nota MIDI esa cantidad (ORQUESTA.md §3.2 ya lo pide para spiccato). Tolerancia: **±1 cuadro (±33 ms a 30 fps)** para hits duros; **±2–3 cuadros** para hits suaves.

### 2.4 Calcular un tempo que atrape varios hits

**Fórmulas base:**
- Periodo de un golpe: `p = 60 / BPM` s. Compás de 4/4: `4p`.
- Dos hits separados `Δ` segundos, con `k` golpes entre ellos: `BPM = 60·k / Δ`.
- Click en cuadros: `BPM = 60·fps / cuadros_por_golpe` (a 30 fps: `1800/n`; a 24 fps: `1440/n`).

**Algoritmo para N hits (confirmado como método: herramienta de Frans Absil, que barre un rango de BPM y minimiza el error RMS; él advierte que muchos hits muy juntos empujan a tempos absurdamente altos):**

```
entrada: hits t_0..t_n (s), rango [BPM_min, BPM_max], subdivisión s (1 = negra, 2 = corchea)
para cada BPM en el rango, paso 0.05:
    p = 60/BPM
    para cada hit: k_i = round((t_i - t_0) / (p/s)); e_i = (t_i - t_0) - k_i·p/s
    costo = RMS(e_i) + penalizaciones (hit en contratiempo, BPM fuera del rango emocional)
devolver los 3 mejores candidatos separados por >2 BPM
```

**Ejemplo (calculado para esta guía).** Hits a 0.00, 7.40, 15.10 y 22.00 s.
- Solo con negras, el mejor ajuste entre 60 y 160 BPM queda a **139 BPM**, con un error de 62 ms en el segundo hit: **no sirve** (casi dos cuadros).
- Permitiendo corcheas: **117.3 BPM**, con errores de 0 / −17 / +10 / +5 ms. Los hits caen en los golpes 0, 14.5, 29.5 y 43: dos en contratiempo y el último en el 4.º tiempo del compás 11.
- Arreglo con métrica: mete **un compás de 3/4** antes del final (p. ej. el compás 10). Así el golpe 43 pasa a ser el "1" de un compás. Los hits en contratiempo se tratan como **anticipaciones** (síncopas que empujan), que en cine suenan bien.

**Herramientas para absorber diferencias (inferido salvo donde se indica):**
- **Compases de métrica irregular**: un 2/4, 3/4 o 5/8 suelto corre el "1" medio compás o un tiempo. Es lo más musical, y en cine es invisible.
- **Rampa de tempo**: para que N golpes con tempo que cambia linealmente (por golpe) de `a` a `b` BPM duren `D` s: `D = 60·N·ln(b/a) / (b − a)`. Ejemplo: 16 golpes de 90 a 120 BPM = **9.21 s**. `pretty_midi` escribe tempos escalonados, así que discretiza la rampa en un cambio por golpe.
- **Fermata / calderón**: sostener un acorde un tiempo libre hasta el hit. En código: alarga la última nota antes del hit y empieza el siguiente compás en el cuadro exacto (tempo map con un compás "elástico").
- **Rubato / free timing**: para piano solo o cuerdas lentas, cada compás puede durar lo que haga falta. **[aplicar]** No hay click que respetar en MIDI renderizado: el generador puede escribir un mapa de tempo compás a compás sin restricciones.
- **Reacomodar el hit**: a veces lo correcto es atrapar el hit con un elemento **fuera de la grilla** (un golpe de timbal o un "stab" de metales libre) mientras el ostinato sigue en su tempo. Es el truco más usado cuando hay house debajo.

**Con house a 124 BPM** (grilla fija): no puedes mover el tempo. Las opciones son, en orden: (1) mover el corte de video unos cuadros hacia el golpe más cercano (si el montaje lo permite: es lo que el estudio ya hace con la intro, "la intro se corta a la música"); (2) atrapar con un elemento libre fuera de grilla; (3) saltar compases completos del colchón (`cues.py`, JUMP_A/B).

### 2.5 Anticipar un corte

- **Preparación:** el hit se siente más grande si los 1–2 s anteriores lo preparan: riser, crescendo, subida de registro o un **silencio** (ver ORQUESTA.md §2.2).
- **Cambio de acorde una corchea antes** del corte (anticipación): la música "sabe" lo que viene. Muy común en montajes (inferido).
- **Pre-lap musical:** la música de la escena siguiente entra 0.5–2 s **antes** del corte, sobre el final de la anterior. Une las dos escenas y sirve para pasar de un cue a otro (inferido, práctica estándar de montaje sonoro).

### 2.6 Stingers

Un **stinger** es un acento corto y aislado (0.5–3 s) que reacciona a algo: una revelación, un chiste, el logo. Variantes:
- Golpe orquestal (tutti en el acorde, con timbales y platillo).
- Acorde sostenido que se apaga (pad + reverb).
- **Comedia:** pizzicato de dos notas, una caída de trombón, un xilófono.
- **[aplicar]** Plantillas de stinger en `pretty_midi`: 4–6 variantes (épico, tenso, cómico, cálido, misterioso, logo). Cada una deja una **cola de 1.5–3 s** y empieza su ataque en el cuadro del evento.

---

## 3. Forma de un cue

### 3.1 Arco básico (inferido; coincide con el arco de tráiler de ORQUESTA.md §2.1)

1. **Establecimiento**: color + pulso o textura. Poca información: un pedal, un ostinato, un motivo.
2. **Desarrollo**: entra el tema o se añaden capas, sube el registro y la densidad, cambia la armonía.
3. **Clímax**: un solo punto, ubicado en el hit más importante.
4. **Resolución**: la energía baja, la armonía vuelve o queda suspendida, y el cue cierra con un **button**, un **ring-out** o una **cola**.

### 3.2 Por duración (inferido; plantillas para el generador)

| Duración | Estructura | Notas |
|---|---|---|
| **5–10 s** (stinger, bumper) | 1 gesto + cola | Un acorde o motivo, sin desarrollo |
| **15 s** | 2 + 6 + 4 + 3 s: entrada, idea, clímax, button | A 120 BPM son 7–8 compases. Un solo acorde de llegada |
| **30 s** | Intro 4 s · A 10 s · B (sube) 10 s · clímax + button 6 s | Típico de un anuncio. El tema se expone una vez |
| **60 s** | Intro 6 · A 16 · A' (+capas) 16 · puente/build 12 · clímax 6 · salida 4 | Dos exposiciones del tema, la segunda reorquestada |
| **2 min** | Intro · A · A' · B (contraste: otro modo o registro) · build · clímax · coda | Necesita contraste a mitad de camino o se vuelve monótono |

**[aplicar]** El generador elige la plantilla por la duración del tramo y estira cada sección **en compases completos**; el resto se absorbe con el tempo (§2.4) o con un compás irregular.

### 3.3 Frases y cuadratura

La música occidental se organiza en frases de 2, 4 y 8 compases. Los videos no. Soluciones (inferido):
- Frases de 4 compases + **compases de extensión** (repetir el último compás o sostener el acorde final).
- **Elisión**: el último compás de una frase es el primero de la siguiente, y así se ganan o pierden 4 tiempos sin que se note.
- En pulso estable (house u ostinato), la cuadratura se mantiene y lo que se ajusta son las **entradas de capas**, que caen en el compás más cercano al evento.

### 3.4 Transiciones entre cues

- **Segue**: el final de un cue es el comienzo del siguiente (misma tonalidad o modulación preparada).
- **Crossfade musical**: el cue A baja durante 1–2 compases mientras B entra, en **tonalidades compatibles** (la misma, la relativa, o una quinta; ORQUESTA.md §3.1). Si las tonalidades chocan, cruza sobre un acorde común o sobre un instante de solo percusión.
- **Modulación por pivote**: un acorde que pertenece a las dos tonalidades. Ejemplo: de A menor a C mayor pivotando sobre F (VI de La menor = IV de Do).
- **Modulación directa a la mediante** (C → E o C → A♭): suena "cinematográfica" sin preparación (ver §5.3). Útil en un corte de escena.
- **Corte seco + silencio**: el más dramático. Va con un corte de imagen.

### 3.5 Finales

- **Button**: un acorde corto y seco en el último hit (logo, título). Es el cierre por defecto en corporativo y tráiler.
- **Ring-out**: el último acorde se sostiene y se apaga con la reverb (3–6 s). Para documental y cierres emotivos.
- **Cola en fade**: la textura se vacía capa a capa (primero lo agudo y lo rítmico, al final el pedal). Para salir bajo voz sin llamar la atención.
- **Final suspendido**: termina en un acorde no resuelto (sus2, IV, ♭VI) para dejar una pregunta abierta. Útil antes de "continuará" o de un corte a negro.
- **Salir bajo voz:** las fuentes recomiendan que la música subyacente entre y salga sin que se note (confirmado, Thinkspace). **[aplicar]** Salidas en 2–4 s, en un cambio de frase de la voz, nunca en medio de una palabra.

---

## 4. Temas y motivos

### 4.1 Leitmotiv y motivo corto

Un **leitmotiv** es una idea musical asociada a un personaje, lugar o idea, que vuelve transformada. Para video corto lo eficaz es un **motivo de 2–5 notas**, reconocible en una sola escucha y transformable.

**Técnicas de compositores (descritas, no copiadas):**
- **John Williams, *Jaws*:** un motivo de **dos notas a medio tono** que alternan, asociado al peligro. Funciona porque es elástico: pasa por distintos instrumentos y su tempo se acelera o frena con la acción. Según un análisis citado en Wikipedia, solo suena cuando el tiburón está presente de verdad: no en la falsa alarma (confirmado). Lección: **el motivo mantiene su significado si no lo desperdicias**.
- **Zimmer y Howard, *The Dark Knight*:** un motivo de dos notas como ostinato de acompañamiento (confirmado, ver ORQUESTA.md §1.1). Lección: un motivo mínimo deja espacio a la imagen y se puede repetir sin cansar.
- **Michael Giacchino, *Up*:** un solo tema, el de Ellie, recorre la película en variantes: alegre y jazzeado al principio, después lento y delicado, como vals, en el montaje de la vida de la pareja (confirmado, Filmtracks; análisis de Spiers en *Nota Bene*). Lección: **el mismo tema cambia de carácter** con tempo, compás y orquestación, y el espectador siente la historia completa.
- **Ludwig Göransson, *Oppenheimer*:** empezó por el tema en **violín solo**, sin tecnología, y después lo llevó a cornos y sintetizadores; pasó horas experimentando con glissandos microtonales (confirmado, entrevistas en Slashfilm, Awards Daily y Oscars.org). Lección: componer el tema **desnudo** y después vestirlo.
- **Jóhann Jóhannsson, *Sicario*:** percusión en vivo tratada electrónicamente, orquesta de 65 músicos y órgano de 32 pies para el suspenso; la crítica habló de una "tensión palpitante" constante (confirmado, Cyclic Defrost, LAist). Lección: en suspenso, **el pulso y el timbre pesan más que la melodía**.
- **Alexandre Desplat:** orquestación transparente, donde cada instrumento tiene espacio (confirmado, Film Independent). Él dice que tarda en encontrar el equilibrio y que busca que la música, aunque sea épica, nunca estorbe a la trama (confirmado, BAFTA y BMI). Lección: **pocas líneas, bien elegidas**, mejor que tutti.
- **Thomas Newman:** voicings triádicos simples, la armonía repartida entre instrumentos, percusión característica e instrumentos preparados o procesados (en *Shawshank*, zanfonas procesadas y pianos solos) (confirmado, análisis de Rick Beato, Film Score Monthly). Lección: **el color tímbrico como identidad**, más que la melodía.

### 4.2 Diseñar un motivo para el generador (inferido)

- **Longitud:** 3–5 notas, 1–2 compases.
- **Intervalo característico:** un salto memorable (4.ª justa ascendente = llamada heroica; 6.ª menor = anhelo; 2.ª menor = amenaza; 5.ª justa = nobleza, apertura) seguido de un movimiento por grado.
- **Ritmo característico:** una figura que sobreviva si cambian las notas (p. ej. corchea con puntillo + semicorchea + negra).
- **Ejemplo propio** (en D menor): D4 – A4 – G4 – F4 (salto de 5.ª + descenso por grado), ritmo negra · blanca · corchea · corchea.

### 4.3 Transformaciones (inferido; vocabulario clásico de desarrollo motívico)

Con el ejemplo D4–A4–G4–F4:

| Transformación | Resultado | Emoción típica |
|---|---|---|
| **Modo mayor** (D mayor): D–A–G–F# | Igual contorno, tercera mayor | Triunfo, calidez |
| **Lidio** (sobre D): D–A–G#–F# | 4.ª aumentada | Asombro, magia |
| **Frigio / ♭2**: D–A–G–F–E♭ | Agrega ♭2 al final | Amenaza, exotismo oscuro |
| **Aumentación** (valores ×2) | Lento, solemne | Tristeza, peso, recuerdo |
| **Disminución** (valores ÷2) en ostinato | D–A–G–F en semicorcheas | Urgencia, persecución |
| **Inversión**: D4–G3–A3–B♭3 (intervalos espejados) | Sube por grado tras bajar una 5.ª | Duda, pregunta |
| **Fragmentación**: solo D–A, repetido | Llamada | Tensión, expectativa |
| **Secuencia**: el motivo un tono más arriba cada compás | Subida continua | Build-up |
| **Reorquestación**: piano solo → violín solo → cornos al unísono con chelos | Mismo material | Intimidad → emoción → épica |
| **Reharmonización**: la misma melodía sobre otro bajo (F bajo D → B♭ bajo D) | Cambia el sentido | Esperanza ↔ melancolía |

**[aplicar]** El generador guarda **un** motivo por video (alturas relativas + ritmo) y lo deriva por función: `motivo.variant(mode="lydian", rhythm="augment", register=+12, orch="horns")`. Regla: el motivo **completo** aparece máximo 3–4 veces en un video de 3 min; el resto son fragmentos.

---

## 5. Lenguaje armónico por emoción y género

### 5.1 Progresiones de cine típicas (inferido salvo indicación; grados en menor natural)

| Progresión | En A menor | Carácter |
|---|---|---|
| **i – ♭VI – ♭III – ♭VII** | Am – F – C – G | "Épico moderno" en loop: grave, heroico, sin resolver. Muy usado en tráiler y pop épico |
| **i – ♭VI – ♭VII – i** | Am – F – G – Am | Épica que vuelve a casa (cadencia eólica) |
| **i – iv** (alternando) | Am – Dm | Lamento, peso. Funciona sobre un pedal de A |
| **i – ♭VI** | Am – F | Oscuridad que respira; en la trilogía de Batman se asocia al antagonista (confirmado, *Music and the Moving Image*) |
| **i – IV** ("Fantasy Fifth") | Am – D (D mayor) | **Fantasía, cruce a otro mundo, transcendencia.** La nota común sube y las otras dos voces suben por tono (confirmado: Patrick, *Integral* 36, con siete ejemplos de películas) |
| **I – iv – I** (iv menor en mayor) | C – Fm – C | Nostalgia, pérdida tierna. La "teardrop chord" (confirmado, Baxter, SMT-Pod) |
| **I – ♭VI – ♭VII – I** | C – A♭ – B♭ – C | Triunfo con grandeza, "llegada" (préstamo modal) |
| **I – ♭VII – IV – I** | C – B♭ – F – C | Mixolidio: optimismo abierto, terreno |
| **I – iii** (alternancia) | C – Em | Melancolía, pérdida suave. Horner la usó en *Cocoon* (confirmado como tónica–mediante, MTO; la calidad exacta es inferida) |
| **Mayor → mayor a tritono** | C – F# | **Espacio exterior, distancia, extrañeza** (confirmado: Murphy, MTO 2006, "major tritone progression") |
| **VI – IV** | F – D (en A menor: ♭VI – IV) | Heroísmo en la música de pantalla reciente (confirmado como propuesta de Murphy, citada por Patrick) |

### 5.2 Pedal + acordes que cambian encima

Un bajo inmóvil (pedal de tónica o de dominante) y acordes que cambian encima. Es la base de casi todo el cine híbrido moderno (inferido):
- **Pedal de tónica** (A1 + A2) con Am – F/A – C/A – G/A: tensión estable. Sirve bajo voz porque el bajo no se mueve.
- **Pedal de dominante** (E) con acordes de A menor encima: expectativa, todo "espera" resolver.
- **[aplicar]** Bajo voz, el pedal va en el contrabajo (≤ G2) y los acordes en violines/violas por encima de C5 o como pad muy suave.

### 5.3 Mediantes cromáticas

Dos acordes de la misma calidad (mayor–mayor o menor–menor) cuyas fundamentales están a una 3.ª mayor o menor y que comparten una sola nota: C – E, C – A♭, C – E♭, C – A. En cine se asocian a asombro, grandeza, lo sagrado, y también a angustia (confirmado: Lee & Lee, análisis neo-riemanniano de cuatro compositores; Heine, sobre todo en ciencia ficción y fantasía). Lehman las vincula a la aventura y al asombro "oceánico" (confirmado, citado por Patrick).

**Recetas (inferido):**
- **Asombro:** C – E – C (mayor a mayor, sube una 3.ª mayor), con cuerdas en registro medio-agudo, *pp* → *mf*.
- **Amenaza:** Cm – A♭m (menor a menor, baja una 3.ª mayor), cuerdas graves + metales graves.
- **Revelación:** sostener C mayor 2 compases y saltar a A♭ mayor en el hit.

### 5.4 Color de los modos (inferido, uso convencional)

| Modo | Nota característica (sobre D) | Color | Uso |
|---|---|---|---|
| **Jónico** (mayor) | — | Estable, feliz | Cierres positivos |
| **Lidio** | G# (#4) | Asombro, flotación, fantasía, "volar" | Revelaciones, innovación, tecnología positiva. Acorde típico: I – II (D – E) |
| **Mixolidio** | C (♭7) | Optimismo terrenal, aventura | Viajes, equipo, emprendimiento |
| **Dórico** | B (6 mayor en menor) | Melancolía con esperanza, determinación | Esfuerzo, historia de origen, humor seco. i – IV (Dm – G) |
| **Eólico** (menor natural) | B♭ (♭6) | Drama, épica seria | Tráiler, problema |
| **Frigio** | E♭ (♭2) | Oscuridad, amenaza, exotismo | Peligro, villano. i – ♭II (Dm – E♭) |
| **Armónico menor** | C# con B♭ | Tensión clásica, intriga | Suspense clásico |

### 5.5 Recetas por emoción

**Épico (estilo de la escuela de Zimmer, sin copiar):**
- Menor eólico; i – ♭VI – ♭III – ♭VII o i – ♭VI – ♭VII; pedal de tónica.
- **Quintas abiertas** sin tercera en metales graves y chelos (A2–E3), que suenan "poderosas" y ambiguas.
- Ostinato en corcheas/semicorcheas + percusión grande; tema largo en cornos al unísono.
- Zimmer contó que en *Dunkirk* el problema era sostener la sensación de tensión que sube sin parar (confirmado, The Wrap).
- Tempo 80–100 BPM (o 140–170 sentidos a medio tiempo).

**Asombro / "wonder" (lidio):**
- Acorde I con #4 (C – D/C, o Cmaj7#11). Arpegios de celesta, arpa o piano agudo en corcheas. Cuerdas en divisi agudo.
- **Fantasy Fifth** (i → IV) en el momento de la revelación (confirmado como asociación, ver §5.1).
- Tempo 60–90; dinámica *pp* que sube a *mf*.

**Triste (lento, al estilo del "adagio para cuerdas", sin copiar):**
- Cuerdas solas, legato, **movimiento por grado** con suspensiones (4–3, 9–8, 7–6) que retrasan la resolución.
- Menor, tempo 50–66 BPM, armonía que cambia cada 1–2 compases.
- La melodía sube despacio a un clímax agudo (violines en el registro A5–C6) y después cae; silencio general antes del último acorde.
- Recurso clave: **suspensión**: una nota del acorde anterior se queda mientras el bajo cambia, y resuelve un tiempo después.

**Suspenso:**
- **Ostinato + disonancia**: ostinato grave (§6) + una nota sostenida que forma 2.ª menor o tritono con él.
- **Clusters** (C – C# – D en divisi) en trémolo *ppp* → *f*. Pedal grave. Sin melodía.
- Ritmo armónico **muy lento** o nulo: el suspenso es esperar.
- Tempo del pulso 60–100; el "tic" puede ir más rápido que el resto.

**Humor:**
- Mayor (o dórico para humor seco). Pizzicato, staccato de maderas (fagot, clarinete), xilófono.
- Mickey-mousing ligero permitido: la nota cae con el gesto (§2.2).
- Saltos grandes (octavas, 7.ªs), cromatismos "de puntillas", **pausas** antes del remate.
- Tempo 100–140 BPM; dinámica *mp*.

**Documental "neutral / inspiración" (post-clásico, estilo Max Richter / Ólafur Arnalds):**
- Las reseñas describen el estilo como repetición post-minimalista, piano y cuerdas, texturas electrónicas, uso del espacio y de los intervalos, y pocas notas (confirmado, varias reseñas; no hay análisis armónico académico en lo que encontré).
- Receta (inferido): **piano en arpegio repetido** (corcheas, en 2–4 acordes que rotan: vi – IV – I – V o i – ♭VI – ♭III – ♭VII), registro medio, pedal de resonancia, *p*. Después entran cuerdas sostenidas, una línea de chelo y, al final, violines en octavas.
- Armonía **diatónica** con inversiones y notas añadidas (add9, sus2) para evitar el sabor de canción pop.
- Tempo 60–80 BPM. Cambios cada 1–2 compases. Crecimiento por **capas**, no por armonía.
- Es el estilo que mejor convive con la voz: es tonal, repetitivo y predecible, así que el oído deja de prestarle atención.

**Corporativo / inspiración "upbeat":**
- Mayor, I – V – vi – IV o I – IV – vi – V; piano en corcheas o semicorcheas + palmas/percusión ligera + cuerdas staccato; tempo 100–128 BPM.
- Riesgo: suena genérico. Diferénciate con un motivo propio y un color (marimba, pizz, guitarra).

### 5.6 Tensión sin resolver

- Termina frases en **♭VI, IV, o en un acorde sus2/sus4** en vez de i/I (inferido).
- **Evita la cadencia V – I** durante el cuerpo del cue; resérvala para el final (o no la uses nunca en cine moderno).
- Mantén una **nota común** (pedal agudo, p. ej. E5 en violines) a través de acordes que cambian: crea continuidad y ambigüedad.
- **Retardo del clímax armónico:** la tónica mayor aparece por primera vez **en el hit**, no antes.

---

## 6. Ritmo y textura

ORQUESTA.md §1.1 y §3.2 cubren el ostinato de chelo como técnica y sobre la grilla del house. Aquí van los patrones y la forma de hacerlos crecer.

### 6.1 Patrones de ostinato (inferido; notación en semicorcheas, x = nota, . = repetición sin acento, > = acento)

- **3+3+2 (tresillo largo):** `>x . . >x . . >x .` en un compás de 8 corcheas, o el doble en 16 semicorcheas. Es el motor de la acción moderna.
- **Tónica–quinta–octava** en corcheas: A2 E3 A3 E3 | A2 E3 A3 E3. Épico.
- **Bordadura:** A2 A2 B♭2 A2 (2.ª menor). Amenaza.
- **Dos notas a tercera menor** (A–C) alternando, al estilo de un motivo de dos notas. Tensión.
- **Arpegio roto** que cambia con el acorde (chelos + violas), definiendo la armonía mientras mantiene el movimiento: las cuerdas graves en corcheas sostienen a la vez el pulso y la armonía (confirmado como práctica, Sound on Sound).

**Articulación y humanización:**
- El staccatissimo de cuerdas es el estándar para cues de acción y tensión (confirmado, Sound on Sound).
- Los acentos se programan con dinámica (mod wheel / CC1 o velocity) y no con notas distintas (confirmado, manual de Spitfire Spiritoso).
- Los músicos no cortan las notas en seco, las "biselan" con un pequeño diminuendo (confirmado, Christian Henson para Spitfire). **[aplicar]** En `pretty_midi`: duración del 60–80 % del valor nominal, velocity 100–112 en acentos y 60–78 en el resto, jitter de ±4 velocity y ±5 ms.

### 6.2 Pulso híbrido

Capas que se reparten la grilla (inferido):
- **Grave:** contrabajo/sinte en negras o blancas (pedal).
- **Medio:** chelo/viola en semicorcheas 3+3+2.
- **Agudo:** violines en notas largas o trémolo.
- **Percusión:** bombo/taiko en 1 y 3 (o 1 y el "y" del 2), caja/aro en contratiempo.
- **Tic:** un elemento agudo y seco (col legno, hi-hat, reloj) en corcheas o semicorcheas.

### 6.3 Build-ups (densidad creciente)

Formas de subir la energía sin subir solo el volumen (inferido):
1. **Agregar capas** cada 2–4 compases (orden típico: pedal → ostinato → percusión ligera → contramelodía → metales → percusión grande).
2. **Subdividir**: negras → corcheas → tresillos → semicorcheas en la misma figura.
3. **Subir de registro**: el ostinato sube una octava; los violines suben por grado.
4. **Acelerar el ritmo armónico**: acordes cada 2 compases → cada compás → cada 2 tiempos.
5. **Crescendo** de dinámica (CC1/CC11) de *p* a *ff*.
6. **Riser** (ORQUESTA.md §6.3) en los últimos 1–2 compases.

**Duración (inferido):** build corto = **4 compases** (~8 s a 120 BPM); estándar = **8 compases**; largo = **16 compases** (solo en piezas de >90 s). Bajo voz: el build sube **sin** acentos fuertes hasta que la voz termina.

### 6.4 "Drop" orquestal y silencio antes del impacto

- **Drop** = todo se detiene (o queda solo un pedal o un reverso) y en el "1" siguiente entra el tutti. Es el equivalente orquestal del drop del house.
- **Silencio previo:** 1 tiempo a 1 compás de vacío (0.3–1 s; ORQUESTA.md §2.2). Bertelmann describe, en *A House of Dynamite*, rampas de tensión que arrancan justo después de que la música se corta de golpe (confirmado, The Wrap): la técnica funciona en las dos direcciones.
- **Después del impacto**: o sigue el tutti, o **se vacía** (impacto + cola, y la voz vuelve). En video corporativo casi siempre es lo segundo.

### 6.5 Textura según densidad

| Nivel | Contenido | Uso |
|---|---|---|
| 1 | Pad o pedal sola | Bajo voz densa, apertura |
| 2 | + ostinato suave o arpegio de piano | Bajo voz normal |
| 3 | + contramelodía lenta, percusión ligera | Pausas de la voz, montaje |
| 4 | + tema en primer plano | Sin voz |
| 5 | Tutti + percusión grande | Clímax, sin voz |

**[aplicar]** El generador asigna un nivel por segmento según `transcript.json`: con voz, máximo nivel 2 (3 en pausas de >1.5 s); sin voz, cualquiera.

---

## 7. Orquesta + house a 124 BPM

ORQUESTA.md §3 ya cubre la tonalidad compatible, el ostinato sobre la grilla, el pad como capa y las transiciones. Lo que agrega esta guía es la **dirección**: quién lidera.

### 7.1 Valores a 124 BPM (para escribir en compases)

- Negra 0.484 s · corchea 0.242 s · semicorchea 0.121 s · compás 1.935 s · 4 compases 7.74 s · 8 compases 15.48 s (ORQUESTA.md §3.2).
- **Medio tiempo** = 62 BPM sentido: blancas a 0.968 s. Es el tempo natural de un tema orquestal lento sobre house.
- Para pensar como compositor de cine sobre esa grilla: **una frase lírica de 4 compases a 62** ocupa 8 compases de house (15.5 s).

### 7.2 Tres roles posibles (inferido)

| Rol | Quién lidera | Orquesta | House |
|---|---|---|---|
| **A. Color** | House | Pad de cuerdas filtrado, armónicos, un hit en el drop | Completo |
| **B. Diálogo** | Alternan cada 4–8 compases | Tema en los breaks del house; ostinato en el groove | Breaks y drops normales |
| **C. Orquesta lidera** | Orquesta | Tema, metales, percusión | Solo bombo + bajo filtrados, o fuera |

- Bajo voz: **A**.
- Montajes sin voz: **B**.
- Clímax narrativo (revelación, cierre): **C** durante 8–16 compases y vuelta al house en fase (ORQUESTA.md §3.4, half-time).
- Nunca un tema orquestal en primer plano **y** el drop del house a la vez (ya está en ORQUESTA.md §3.4).

### 7.3 Armonía sobre el house (inferido)

- Los loops de deep house suelen girar en **2–4 acordes menores con 7.ª/9.ª** (p. ej. Am7 – Fmaj7 o Am9 – Dm9). La orquesta escribe **sobre esos mismos acordes**: transcribe el loop (cromagrama por compás) antes de componer.
- Los acordes con 7.ª y 9.ª del house chocan con las tríadas "limpias" de cuerdas si la tercera difiere. Usa **quintas abiertas y notas comunes** (la tónica y la 5.ª del loop) en la orquesta.
- Bajo: **o** el bajo del house **o** el contrabajo orquestal, nunca los dos.

---

## 8. Proceso de trabajo y feedback

### 8.1 De temp track a cue final

1. **Temp track:** música existente que el editor o el director usa durante el montaje como referencia (confirmado, Packt). Es útil para entender la intención, pero peligroso: el director se "enamora" del temp y el compositor termina casi copiándolo (confirmado, Packt). Algunos compositores lo silencian durante el spotting (confirmado, Film Scoring Tips). **[aplicar]** En el estudio, el temp es el house del colchón o una referencia de Pixabay. Extrae de él **parámetros** (tempo, modo, densidad, instrumentación, curva de energía), nunca melodías.
2. **Spotting** con el usuario (§1) → tabla de cues.
3. **Tema/motivo** (§4) en un boceto de 15–30 s, aprobado antes de escribir cues.
4. **Mock-up** de cada cue (en el estudio, render MIDI = mock-up y final a la vez).
5. **Revisión con imagen**, cue por cue.
6. **Revisiones por notas** (§8.2).
7. **Conform**: si cambia el corte, se reajustan los hits. **[aplicar]** Con el patrón `build.py` del estudio (cues anclados a palabras de `transcript.json`), un recorte regenera la música igual que los gráficos.
8. **Mezcla y entrega** (ORQUESTA.md §7, `music_mix.py`).

En documental, las guías piden que el realizador defina de antemano qué tipo de música quiere y que use el temp para orientar al compositor, no para pedirle una copia (confirmado, Documentary.org: Cutler, Fiocca).

### 8.2 Traducir notas vagas

Las notas de un director rara vez son técnicas. Un foro de compositores recomienda pactar **referencias concretas** de lo que el director entiende por "trágico" o "tenso" antes de escribir (confirmado, VI-Control). Darren Fung cuenta que su director le pedía siempre "más caótico", y eso lo obligó a ampliar su repertorio de técnicas (confirmado, No Film School). Zimmer dedica una lección entera de su MasterClass a feedback y revisiones (confirmado, existe; contenido no verificado).

**Tabla: feedback del cliente → parámetros que cambiar (inferido, práctica común)**

| Nota del cliente | Tempo | Registro | Densidad | Armonía | Dinámica / timbre |
|---|---|---|---|---|---|
| **"Más tensión"** | Igual o +5–10 %; o pulso más rápido sobre armonía lenta | Extremos: pedal más grave + nota aguda sostenida | Agrega ostinato o tic en semicorcheas | Quita resoluciones; agrega 2.ª menor, tritono o pedal de dominante | Crescendo largo; trémolo, sul ponticello |
| **"Menos épico"** | −10–20 % o quita el medio tiempo | Sube los graves (quita contrabajo y metales graves) | Quita percusión grande y metales | Tríadas → acordes con add9/sus2; menos ♭VI–♭VII | Menos de *f*; reverb más corta; piano/cuerdas solas |
| **"Más épico"** | Medio tiempo sentido (pulso al doble, armonía a la mitad) | Amplía: contrabajo + violines en octavas agudas | Agrega metales al unísono, percusión grande, coro | Quintas abiertas, ♭VI–♭VII–i, pedal | *ff*; reverb larga |
| **"Más emotivo"** | −10 % | Melodía al registro cantable alto (violín A4–E6, chelo en registro tenor) | Menos notas, más largas | Suspensiones, iv menor en mayor, mediante | Swells (CC1), legato |
| **"Demasiado triste"** | +10–15 % | Sube todo una 3.ª/5.ª | Agrega pulso en corcheas | Menor → dórico o mayor; iv → IV | Más brillo (violines, celesta) |
| **"Muy cursi / meloso"** | Igual | Quita los violines agudos en octava | Quita la contramelodía | Menos suspensiones; tríadas abiertas | Menos vibrato/legato; más piano seco |
| **"Que no compita con la voz"** | Igual | Vacía C3–C5 (§1.4) | Nivel 1–2 de §6.5 | Ritmo armónico más lento | Sin melodía; ataques suaves |
| **"Más energía / más rápido"** | +10–20 % o subdivide (corcheas → semicorcheas) | Ostinato una octava arriba | Agrega percusión en contratiempo | Ritmo armónico al doble | Staccato, acentos |
| **"Muy genérico / de stock"** | — | — | Quita capas de relleno | Cambia una progresión de 4 acordes por pedal + mediante, o modo menos común (lidio, dórico) | Un color distintivo (instrumento solista, técnica extendida) |
| **"No llega al clímax"** | Rampa de tempo en el build (+5–10 BPM) | Melodía a la nota más aguda del cue en el hit | +1 capa cada 2 compases | La tónica mayor, por primera vez en el hit | Silencio de 0.5 s antes; riser |
| **"Se siente plano / repetitivo"** | Un cambio de tempo o de métrica a mitad | Cambio de octava en la sección B | Quita y vuelve a poner capas (respiración) | Modulación por mediante en la sección B | Cambio de timbre (pizz ↔ arco) |
| **"Más oscuro"** | −5–15 % | Más grave | Igual | Eólico → frigio; acordes menores con ♭6 | Metales graves, sordina, menos agudos |
| **"Más moderno"** | Grilla fija + elementos sintéticos | Sub-bajo | Pulso híbrido (§6.2) | Pedal + 2 acordes; quintas | Sintes, percusión procesada, menos vibrato |

**[aplicar]** Cada nota del usuario se registra en `project.md` con los parámetros que se cambiaron. Así el generador aprende sus preferencias.

---

## 9. Reglas operativas para un generador

Todas son **(inferido)**: valores de partida derivados de la práctica y de las fuentes de arriba. Se ajustan de oído y se registran en `project.md`.

### 9.1 Spotting y forma

1. **Duración mínima de un cue:** 8 s (por debajo, es un stinger). **Mínimo entre cues:** 2 s de silencio, o crossfade de ≥1 compás.
2. **Cobertura** de música en un video de 1–5 min: 60–85 %. **Huecos deliberados:** 2–4, de 1–4 s, junto a las frases clave.
3. **Un clímax por cue**; uno principal por video, a los **70–85 %** de la duración.
4. **Entrada:** en un corte, en una pausa de voz de >0.4 s o en el inicio de una palabra no acentuada. **Nunca** en medio de una palabra acentuada.
5. **Salida bajo voz:** fade de 2–4 s que termina en una pausa. **Salida sin voz:** button o ring-out de 3–6 s.
6. **Plantilla de forma** por duración (§3.2). Las secciones se estiran en compases completos.

### 9.2 Sincronía

7. **Hits duros:** 1–3 por cue, tolerancia ±1 cuadro (33 ms a 30 fps), medida en el **onset del sample**. **Hits suaves:** ±3 cuadros.
8. **Búsqueda de tempo:** barrido de 0.05 BPM en el rango emocional (regla 13), subdivisión de corchea, costo = RMS + 15 ms por hit en contratiempo. Acepta si el error máximo es ≤ 25 ms; si no, compás irregular, rampa o hit fuera de grilla.
9. **Rampa de tempo máxima:** ±15 % en 8 compases (más se oye como error, salvo un accelerando expresivo).
10. **Silencio antes de un hit duro:** 0.3–1.0 s (o un tiempo completo). **Cola después:** ≥1.5 s.
11. **Anticipación:** el acorde del hit puede empezar 1 corchea antes del corte; el golpe de percusión, en el cuadro exacto.
12. **Con house debajo:** el tempo es fijo; los hits se resuelven moviendo el corte (±3 cuadros), con elementos fuera de grilla, o saltando compases.

### 9.3 Tempo por emoción (BPM de la pulsación sentida)

13. Tabla de rangos:

| Emoción | BPM | Notas |
|---|---|---|
| Triste, duelo | 50–66 | Ritmo armónico de 1–2 compases |
| Reflexivo, documental neutro | 60–80 | Arpegio en corcheas da movimiento |
| Tierno, testimonio | 66–84 | |
| Misterio, suspenso | 60–90 (pulso) | Armonía casi inmóvil |
| Asombro | 60–90 | |
| Corporativo inspirador | 100–128 | |
| Humor | 100–140 | |
| Épico | 80–100 (o 160–190 sentido a medio tiempo) | |
| Acción, urgencia | 130–170 | Ostinato en semicorcheas |
| Sobre house | 124 (o 62 a medio tiempo) | Fijo |

### 9.4 Bajo voz

14. **Densidad de ataques** (notas que empiezan por segundo, sumando todas las voces salvo pedales): **≤ 4/s** bajo voz; **≤ 2/s** en la banda C3–C5. Sin voz: libre (un ostinato de semicorcheas a 124 son 8.3/s por sí solo, así que va en un registro que no choca).
15. **Registro vedado para líneas activas:** voz masculina **C3–C5**; voz femenina **G3–G5**. Ahí solo van notas de ≥2 s con velocity ≤ 60.
16. **Melodía:** prohibida bajo voz; un fragmento de motivo (≤ 2 compases) solo en pausas de ≥1.5 s.
17. **Cambios de acorde:** a menos de 150 ms de una pausa de la voz (usa `transcript.json`); si no, se retrasan al siguiente tiempo que caiga en una pausa, o se mantiene el acorde.
18. **Dinámica bajo voz:** velocity 40–75; nada de acentos > 90 salvo en pausas.
19. **Percusión bajo voz:** solo baja (≤ 120 Hz) o muy aguda y suave; nada de platillos.

### 9.5 Armonía y motivos

20. **Un motivo por video**, de 3–5 notas. Aparece completo 3–4 veces como máximo en 3 min; el resto son fragmentos y variantes (§4.3).
21. **Ritmo armónico:** 1 acorde cada 1–2 compases bajo voz; cada 1/2–1 compás en un build; cada 2 tiempos solo en el clímax.
22. **Cadencia perfecta V–I:** solo al final del video o del clímax. En el resto, cadencias eólicas (♭VI–♭VII–i), plagales (iv–I) o finales suspendidos.
23. **Paleta por emoción** (§5.5) como diccionario: `{"epic": {"mode": "aeolian", "progs": [[1,6,3,7],[1,6,7,1]], "voicing": "open5"}, …}`.
24. **Conducción de voces:** acordes en posición cerrada en violas/violines, notas comunes sostenidas, movimiento por grado ≤ 2 semitonos por voz cuando sea posible. Bajo en fundamental o pedal.
25. **Registro de los acordes:** nada de terceras por debajo de C3 (suena turbio): en el grave, solo octavas y quintas.

### 9.6 Textura y builds

26. **Build:** 4 compases (corto), 8 (estándar) o 16 (largo, solo en piezas de >90 s). +1 capa cada 2 compases; subdivisión ×2 a la mitad del build; crescendo de CC1 de 40 a 110.
27. **Drop:** 1 tiempo a 1 compás de silencio (o solo pedal/reverso) antes del "1".
28. **Nivel de textura** (§6.5) por segmento: con voz ≤ 2 (3 en pausas de >1.5 s); sin voz, libre. Nivel 5 máximo 8 compases seguidos.
29. **Humanización:** duraciones al 60–80 % en staccato; velocity con acentos (100–112) y relleno (60–78) ± 4; timing ± 5 ms; legato con solapamiento de 20–40 ms entre notas.
30. **Rangos útiles de los instrumentos** (para no escribir notas que el sample no tiene): consulta el mapa de cada SFZ/SF2 al cargarlo y descarta las notas fuera de rango en vez de transponerlas en silencio.

### 9.7 Orquesta + house

31. **Tonalidad del house medida** antes de escribir (ORQUESTA.md §3.1). Orquesta en la misma tonalidad o la relativa.
32. **Rol por segmento:** A (color) bajo voz, B (diálogo) en montajes, C (orquesta lidera) en un clímax de 8–16 compases (§7.2).
33. **Un solo bajo**: el del house o el contrabajo.
34. **Cambios de rol** solo en el "1" de un compás que inicia una frase de 4 u 8.

### 9.8 Revisión

35. **Cada nota del cliente** se traduce con la tabla de §8.2 a ≤ 3 cambios de parámetros, se renderiza y se compara con la versión anterior en el mismo tramo.
36. **Verificación:** renderiza, mide los onsets de los hits contra los cuadros objetivo (tolerancia de la regla 7) y comprueba la relación voz/música con `music_mix.py --bed-only` (ORQUESTA.md §9, paso 7).

---

## Fuentes

**Spotting, proceso y documental**
- [Film Scoring Tips — spotting y edición musical](https://filmscoringtips.com/?p=537) · [temp music](https://filmscoringtips.com/?p=1331)
- [Packt — *Scoring to Picture in Logic Pro*: spotting session, hit points, tempo maps](https://packtpub.com/en-MT/product/scoring-to-picture-in-logic-pro-9781837636891/chapter/chapter-1-understanding-film-music-industry-standards-2/section/what-is-a-spotting-session-ch02lvl1sec05)
- [CreativeLive — *Modern Approach to Film Composing*, "Spot the Film"](https://site.creativelive.com/class/modern-film-composing/lessons/spot-the-film)
- [Soundbridge — Spotting session](https://soundbridge.io/spotting-session-film) · [Syncing in Film Score](https://www.soundbridge.io/syncing-film-score)
- [Documentary.org — Miriam Cutler, "Minding Your Beats and Cues"](https://documentary.org/feature/minding-your-beats-and-cues-tips-working-composer) · ["You Shoot, They Score"](https://www.documentary.org/feature/you-shoot-they-score-film-composers-tips-finding-right-musical-accompaniment)
- Richard Davis, *Complete Guide to Film Scoring* (Berklee Press, 2.ª ed. 2010) — [índice](https://libcat.library.tamu.edu/Record/in00002644064/TOC). Fred Karlin y Rayburn Wright, *On the Track* (Routledge) — capítulos "Spotting the Film" y "Temp Tracks". (Consultados solo por índice; no se leyó el texto.)

**Sincronía**
- [Ryan Leach — The Three Fundamental Principles of Film Scoring](https://ryanleach.squarespace.com/blog/2015/08/05/the-three-fundamental-principles-of-film-scoring)
- [Frans Absil — Film Music Tempo Calculation Tool](https://fransabsil.nl/htm/eventhit.htm)
- [Phaedrus Audio — Music to Picture (click books)](https://phaedrus-audio.com/music_2_picture.htm)
- [Harman — David Newman y el sistema Newman](https://pro.harman.com/insights/?p=1606) · [Sweetwater — Streamer](https://www.sweetwater.com/insync/streamer/)
- [iZotope — Writing music to picture](https://www.izotope.com/en/learn/writing-music-to-picture-film-tv-beyond.html) · [Morphic — Syncing sound effects](https://morphic.com/resources/how-to/how-to-sync-sound-effects-to-video)
- [Wikipedia — Mickey Mousing](https://en.wikipedia.org/wiki/Mickey_Mousing) · [StudioBinder — Mickey Mousing](https://www.studiobinder.com/blog/mickey-mousing/)

**Diálogo**
- [Thinkspace — How to Underscore](https://thinkspace.ac.uk/blog/blog-how-to-underscore/)
- [Foro VSL — Orchestrating with open space for dialog](https://forum.vsl.co.at/topic/11371/orchestrating-with-open-space-for-dialog/28?page=1)
- [MasterClass — Hans Zimmer, "Scoring Under Dialogue"](https://www.masterclass.com/classes/hans-zimmer-teaches-film-scoring/chapters/scoring-under-dialogue) (descripción del capítulo)

**Armonía en cine (teoría)**
- [Morgan Patrick — "Fantasy Fifth", *Integral* 36](https://theory.esm.rochester.edu/integral/36-2023/patrick/)
- [Scott Murphy — The Major Tritone Progression in Recent Hollywood Science Fiction Films, MTO 12.2](https://mtosmt.org/issues/mto.06.12.2/mto.06.12.2.murphy.php)
- [John Baxter — The Teardrop Chord (SMT-Pod)](https://player.captivate.fm/episode/c1e4e5dc-d631-4834-964f-4213b714568e)
- [Lee & Lee — Chromatic mediants con teoría neo-riemanniana](https://dergipark.org.tr/en/download/article-file/2652050)
- [Donald Greig — *Crimson Tide*: Zimmer y la armonía subliminal](https://riviste.unimi.it/index.php/cinemaetcie/article/view/23447)

**Compositores**
- [Wikipedia — *Jaws* (soundtrack)](https://en.wikipedia.org/wiki/Jaws_(soundtrack))
- [Filmtracks — *Up*](https://www.filmtracks.com/titles/up.html) · [Spiers, *Nota Bene* 5(1)](https://ir.lib.uwo.ca/notabene/vol5/iss1/7)
- [Slashfilm — Göransson, *Oppenheimer*](https://www.slashfilm.com/1448770/composer-ludwig-goransson-oppenheimer-score-exclusive-interview) · [Oscars.org](https://attheacademy.oscars.org/features/ludwig-goransson-oppenheimer-interview)
- [Cyclic Defrost — Jóhannsson](https://www.cyclicdefrost.com/2015/10/johann-johannsson-obsessive-repetition-of-ideas-interview-by-david-sullivan/) · [LAist — órgano de 32 pies en *Sicario*](https://laist.com/shows/the-frame/composer-johann-johannsson-used-a-32-ft-pipe-organ-to-create-suspense-in-sicario)
- [BAFTA — Desplat](https://www.bafta.org/?p=272889) · [Film Independent — *The French Dispatch*](https://www.filmindependent.org/?p=156031) · [BMI — Desplat](https://bmi.com/special/alexandre_desplat)
- [BFI — Thomas Newman](https://www.bfi.org.uk/interviews/scoring-mr-banks-composers-life-hollywood) · [Rick Beato — Thomas Newman](https://rosetta.to/u/rickbeato/how-to-write-like-thomas-newman-secrets-of-film-scoring-part-1) · [Film Score Monthly vía kgsorkney](https://www.kgsorkney.com/uploads/1/4/9/3/14935550/newmanonshawshank_1.pdf)
- [The Wrap — *A House of Dynamite* (Bertelmann)](https://www.thewrap.com/a-house-of-dynamite-editor-composer-sound-designer-interviews)
- [brettworks — New Simplicities (Richter, Arnalds, Frahm)](https://brettworks.com/2016/04/07/new-simplicities-on-the-trickle-down-of-pop-and-soundtrack-aesthetics-in-contemporary-classical-music/) · [Sebastian Zawadzki — artistas similares a Richter](https://www.sebastian-zawadzki.com/artists-similar-to-max-richter)

**Escritura de cuerdas y feedback**
- [Sound on Sound — Arranging Strings, parte 2](https://www.soundonsound.com/techniques/arranging-strings-part-2)
- [Spitfire — guía de orquesta virtual](https://www.spitfireaudio.com/en-us/blogs/editorial/how-to-create-orchestra-music-with-virtual-instruments-a-beginners-guide) · [Spitfire — Programming realistic strings](https://spitfireaudio.com/programming-realistic-strings-part-two)
- [No Film School — How to Compose a More Chaotic Film Score (Darren Fung)](https://nofilmschool.com/compose-a-chaotic-film-score)
- [VI-Control — interpretación de estados de ánimo](https://vi-control.net/community/threads/interpretation-creation-of-moods-in-film-music.66015/post-4147281)
- [MasterClass — Zimmer, Feedback & Revisions](https://www.masterclass.com/classes/hans-zimmer-teaches-film-scoring/chapters/feedback-revisions)

**Límites de esta investigación:** no se leyó el texto de Karlin & Wright ni de Davis (solo los índices); los cursos de Berklee, Spitfire y Hollywood Music Workshop se consultaron de forma indirecta (blogs, manuales); no encontré un análisis armónico académico del estilo post-clásico ni la clasificación completa de Murphy por emoción. Las cifras de §9 son puntos de partida para probar de oído, no normas.
