# Cómo componer por género: investigación y recetas (24-nov-2026)

Esta guía es la referencia del estudio para componer música en estilos que no son orquesta ni deep house. Para esos dos hay guías propias: `COMPOSICION-CINE.md`, `ORQUESTACION.md` y `ORQUESTA.md` para la orquesta, y la sección 3b de `CLAUDE.md` para el house. Aquí está lo que define cada género: tempo, sensación rítmica, patrón de batería, bajo, armonía, instrumentos, forma y mezcla. También dice con qué librería del estudio se toca cada uno.

Convenciones (igual que en `ORQUESTA.md`):
- **(confirmado)** = lo dice una fuente enlazada al final de la sección.
- **(inferido)** = práctica común o criterio propio que no verifiqué en una fuente. Hay que probarlo con medición y con el oído del usuario.
- **[aplicar]** = decisión concreta para el kit (`scripts/compose_kit.py` + `scripts/orch.py`).

Notación de los patrones: una fila = un compás de 4/4 en semicorcheas (16 pasos), `x` = golpe, `X` = acento, `o` = abierto, `g` = nota fantasma (ghost), `.` = silencio.
```
paso:  1 e & a 2 e & a 3 e & a 4 e & a
```

---

## 0. Qué hace que un género suene a ese género

Un género se reconoce por siete cosas, casi siempre en este orden de importancia **(inferido, síntesis de todas las fuentes)**:

1. **Tempo y sensación**: recto, swing, medio tiempo (*half-time*) o ternario. El trap a 140 BPM se siente a 70, y el boom bap vive del swing de la MPC.
2. **La firma rítmica**: el patrón que nadie puede cambiar. En salsa es la clave; en reggaetón, el dembow; en house, el bombo en negras; en bachata, la güira con el bajo en 1, 3 y 4.
3. **El papel del bajo**: anticipado (tumbao de salsa), en la fundamental (house), deslizándose (808 de trap), caminando (jazz) o en octavas (disco).
4. **El vocabulario armónico**: triadas mayores (merengue, cumbia), menor con bVI–bVII (reggaetón, trap), séptimas y novenas (bossa, lo-fi, neo-soul) o dos acordes estáticos (champeta, funk, afro).
5. **La paleta de timbres**: los instrumentos *de verdad* del género. Un dembow con congas orquestales no suena a reggaetón.
6. **La forma**: verso–coro (pop), coro–pregón–mambo (salsa), frases de 8/16 compases con quiebre y drop (electrónica), paseo–merengue–jaleo (merengue).
7. **La estética de mezcla**: seca y al frente (salsa, reggaetón), con vinilo y saturación (lo-fi), con reverb compuerta (synthwave), con el bombo y el bajo en mono y fuertes (todo lo bailable).

**[aplicar]** Cada pieza nueva empieza con una ficha de 7 líneas que responde esos 7 puntos antes de escribir notas. Así se trabajó la salsa del estudio y funcionó.

### 0.1 Cómo verificar sin oír

No puedo escuchar. Cada género se mide igual (`examples/generos/medir.py` hace estas mediciones):
- **Grilla:** los golpes de la firma rítmica (clave, dembow, güira) caen en su posición, con un error mediano menor a 10 ms.
- **Swing medido:** la razón de duración entre la corchea larga y la corta. Recto = 1.0; swing de MPC del 58 % ≈ 1.38; swing de jazz a tempo medio ≈ 1.6–2.0 **(inferido)**.
- **Balance por grupo y por sección:** bombo/bajo, ritmo, armonía y melodía, en RMS por bloques. Todo lo bailable lleva el bombo y el bajo fuertes y en mono.
- **Contra datos reales:** el **Groove MIDI Dataset** (abajo, §22) trae grooves de bateristas profesionales en 18 estilos. De ahí salen la densidad de golpes, las velocidades y el *microtiming* real de cada estilo, para comparar los patrones generados.

---

## 1. Salsa (hecha en el estudio)

- **Tempo:** 180–200 BPM en negras (se baila en 2) **(inferido, práctica)**. Clave 2-3 o 3-2: todo se escribe en ciclos de 2 compases.
- **Forma (confirmado):** cuerpo/verso → montuno (coro–pregón) con subsecciones mambo, moña, diablo y especial. La intro suele ser de metales o de percusión.
- **Firma:**
  ```
  clave 2-3:  . . . . X . . . X . . . . . . . | X . . . . . X . . . . . X . . .
  ```
- **Bajo (tumbao):** toca el "y" del 2 y el 4. El 4 anticipa la fundamental del acorde siguiente y se liga sobre la barra. **Piano montuno:** octavas sincopadas que anticipan el acorde en el "y" del 4.
- **Lecciones del estudio:**
  - Las muestras de VSCO vienen a nivel natural: hay que normalizar cada golpe en el SFZ.
  - La percusión va unos 10 dB por debajo de los metales.
  - Los trombones "murga" son graves, en octavas, con saturación que crece con la dinámica y desafinación de unos 9 cents.

## 2. Cumbia colombiana

- **Instrumentos tradicionales (confirmado):** tambora (el grave), tambor alegre (improvisa y le contesta a la flauta o la gaita), llamador (marca los contratiempos) y maracas. La guacharaca hace el "chu-chucu-chu" característico.
- **Versión orquestal / moderna (inferido):** bajo eléctrico, piano o acordeón, metales o clarinete, güiro o guacharaca, congas y timbal.
- **Tempo (inferido):** unos 85–100 BPM contando la blanca, en 2/2 o 2/4. En 4/4 equivale a 170–200 BPM en negras.
- **Firmas (inferido, a partir de las descripciones confirmadas):**
  ```
  guacharaca: X . x x X . x x X . x x X . x x     (larga hacia abajo + dos cortas: "chu-chucu")
  llamador:   . . x . . . x . . . x . . . x .     (contratiempo de cada negra)
  tambora:    X . . . . . . . X . . x . . . .
  ```
