# Diseño de sonido con instrumentos clásicos: investigación y guía (11-nov-2026)

Esta guía complementa el deep house / tech house del estudio (124 BPM, `projects/musica/cues.py` + `scripts/music_mix.py`). Cubre cuerdas (chelo, violín, viola, contrabajo), piano, percusión orquestal, metales graves y coro, para momentos de **tensión, drama, épica y emoción** en documentales cortos, pitches y videos universitarios o de negocios.

Convenciones:
- **[aplicar]** = una decisión concreta para el pipeline del estudio.
- **(confirmado)** = lo dice una fuente enlazada.
- **(inferido)** = criterio propio o práctica común que no verifiqué en una fuente. Hay que probarlo de oído.

No se descargó ningún archivo. Donde se propone una descarga, va con tamaño y licencia para que el usuario la autorice.

---

## 1. Técnicas de cuerda y su efecto narrativo

Una idea de base **(inferido, práctica de composición)**: el chelo y el contrabajo comparten registro con la voz masculina (fundamental de 85–180 Hz y armónicos hasta ~1 kHz). Bajo alguien que habla, las cuerdas graves funcionan como **pulso o pedal**, nunca como melodía. La melodía de cuerdas solo va donde la voz calla.

### 1.1 Ostinato de chelo (spiccato / staccato)

**Qué es.** Una figura corta que se repite en corcheas o semicorcheas, con arco que rebota (spiccato) o notas cortas y separadas (staccato). Es el "motor" del cine de acción moderno.

**Referencias.**
- En *The Dark Knight*, Zimmer y Howard construyen el motivo de Batman con **dos notas (Re y Fa)**, usadas como ostinato de acompañamiento en las cuerdas graves (confirmado, análisis en Film Music Notes).
- Un análisis de la Universidad de Keele describe cómo la secuencia inicial mantiene la urgencia con un bajo que se mueve sobre un pedal y cambia el timbre de las cuerdas en un corte de imagen (confirmado).
- Zimmer contó que usar un recurso de dos notas le pareció arriesgado al principio (confirmado).

**Qué transmite.** Urgencia, proceso en marcha, cuenta regresiva, "algo se está construyendo".

**Dónde usarlo en un video.**
- Bajo una explicación de un problema que escala ("cada mes perdemos…").
- En montajes de proceso (fábrica, código, equipo trabajando).
- En los 8–16 compases antes de una revelación.

**Parámetros (inferido, práctica común).**
- 120–140 BPM en semicorcheas, o 60–70 BPM con sensación de "half-time".
- Tonalidades menores con cuerdas al aire graves, que resuenan: **Re menor, Do menor, La menor, Mi menor**.
- Patrón típico: tónica repetida con acentos cada 3 semicorcheas (3+3+2), que da impulso sin melodía.

**[aplicar]** Es la técnica que mejor convive con el house: a 124 BPM una semicorchea dura 0.121 s y una corchea 0.242 s. Ver §3.

### 1.2 Trémolo (con arco)

**Qué es.** El arco va y viene muy rápido sobre una misma nota, sin ritmo medido. Se oye como un temblor continuo.

**Qué transmite.** Suspenso, inminencia, frío. En pianissimo y agudo suena a misterio; en fortissimo y grave, a amenaza.

**Dónde usarlo.** Bajo la pregunta que abre un documental. Antes de mostrar una cifra mala. En la "tensión silenciosa" antes de un clímax.

**Parámetros (inferido).** No tiene BPM propio: flota sobre cualquier tempo. Funciona mejor en un acorde menor o en un intervalo disonante (segunda menor, tritono) que se resuelve en el golpe.

### 1.3 Sul ponticello

**Qué es.** Tocar con el arco pegado al puente. El sonido se vuelve vidrioso y metálico, con muchos armónicos agudos y poca fundamental. Casi siempre se combina con trémolo.

**Qué transmite.** Inquietud, algo antinatural, tecnología fría, peligro.

**Dónde usarlo.** Para presentar un riesgo (ciberseguridad, fraude, crisis) o para crear una cama "fantasmal" bajo datos inquietantes.

**Mezcla (inferido).** Está lleno de energía entre 2 y 6 kHz, justo donde vive la inteligibilidad de la voz. Bajo voz hay que bajarlo mucho o recortarle un pasa-bajos a ~3 kHz.

### 1.4 Col legno

**Qué es.** Golpear la cuerda con la madera del arco (*col legno battuto*). Suena seco, a percusión de madera, como un tic-tac.

**Qué transmite.** Reloj, nerviosismo, algo mecánico o esquelético. El ejemplo clásico es la danza de esqueletos de *Danse macabre* (ver §4).

**Dónde usarlo.** En cuentas regresivas, plazos ("teníamos 30 días") y transiciones con humor oscuro.

**Parámetros (inferido).** Se usa en corcheas o semicorcheas. Combina bien con el tic-tac sintetizado (§6.6), en la línea del reloj de *Dunkirk*.

### 1.5 Pizzicato

**Qué es.** La cuerda se pellizca con el dedo, sin arco.

**Qué transmite.**
- Rápido y staccato: curiosidad, travesura, humor, "tip-toe" o sigilo cómico.
- Lento y grave en el contrabajo: suspenso de cine negro, un paso a la vez.

**Dónde usarlo.** En el "error" gracioso de un pitch, en un dato curioso de un video universitario o en la escena de "intentamos esto y no funcionó".

**Parámetros (inferido).**
- Humor: 100–130 BPM, tonalidades mayores o modo dórico.
- Suspenso: 60–80 BPM, menor.
- Ventaja: deja mucho aire a la voz, porque es intermitente y su ataque es corto.

### 1.6 Glissandos y clusters (terror, caos)

**Qué es.**
- **Glissando:** deslizar el dedo por la cuerda, de modo que la altura sube o baja de forma continua.
- **Cluster:** muchas notas vecinas a la vez (semitonos o cuartos de tono).

Penderecki, en *Threnody* (1960), y Ligeti, en las obras que usó Kubrick, son los referentes. **Ambos tienen derechos vigentes** (ver §4).

**Referencia confirmada.** Para el Joker de *The Dark Knight*, Zimmer partió de una nota sostenida en el chelo, mientras otra sube en glissando. Él lo describió como "cuchillas de afeitar sobre cuerdas" (confirmado).

**Qué transmite.** Pánico, desorden, una crisis que se sale de control.

**Dónde usarlo (con moderación).** En el momento "todo se vino abajo" (la caída de un mercado, un fracaso). En un video de negocios conviene durar 2–4 s, no más.

### 1.7 Legato y swells (emoción)

**Qué es.**
- **Legato:** notas ligadas, sin corte entre ellas.
- **Swell:** crescendo y decrescendo sobre un acorde sostenido (de *pp* a *mf* y de vuelta).

**Qué transmite.** Ternura, nostalgia, gratitud, el "por qué lo hacemos".

**Dónde usarlo.** En testimonios, en cierres emotivos o en la historia de origen de un emprendimiento.