- **Bajo (inferido):** fundamental en el 1 y quinta en el 3, con notas de paso en los contratiempos. La tesis de la UPN (enlace abajo) arma el bajo eléctrico a partir de las células del alegre, la tambora y el llamador.
- **Armonía:** I–V y I–IV–V, mayor, muy estable.
- **[aplicar]**
  - Guacharaca: no hay muestra propia. Sirven el güiro de VSCO/VCSL (golpe largo + 2 cortos) o el Guiro-M/Hit de VSCO, transpuesto un poco más agudo.
  - Llamador: conga (VCSL o VSCO) en toque seco y agudo.
  - Tambora: tumba más el bombo de VSCO.

## 3. Vallenato

- **Trío base (confirmado):** acordeón diatónico, caja (tambor a mano) y guacharaca. Se suma el bajo eléctrico en el vallenato moderno.
- **Los cuatro aires (confirmado):** son, paseo, merengue y puya. La puya es la más rápida; el son es lento y melancólico, con acento en los bajos del acordeón.
- **Métrica: las fuentes chocan.** Wikipedia: son y paseo en 2/4, merengue y puya en 6/8. Otra fuente pone el paseo en 4/4. **[aplicar]** Antes de componer un vallenato, escuchar una referencia con el usuario y confirmar la métrica del aire elegido.
- **Acordeón:** no hay acordeón diatónico libre en SFZ (busqué en sfzinstruments, Pianobook y MuseScore).
  - **Weresax** de Karoryfer (CC0) trae un "saxcordion": un acordeón simulado hecho con el saxo.
  - **MuseScore General** (MIT) trae Acordeón (GM 21), Bandoneón (23) y Acordeón italiano. Se toca con fluidsynth, que ya está instalado.
  - Ninguno es un Hohner de botones de verdad: **la limitación más grande de esta guía.**
- **Armonía (inferido):** I–IV–V mayor y algún II7 o VI menor. Las melodías del acordeón van en terceras y sextas.

## 4. Champeta

- **Origen (confirmado):** fusión de soukous, highlife, mbaqanga y juju con compás haitiano, zouk y soca. La guitarra brillante y en cascada viene del *sebene* del soukous congoleño.
- **Instrumentos (confirmado):** voz, batería, guitarras eléctricas, bajo, congas y sintetizador para efectos rítmicos.
- **Armonía (confirmado, fuente menor):** dos o tres acordes estáticos que repiten, para que mande el groove.
- **Tempo:** no encontré una fuente con el BPM. **(inferido)** unos 120–140; medirlo en una referencia antes de componer.
- **[aplicar]**
  - Guitarra: Shinyguitar o Black-and-Green de Karoryfer, limpias, en semicorcheas arpegiadas en el registro agudo.
  - Bajo: Fashionbass o Black-and-Blue.
  - Batería: Big Rusty con bombo en negras y redoblante sincopado.
  - Sintetizador: Surge XT.

## 5. Reggaetón / dembow

- **Tempo (confirmado):** 85–100 BPM, algunos temas actuales hasta 110. Para practicar, 90.
- **Firma (confirmado: bombo en negras + redoblante fuera de la grilla, con raíz en el tresillo 3:2):**
  ```
  bombo:      X . . . X . . . X . . . X . . .
  redoblante: . . . x . . x . . . . x . . x .     (el dembow: "a" del 1, "y" del 2, "a" del 3, "y" del 4)
  hi-hat:     x . x . x . x . x . x . x . x .     (o semicorcheas con swing leve)
  ```
- **Producción (confirmado):**
  - Bombo profundo y redondo, con poco *click*; ojo con sobrecomprimir las colas.
  - Swing moderado en las semicorcheas y redobles de semicorchea con velocidad variada.
  - Cambiar el sonido del bombo y del redoblante entre secciones; capas de *clap*.
- **Armonía (confirmado):** menor. VI–i–VII y i–VII son los más usados; i–VI–III–VII es el lazo menor de cuatro acordes.
- **Bajo (inferido):** 808 o sub en la fundamental, siguiendo al bombo con alguna anticipación del tresillo.
- **[aplicar]**
  - Batería: hoy el estudio no tiene una caja de ritmos de calidad. El bombo y el 808 se sintetizan (`sc.sub808` ya existe) o se hacen con Surge XT. El redoblante y el *clap* salen de VCSL (Claps, Snare Modern) o de Big Rusty, cortos y secos.
  - Armonía: pad en Surge XT y piano "pluck".

## 6. Bachata

- **Instrumentos (confirmado):** requinto (guitarra líder: arpegios y respuestas a la voz), segunda (guitarra rítmica), bajo, bongó y güira.
- **Tres ritmos por canción (confirmado):** derecho en los versos, majao en los coros y mambo en las partes instrumentales, más sueltas.
- **Bajo (confirmado):** toca los tiempos 1, 3 y 4, se salta el 2 ("1, (2), 3, 4") y coincide con los bajos de la segunda.
- **Bongó en el derecho (confirmado):** el golpe más agudo va en el 1 y el 3, y el más grave en el 4.
- **Güira (confirmado):**
  - majao: los cuatro tiempos con raspados más largos;
  - mambo: patrón fijo "1, 2-y, 3, 4-y".
- **Tempo (inferido):** unos 120–140 BPM.
- **Armonía (inferido):** menor, i–iv–V7 o i–VI–VII–V. El requinto adorna con arpegios en terceras.
- **[aplicar]**
  - Requinto: no hay guitarra de nylon ni acústica libre en SFZ. Opciones: Nylon Guitar de MuseScore General (GM 24); Shinyguitar en su versión acústica (tiene muestras acústicas de la archtop); o la MDM Classical Guitar de Pianobook (licencia sin confirmar).
  - Güira: Shaker o Cabasa de VCSL más un raspado del güiro, agudo.

## 7. Merengue