**Parámetros (inferido).**
- 60–80 BPM.
- Tonalidades mayores con acordes suspendidos (sus2, add9), o menores para la melancolía.
- La progresión **vi–IV–I–V** en Re mayor o Do mayor es la base de mucha música "inspiracional" de stock.

**Mezcla.** El swell debe llegar a su cima **entre frases** del orador, no encima de una palabra clave.

### 1.8 Armónicos

**Qué es.** Tocar la cuerda apenas rozándola, en puntos nodales. El sonido es aflautado, muy agudo y etéreo.

**Qué transmite.** Asombro, espacio, frialdad, algo "suspendido en el aire".

**Dónde usarlo.** En la pausa antes de una gran idea, en tomas aéreas o de producto en cámara lenta, o sobre "imaginen que…".

**Mezcla.** Muy agudos, por encima de 2 kHz. Bajo voz, a nivel bajo. Solos, son perfectos para un silencio "lleno".

### 1.9 Contrabajo en pedal

**Qué es.** Una nota grave sostenida (pedal), a veces con trémolo o crescendo, mientras arriba cambia la armonía.

**Qué transmite.** Gravedad, peso, "esto es serio". Es la base del suspenso documental.

**Parámetros (inferido).** Notas útiles: Re1 (36.7 Hz), Mi1 (41.2 Hz), Do2 (65.4 Hz), Re2 (73.4 Hz).

**[aplicar]** Bajo voz masculina, el pedal debe quedar **por debajo de 80 Hz** o filtrado, para no enmascarar la fundamental del orador (§7). Es fácil de **sintetizar** con aceptable calidad si se mezcla bajo (§6.5).

### 1.10 String risers

**Qué es.** Un ascenso de 2–8 s hacia un golpe. Combina:
- glissando ascendente de todas las cuerdas;
- trémolo en crescendo;
- escalas rápidas hacia arriba.

**Qué transmite.** Anticipación pura.

**Dónde usarlo.** Antes del logo, del número hero o del "lanzamos".

**Regla de trailer (confirmado, guías de sound design).** El riser se programa para que su cima caiga **exactamente** en el golpe del downbeat.

### 1.11 "Braams" (metales graves) y su relación con las cuerdas

**Origen (confirmado).** El "BRAAAM" de *Inception* se atribuye a Mike Zarin, diseñador de sonido del tráiler. Zimmer lo reelaboró en la partitura, y el sonido se volvió omnipresente en los tráilers que siguieron.

**Construcción típica (inferido).** Metales graves (tubas, trombones bajos, cornos en fortissimo) más sintetizador de sierra distorsionado y percusión grave, a menudo un cluster de quinta + octava.

**Relación con las cuerdas.** El braam es el "punto": deja una cola de 2–4 s. Las cuerdas graves en ostinato o pedal suelen ser la "línea" que lleva de un braam al siguiente.

**Qué transmite.** Escala colosal, amenaza, "este es un asunto enorme".

**Advertencia de estilo (inferido).** Desde ~2012 es un cliché que sonó a parodia. Úsalo **una vez** por video, como mucho, y no en un pitch amable.

### 1.12 Otros instrumentos

| Instrumento | Uso | Nota |
|---|---|---|
| Piano | Notas sueltas agudas con mucho pedal y reverb = reflexión, "dato humano"; octavas graves = golpe de destino | Bajo voz, es el instrumento orquestal que mejor se entiende |
| Timbales (timpani) | Redobles en crescendo hacia un golpe; golpe con *choke* | Su fundamental está en 60–150 Hz: cuidado con la voz |
| Bombo orquestal / taikos | Pulso épico en half-time (62 BPM sobre 124) | La base de la "trailer percussion" |
| Platos suspendidos | Swell con baqueta suave = riser natural | Sintetizable con ruido filtrado (§6.3) |
| Coro (ahh/ooh) | Épica sagrada, clímax | **Nunca bajo voz hablada**: compite con ella directamente |
| Metales graves | Braam, coral solemne | Ver §1.11 |

---

## 2. Trailer music y música híbrida

### 2.1 Estructura

Las fuentes coinciden en un arco de tres actos (confirmado: guías de Violet Recording y blogs de compositores).

1. **Acto I — pulso/establecimiento.** Una idea mínima: un ostinato, un tic-tac, notas sueltas de piano o un drone. Deja todo el espacio a la imagen y la voz.
2. **Acto II — construcción.** Entran capas cada 4–8 compases: cuerdas graves, percusión, metales. La tensión sube hacia un punto de giro.
3. **Acto III — clímax.** Toda la fuerza junto con las imágenes más fuertes.
4. **"Button" ("money note").** El golpe final más grande, sincronizado con el título o el logo. Una guía recomienda guardar el impacto más grande y con más capas para el button, para que la pieza escale en vez de estancarse (confirmado).

Un matiz confirmado: el clímax **no tiene que ser fuerte**. En tráilers emotivos puede ser una voz que sube o un piano escueto.

### 2.2 El kit de sonidos

Según las guías de sound design para tráilers (confirmado), el kit mínimo es:
- drone de tensión;
- riser;
- whoosh;
- golpe grande (hit);
- sub drop.

El movimiento central es un **riser de unos segundos que corta a un hit en el downbeat**. Ableton documenta que los risers se construyen con automatización de altura y filtro (confirmado).

Otros recursos:

| Recurso | Qué es | Notas |
|---|---|---|
| **Hit / impacto** | Golpe de percusión + metal + sub | Para cifras hero y cortes |
| **Sub drop** | Seno que cae de ~60 a ~25 Hz en 1–2 s | Da "peso" a un corte. Inaudible en celular: siempre con un componente de 80–150 Hz (inferido) |
| **Reverso** | Un hit o un platillo invertido, que crece hacia el golpe | Es un riser corto (0.5–2 s) |
| **Shepard tone** | Ilusión de un tono que sube sin fin | *Dunkirk*: Zimmer construyó la tensión de toda la partitura con esta ilusión, y el pulso salió del reloj de bolsillo de Nolan convertido en sonido de sintetizador (confirmado). Nolan ya la había usado en *The Prestige* (confirmado) |
| **Silencio antes del impacto** | 0.3–1 s de nada (o solo la cola de la reverb) antes del golpe | Hace que el golpe parezca el doble de grande (inferido, práctica universal) |

### 2.3 Casas y compositores de referencia (solo estilo, no fuente)

- **Two Steps From Hell** (Thomas Bergersen, Nick Phoenix): épica coral y orquestal.
- **Audiomachine:** híbrido orquesta + percusión.
- **Hans Zimmer:** ostinatos, braams, Shepard, cuerdas graves.
- **Jóhann Jóhannsson** (*Sicario*): drones y pulsos graves.
- **Ludwig Göransson** (*Tenet*): pulso sintético + cuerdas.

Ninguna de estas músicas es utilizable: todas tienen derechos y Content ID. Sirven de referencia para escuchar.

### 2.4 Adaptación a un video de 1–5 min

**[aplicar]** (inferido)
- Un "mini-tráiler" de 20–40 s funciona como **segmento de clímax** dentro del video, no como el video entero.
- Estructura: 8 compases de pulso → 8 de construcción → riser de 2–4 s → silencio de 0.5 s → hit en la revelación → cola de 3–4 s mientras vuelve la voz.
- A 124 BPM, 8 compases = 15.5 s.

---

## 3. Cuerdas + deep house / tech house a 124 BPM

### 3.1 Tonalidad compatible

- **[aplicar]** Antes de elegir material orquestal, **mide la tonalidad de la pista house** con librosa: cromagrama promedio (`librosa.feature.chroma_cqt`) y correlación con los perfiles de Krumhansl, más una escucha de confirmación. El estudio ya mide BPM y fase de esta forma (CLAUDE.md §3b).
- Compatibilidad (inferido, teoría armónica): misma tonalidad, relativa (La menor ↔ Do mayor) o a una quinta (rueda de Camelot: ±1 posición).
- Si no hay coincidencia, transpón la parte orquestal **sintetizada o renderizada desde MIDI** (gratis). No transpongas la pista house: el time-stretch o pitch-shift la degrada.
- El deep house suele estar en menor (La, Fa, Sol, Re menor). Encaja de forma natural con ostinatos de chelo en menor.

### 3.2 Ostinato de chelo sobre la grilla

- Corchea = 0.2419 s, semicorchea = 0.1210 s, compás 4/4 = 1.9355 s, frase de 8 compases = 15.48 s.
- **[aplicar]** Genera el ostinato en MIDI con `mido`/`pretty_midi`, alineado a la grilla de la pista (período y fase ya calculados en `cues.py`), y renderízalo con un instrumento SFZ/SF2 (§5).
- Patrones probados (inferido):
  - Semicorcheas en la tónica con acento 3+3+2 (urgencia).
  - Corcheas tónica–quinta–octava (épica).
  - Dos notas a distancia de tercera menor, en la línea del motivo de Re–Fa de Batman (tensión).
- Las notas spiccato deben empezar **unos 10–20 ms antes** de la grilla, por el ataque lento del arco. Los instrumentos sampleados suelen tenerlo en cuenta; verifícalo midiendo onsets (inferido).
- Velocity: alterna acentos (100–110) con notas no acentuadas (60–75). La "máquina de coser" plana suena falsa.

### 3.3 Pad de cuerdas como capa

- Un acorde sostenido de cuerdas (legato o *sordino*), muy bajo y filtrado, debajo del drop de house, da "cine" sin cambiar el género.
- Mezcla (inferido): pasa-altos a 200 Hz (el bajo de house ya ocupa los graves) y pasa-bajos a ~6 kHz. Nivel 8–12 dB por debajo del colchón.

### 3.4 Transiciones house ↔ orquesta

Las cuatro son inferidas a partir de la práctica de DJ y de trailer music:

1. **Corte en el compás.** La pista house corta seco en el "1" de un compás. En ese mismo cuadro entra un hit orquestal o un braam. Es lo más limpio.
2. **Filtro.** Pasa-bajos sobre la pista house en 2–4 compases (de 20 kHz a 300 Hz, curva exponencial) mientras sube un trémolo de cuerdas o un riser. El hit cae en el "1".
3. **Half-time.** El bombo pasa de negras (124) a blancas (62). Entran taikos y chelos en blancas y negras. La sensación es más lenta y épica sin cambiar de grilla, así que la vuelta al house es en fase.
4. **Silencio + reverso.** Un compás de silencio con un reverso de platillo, y la orquesta entra en el siguiente "1". Coincide con la regla del estudio de cortar la música en seco para un remate.

**[aplicar]**
- Todas las entradas y salidas orquestales se ubican por muestra sobre la grilla de `cues.py`, igual que los efectos actuales.
- **El 2º drop del house no debe chocar con un clímax orquestal.** Uno u otro.

---

## 4. Música clásica de dominio público: composición ≠ grabación

### 4.1 La distinción clave

- **Composición** (las notas escritas): pasa a dominio público según la muerte del compositor.
- **Grabación** (la interpretación grabada): es otra obra, con sus propios derechos (del sello, la orquesta o el intérprete). Un blog comercial lo resume así: la composición es de dominio público, pero la grabación casi siempre está protegida (confirmado, Artyfile).
- **Partituras editadas modernas:** también pueden tener derechos propios.

### 4.2 Plazos que importan

- **Colombia:** la vida del autor **más 80 años** (Ley 23 de 1982, modificada por la Ley 44 de 1993; confirmado vía Commons y DMS Jurídica). La Ley 1915 de 2018 introdujo cambios: revisa el texto si hay un caso dudoso.
- **UE:** vida + 70.
- **EE. UU.:** depende de la fecha de publicación (95 años desde la publicación para obras de 1927 en adelante).
- **YouTube aplica Content ID sin importar la ley:** si un sello registró su grabación, cualquier grabación parecida puede ser reclamada.

### 4.3 El problema de Content ID con la música clásica

- Los foros de Musopen explican que el algoritmo de YouTube no puede distinguir si una grabación clásica es libre o no. Los grandes sellos registraron sus catálogos clásicos, y las interpretaciones de una misma obra se parecen tanto que se producen falsos positivos (confirmado, foro de Musopen; información de usuarios, no legal).
- Hay usuarios con disputas rechazadas incluso con grabaciones etiquetadas como de dominio público (confirmado, mismo foro).
- **[aplicar]** Una obra famosa en una grabación orquestal "normal" tiene **alto riesgo** de reclamo. Hay tres maneras de bajarlo:
  - usar solo un **fragmento corto** (inferido);
  - **procesarlo** (filtro, reverb, mezcla con house), aunque Content ID a veces detecta igual;
  - **renderizar uno mismo la composición desde MIDI** con samples libres (§5). Esta es la vía más segura: la composición es de dominio público y la grabación es nuestra.

### 4.4 Obras útiles

Estado de la composición en Colombia (vida + 80) y en la UE, según la fecha de muerte. Recomiendo verificar cada una antes de usarla.