- **Instrumentos (confirmado):**
  - típico: acordeón, tambora (dos parches: palo en uno y mano en el otro) y güira, que mantiene la subdivisión continua;
  - orquestal: saxos, metales y piano (Tatico Henríquez sumó el saxo al acordeón).
- **Tempo (confirmado):** unos 120–160 BPM; el mambo, hasta unos 186.
- **Forma (confirmado):** paseo → merengue → jaleo. El paseo suele omitirse; el jaleo alterna partes vocales e instrumentales. Ritmos de tambora: merengue derecho, pambiche y maco. El quintillo (5 notas en 2 tiempos) es central para los puristas.
- **Güira (inferido):** corcheas con acento en el tiempo y un raspado largo en el 1.
- **Bajo (inferido):** fundamental y quinta en tiempos anticipados, similar al tumbao pero más cuadrado.
- **Armonía:** mayor, I–IV–V. Los saxos tocan los "mambos": riffs repetitivos en terceras, en semicorcheas.
- **[aplicar]**
  - Saxos: Weresax (alto, CC0) y el saxo tenor de VCSL (CC0); para el barítono, Bear Sax (CC0).
  - Tambora: tumba de VSCO más un golpe seco de aro.
  - Piano: SSO.

## 8. Trap

- **Tempo y sensación (confirmado):** 140 BPM (rango 130–160, hasta 200) en medio tiempo: el pulso se siente a 70. El redoblante cae en el 3 de cada compás (o en los pasos 5 y 13 de una grilla de 16 a medio tiempo), con *clap* encima.
- **Hi-hats (confirmado):** corcheas o semicorcheas, con redobles de fusas (1/32) antes de algunos redoblantes o al final de frases de 4 compases, más tresillos y velocidad variada.
  ```
  (compás de 140 BPM, medio tiempo)
  bombo:      X . . . . . . x . . X . . . . .
  redoblante: . . . . . . . . X . . . . . . .
  hi-hat:     x x x x x x x x x x x x xxxxxxxx    (fusas al final)
  ```
- **808:** tono afinado a la tonalidad, con *glide* entre notas y saturación. Debe oírse en celular (`sc.sub808` ya agrega la capa de armónicos).
- **Armonía (confirmado):** elementos melódicos oscuros, menor. **(inferido)** Frigio y menor armónica, campanas o pluck y pads tristes.
- **[aplicar]** 808 sintetizado con glide (`sub808(glide=…)`), hi-hats de VCSL (Hi-Hat Cymbal) o de Surge XT, campanas con VCSL (Glockenspiel, Vibraphone) y una melodía en Surge.

## 9. Boom bap y lo-fi hip hop

- **Boom bap (confirmado en una fuente):** swing de MPC del 50–60 % en los hi-hats y la batería tocada 10–30 ms tarde. Tempo 85–90 BPM; el lo-fi, más lento (75–84).
  ```
  bombo:      X . . . . . . . . . X . . . . .     (con "a" del 2 o "y" del 3 opcionales)
  redoblante: . . . . X . . . . . . . X . . .
  hi-hat:     x . x . x . x . x . x . x . x .     (con swing)
  ```
- **Paleta (confirmado):** Rhodes cálido, samples de jazz, piano picado (*chopped*), bajo analógico, crepitar de vinilo y siseo de cinta.
- **Armonía (inferido):** m7, maj7, m9, ii–V sin resolver y acordes con la 7.ª en el grave.
- **Mezcla lo-fi (inferido):** pasa-bajos en unos 6–8 kHz, bitcrush leve, *wow/flutter* de cinta (modulación de tono de ±5–10 cents) y saturación.
- **[aplicar]**
  - Rhodes: no hay Rhodes libre para uso comercial; los jRhodes son NC y quedan descartados. En su lugar, las E-Pianos de Greg Sullivan (CC-BY-3.0, con crédito: Wurlitzer, Pianet y CP80) o el FM Piano del TX81Z de VCSL (CC0).
  - Swing: el kit necesita un parámetro `swing` por pista (ver §21).
  - Efectos: pedalboard (Bitcrush, LowpassFilter, Distortion, Chorus).

## 10. House: deep, tech y clásico

Es el género por defecto del estudio (ver la sección 3b de `CLAUDE.md`). Lo confirmado:
- **Tempo:** clásico y deep 120–124 BPM; tech house 126–128.
- **Batería:** bombo en cada tiempo, *clap* en 2 y 4, hi-hat abierto en los contratiempos y cerrado en negras para darle presencia al bombo.
  ```
  bombo:    X . . . X . . . X . . . X . . .
  clap:     . . . . X . . . . . . . X . . .
  hat ab.:  . . o . . . o . . . o . . . o .
  ```
- **Forma:** frases de 8 o 16 compases. Los elementos entran por bloques (bombo, hi-hat en el compás 9, bajo en el 17). Antes del quiebre se saca un elemento un compás, y al final de la frase se manda el *clap* a una reverb enorme.

## 11. Techno

- **Tempo (confirmado):** unos 120–130 BPM; el techno de Berlín y el *rolling* van más rápido **(inferido, 128–140)**.
- **Bajo (confirmado):** según el subgénero, puede rebotar y ser melódico, ser sutil y minimalista, o un drone ominoso.
- **(inferido)**
  - Bombo con "rumble": el bombo mandado a una reverb oscura y con pasa-bajos, sidechain y saturación.
  - Percusión metálica en semicorcheas y automatizar filtros durante 16–32 compases.
- **[aplicar]** Bombo sintetizado, rumble con la sala de `orch` o la Reverb de pedalboard más un pasa-bajos, y sintes en Surge XT (tiene secuenciador y LFO).

## 12. Drum and bass

- **Tempo (confirmado):** 165–185 BPM; 174 es el estándar. El *amen break* sale de "Amen, Brother" (The Winstons). El *reese* es un bajo grave de dientes de sierra desafinados, de Kevin Saunderson.
- **Patrón de dos pasos (inferido):**
  ```
  bombo:      X . . . . . . . . . x . . . . .
  redoblante: . . . . X . . . . . . . X . . .
  ```
- **Liquid (confirmado):** la rama más melódica, con pads, arpegios y bajos más suaves.
- **[aplicar]** No se usa el *amen* grabado: hay dudas de derechos y no lo tenemos. Se arman breaks propios con Big Rusty o Virtuosity, cortados y re-secuenciados. El reese, en Surge XT.

## 13. Afrobeats y amapiano

- **Afrobeats (confirmado):**
  - Tempo según la fuente: 95–115 o 100–130; empezar en unos 105.
  - Una capa tipo clave 3-2 y, por lo general, sin bombo en negras (en eso se distingue del amapiano).
- **Amapiano (confirmado):**
  - Tempo de 108 a 115 BPM, con 112 como punto de partida.
  - El *log drum* es un sonido híbrido entre bombo, 808, bajo de sinte y tambor de madera. Se afina a la tonalidad, se empieza por las fundamentales y se mete en los huecos del bombo. Va doblado por un sub con la misma envolvente.
  - Shaker continuo en semicorcheas (2–3 capas paneadas, cada una con su acento) y hi-hat abierto en los contratiempos.
  - El mismo swing en la batería, la percusión y el *log drum*.
- **Armonía (inferido):** piano jazzeado (m9, maj9) en acordes largos y pads.
- **[aplicar]**
  - *Log drum*: sintetizado (seno con caída de tono rápida y algo de ruido de golpe) o un patch de Surge.
  - Shakers: VCSL (Shaker Large/Small, Cabasa), tres capas.
  - Piano: SSO o VCSL.

## 14. Funk y disco

- **Funk (confirmado):**
  - Notas fantasma: redoblante suave (1–3 de 10) en las "e" y las "a", sobre todo la 2.ª y la 4.ª semicorchea.
  - El hi-hat se quita donde suena el redoblante, como lo tocaría un baterista. Hay *barks* (hi-hat abierto corto).
  ```
  hi-hat:     x x x x x x x x . x x x x x x o
  redoblante: . g . . X . . g . g . . X . . g
  bombo:      X . . x . . x . . . X . . . . .
  ```
- **Metales de funk (confirmado):**
  - Ataques staccato como de ametralladora, que funcionan como parte de la sección rítmica.
  - Unísonos apretados y potentes; la trompeta líder fuerte.
  - Tempo para el máximo funk: 104–106 BPM.
- **Disco (confirmado):** bombo en negras, hi-hat en semicorcheas a dos manos y hi-hat abierto en los contratiempos. **(inferido)** 110–125 BPM, bajo en octavas, cuerdas en *stabs* y glissandos.
- **[aplicar]**
  - Batería: Virtuosity (CC0) o Big Rusty, con las notas fantasma en `v≈20–35`.
  - Metales: los que ya armamos para la salsa.
  - Bajo: Fashionbass/Black-and-Blue, más el bajo slap de Surge si hace falta.
  - Guitarra: Emilyguitar/Shinyguitar en rasgueo muteado de semicorcheas.

## 15. Pop

- **Curva de energía (confirmado):**
  - el verso arranca más bajo que el pre-coro, y el pre-coro más bajo que el coro;
  - el pre-coro (2–4 compases) acumula tensión hacia el coro, que es el pico.
- **Arco armónico (confirmado):** tónica → predominante → dominante → tónica, repartido entre verso, pre-coro y coro.
- **(inferido)**
  - Lazos I–V–vi–IV y vi–IV–I–V.
  - El coro suma capas (2.ª guitarra, pad, *claps*, voces dobladas) y un salto de registro en la melodía.
  - El segundo verso varía algo respecto del primero, y antes del último coro va un puente o un *drop* a solo voz y piano.
- **[aplicar]** En la ficha de 7 líneas, un mapa de energía por sección (de 1 a 5). `check.py` mide el RMS por sección y debe crecer como lo dice el mapa.

## 16. Rock

Lo que sigue es todo **(inferido)**; no busqué fuentes de rock.
- **Tempo y batería:** 100–140 BPM; bombo en el 1 y el 3, redoblante en el 2 y el 4, hi-hat o ride en corcheas.
- **Guitarras:** *power chords* (fundamental + quinta) con distorsión, dobladas y paneadas a los lados.
- **Bajo:** corcheas sobre la fundamental.
- **Forma:** como el pop, más un solo de guitarra.
- **[aplicar]** La distorsión se hace con pedalboard (Distortion + un IR de gabinete por convolución) sobre Emilyguitar o Black-and-Green limpias. Hay que probar que el *power chord* no se embarre: medir la intermodulación.

## 17. Jazz (swing)

- **Walking bass (confirmado):**
  - tiempo 1 = fundamental; tiempo 2 = nota de la escala; tiempo 3 = nota del acorde que no sea la fundamental; tiempo 4 = nota de aproximación a la siguiente fundamental (cromática desde medio tono arriba o abajo, diatónica o por quinta);
  - variante: dos notas cromáticas seguidas hacia la fundamental.
- **Ride (inferido, "spang-a-lang"):** negra en el 1, corcheas con swing en el 2-y, negra en el 3 y corcheas en el 4-y. El hi-hat con el pie en el 2 y el 4.
- **Armonía (confirmado):** ii–V–I con voicings *drop 2* y *drop 3*.
- **[aplicar]**
  - Batería: Virtuosity Drums (CC0), un kit de jazz con escobillas y baquetas.
  - Contrabajo: Sneakybass (ya está).
  - Piano y vibráfono: SSO y VCSL.
  - Kit: hace falta `swing` por pista y un generador de walking bass con las 4 reglas de arriba.

## 18. Bossa nova