| Obra | Compositor (muerte) | Composición | Uso en video |
|---|---|---|---|
| *En la gruta del rey de la montaña* (Peer Gynt) | Grieg (1907) | DP | Accelerando de tensión cómica → caos; crecimiento exponencial |
| *Dies irae* (canto gregoriano, s. XIII) | anónimo | DP | Motivo de 4 notas = muerte/destino; citado en *El resplandor*, Berlioz y Rachmaninov |
| *Dies irae* del Réquiem | Verdi (1901) | DP | Catástrofe, impacto máximo (golpes de bombo) |
| *Lacrimosa* / *Dies irae* (Réquiem K. 626) | Mozart (1791) | DP | Drama solemne, coro |
| *Invierno* (Las cuatro estaciones), I mov. | Vivaldi (1741) | DP | Ostinato tenso en cuerdas, urgencia "barroca" |
| *Marte* (Los planetas) | Holst (1934) | DP en Colombia desde 2015 y en la UE; en EE. UU. es discutido (confirmado, IMSLP) | Compás de 5/4 col legno, amenaza bélica; el antecedente de la música épica de cine |
| *Danse macabre* | Saint-Saëns (1921) | DP | Col legno, xilófono, violín desafinado: macabro con humor |
| Suites para chelo solo (Preludio de la nº 1) | Bach (1750) | DP | Reflexión, elegancia, "proceso". Chelo solo: deja aire a la voz |
| *Cabalgata de las valquirias* | Wagner (1883) | DP | Épica bélica; muy asociada a *Apocalypse Now* (cliché) |
| *Una noche en el Monte Pelado* | Mussorgsky (1881) / Rimsky (1908) | DP | Caos, terror |
| 7ª sinfonía, II mov. (Allegretto) | Beethoven (1827) | DP | Ostinato grave que crece: solemnidad, épica contenida |
| *Nimrod* (Variaciones Enigma) | Elgar (1934) | DP en Colombia y la UE | Emoción noble, homenaje |
| *Boléro* | Ravel (1937) | DP en Colombia desde 2018, en la UE desde 2016 y en EE. UU. desde 2024 (inferido de las fechas; verificar) | Crescendo de 15 minutos: "construcción" |
| **Adagio para cuerdas** | **Barber (1981)** | **PROTEGIDA** (partitura © 1939 G. Schirmer, confirmado; en Colombia hasta ~2062) | No usar. Alternativa: escribir un legato propio en el mismo estado de ánimo |
| *Carmina Burana* ("O Fortuna") | **Orff (1982)** | **PROTEGIDA** | No usar |
| *Danza de los caballeros* (Romeo y Julieta) | **Prokófiev (1953)** | **Protegida en Colombia hasta 2033** (vida + 80); DP en la UE desde 2024 (inferido) | No usar en Colombia |
| *Threnody*; *Atmosphères* | Penderecki (2020) / Ligeti (2006) | **PROTEGIDAS** | Solo como referencia de técnica (clusters) |

### 4.5 Fuentes legales de grabaciones

| Fuente | Licencia | Riesgo / nota |
|---|---|---|
| **Musopen** | Sus grabaciones propias (p. ej. la Orquesta Sinfónica Nacional Checa) se publican como dominio público; Commons las etiqueta como DP mundial (confirmado). Su FAQ *pide*, sin exigirlo, no revenderlas y atribuir | El catálogo mezcla DP y CC: **revisa la licencia de cada pista**. Riesgo de Content ID falso en obras famosas (confirmado, foro) |
| **IMSLP** (audio) | Variada: DP, CC0, CC BY, CC BY-SA. Las licencias NC están desaconsejadas y las ND ya no se aceptan (confirmado, política de IMSLP) | Se aceptan grabaciones que son DP en Canadá; puede que no lo sean en tu país |
| **Wikimedia Commons** | DP, CC0, CC BY, CC BY-SA (cada archivo tiene su ficha) | Muchas son copias de Musopen. CC BY-SA obliga a compartir igual: complicado para un video comercial (inferido) |
| **Free Music Archive** | Licencia **por pista**; las páginas de álbum pueden diferir (confirmado). Mucha música clásica está en CC BY-NC | NC = no comercial: no sirve para pitches ni contenido monetizado. Algunos artistas venden una licencia comercial aparte (p. ej. €25, confirmado) |
| **YouTube Audio Library** | Licencia estándar sin atribución o CC BY (crédito en la descripción; confirmado, ayuda de YouTube) | Pensada para YouTube; revisa los términos si el video va a otra plataforma (inferido) |
| **Pixabay Music** | Licencia de Pixabay (sin atribución) | Algunos autores registran sus pistas en Content ID. El certificado de licencia de Pixabay sirve para disputar, pero Pixabay no puede limpiar el reclamo por ti (confirmado, fuentes secundarias). **[aplicar]** la regla del estudio sigue igual: descartar las marcadas "Content ID Registered". Las subidas de obras clásicas en Pixabay son a menudo grabaciones de terceros: mayor riesgo |

**Términos de licencia (para leer las fichas):**
- **DP / PD Mark:** sin derechos conocidos.
- **CC0:** el autor renunció a todo.
- **CC BY:** uso libre, comercial incluido, con crédito.
- **CC BY-SA:** igual, pero lo derivado debe llevar la misma licencia.
- **NC:** no comercial.
- **ND:** sin obras derivadas; mezclarla en un video ya es derivar.

Para videos de negocios y pitches, aceptar solo **DP, CC0 o CC BY**.

---

## 5. Muestras e instrumentos gratis: qué sirve en macOS sin DAW

### 5.1 Comparativa

| Biblioteca | Licencia | Formato / tamaño | Cuerdas útiles | Pipeline sin DAW |
|---|---|---|---|---|
| **VSCO 2 Community Edition** (Versilian) | **CC0** (confirmado, repo de GitHub) | SFZ + WAV; ~3 GB en disco según Versilian, 1.9 GB de descarga del WAV original (confirmado, BPB 2016) | Cuerdas de cámara. Un usuario de MuseScore critica la dinámica de una sola capa en sus cuerdas (confirmado) | **Excelente**: SFZ abierto + WAV sueltos, cero restricciones |
| **Sonatina Symphonic Orchestra** v4 (Westlund; Eastman desde 2017) | **CC Sampling Plus 1.0** (confirmado) | SFZ, 1.39 GB (confirmado); existe una versión SF2 de ~503 MB (confirmado, MuseScore) | Secciones y solistas, con pizz, trémolo y staccato según el patch. En MuseScore la recomiendan por sus cuerdas (confirmado) | Muy bueno; SF2 directo con FluidSynth. Licencia antigua: un foro la resume como "no usarla para promocionar otra cosa que la obra creada", **sin verificar** contra el texto legal. Úsala con cuidado en publicidad |
| **Philharmonia Orchestra sound samples** | Libres para cualquier uso, comercial incluido; solo no se pueden vender o distribuir "tal cual" como samples (confirmado, página oficial) | ZIP por familia (cuerdas, metales…). Formato y articulaciones no listados en la página | Notas sueltas por técnica (inferido: cortas, sin loops) | Bueno para **one-shots** (pizz, col legno, golpes de timbal) colocados por numpy. Malo para legato |
| **Spitfire LABS** | Gratis; plugin VST/AU/AAX que requiere la Spitfire Audio App (confirmado). En 2024 pasó a pedir conexión a internet, y hay reportes de que se integró en Splice INSTRUMENT (sin verificar) | Plugin, no samples sueltos | Muy expresivo (cuerdas, piano, coros) | Posible con `pedalboard` (abajo), pero frágil: login, app, red |
| **BBC Symphony Orchestra Discover** (Spitfire) | Gratis, descarga inmediata (confirmado); requiere la Spitfire Audio App | Plugin VST/AU/AAX | La mejor calidad gratis de esta lista: orquesta completa con articulaciones (spiccato, legato, pizz, trémolo) | Ídem LABS: `pedalboard` cargando el AU/VST3 |
| **Freesound** | Por archivo: CC0, CC BY, CC BY-NC | WAV/FLAC sueltos | One-shots, texturas, glissandos, golpes de chelo | Buena para **efectos**; filtra por CC0/CC BY |
| **MuseScore General / FluidR3** (SF2) | Licencias libres (verificar cada una) | SF2 | Cuerdas "poco realistas y ásperas" según usuarios (confirmado) | Fácil, pero de calidad baja |