- **Armonía (confirmado):** séptimas (maj7, m7, 7) con novenas y trecenas. Muchas veces es un ii–V–I, con sustituciones por m6 y disminuidos.
- **Ritmo (confirmado):** acordes de cuatro notas sobre la "clave de bossa", con acento en el 2 y el 4 y un impulso que no es swing. Tiene su propia lógica: no es jazz con barniz latino.
- **Patrones (inferido):**
  ```
  guitarra/rim: X . . X . . X . . . X . . X . .   (clave de bossa, 2 compases: aquí el primero)
  bajo:         X . . . . . x . X . . . . . x .   (fundamental + quinta anticipada, tipo surdo)
  ```
- **Tempo (inferido):** 120–140 BPM, íntimo.
- **[aplicar]** Guitarra de nylon de MuseScore General como respaldo, piano SSO, contrabajo Sneakybass y batería Virtuosity con escobillas.

## 19. Synthwave (años 80)

- **Reverb compuerta en el redoblante (confirmado):**
  - se manda el redoblante a una reverb de cola larga (más de 10 s);
  - se le pone una compuerta con *sidechain* desde el propio redoblante, o se recorta el *release* hasta que la cola sea brillante y percusiva;
  - va mejor con reverbs artificiales que con convolución.
- **Sidechain (confirmado):** pads y bajo se apartan del bombo con sidechain. Grabaciones de campo o siseo de cinta muy bajo dan la atmósfera "polvorienta".
- **(inferido)**
  - 80–118 BPM; arpegios de semicorcheas en sinte.
  - Pads tipo Juno con chorus y bajo en corcheas (octavas o fundamental).
  - Lazo menor i–VI–III–VII (confirmado como lazo menor común).
- **[aplicar]**
  - Sintes: Surge XT.
  - Reverb compuerta: pedalboard (Reverb + NoiseGate), o en numpy con una envolvente que se cierra a los 250–400 ms.
  - Batería: Big Rusty con mucha sala.
  - Piano FM tipo DX: TX81Z de VCSL.

## 20. Cine y orquesta

Ya está cubierto en `COMPOSICION-CINE.md`, `ORQUESTACION.md`, `MOCKUP-MIDI.md`, `ORQUESTA.md` y `GRAVES-INVESTIGACION.md`.

---

## 21. El kit de géneros (`scripts/genre_kit.py`)

**Implementado el 24-nov-2026.** Lo prueba el muestrario `examples/generos/muestrario.py`, que se mide con `examples/generos/medir.py`; los resultados están en §21.1. Uso:
```python
from genre_kit import *                       # extiende compose_kit (todo lo de la orquesta sigue igual)
sc = GenreScore(tempo=92, seed=1, room=ROOMS["seco"])            # salas: seco, estudio, club, sala
prog = chords_bars(["Am", "F", "C", "G"] * 4)                   # un acorde por compás ("F G" = dos)
sc.drums("rock", PATTERNS["dembow"], bar=4, bars=12)            # kits: rock (Big Rusty), jazz (Virtuosity, con percusión GM)
sc.perc("guiro_med", "X...X...X...X...", 0, 16)                 # VCSL (PERC) o percusión GM de Virtuosity (timbal_hi…)
pad = sc.surge_lane("pad", "Pads/MKS-70 Warm Pad", gain_db=-8)  # Surge XT: cualquier patch de fábrica
acc = sc.gm_lane("acordeon", "accordion")                       # fluidsynth + MuseScore General
sc.comp(pad, prog, 0, rhythm="X" + "."*15, n=4, lo=57, hi=76, dur=3.9)  # acordes con conducción de voces
sc.bass(sc.sink("bass_fashion", "clean", name="bass"), prog, 0, style="cumbia")  # root8 octaves offbeat tumbao bachata cumbia reggaeton walking
sc.arp(pad, prog, 0, pattern=(0, 1, 2, 3), step=0.25); sc.trap_hats(2, 10)
sc.swing("jazz_hh", 0.60, grid=0.5); sc.push("jazz_snare", 22)  # el grid es el de las notas que se mueven (8vas → 0.5)
sc.fx("epiano", ("tape", 9, 0.5), ("lp", 6500), ("bitcrush", 12))   # dist sat murga bitcrush lp hp chorus phaser comp delay reverb gated tape gain
sc.duck("pad", "rock_kick", depth_db=6)                         # sidechain al bombo
sc.mix("pluck", gain_db=5)                                      # ajuste por prefijo (pistas y carriles)
sc.render("projects/musica/<proyecto>/out/<pieza>", "<pieza>")
```
- **Golpes:** cada uno se normaliza solo a un pico objetivo (`ROLE_PEAK`, calibración en caché en `projects/musica/generos/cal/`).
- **Patrones:** de 16 pasos (o 12 para tresillo), con `X` acento, `x` normal, `g` fantasma, `o` hi-hat abierto y dígitos 1–9 para la velocidad.
- **Swing:** mueve solo las notas que caen en las posiciones impares de la grilla. Con hi-hats en corcheas hay que usar `grid=0.5`; con `grid=0.25` no se mueve nada (error real del primer render).
- **Pendiente (no verificado):** el choke del hi-hat (`off_by`, que un cerrado corte al abierto). `orch` no lo implementa, así que un abierto sigue sonando aunque entre un cerrado.

### 21.1 Muestrario medido (24-nov-2026)

| Pieza | BPM | Bat. / Bajo / Arm. / Mel. (dB RMS activo) | Master | Groove verificado en el audio |
|---|---|---|---|---|
| reggaetón | 92 | −21.6 / −15.6 / −28.1 / −24.5 | −14.2 LUFS, −1.5 dBFS | dembow: 12/12 golpes en "a" del 1, "y" del 2, "a" del 3, "y" del 4 |
| lo-fi | 82 | −17.6 / −21.8 / −16.9 / −23.9 | −14.2 | swing medido 0.616 (pedido 0.60); redoblante 18 ms tarde vs bombo (pedido 22) |
| cumbia | 92 | −22.0 / −22.9 / −24.0 / −21.4 | −14.2 | guacharaca corta: 64/64 en "y" y 64/64 en "a" |
| funk | 104 | −21.0 / −17.3 / −22.1 / −17.9 | −14.1 | — |
| synthwave | 100 | −22.2 / −20.0 / −25.0 / −25.7 | −14.2 | — |
| trap | 140 | −20.5 / −15.3 / −28.7 / −23.7 | −14.1 | — |

En todas: 0 clics. Hubo que corregir el primer balance:
- lo-fi: la batería estaba 10 dB debajo del Wurlitzer;
- cumbia: la melodía estaba 15 dB debajo de los acordes;
- synthwave: el arpegio estaba 15 dB debajo de la batería.

**[aplicar]** Medir los grupos en cada pieza antes de entregar.

### 21.2 Diseño original

1. **`swing` por pista:** desplaza las semicorcheas (o corcheas) pares con una razón, por ejemplo 0.58 de MPC. También un *microtiming* por instrumento: el redoblante del boom bap 10–30 ms tarde.
2. **`Pattern`:** patrones de 16 pasos en texto, como las grillas de esta guía (`"X...X...X...X..."` con velocidades por letra), para batería y percusión. Así se escribe un dembow en una línea.
3. **Instrumentos del kit para las librerías nuevas:** baterías (Big Rusty y Virtuosity con el mapa GM), guitarras, bajos, saxos, VCSL latino y E-pianos, con rangos medidos y el mismo `PEAK_TARGET` que usa la salsa para normalizar golpes.
4. **Puente con Surge XT** (pedalboard): renderiza una pista con un patch dado a partir de las notas de la partitura y la entrega a `orch` como una pista de audio más (`sc.audio`).
5. **Efectos por pista con pedalboard:** distorsión, bitcrush, chorus, compresor, compuerta y delay. Generaliza el `_dirty_track` de la salsa.
6. **Respaldo con fluidsynth + MuseScore General** para instrumentos que no tienen SFZ libre: acordeón, bandoneón, guitarra de nylon y armónica.
7. **Generadores por género:** `tumbao`, `montuno` (ya escritos en la salsa), `walking_bass`, `dembow`, `guira(ritmo)`, `trap_hats(rolls)`, `four_on_floor`, etc.
8. **Groove MIDI Dataset como referencia:** se compara contra él la distribución de velocidades y el *microtiming* de nuestros patrones, y se pueden tomar grooves reales (CC BY 4.0, con crédito) para baterías de rock, funk, jazz, reggae y afro.

## 22. Fuentes de sonido y datos (licencias verificadas el 24-nov-2026)

Lo que ya está en `tools/samples/`: VSCO 2 CE (CC0), Sonatina (CC Sampling+), graves de Sonniss y OpenGameArt, y los bajos Growlybass, Sneakybass y Caveman (CC0).

**Descargado y probado el 24-nov-2026**, en `tools/samples/generos/` (5.6 GB; lo instala `install.sh`). Surge XT va en `tools/plugins/` y sus patches en `~/Library/Application Support/Surge XT/`. Las pruebas se rehacen con `examples/generos/probar_librerias.py`.

### 22.1 Resultado de las pruebas (motor `orch.py`)

| Instrumento (programa) | ¿Suena? | Pico | Nota |
|---|---|---|---|
| Big Rusty `Programs/02-basic.sfz` | sí, 19 de 21 teclas con ataque | −9 dB | Usar los programas de `Programs/`; las variantes de `default/` y `ekit/` no cargan |
| Virtuosity `Programs/02-full-kit.sfz` | sí, 41 de 48 | −3 dB | Trae **timbales (13" y 14"), bongós, congas, güiro, cuíca, shakers, cencerro y claves**: cubre la percusión latina que faltaba |
| Black&Green `05-green_staccato`, `07-black_twang` | sí | −7 / −9 dB | Hay programas con keyswitch (01–03) |
| Shinyguitar `main.sfz` | sí | −7 dB | Necesita la variable `$sample_dir` de su `.bank.xml` (ahora `orch` la lee) |
| Emilyguitar `emily_clean` | sí | −11 dB | |
| Fashionbass `fashionbass_clean` | sí | −6 dB | |
| Black&Blue `05-darkblack_pluck` | sí | −13 dB | |
| Weresax `Sax.sfz` | sí | −7 dB | |
| Weresax `saxcordion.sfz` | sí, **muy bajo** | −34 dB | Subirle unos +20 dB; depende de CC (expresión) |
| Bear Sax `1-solo-mono` | sí | −17 dB | |
| Wurlitzer, CP80 (Greg Sullivan) | sí | −8 dB | |
| VCSL: saxo tenor, vibráfono, bongós, conga, güiro, shaker, cajón, hi-hat | sí | −3 a −26 dB | El güiro viene a −26 dB: normalizar con `PEAK_TARGET` como en la salsa |
| MuseScore General (fluidsynth): acordeón, acordeón italiano, bandoneón, nylon, saxo alto | sí | −13 a −17 dB | Calidad GM: sirve de respaldo, no como instrumento principal |
| Surge XT (pedalboard + `scripts/surge.py`) | sí, 8 categorías probadas | −1 a −12 dB | 637 patches de fábrica y 2.371 de terceros |
| Groove MIDI Dataset | 1.150 MIDI leídos con pretty_midi | — | rock 341, funk 160, jazz 101, latin 97, hiphop 95, soul 63, afrocuban 60, punk 58, neworleans 53, country 29, pop 27, reggae 20, gospel 19, afrobeat 13; 503 grooves y 647 rellenos |

**Cambio en `scripts/orch.py`:** los `#include` ahora se resuelven relativos al `.sfz` raíz, como dice la especificación, y se leen los `<Define>` del `.bank.xml` de Sforzando. Se verificó que las 695 librerías anteriores cargan idénticas; de paso empezó a cargar el `main.sfz` de Caveman, que antes daba 0 regiones.