### 5.2 Cómo integrarlo a Python

**FluidSynth (SF2).** Está disponible en Homebrew (`fluid-synth` 2.6.2, verificado en este Mac; no instalado). Para renderizar sin tiempo real:

```bash
fluidsynth -ni -F out.wav -r 48000 Sonatina.sf2 ostinato.mid
```

**sfizz (SFZ).** `sfizz_render --sfz FILE --wav FILE --midi FILE` renderiza MIDI a WAV, con opciones de frecuencia de muestreo, calidad de remuestreo y `--use-eot` para terminar en el último End of Track (confirmado, página man v1.2.3). **No está en Homebrew** (verificado): hay que compilarlo con CMake (inferido: unos minutos, sin dependencias raras).

**pedalboard (Spotify).** `load_plugin()` carga instrumentos AU (solo macOS) y VST3. Se le pasa una lista de mensajes MIDI (mido) más una duración y devuelve audio en numpy (confirmado; instrumentos desde la v0.7.4). Permite usar BBC SO Discover o LABS desde Python **sin DAW**. Riesgo (inferido): plugins que necesitan su app o licencia activa pueden no cargar en modo headless, o tardar en cargar sus samples.

**Generar el MIDI.** `pretty_midi` o `mido` desde el script de cues, con tiempos en segundos tomados de la grilla del house.

**Recomendación práctica (inferido).**
1. **Primera opción: VSCO 2 CE (CC0) + Sonatina (SF2/SFZ) con FluidSynth o sfizz.** Ningún riesgo legal (CC0) o uno bajo (Sampling Plus), todo por línea de comandos y reproducible.
2. **Segunda: BBC SO Discover vía pedalboard**, si el usuario quiere más realismo y acepta instalar la app de Spitfire (con su login). Pruébalo primero con una nota.
3. **One-shots Philharmonia + Freesound (CC0)** para pizz, col legno y golpes, colocados por muestra con numpy, igual que los SFX actuales.

### 5.3 Descargas propuestas (requieren permiso)

| Qué | Tamaño | Licencia | Por qué |
|---|---|---|---|
| VSCO 2 CE, versión SFZ (GitHub sgossner/VSCO-2-CE) | ~2–3 GB | CC0 | Base legal sin fricción |
| Sonatina Symphonic Orchestra 4.0 (GitHub peastman/sso) | 1.39 GB | CC Sampling Plus 1.0 | Las mejores cuerdas de secciones en SFZ libre |
| Philharmonia — solo el ZIP de cuerdas + percusión | sin tamaño publicado; estimado, unos cientos de MB (inferido) | Libre de uso, sin reventa | Pizz y col legno reales |
| `brew install fluid-synth` | ~10 MB (inferido) | LGPL | Renderizador |
| 1–2 IR de sala de concierto de OpenAIR (p. ej. una sala de auditorio en CC BY 4.0, confirmado) | 1–10 MB c/u (inferido) | CC BY 4.0 (revisar cada ficha) | Reverb por convolución realista |

**Disco:** el Mac tiene 8 GB de RAM y antes el disco se llenó con los tramos de render. Antes de bajar los 3 GB de VSCO, revisa el espacio libre.

---

## 6. Síntesis en numpy: qué sí y qué no

### 6.1 Qué se puede sintetizar y qué no

**Sí, con calidad aceptable (inferido, experiencia común de sound design):**
- impactos y sub drops;
- risers (de ruido y tonales);
- Shepard tones;
- drones y pedales graves;
- braams sintéticos;
- tic-tac de reloj;
- whooshes;
- reversos.

**No:**
- **cuerdas realistas** (el vibrato, el ruido del arco, los cambios de arco y las resonancias del cuerpo no salen con osciladores; suenan a sintetizador de los 80);
- coro;
- metales expuestos;
- piano.

Para todo eso, samples (§5).

**Convención:** `sr = 48000`, `t = np.arange(int(dur*sr))/sr`, todo en float32 en [−1, 1], con un `fade` de 5–10 ms en cada borde para evitar clics.

### 6.2 Impacto (hit)

**Capas (inferido):**
1. **Sub:** seno con barrido de altura de 90 → 40 Hz en 0.25 s: `f(t) = 40 + 50·exp(−t/0.06)`. La fase se integra con `phase = 2π·cumsum(f)/sr`. Envolvente con ataque de 2 ms y caída exponencial `exp(−t/0.5)`.
2. **Cuerpo:** ruido rosa con pasa-banda de 80–400 Hz, caída `exp(−t/0.15)`.
3. **Transiente:** ruido blanco con pasa-altos a 2 kHz, de 15 ms.
4. **Cola:** convolución con una IR de sala (ver §6.8), con 30 % de mezcla húmeda.
5. Saturación suave: `np.tanh(1.5·x)/np.tanh(1.5)`.

**[aplicar]** La versión de celular necesita energía en 100–200 Hz (el sub de 40 Hz no se oye en un parlante de teléfono).

### 6.3 Riser

- **De ruido:** ruido blanco con pasa-banda cuya frecuencia central sube de 300 Hz a 8 kHz con curva exponencial. Volumen de −30 a 0 dB. Duración de 2–8 s, o en compases: 1, 2 o 4 a 124 BPM = 1.94, 3.87 o 7.74 s.
- **Tonal:** 3–5 sierras desafinadas ±7 cents que suben una octava en el último 60 % (el arranque lento genera la tensión).
- Corte **en seco** en el downbeat, sin cola. El hit se encarga de la cola.
- En numpy, el filtro variable se hace por bloques de 256 muestras con `scipy.signal.lfilter` y coeficientes recalculados (biquad RBJ), o con un SVF propio (inferido).

### 6.4 Shepard tone

Ilusión de ascenso infinito (confirmado como recurso de *Dunkirk*). Receta (inferido):
- N = 8 senos separados por octavas, a partir de `f0 = 27.5 Hz`.
- Cada componente sube: `f_k(t) = f0 · 2^((k + r·t) mod N)`, con `r` en octavas por segundo (p. ej. 1/8 → una octava cada 8 s).
- Amplitud de cada componente con campana gaussiana en log-frecuencia, centrada en ~440 Hz y con σ de ~1.5 octavas. Así los componentes entran y salen inaudibles por los extremos.
- La fase de cada componente se integra a partir de su frecuencia instantánea.
- Variante "orquestal": aplica la misma envolvente a ruido filtrado en bandas de octava, o a sierras con pasa-bajos (más agresivo).
- Bajo voz: centra la campana en ~250 Hz y bájala a −24 dB respecto de la voz.

### 6.5 Drone / pedal grave

- Seno a la nota pedal (p. ej. Re2 = 73.4 Hz) + sierra una octava arriba con pasa-bajos a 400 Hz + un poco de ruido rosa a 200–800 Hz.
- LFO de amplitud a 0.1–0.2 Hz (±1.5 dB), para que "respire" sin moverse.
- Para tensión, añade una segunda voz a una segunda menor y súbela poco a poco hacia el semitono.

### 6.6 Tic-tac (estilo *Dunkirk*)

- Clic: ruido blanco de 3 ms con pasa-banda a 3–5 kHz, más un seno de 2 kHz con caída de 8 ms.
- "Tic" y "tac" alternados a frecuencias levemente distintas (±10 %).
- A 124 BPM en corcheas (0.242 s). Acelerar al doble = semicorcheas.

### 6.7 Braam sintético

Se construye combinando fuentes de síntesis de metales; no encontré un tutorial único (confirmado: sierras, desafinación, filtro y saturación; el resto, inferido).

1. Fuentes: 6 sierras (con PolyBLEP para evitar aliasing) a Do1–Sol1–Do2 (32.7 / 49 / 65.4 Hz), cada una desafinada ±5–12 cents.
2. Pasa-bajos resonante (Q de ~2) con envolvente de filtro de 150 → 1800 Hz en 0.15 s, que cae a 600 Hz en 2 s. El filtro abre un poco más lento que el volumen, como en los metales (confirmado como principio).
3. Saturación `tanh` con drive 3–5 (el "metal soplado"; confirmado como técnica).
4. Envolvente de volumen: ataque de 40–80 ms, sostenido de 1.5 s, cola de 2 s.
5. Capa sub: seno a 32.7 Hz.
6. Capa de impacto (§6.2) en el ataque.
7. Reverb de sala grande (30–40 % húmeda).

Seguirá sonando a sintetizador, pero en el estilo "híbrido" eso es aceptable.

### 6.8 Reverb por convolución