**Surge XT desde Python (`scripts/surge.py`):** pedalboard no lee `.fxp`. El cargador reemplaza el chunk "sub3" dentro del estado VST3 de JUCE (que va en base64 de JUCE) y después procesa un bloque vacío de calentamiento, porque Surge aplica el patch en el hilo de audio. Sin ese bloque, la primera nota sale en silencio.
```python
from surge import Surge, list_patches
s = Surge("Basses/FM Bass 1")
y = s.render([(36, 0.0, 0.5, 110), (43, 0.5, 0.5, 100)], seconds=2)   # (nota, t0 s, dur s, vel) → (2, n) a 48 kHz
```

**Avisos de la medición:**
- **Afinación con pyin:** la mediana sale en escalones de 1.3 y 8.7 cents por la resolución de pyin, así que solo descarta errores gruesos.
- **Clics:** el detector marca 33 "clics" en el shaker de VCSL y 6 en Virtuosity. Son transientes de ruido de esas muestras, no cortes; hay que confirmarlo cuando se usen en una pieza.

### 22.2 Créditos obligatorios (CC BY)

Toda pieza que use estas librerías debe llevar el crédito en sus notas o en la descripción del video:
- Groove MIDI Dataset: "Groove MIDI Dataset © Google LLC, CC BY 4.0" (Gillick et al., 2019).
- Greg Sullivan E-Pianos: "E-Pianos por Greg Sullivan, CC BY 3.0".

Surge XT (GPL-3) y pedalboard (GPL-3) no imponen nada sobre el audio que producen.

### 22.3 Tabla de lo descargado

Catálogo de sfzinstruments.github.io, con la licencia leída en cada repositorio de GitHub:

| Librería | Qué es | Licencia | Descarga | Para |
|---|---|---|---|---|
| Groove MIDI Dataset (solo MIDI) | 1.150 grooves de bateristas reales, 18 estilos | CC BY 4.0 (crédito a Google/Magenta) | 3.1 MB | Patrones y microtiming reales |
| Virtuosity Drums | Kit de jazz, baquetas y escobillas | CC0 | 1.17 GB | Jazz, bossa, funk, soul |
| Big Rusty Drums | Kit acústico grande (más de 4.400 muestras) | CC0 | 591 MB | Pop, rock, synthwave, breaks |
| Black And Green Guitars | Dos guitarras eléctricas hollowbody | CC0 | 460 MB | Champeta, pop, rock, funk |
| Shinyguitar | Archtop eléctrica y acústica | CC0 | 351 MB | Jazz, bossa, champeta, requinto |
| Emilyguitar | Gibson SG | CC0 | 99 MB | Rock, funk |
| Fashionbass | Bajo tipo Jazz Bass | CC0 | 301 MB | Pop, funk, cumbia, reggaetón |
| Black And Blue Basses | Dos bajos de 5 cuerdas | CC0 | 962 MB | Graves extendidos, R&B, trap |
| Weresax | Saxo alto + "saxcordion" (acordeón simulado) | CC0 | 188 MB | Merengue, funk, vallenato (aproximado) |
| Bear Sax | Saxo barítono Conn de 1926 | CC0 | 125 MB | Merengue, funk, ska |
| VCSL (selección) | Bongós, conga, güiro, shakers, cabasa, cajón, agogó, claps, cencerros, hi-hat, vibráfono, marimba, saxo tenor, kalimbas, FM piano del TX81Z | CC0 | ~470 MB (de 5.9 GB) | Percusión latina y afro, lo-fi, synthwave |
| Greg Sullivan E-Pianos | Wurlitzer, Pianet y CP80 | CC-BY-3.0 (crédito) | 18 MB | Lo-fi, neo-soul, pop |
| MuseScore General (.sf3) | Soundfont GM completo: acordeón, bandoneón, nylon, saxos, kit TR-808 | MIT | 38 MB | Respaldo de lo que no existe en SFZ |
| Surge XT 1.3.4 | Sintetizador híbrido, más de 2.800 patches y 700 wavetables | GPL-3.0 | 397 MB | 808, reese, pads, leads, arpegios, log drum |
| pedalboard + mido + pretty_midi + pyloudnorm | Python: tocar VST3, efectos, MIDI, loudness | GPL-3.0 / MIT | ~30 MB | Pegamento del kit |

Descartados:
- **jRhodes3c/3d y Rickenbacker 4001:** licencia no comercial (NC).
- **MF Tin Whistle:** CC BY-NC-SA 3.0.
- **Amen break:** derechos dudosos.
- **Packs de cajas de ritmo "808/909" de terceros:** sin licencia clara; esos sonidos se sintetizan.
- **E-GMD (90 GB):** demasiado pesado para lo que aporta sobre el GMD.

## Fuentes