- `scipy.signal.fftconvolve(dry, ir)[:len(dry)+len(ir)]`. Normaliza la IR. Mezcla seco/húmedo y aplica una pre-demora de 10–30 ms para separar el ataque.
- IR: OpenAIR (Universidad de York), mayormente Creative Commons, revisando cada ficha; el ejemplo verificado es CC BY 4.0 (confirmado). MAIR (Huddersfield, sala de conciertos St Paul's) también es CC BY 4.0 (confirmado).
- **[aplicar]** Pasa-altos de 200 Hz en la señal húmeda: la reverb grave embarra la voz (inferido).

---

## 7. Mezcla de orquesta bajo voz

### 7.1 Niveles

- **Fuentes:**
  - En la práctica, la música bajo diálogo va **10–20 dB por debajo de la voz** (confirmado, guías).
  - WCAG 1.4.7 pide **≥20 dB** de diferencia para audio centrado en la palabra (confirmado; norma de accesibilidad).
  - Una guía propone un ducking de −6 a −12 dB según la densidad de la música (confirmado). Contradice parcialmente a las otras: depende de cuánto nivel tenía la música antes.
- **[aplicar]** El estudio ya trabaja con la voz ~17 dB por encima (mediana) y p10 de ~9 dB, con el colchón house a −7 dB. Para orquesta (inferido):
  - Cuerdas sostenidas (pad, pedal, trémolo): **2–3 dB por debajo** del nivel del colchón house. Son continuas y enmascaran más que un bombo intermitente.
  - Ostinato de chelo bajo voz: igual que el colchón, pero con la EQ de §7.2.
  - Hits y braams **entre frases**: pueden pasar la voz por 3–6 dB en el pico, porque son eventos de <1 s en un hueco. Nunca encima de una palabra.
  - Coro, melodía de violín, metales: **solo sin voz**.
- Integrado final: −14 LUFS con el loudnorm de dos pasadas actual. Un tráiler orquestal tiene mucho rango dinámico: verifica el true peak (−1 dBTP) después de los hits. Si los hits activan el limitador, bájalos en vez de comprimir toda la mezcla (inferido).

### 7.2 EQ: hueco para la voz

- La presencia de la voz está en ~2–5 kHz (confirmado, varias fuentes; los rangos varían). Se recomienda recortar la música en las frecuencias de la voz y, en particular, en **200–400 Hz** para dejar espacio a la fundamental del diálogo (confirmado).
- **[aplicar]** (inferido, adaptando la `duck.eq` del estudio):
  - Pasa-altos de 60–80 Hz en todas las cuerdas, salvo el contrabajo pedal deliberado.
  - Recorte de −3 a −4 dB centrado en **250 Hz** (Q de ~1) en chelos y violas. Ahí chocan con la fundamental y el pecho de la voz masculina (100–250 Hz).
  - Recorte de −3 a −6 dB entre **1.5 y 4 kHz** (Q ancho de ~0.7) en todo el bus orquestal **solo mientras hay voz**: EQ dinámica o sidechain multibanda. Así la música recupera brillo en los huecos.
  - Cuerdas agudas y sul ponticello: pasa-bajos a 8–10 kHz o atenuación de agudos para que no "chillen" sobre las sibilantes.
- **El chelo contra la voz masculina:**
  - el chelo lleva el ostinato **una octava arriba** de la voz (Do3–Do4, 130–260 Hz) y se recorta en 100–200 Hz;
  - o el contrabajo lleva el pedal **por debajo** (<80 Hz) y el chelo calla mientras se habla.
  - Nunca los dos ocupando 90–250 Hz a la vez bajo voz.

### 7.3 Ducking

- Sidechain con la voz como en `music_mix.py` (ratio 4, threshold 0.02).
- **Para cuerdas:** ataque más lento (30–50 ms) y release más largo (400–800 ms) que para el house. Un pad que "bombea" con cada sílaba suena roto (inferido).
- **Para hits:** sin ducking. Se ubican en huecos.

### 7.4 Panorámica (disposición orquestal típica, inferido)

Disposición americana moderna, de izquierda a derecha:

| Grupo | Paneo |
|---|---|
| Violines I | 30–50 % izquierda |
| Violines II | 15–30 % izquierda |
| Violas | 10–20 % derecha |
| Chelos | 30–40 % derecha |
| Contrabajos | 40 % derecha, o al centro con graves mono |
| Metales | centro-derecha |
| Timbales | centro-izquierda, detrás |
| Coro | ancho, detrás |

- **[aplicar]** La voz está siempre al centro. **Todo lo que esté por debajo de 150 Hz, en mono** (para celulares y para que no se cancele).
- Mantén el centro relativamente libre entre 1 y 4 kHz: cuerdas a los lados, voz en el medio.

### 7.5 Reverb

- **Orquesta:** sala de 1.8–2.5 s de RT60 para épica, o 1.2 s bajo voz.
- **La voz seca.** Si la orquesta tiene mucha sala y la voz ninguna, la voz queda "encima", y eso está bien para un documental (inferido).
- Pasa-altos de 200 Hz y pre-demora de 20 ms en el retorno de reverb.

---

## 8. Mapa emocional rápido

| Emoción / momento | Técnica / instrumento | BPM / tonalidad | Referencia u obra |
|---|---|---|---|
| Pregunta que abre el documental | Trémolo *pp* de violas + armónicos; pedal grave sintetizado | Libre; Re menor | Jóhannsson, *Sicario* (estilo) |
| Problema que escala / "cada mes perdemos…" | Ostinato de chelo en semicorcheas, acentos 3+3+2 | 124 (sobre el house) o 62 half-time; Re/La menor | Zimmer, *The Dark Knight* (motivo de 2 notas) |
| Cuenta regresiva / plazo | Col legno + tic-tac sintetizado, acelerando | 124 en corcheas → semicorcheas | *Dunkirk* (reloj); *Danse macabre* (col legno, DP) |
| Riesgo, fraude, peligro técnico | Sul ponticello + trémolo, cluster leve | Libre; disonancia de segunda menor | Penderecki (técnica, obra protegida) |
| Crecimiento exponencial / caos que acelera | Ostinato en accelerando | 80 → 160 BPM | Grieg, *En la gruta del rey de la montaña* (DP) |
| Colapso, "todo se vino abajo" | Glissandos descendentes de cuerdas + sub drop + silencio | — | Joker, *The Dark Knight* (glissando de chelo) |
| Destino, muerte de un proyecto | Motivo del Dies irae en metales graves / chelos | Lento, 50–60; menor | Dies irae gregoriano; Verdi (DP) |
| Escala colosal, "el mercado es enorme" | Braam (una sola vez) + taikos | Half-time 62; Do menor | *Inception* (Zarin/Zimmer) |
| Construcción hacia una revelación | Riser de cuerdas + Shepard + reverso → silencio 0.5 s → hit | 2–4 compases a 124 | Tráiler de 3 actos |
| Revelación / cifra hero | Hit orquestal + sub en el downbeat | En el "1" del compás | Button de tráiler |
| Curiosidad, dato gracioso | Pizzicato staccato | 100–130; mayor o dórico | Estilo "tip-toe" |
| Reflexión, "proceso" elegante | Chelo solo (Bach) o piano con notas sueltas | 60–76; Sol mayor | Bach, Suite nº 1 (DP; grabación propia o CC0) |
| Testimonio, origen, gratitud | Legato + swells; piano | 60–80; Re o Do mayor, vi–IV–I–V | Elgar, *Nimrod* (DP en Colombia) |
| Triunfo, lanzamiento, cierre épico | Ostinato + metales + percusión + coro (sin voz encima) | 124 → button | Two Steps From Hell / Audiomachine (estilo) |
| Solemnidad contenida | Ostinato grave que crece | ~76; La menor | Beethoven, 7ª, II (DP) |
| Amenaza externa (competencia, crisis) | Ostinato en 5/4 col legno + metales | ~ 90 en 5/4; Do menor | Holst, *Marte* (DP en Colombia) |

---

## 9. Receta para este estudio

1. **Decidir por guion** (en la etapa de estrategia, antes de construir): marca en el storyboard 1–3 "momentos orquestales" por video, con emoción, segundos y si hay voz encima. Confírmalo con el usuario, como cualquier plan.
2. **Medir la pista house:** BPM y fase exactos (ya en `cues.py`) + **tonalidad** (cromagrama librosa + escucha). Anota la tonalidad en el `project.md`.
3. **Elegir la fuente** de cada momento:
   - **Efectos de tensión** (riser, hit, sub drop, Shepard, drone, tic-tac, braam): **numpy** con las recetas de §6. Nuevo módulo propuesto: `scripts/orch_fx.py`.
   - **Cuerdas reales** (ostinato, pizz, legato): MIDI con `pretty_midi` sobre la grilla → render con **FluidSynth + Sonatina SF2**, o con **sfizz + VSCO 2 CE**. Requiere permiso de descarga (§5.3).
   - **Obra clásica reconocible:** preferir **render propio desde MIDI** (composición DP, grabación nuestra). Si se usa una grabación, que sea Musopen o Commons **DP/CC0**, con la licencia guardada en `projects/musica/candidatas/LICENCIAS.md` y un fragmento corto.
   - **Pixabay "cinematic/orchestral":** mismas reglas del estudio (permiso, sin "Content ID Registered").
4. **Ubicar por muestra** en `cues.py`:
   - riser con su cima en el downbeat;
   - 0.3–0.5 s de silencio antes de los hits grandes;
   - hits y braams solo en los huecos de la voz (usa los tiempos de `transcript.json`).
5. **Transiciones house ↔ orquesta** en el "1" de un compás: corte seco, pasa-bajos de 2–4 compases o half-time (§3.4). Nunca un clímax orquestal sobre un drop de house.
6. **Mezcla** (extender `music_mix.py` con un bus "orq"):
   - pasa-altos de 70 Hz;
   - −3 dB a 250 Hz;
   - EQ dinámica de −3 a −6 dB en 1.5–4 kHz con la voz como sidechain;
   - ducking más lento (ataque de 40 ms, release de 600 ms);
   - pads 2–3 dB por debajo del colchón house;
   - graves por debajo de 150 Hz en mono;
   - reverb de convolución con pasa-altos de 200 Hz.
7. **Medir:**
   - `music_mix.py --bed-only` contra la voz en bloques de 0.5 s: mediana de ≥15 dB y p10 de ≥9 dB bajo voz;
   - true peak ≤ −1 dBTP después de los hits;
   - integrado a −14 LUFS;
   - escucha en parlante de celular (que el hit se oiga en 100–200 Hz).
8. **Antes de publicar:** si hay una grabación clásica de terceros, sube el video como **no listado** a YouTube y espera el escaneo de Content ID antes de entregar (inferido; es lo más barato para detectar falsos positivos).
9. **Registrar** en `project.md`: qué sonidos son sintetizados, cuáles renderizados (con qué biblioteca y licencia) y cuáles descargados (fuente, licencia y fecha).

---

## Fuentes

**Técnicas y referencias de cine**
- [Film Music Notes — temas de la trilogía de The Dark Knight](https://filmmusicnotes.com/music-of-the-dark-knight-trilogy-part-1-batman-begins/)
- [Filmtracks — The Dark Knight](https://filmtracks.com/titles/dark_knight.html)
- [Keele University — análisis de la secuencia inicial (PDF)](https://keele-repository.worktribe.com/OutputFile/455433)
- [MasterClass — Hans Zimmer, tema de Batman](https://www.masterclass.com/classes/hans-zimmer-teaches-film-scoring/chapters/character-theme-batman)
- [Business Insider — Nolan explica la ilusión de audio de Dunkirk](https://www.businessinsider.in/christopher-nolan-explains-the-audio-illusion-that-created-the-unique-music-in-dunkirk/amp_articleshow/59742153.cms)
- [Dunkirk (soundtrack) — Wikipedia](https://en.wikipedia.com/wiki/Dunkirk_(soundtrack))
- [Vox — La ilusión sonora de Dunkirk](https://rosetta.to/u/vox/the-sound-illusion-that-makes-dunkirk-so-intense)

**Trailer music y sound design**
- [Violet Recording — Sound Design for Trailers](https://violetrecording.com/sound-design-for-trailers/)
- [Ableton — Sonidos de alto impacto para películas y tráilers](https://www.ableton.com/fr/blog/learn-how-to-make-high-impact-sounds-for-movies-and-trailers)
- [Trailer music structure (blog)](https://trailer-music.pages.dev/blog/unpacking-trailer-music-structure-sound-cinematic-impact.html)
- [What Makes Great Trailer Music](https://tonalchaos.pages.dev/blog/what-makes-great-trailer-music/)
- [Sound on Sound — síntesis de metales](https://www.soundonsound.com/techniques/brass-synthesis-minimoog)
- [Yamaha — Ensemble Brass Voices](https://yamahasynth.com/learn/synth-programming/mannys-modulation-manifesto-ensemble-brass-voices/)

**Derechos y licencias**
- [Adagio for Strings — Wikipedia](https://wikipedia.com/wiki/Adagio_for_strings) · [Partitura © 1939 G. Schirmer (Benslow)](https://benslowmusic.org/documents/Barber%20Adagio%20Violin%201.pdf)
- [IMSLP — The Planets (Holst), estado de derechos](https://imslp.org/wiki/The_Planets,_Op.32_(Holst,_Gustav))
- [Commons — Reglas de copyright de Colombia](https://download.osmand.net/wiki/Commons:Copyright_rules_by_territory/Colombia/es) · [Ley 44 de 1993 (Cancillería)](https://www.cancilleria.gov.co/sites/default/files/Normograma/docs/pdf/ley_0044_1993.pdf) · [Ley 1915 de 2018](https://normograma.icfes.gov.co/docs/pdf/ley_1915_2018.pdf)
- [Musopen — foro: Content ID en obras de dominio público](https://musopen.org/music/4107-goldberg-variations-bwv-988/questions/70/)
- [SFCV — Musopen (grabaciones propias)](https://sfcv.org/article/musopen-will-this-site-set-music-free)
- [Artyfile — composición vs. grabación](https://artyfile.com/blog/free-classical-music-for-videos)
- [IMSLP — Licensing Policy](https://imslp.org/wiki/IMSLP:Licensing_Policy_and_Guidelines)
- [Free Music Archive — ejemplo de licencia por pista](https://freemusicarchive.org/music/maarten-schellekens/free-classical-music)
- [YouTube — Audio Library (ayuda)](https://support.google.com/youtube/answer/3376882)
- [YouTube — restricciones de música reclamada](https://support.google.com/youtube/answer/6364458?hl=en)
- [Foximusic — Pixabay y Content ID (secundaria)](https://www.foximusic.com/blog/need-background-music-that-wont-trigger-content-id/)

**Samples e instrumentos**
- [VSCO 2 CE — GitHub (CC0)](https://github.com/sgossner/VSCO-2-CE) · [Versilian — Community Edition](https://versilian-studios.com/vsco-community/) · [BPB 2016 — tamaño](https://bedroomproducersblog.com/2016/06/29/vsco-community-edition/)
- [Sonatina Symphonic Orchestra — GitHub](https://github.com/peastman/sso) · [SFZ Instruments — SSO](https://sfzinstruments.github.io/orchestra/sso) · [KVR — resumen de Sampling Plus](https://www.kvraudio.com/forum/viewtopic.php?p=4408987)
- [Philharmonia — sound samples (términos)](https://philharmonia.co.uk/audio-sound-samples/)
- [Spitfire — LABS FAQ](https://www.spitfireaudio.com/info/faq/labs/) · [BBC SO Discover](https://www.spitfireaudio.com/bbc-symphony-orchestra-discover/) · [MusicRadar — Discover gratis](https://www.musicradar.com/news/spitfire-audio-free-bbc-symphony-orchestra) · [Petición "fix labs" (requisito online)](https://www.change.org/p/fix-labs)
- [MuseScore — SoundFonts y SFZ](https://musescore.org/en/handbook/2/soundfonts-and-sfz-files) · [Foro: soundfonts orquestales](https://musescore.org/en/node/304354)
- [sfizz_render — página man](https://man.archlinux.org/man/sfizz_render.1.en) · [sfizz — build](https://sfztools.github.io/sfizz/development/build)
- [FluidSynth — render por línea de comandos (gist)](https://gist.github.com/ryanfb/38099a674976295c4b4ee54d0b780606)
- [pedalboard — API](https://spotify.github.io/pedalboard/reference/pedalboard.html) · [pedalboard — GitHub](https://GitHub.com/spotify/pedalboard)
- [OpenAIR — biblioteca de IR](https://www.openair.hosted.york.ac.uk) · [OpenAIR — ejemplo CC BY 4.0](https://www.openair.hosted.york.ac.uk/?p=659) · [MAIR — Zenodo](https://zenodo.org/records/2639677)

**Mezcla**
- [WCAG 1.4.7 — fondo ≥20 dB bajo la voz](https://www.disabilityworld.org/toolkit/standards/wcag/1-4-7-low-or-no-background-audio/)
- [Fiveable — mezcla en documental](https://fiveable.me/narrative-documentary-production/unit-5/sound-mixing/study-guide/lB50SjVAL5pg6e75)
- [Cursa — diálogo, música y mezcla](https://cursa.app/en/page/audio-basics-for-video-editing-dialogue-music-and-clean-mixes)
- [Salford — inteligibilidad del habla en TV](https://salford-repository.worktribe.com/OutputFile/1489990)

---

## 10. Instalado en el estudio (11-nov-2026)

- `tools/samples/vsco2ce/` — VSCO 2 Community Edition (CC0, 3.0 GB). WAVs de la rama `master` + los 75 `.sfz` de la
  rama `SFZ` en la raíz (ej. `CelloEnsSpic.sfz`, `ContrabassSusVB.sfz`, `SViolinTrem.sfz`, `Timpani.sfz`).
  Los nombres de archivo usan otra numeración de octavas (E3 = MIDI 64); los `.sfz` mapean bien.
- `tools/samples/sso/Sonatina Symphonic Orchestra/` — Sonatina 4.0 (CC Sampling Plus 1.0, 1.4 GB): secciones completas,
  incluye col legno, trémolo, armónicos, coro, metales.
- `scripts/sfz_render.py` — sampler SFZ en numpy (sin loops; las sustentadas duran 7–12 s). `render(sfz, notes)`.
- `pretty_midi` en `tools/media/.venv`; FluidSynth 2.6 (Homebrew) para SoundFonts `.sf2` si hacen falta.
- Demo: `projects/musica/orquesta/demo_cuerdas.py` → ostinato de chelo spiccato en re menor a 124 BPM + pedal de
  contrabajo + trémolo de violín + timbales, reverb por convolución sintética. Mezcla cruda ≈ −21 LUFS antes de normalizar.