- Salsa: [Salsa (estructura musical)](https://en.wikipedia.org/wiki/Salsa_(musical_structure)), [Coro-pregón](https://en.wikipedia.org/wiki/Coro-preg%C3%B3n).
- Cumbia: [Cumbia (Wikipedia)](https://Www.wikipedia.org/wiki/Cumbia), [Orphiq: What is cumbia](https://orphiq.com/resources/what-is-cumbia), [Reverb: Latin beats, cumbia](https://reverb.com/news/latin-beats-how-to-play-the-cumbia-style), [Tesis UPN (bajo desde las células folclóricas)](https://repositorio.upn.edu.co/bitstreams/bfe64022-4c23-44a8-bf41-47e01d0ae62b/download).
- Vallenato: [Vallenato (Wikipedia)](https://en.wikipedia.org/wiki/Vallenato), [Smithsonian Folkways](https://folkways-media.si.edu/docs/folkways/artwork/SFW40546.pdf), [World Music Central](https://worldmusiccentral.org/?p=6179).
- Champeta: [Champeta (Wikipedia)](https://en.wikipedia.org/wiki/Champeta), [NPR](https://www.npr.org/2016/01/15/462966802/songs-we-love-tribu-bahar-made-in-tribu-bahar), [EcuRed](https://www.ecured.cu/Champeta_(g%C3%A9nero_musical_de_Colombia)), [Tesis U. Distrital](https://repository.udistrital.edu.co/items/01b30c6b-4e5f-4b13-b39f-1042562d1565).
- Reggaetón: [MusicRadar: reggaeton beat](https://www.musicradar.com/news/beat-building-how-to-produce-a-reggaeton-beat), [UJAM: dembow groove](https://www.ujam.com/tutorials/how-to-make-a-dembow-groove/), [Native Instruments](https://www.native-instruments.com/blogs/blog/reggaeton), [Soundation](https://soundation.com/make-music/music-genres/how-to-make-reggaeton), [Mixed In Key](https://mixedinkey.com/?p=1359).
- Bachata: [Rocksmith+: Breaking down bachata 1](https://www.ubisoft.com/en-us/game/rocksmith/plus/news-updates/4JGuRsatSHe2lZ4XuGxuUF/breaking-down-bachata-part-1-overview), [parte 2: percusión](https://ubisoft.com/en-au/game/rocksmith/plus/news-updates/3DgS3IltlNGQk5RL2CvHgZ/breaking-down-bachata-part-2-percussion), [parte 3: guitarras](https://ubisoft.com/en-gb/game/rocksmith/plus/news-updates/42YP2fih1AY3wVyZhWhLrZ/breaking-down-bachata-part-3-guitars).
- Merengue: [Merengue (Wikipedia)](https://www.wikipedia.org/wiki/Merenque), [Soundbrenner](https://www.soundbrenner.com/blogs/articles/merengue-rhythm), [Clark College, clínica de percusión latina](https://www.clark.edu/about/arts-events/music/jazz_festival/documents/latinpercussionclinicfernandez2020.pdf).
- Trap: [MusicRadar: 10 trap tricks](https://www.musicradar.com/tuition/tech/10-tricks-every-trap-producer-should-know-638684), [Native Instruments](https://www.native-instruments.com/blogs/blog/how-to-make-a-trap-beat), [eMastered: trap drum patterns](https://emastered.com/blog/trap-drum-patterns).
- Boom bap / lo-fi: [Output: J. Cole type beat](https://output.com/blog/j-cole-type-beat), [Attack: boom bap](https://www.attackmagazine.com/technique/boom-bap-with-toontrack/), [MusicRadar: lo-fi](https://musicradar.com/news/beat-building-how-to-make-lo-fi-hip-hop-beat).
- House / techno: [MusicRadar: classic house](https://www.musicradar.com/news/beat-building-how-to-make-classic-house), [Beat Kitchen: arrangement](https://beatkitchen.io/guides/electronic-music/06-arrangement-and-energy/), [Native Instruments: techno](https://www.native-instruments.com/blogs/blog/how-to-make-techno), [Attack: rolling techno](https://www.attackmagazine.com/technique/beat-dissected/rolling-techno/).
- Drum and bass: [Drum and bass (Wikipedia)](https://en.wikipedia.com/wiki/DnB).
- Afro / amapiano: [Roland: amapiano](https://articles.roland.com/?p=67237), [Splice: Kooldrink](https://splice.com/blog/?p=34710), [Inspired by Beatz: log drum](https://www.inspiredbybeatz.com/en/amapiano-production-how-the-log-drum-sound-is-created/), [Orphiq: amapiano](https://orphiq.com/resources/what-is-amapiano), [Bay Eight: afrobeats](https://bayeight.com/blog/how-to-make-an-afrobeats-banger/).
- Funk / disco: [MusicRadar: ghost notes](https://musicradar.com/tuition/tech/how-to-add-groove-and-pace-to-a-beat-using-ghost-notes-625526), [MusicRadar: disco beat](https://musicradar.com/how-to/how-to-program-a-typical-disco-drum-beat), [MusicRadar: hi-hat barks](https://www.musicradar.com/how-to/next-level-grooves-part-2-hi-hat-barks), [Mix: Tower of Power, What Is Hip?](https://www.mixonline.com/recording/classic-tracks-tower-powers-what-hip-375169), [Sound On Sound](https://www.soundonsound.com/node/4911247).
- Pop: [Soundfly: scaffolding](https://flypaper.soundfly.com/write/scaffolding-song-structure/), [Music Theory Online: teleología verso–pre-coro–coro](https://www.mtosmt.org/ojs/index.php/mto/article/view/864/206), [MusicRadar: arrangement template](https://musicradar.com/news/song-arrangement-template-explained).
- Jazz / bossa: [Fundamental Changes: walking bass](https://www.fundamental-changes.com/walking-basslines-on-guitar/), [The Jazz Piano Site: walking bass](https://www.thejazzpianosite.com/jazz-piano-lessons/jazz-chord-voicings/walking-bass-lines/?amp=1), [Guitar World: bossa](https://www.guitarworld.com/lessons/jazz-guitar-corner-basic-bossa-rhythm-guitar), [Learn Jazz Standards: bossa](https://learnjazzstandards.com/blog/bossa-nova-chord-progressions), [Premier Guitar: Brazilian 101](https://www.premierguitar.com/rhythm-rules-brazilian-guitar-101).
- Synthwave: [Audiotent: gated snare](https://www.audiotent.com/blogs/production-tips/gated-snare-reverb), [Loopmasters: gated reverb](https://loopmasters.com/articles/2928-How-to-Make-a-Gated-Reverb-Snare), [MusicRadar: Stranger Things synthwave](https://musicradar.com/how-to/11-quick-fire-tips-for-creating-stranger-things-style-synthwave), [Mode Audio](https://modeaudio.com/magazine/synthwave-5-production-essentials).
- Librerías: [SFZ Instruments](https://sfzinstruments.github.io/), [VCSL](https://versilian-studios.com/vcsl/), [Groove MIDI Dataset](https://magenta.tensorflow.org/datasets/groove), [Surge XT](https://surge-synthesizer.github.io/), [pedalboard](https://github.com/spotify/pedalboard), [MuseScore General](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/).
