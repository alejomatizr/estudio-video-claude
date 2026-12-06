# Graves de cine: investigación de librerías (efectos + instrumento bajo)

Fecha: 2026-11-12 · Solo lectura: no se descargó ningún paquete. Para verificar los enlaces se usaron solo encabezados HTTP (HEAD), listados de directorios y lecturas de 200 bytes de cabecera WAV.
Marcas: **(confirmado)** = lo verifiqué en la fuente o con una petición HTTP; **(inferido)** = deducción o fuente secundaria sin verificar.

---

## 1. Hallazgo clave

El espejo **ftpmirror.your.org** de Sonniss tiene una carpeta `individual/` para cada año de los GDC Bundles 2016–2020. Ahí cada librería está como **carpeta suelta con sus WAV** (no hace falta bajar zips de 3,5 GB). Se puede descargar cada archivo con `curl`, sin cuenta, sin captcha y sin Cloudflare **(confirmado: 98/98 URLs respondieron HTTP 200)**.

Cada librería trae **2–4 archivos** (los GDC Bundles son muestrarios). Por eso la estrategia es **juntar unos 30 muestrarios de graves de cine** de proveedores de tráiler (Federico Soler "Effective Trailer…", 344 Audio, PMSFX, Bluezone, Fox Audio, SoundBits, Wakerone…).

El servidor oficial `downloads.sonniss.com` y los `.torrent` de sonniss.com devuelven **403 con desafío de Cloudflare** (`cf-mitigated: challenge`) para curl **(confirmado)**: funcionan en un navegador, no en scripts.

---

## 2. Tabla de candidatos: EFECTOS GRAVES

| Candidato | Qué trae | Formato | Tamaño | Licencia (+enlace) | Descarga directa sin login | Veredicto |
|---|---|---|---|---|---|---|
| **Sonniss GDC 2016–2020, selección "individual/" (espejo your.org)** | 30 librerías de tráiler/cine, 98 WAV: sub drops, LFE rumble, booms, braams, downers, drones, risers, reversos, impactos de tráiler, whooshes, sub bass (detalle en §6) | WAV 24-bit, 48 o 96 kHz, estéreo (confirmado en 3 muestras) | **98 archivos, 579 MiB** (confirmado) | Royalty-free comercial, sin atribución. Frase clave: *"No attribution is required"* (sonniss.com/gameaudiogdc). Licencia: https://sonniss.com/gdc-bundle-license/ . Prohíbe entrenar IA y redistribuir los sonidos sueltos. | **SÍ**: `https://ftpmirror.your.org/pub/misc/sonniss20XX/individual/<Proveedor - Librería>/<archivo>.wav` (lista completa en §6) | **PRINCIPAL** |
| Sonniss GDC bundles completos (zips por partes) | 2019: 8 partes / 26,2 GB; 2020: 14 partes / 48,2 GB; 2024: 9 partes / 23,5 GB; 2021–23: 38,7 GB | WAV | 3–3,6 GiB por parte (your.org, confirmado) | Igual que arriba | your.org: SÍ para 2015–2020 (p. ej. `.../sonniss2019/Sonniss.com%20-%20GDC%202019%20-%20Game%20Audio%20Bundle%20Part%201of8.zip`, 3.817.741.512 bytes, HTTP 200). `downloads.sonniss.com` y los torrents: bloqueados por Cloudflare para curl (navegador sí). | Alternativa (demasiado grande y con poca proporción de graves) |
| Sonniss GDC 2026 (gdc.sonniss.com) | >347 WAV, 7,47 GB; reseña de BPB sin librerías de tráiler destacadas | WAV | 7,47 GB | Royalty-free comercial (BPB) | Página 403 (Cloudflare) para curl; no verifiqué la mecánica de descarga | Descartado por ahora (contenido poco relevante, inferido) |
| **99Sounds "Cinematic Sounds"** (Flame Sound, oct-2025) | 99 sonidos: braams, booms, impactos, whooshes, texturas, tension builders, loops (sin conteo por categoría) | WAV 24-bit/48 kHz | 357 MB según 99Sounds; 309 MB según Gumroad (confirmado en la página) | Royalty-free, sin atribución, YouTube permitido explícitamente; no se puede redistribuir. Frase: *"You do not have the right to sell or redistribute"*. https://99sounds.org/license/ | **NO**: es un producto de Gumroad a "$0+" (`https://99sounds.gumroad.com/l/cinematic-sounds/FREECINEMATIC`). El checkout de Gumroad pide email (inferido: comportamiento estándar de Gumroad). | **Alternativa n.º 1** (buena calidad, pide email) |
| 99Sounds "99 Sound Effects" | 99 SFX (incluye 14 impactos y 4 subs) | WAV | ? | Igual (99Sounds) | Pago "lo que quieras" (inferido Gumroad/email) | Alternativa menor |
| BOOM Library "Free Sounds – Cinematic Series" | 667 sonidos en 129 WAV, muestrario de 12 librerías (Impacts, Hits, Trailers, Trailers Designed 2, Darkness…) | WAV 24-bit/96 kHz, UCS | 2,3 GB | Royalty-free (cine, TV, tráileres, web); prohíbe revender o redistribuir los sonidos | **NO**: "Add to cart" a $0 → checkout de la tienda (cuenta o email, inferido) | Alternativa n.º 2 (la de mejor calidad, pero con registro) |
| OpenGameArt "Impacts/Gun/sfx" (Eldritch Grim) | ~50 impactos con graves realzados | WAV en zip | 12,5 MB (confirmado) | **CC0** (confirmado en la página) | **SÍ**: `https://opengameart.org/sites/default/files/impacts.zip` (HTTP 200) | Complemento opcional (calidad de juego indie) |
| OpenGameArt "Muffled Distant Explosion" (NenadSimic) | 1 boom lejano con cola | WAV | 0,9 MB | CC0 | SÍ: `https://opengameart.org/sites/default/files/NenadSimic%20-%20Muffled%20Distant%20Explosion.wav` | Complemento opcional |
| VCSL (Versilian Community Sample Library) | Golpes orgánicos: Bass Drum 1–3 (gran cassa), Timpani 1–2, Gong 1–2, Ocean Drum… | WAV + SFZ | El repo completo pesa ~3,8 GB (bajar solo `Membranophones/` con sparse-checkout) | **CC0** (GitHub, confirmado) | SÍ: `https://github.com/sgossner/VCSL` | Opcional (complementa VSCO 2 CE, que ya tienes) |
| Pixabay Sound Effects | Archivos sueltos ("sub drop", "boom", "braam") | MP3/WAV | por archivo | Licencia de Pixabay: uso comercial | Fuentes contradictorias sobre si pide login; ya se usa en el estudio (`projects/musica/candidatas`) | Ya en uso; descartar las marcadas "Content ID Registered" |
| Freesound (filtro CC0) | Miles de sub drops y booms CC0 | WAV/FLAC | por archivo | CC0 por archivo | **NO**: pide login para descargar | Alternativa (manual) |
| SoundBible, SampleSwap, Cymatics/Splice freebies | — | — | — | SoundBible tiene licencias mixtas (muchas CC-BY o "personal use"); Cymatics pide email; SampleSwap pide cuenta para descargas completas (inferido) | NO o mixto | Descartados |

---

## 3. Tabla de candidatos: INSTRUMENTO BAJO (SFZ/WAV)

Todas son de **sfzinstruments** en GitHub, con archivo LICENSE **CC0-1.0** (confirmado vía la API de GitHub) y un zip en Releases (HTTP 200; tamaño de `content-length`).

| Instrumento | Qué es | Contenido | Zip | URL directa | Veredicto |
|---|---|---|---|---|---|
| **Karoryfer Growlybass** | Bajo eléctrico (Squier Jazz Bass) grabado en directo | 380 WAV 24-bit/44,1 kHz, mono; 7 SFZ (clean, dirty, vicious/staccato, angry, excessive, shifty, strange); 4 capas de velocidad × 4 round robins; afinación EADG + E bajada a C# | **167 MB** | `https://github.com/sfzinstruments/karoryfer.growlybass/releases/download/v1.002/Karoryfer.Growlybass.v1.002.zip` | **PRINCIPAL bajo eléctrico** (liviano, mapeo simple, fácil de leer desde numpy) |
| **Karoryfer Sneakybass** | Contrabajo pizzicato tocado suave, "práctica de noche" (carácter jazz) | 660 WAV; SFZ: keyswitch, pluck, ghost, mute, ruidos de digitación y de release | **340 MB** | `https://github.com/sfzinstruments/karoryfer.sneakybass/releases/download/v1.000/Sneakybass_v1.000.zip` | **PRINCIPAL contrabajo jazz** |
| Karoryfer Meatbass | Contrabajo Otto Rubner 1958, arco y pizz | 536 WAV, varios SFZ | 255 MB | `https://github.com/sfzinstruments/karoryfer.meatbass/releases/download/v1.001/Karoryfer.Meatbass.v1.001.zip` | Alternativa (arco: drones graves orquestales) |
| D. Smolken Double Bass | Contrabajo, arco/pizz | 401 WAV, 3 SFZ | 265 MB | `https://github.com/sfzinstruments/dsmolken.double-bass/releases/download/v1.001/DSmolken.double_bass.v1.001.zip` | Alternativa |
| Karoryfer Fashionbass | Bajo tipo Jazz Bass | 426 WAV, 4 SFZ (incluye unison) | 316 MB | `https://github.com/sfzinstruments/karoryfer.fashionbass/releases/download/v1.001/Karoryfer.Fashionbass.v1.001.zip` | Alternativa |
| Karoryfer Swagbass | Bajo eléctrico | 341 WAV, 5 SFZ | 145 MB | `https://github.com/sfzinstruments/karoryfer.swagbass/releases/download/v1.001/Karoryfer.Swagbass.v1.001.zip` | Alternativa liviana |
| Black And Blue Basses | Dos bajos de 5 cuerdas, muchas articulaciones | 2208 WAV, 64 SFZ | 1,0 GB | `https://github.com/sfzinstruments/karoryfer.black-and-blue-basses/releases/download/v1.002/Black_And_Blue_Basses_1002.zip` | Lo más completo, pero pesado |
| Ergo EUB / Big Little Bass | Bajo eléctrico vertical / bajo grande tocado como uno chico | 398 / 440 WAV | 201 / 264 MB | `.../karoryfer.ergo/releases/download/v1.001/Karoryfer.Ergo_EUB.v1.001.zip` · `.../karoryfer.big-little-bass/releases/download/v1.000/Big_Little_Bass_1000.zip` | Opcionales |
| **Karoryfer Caveman Cosmonaut** | Sintetizador basado en muestras de un órgano Unitra B-11 (incluye mapeos `unitra_bass_*`) | 370 WAV, 29 SFZ (diseñado para Sforzando con CC) | **98 MB** | `https://github.com/sfzinstruments/karoryfer.caveman-cosmonaut/releases/download/v1.001/Karoryfer.Caveman_Cosmonaut.v1.001.zip` | Opcional para **bajo de sintetizador** (desde código, se usan los WAV de oscilador; requiere trabajo, inferido) |
| Rickenbacker 4001 (Project16) | Bajo eléctrico | 508 MB | — | — | **Descartado: CC-BY-NC-SA** (no comercial) |
| Karoryfer comerciales (Beefowulf, Baconwulf, Secret Agent Bass, Karniszbass) | — | — | — | — | Descartados: son de pago |
| **808 / sub bass CC0** | No encontré un multisample 808 con CC0 claro. Stargate sample pack: licencia `NOASSERTION`; Patchbanks, SampleFocus y MusicRadar no son CC0 o no está claro. | — | — | — | **Recomendación: sintetizar el 808 en numpy** (seno + envolvente de pitch + saturación); es trivial y no tiene problemas de licencia |

Sobre la licencia de Meatbass: KVR la lista como GPL-3 y un artículo de BPB de 2015 dice que las librerías de Karoryfer de esa época eran CC-BY 3.0. El repositorio actual en GitHub declara **CC0-1.0** (confirmado). Además, el readme de Growlybass dice *"Royalty-free for all commercial and non-commercial use."*

---

## 4. Recomendación final

### Efectos graves: PRINCIPAL
**Selección Sonniss GDC "individual/" del espejo your.org**: 98 WAV, **579 MiB**, sin cuenta, licencia royalty-free comercial sin atribución (https://sonniss.com/gdc-bundle-license/).

Cubre todas las categorías pedidas:
- **Sub drops / downers:** 344 Audio Sub Drop, Effective Trailer Downers ×4, PMSFX CineDrop ×4.
- **Booms / low hits / trailer hits:** Effective Trailer Booms ×4, Effective Trailer Hits & Impacts ×4, 344 Trailer Hit Cavernous (low end) y Explosive Hit (low end), Baxter "Hit Deep Thud", Glitchedtones "Impact – Dark Bass", SoundBits Cinematic Hits, Bottle Rocket "Impact Boom Distorted", Wakerone Trailer Hits, Bluezone impactos (Thorium, Titanium, Movie Trailer, Ultimate Trailer).
- **Braams:** Effective Trailer Braams ×4 (con tonalidad en el nombre: D, B, G, G#).
- **Rumbles / LFE / drones:** 344 LFE Rumble, Alien Spaceship Rumble (filtrado), Effective Trailer Drones ×4 (con tonalidad), Wakerone Drone, Bluezone ambiences.
- **Risers / reversos:** Effective Trailer Risers ×4, 344 Riser, Async Trailer Reverses ×3, Bluezone rise.
- **Whooshes:** Effective Trailer Whooshes ×4, SoundBits Whooshes, SmartSoundFX, Bluezone transition whoosh-hit.
- **Sub bass:** Fox Audio "Sub Sonic Bass" ×4, Glitchedtones "Bass Sub Wub".

Complemento opcional sin login: OpenGameArt `impacts.zip` (CC0, 12,5 MB).

Si se acepta dar un email: **99Sounds Cinematic Sounds** (99 sonidos, ~357 MB) y **BOOM Cinematic Series Free** (129 WAV a 96k, 2,3 GB) son las dos mejores ampliaciones.

### Instrumento bajo: PRINCIPAL
- **Growlybass** (bajo eléctrico, 167 MB) + **Sneakybass** (contrabajo jazz pizz, 340 MB), ambos CC0. Total **≈ 507 MB**.
- Opcional: **Caveman Cosmonaut** (synth, 98 MB). El 808 se sintetiza en código.

### Total recomendado
579 MiB (efectos) + 507 MB (bajos) ≈ **1,1 GB** (+98 MB si se suma Caveman Cosmonaut, +12,5 MB por OGA).

### Comandos (para que los ejecutes tú)
```bash
# Efectos: lista de URLs en §6 → guárdala como urls.txt y:
mkdir -p tools/samples/graves/sonniss && cd tools/samples/graves/sonniss
while read u; do d=$(python3 -c "import sys,urllib.parse as p;print(p.unquote(sys.argv[1].split('/individual/')[1].rsplit('/',1)[0]))" "$u"); mkdir -p "$d"; (cd "$d" && curl -sSLO -C - "$u"); done < urls.txt
# (con wget: wget -r -np -nH --cut-dirs=4 -A wav "<URL de carpeta>/")

# Bajos
curl -LO https://github.com/sfzinstruments/karoryfer.growlybass/releases/download/v1.002/Karoryfer.Growlybass.v1.002.zip
curl -LO https://github.com/sfzinstruments/karoryfer.sneakybass/releases/download/v1.000/Sneakybass_v1.000.zip
# opcional
curl -LO https://github.com/sfzinstruments/karoryfer.caveman-cosmonaut/releases/download/v1.001/Karoryfer.Caveman_Cosmonaut.v1.001.zip
curl -LO https://opengameart.org/sites/default/files/impacts.zip
```
Nota: `curl -O` sobre URLs con `%20` guarda el nombre codificado. El bucle de arriba crea las carpetas decodificadas. Ajusta la ruta destino a la convención del estudio (los samples viven en `tools/samples/`).

**Riesgo de Content ID (inferido):** la licencia de Sonniss no menciona Content ID. Los reclamos de Content ID suelen apuntar a música, no a efectos sueltos. Aun así, un sonido de tráiler muy popular podría coincidir con un tráiler registrado por un estudio. Mitigación: transponer, capas propias y mezcla, que es lo que hará el pipeline de todas formas.

---

## 5. Cómo se usan los graves en cine (práctico)

**Bandas de frecuencia**
- **Sub (≈30–60 Hz):** se siente más de lo que se oye; es el "peso" de un sub drop o un LFE rumble. Por debajo de ~25–30 Hz conviene filtrar (high-pass), porque gasta headroom sin aportar.
- **Cuerpo (≈60–120 Hz):** es el golpe de un boom o el pecho del bombo; aquí compite con la fundamental del bajo.
- **Definición (≈100–300 Hz y 700 Hz–1 kHz):** es lo que hace que un grave "exista" en celular y laptop.

**Qué usar y cuándo** (los términos se usan de forma laxa en la industria):
- **Boom:** un golpe con los agudos recortados y los graves realzados. Hinchado, para "aterrizar" un título o un número. Para cortes exactos a un frame, mejor un **impact/trailer hit** con ataque percusivo.
- **Sub drop (downer/subfall):** un pitch que cae hasta un rumble casi inaudible. Cierra una sección y deja tensión para la siguiente; viene de la música electrónica. Úsalo en transiciones de escena y antes de una pausa o un silencio.
- **Braam:** metales graves en capas (se popularizó con el tráiler de *Inception*). Da amenaza y escala, y aguanta repetirse. Úsalo en aperturas y en grandes revelaciones, no en cada corte.
- **Riser/reverso → golpe:** generan expectativa y van antes del hit o del drop. Funcionan mejor en la primera mitad. Deja **unos frames de silencio o ducking** justo antes del impacto: el contraste hace el golpe.
- **Drone/rumble grave:** cama de tensión. Elige la tonalidad (los Effective Trailer Drones y Braams la traen en el nombre) para que coincida con la música.

**No tapar la voz**
- La voz vive sobre todo entre ~150 Hz y 4 kHz. Recorta los graves de las camas (el estudio ya usa `duck.eq` y sidechain en `music_mix.py`).
- Dispara los booms **entre frases** o en la primera sílaba de un número, no encima de las consonantes.
- Haz ducking de los demás elementos unos frames antes del golpe.

**Mono por debajo de ~120 Hz**
- Las longitudes de onda largas en estéreo se cancelan al sumar a mono (celulares, parlantes Bluetooth). Deja el sub centrado.
- La convención va de 80 a 175 Hz según la fuente, y no es una ley. Revisa la mezcla en mono.

**Celular y laptop no reproducen < ~80–100 Hz**
- Duplica el grave, satúralo (tanh o waveshaper), filtra los graves de la copia (HPF ~150–200 Hz) y mézclala debajo.
- Los armónicos 2.º, 3.º y 4.º hacen que el oído "reconstruya" la fundamental (efecto de la *fundamental faltante*; el mismo principio de MaxxBass).
- Un toque metálico o de transiente en el ataque también ayuda.
- No exageres: algunos armónicos bastan.

**Niveles**
- YouTube normaliza hacia abajo a unos **−14 LUFS integrados** (dato comunitario, no oficial). El estudio ya masteriza a −14 LUFS con loudnorm de dos pasadas.
- Los graves se comen el loudness: un sub drop puede hacer que todo baje al normalizar. Controla los picos con un limitador (true peak ≤ −1 dBTP para la web).
- Referencia de cine/streaming: Netflix pide **−27 LKFS con compuerta de diálogo (±2 LU)** y true peak de −2 dBFS. Allí manda el diálogo, y los efectos graves se mezclan relativos a él.

---

## 6. Lista exacta de URLs: selección Sonniss (98 WAV, 579 MiB, todas HTTP 200 el 2026-11-12)

Carpetas (año → librería → n.º de archivos, tamaño):
- 2020: 344 Audio – Trailer Instruments Designed (4: LFE Rumble, Riser, Stinger, Sub Drop; 20 MiB) · Federico Soler – Effective Trailer Braams (4; 10 MiB), Downers (4; 11), Drones (4; 32), Risers (4; 29) · Async Audio – Trailer Reverses (3; 8), Trailer Tools (3; 5) · Bluezone – Thorium Cinematic Trailer (4; 26) · SmartSoundFX – Impacts, Hits & Whooshes (4; 3)
- 2019: 344 Audio – Low Frequency Elements (4; 137, incluye un rumble de 99 MiB) · Federico Soler – Effective Trailer Booms (4; 9), Hits & Impacts (4; 12), Whooshes (4; 13) · PMSFX – CineDrop (4; 30) · Glitchedtones – Bass Weight (2; 7) · Baxter Audio – IMPACT (2; 4) · BlueZone – Ultimate Trailer (4; 24), Invasion Cinematic Trailer (4; 54)
- 2018: Fox Audio – Sub Sonic Bass (4; 16) · Glitchedtones – Impact (4; 4) · Wakerone – Trailer Pack (4; 36) · Bluezone – MOVIE TRAILER (4; 13)
- 2017: Bluezone – Titanium Cinematic Trailer (4; 13) · SoundBits – Whooshes & Impacts 2 (4; 21)
- 2016: SoundBits – Cinematic Hits & Transitions 2 (4; 27) · Bottle Rocket Fx – Impact Collection (4; 15)

```text
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/344%20Audio%20-%20Trailer%20Instruments%20Designed/LFE%20Rumble%203.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/344%20Audio%20-%20Trailer%20Instruments%20Designed/Riser%209.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/344%20Audio%20-%20Trailer%20Instruments%20Designed/Stinger%208.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/344%20Audio%20-%20Trailer%20Instruments%20Designed/Sub%20Drop%202.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Braams/Braam%20004%20%28D%29.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Braams/Braam%20013%20%28B%29.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Braams/Braam%20029%20%28G%29.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Braams/Braam%20035%20%28G%23%29.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Downers/Downer%20013.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Downers/Downer%20049.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Downers/Downer%20087.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Downers/Downer%20111.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Drones/Drone%20007%20%28A%23%29.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Drones/Drone%20037%20%28C%23%29.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Drones/Drone%20055%20%28E%29.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Drones/Drone%20067%20%28A%29.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Risers/Riser%20027.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Risers/Riser%20035.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Risers/Riser%20078.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Federico%20Soler%20Fernandez%20-%20Effective%20Trailer%20Risers/Riser%20088.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Async%20Audio%20-%20Trailer%20Reverses/Async%20Choppy%20Pierce%202.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Async%20Audio%20-%20Trailer%20Reverses/Async%20Horror%20Piano.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Async%20Audio%20-%20Trailer%20Reverses/Async%20Tonal%20Deep.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Async%20Audio%20-%20Trailer%20Tools/Async_Impact2.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Async%20Audio%20-%20Trailer%20Tools/Async_Rex%204.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Async%20Audio%20-%20Trailer%20Tools/Async_Stutter%20Pass.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Bluezone%20-Thorium%20-%20Cinematic%20Trailer/Bluezone_BC0260_thorium_cinematic_trailer_ambience_023.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Bluezone%20-Thorium%20-%20Cinematic%20Trailer/Bluezone_BC0260_thorium_cinematic_trailer_impact_023.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Bluezone%20-Thorium%20-%20Cinematic%20Trailer/Bluezone_BC0260_thorium_cinematic_trailer_tension_001.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/Bluezone%20-Thorium%20-%20Cinematic%20Trailer/Bluezone_BC0260_thorium_cinematic_trailer_texture_008.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/SmartSoundFX%20-%20Impacts%2C%20Hits%20%26%20Whooshes/IMPACT%20DARK%20Epic%20Punch_01.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/SmartSoundFX%20-%20Impacts%2C%20Hits%20%26%20Whooshes/IMPACT%20METAL%20Scratchy%20Short%20Punch_03.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/SmartSoundFX%20-%20Impacts%2C%20Hits%20%26%20Whooshes/IMPACT%20METAL%20Short%20Slam_03.wav
https://ftpmirror.your.org/pub/misc/sonniss2020/individual/SmartSoundFX%20-%20Impacts%2C%20Hits%20%26%20Whooshes/WHOOSH%20AIR%20Steady%20Smooth_02.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/344%20Audio%20-%20Low%20Frequency%20Elements/Alien%20Spaceship%20Filtered%2C%20Rumble.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/344%20Audio%20-%20Low%20Frequency%20Elements/Analogue%20Synthesizer%20Filter%20Resonance%20Wave%20Unison%20A1.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/344%20Audio%20-%20Low%20Frequency%20Elements/Explosive%20Hit%2010%20Filtered%2C%20Low%20End.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/344%20Audio%20-%20Low%20Frequency%20Elements/Trailer%20Hit%20Cavernous%2010%20Filtered%2C%20Low%20End.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Federico%20Soler%20Fern%E1ndez%20-%20Effective%20Trailer%20Booms/Boom%20005.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Federico%20Soler%20Fern%E1ndez%20-%20Effective%20Trailer%20Booms/Boom%20036.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Federico%20Soler%20Fern%E1ndez%20-%20Effective%20Trailer%20Booms/Boom%20040.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Federico%20Soler%20Fern%E1ndez%20-%20Effective%20Trailer%20Booms/Boom%20091.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Federico%20Soler%20Fern%E1ndez%20-%20Effective%20Trailer%20Hits%20%26%20Impacts/Angry%20E.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Federico%20Soler%20Fern%E1ndez%20-%20Effective%20Trailer%20Hits%20%26%20Impacts/Dramatic%20E.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Federico%20Soler%20Fern%E1ndez%20-%20Effective%20Trailer%20Hits%20%26%20Impacts/Ruin%20B.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Federico%20Soler%20Fern%E1ndez%20-%20Effective%20Trailer%20Hits%20%26%20Impacts/Smash%20B.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Federico%20Soler%20Fern%E1ndez%20-%20Effective%20Trailer%20Whooshes/Action%20B.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Federico%20Soler%20Fern%E1ndez%20-%20Effective%20Trailer%20Whooshes/Justice%20B.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Federico%20Soler%20Fern%E1ndez%20-%20Effective%20Trailer%20Whooshes/Titan%20D.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Federico%20Soler%20Fern%E1ndez%20-%20Effective%20Trailer%20Whooshes/Warlock%20D.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/PMSFX%20-%20CineDrop/PM_CNDP_08.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/PMSFX%20-%20CineDrop/PM_CNDP_21.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/PMSFX%20-%20CineDrop/PM_CNDP_23.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/PMSFX%20-%20CineDrop/PM_CNDP_57.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Glitchedtones%20-%20Bass%20Weight%20-%20Low%20End%20Elements/Bass%20Gritty%20Wobble.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Glitchedtones%20-%20Bass%20Weight%20-%20Low%20End%20Elements/Bass%20Sub%20Wub%2002.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Baxter%20Audio%20-%20IMPACT/03%20Hit%20Big%20Drum.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/Baxter%20Audio%20-%20IMPACT/10%20Hit%20Deep%20Thud.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/BlueZone%20-Ultimate%20Trailer%20Sound%20Effects/Bluezone_BC0253_ambience_texture_synth_21.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/BlueZone%20-Ultimate%20Trailer%20Sound%20Effects/Bluezone_BC0253_impact_11.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/BlueZone%20-Ultimate%20Trailer%20Sound%20Effects/Bluezone_BC0253_texture_03.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/BlueZone%20-Ultimate%20Trailer%20Sound%20Effects/Bluezone_BC0253_transition_pan_04.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/BlueZone%20-%20Invasion%20Cinematic%20Trailer%20Samples/Bluezone_BC0246_003_ambience_synth_tonal.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/BlueZone%20-%20Invasion%20Cinematic%20Trailer%20Samples/Bluezone_BC0246_043_synth_texture_tonal.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/BlueZone%20-%20Invasion%20Cinematic%20Trailer%20Samples/Bluezone_BC0246_100_rise.wav
https://ftpmirror.your.org/pub/misc/sonniss2019/individual/BlueZone%20-%20Invasion%20Cinematic%20Trailer%20Samples/Bluezone_BC0246_139_sfx.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Fox%20Audio%20Post-Production%20-%20Sub%20Sonic%20Bass%20%3F%20Mini%20Library/SFX_Sub_Sonic_Bass_04.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Fox%20Audio%20Post-Production%20-%20Sub%20Sonic%20Bass%20%3F%20Mini%20Library/SFX_Sub_Sonic_Bass_09.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Fox%20Audio%20Post-Production%20-%20Sub%20Sonic%20Bass%20%3F%20Mini%20Library/SFX_Sub_Sonic_Bass_18.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Fox%20Audio%20Post-Production%20-%20Sub%20Sonic%20Bass%20%3F%20Mini%20Library/SFX_Sub_Sonic_Bass_28.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Glitchedtones%20-%20Impact/Impact%20-%20Abstract%2005.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Glitchedtones%20-%20Impact/Impact%20-%20Dark%20Bass%2005.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Glitchedtones%20-%20Impact/Impact%20-%20Large%20Space%2002.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Glitchedtones%20-%20Impact/Impact%20-%20Tech%20Debris%2012.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Wakerone%20-%20Trailer%20Pack/12%20Hit%20Broken%20Circuit-%20Dry.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Wakerone%20-%20Trailer%20Pack/20%20Drone.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Wakerone%20-%20Trailer%20Pack/3%20Fast%20Hit%20Trailer%20-%20Dry.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Wakerone%20-%20Trailer%20Pack/6%20Big%20Metal%20Hit%20.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Bluezone%20Corporation%20-%20MOVIE%20TRAILER/Bluezone_BC0237_ambience_014.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Bluezone%20Corporation%20-%20MOVIE%20TRAILER/Bluezone_BC0237_impact_017.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Bluezone%20Corporation%20-%20MOVIE%20TRAILER/Bluezone_BC0237_sound_effect_001.wav
https://ftpmirror.your.org/pub/misc/sonniss2018/individual/Bluezone%20Corporation%20-%20MOVIE%20TRAILER/Bluezone_BC0237_transition_whoosh_hit_006.wav
https://ftpmirror.your.org/pub/misc/sonniss2017/individual/Bluezone%20Corporation%20-%20Titanium%20-%20Cinematic%20Trailer%20Samples/Bluezone-BC0224-impact-003.wav
https://ftpmirror.your.org/pub/misc/sonniss2017/individual/Bluezone%20Corporation%20-%20Titanium%20-%20Cinematic%20Trailer%20Samples/Bluezone-BC0224-impact-016.wav
https://ftpmirror.your.org/pub/misc/sonniss2017/individual/Bluezone%20Corporation%20-%20Titanium%20-%20Cinematic%20Trailer%20Samples/Bluezone-BC0224-rise-001.wav
https://ftpmirror.your.org/pub/misc/sonniss2017/individual/Bluezone%20Corporation%20-%20Titanium%20-%20Cinematic%20Trailer%20Samples/Bluezone-BC0224-sequence-001.wav
https://ftpmirror.your.org/pub/misc/sonniss2017/individual/SoundBits%20-%20Whooshes%20%26%20Impacts%202/Impacts_063.wav
https://ftpmirror.your.org/pub/misc/sonniss2017/individual/SoundBits%20-%20Whooshes%20%26%20Impacts%202/Impacts_082.wav
https://ftpmirror.your.org/pub/misc/sonniss2017/individual/SoundBits%20-%20Whooshes%20%26%20Impacts%202/Whooshes_059.wav
https://ftpmirror.your.org/pub/misc/sonniss2017/individual/SoundBits%20-%20Whooshes%20%26%20Impacts%202/Whooshes_135.wav
https://ftpmirror.your.org/pub/misc/sonniss2016/individual/SoundBits%20-%20%20Cinematic%20Hits%20%26%20Transitions%202/CHT2_Cinematic_Hit_096.wav
https://ftpmirror.your.org/pub/misc/sonniss2016/individual/SoundBits%20-%20%20Cinematic%20Hits%20%26%20Transitions%202/CHT2_Cinematic_Hit_214.wav
https://ftpmirror.your.org/pub/misc/sonniss2016/individual/SoundBits%20-%20%20Cinematic%20Hits%20%26%20Transitions%202/CHT2_Cinematic_Transition_019.wav
https://ftpmirror.your.org/pub/misc/sonniss2016/individual/SoundBits%20-%20%20Cinematic%20Hits%20%26%20Transitions%202/CHT2_Cinematic_Transition_105.wav
https://ftpmirror.your.org/pub/misc/sonniss2016/individual/Bottle%20Rocket%20Fx%20-%20Impact%20Collection/Impact_Boom_Distorted_02.wav
https://ftpmirror.your.org/pub/misc/sonniss2016/individual/Bottle%20Rocket%20Fx%20-%20Impact%20Collection/Impact_Drum%20Hit_03.wav
https://ftpmirror.your.org/pub/misc/sonniss2016/individual/Bottle%20Rocket%20Fx%20-%20Impact%20Collection/Swell_Metallic%20Ring_02.wav
https://ftpmirror.your.org/pub/misc/sonniss2016/individual/Bottle%20Rocket%20Fx%20-%20Impact%20Collection/Whoosh_Twisted%20Vocal_04.wav
```

---

## 7. Fuentes
- Sonniss, página de los GDC bundles (mirrors, tamaños, "No attribution is required"): https://sonniss.com/gameaudiogdc/
- Licencia de los GDC Bundles v2.0: https://sonniss.com/gdc-bundle-license/
- Espejo your.org (listados `individual/`): https://ftpmirror.your.org/pub/misc/sonniss2019/individual/ · https://ftpmirror.your.org/pub/misc/sonniss2020/individual/
- Listas de pistas de Sonniss (Google Sheets) para 2019, 2020 y 2023/24 (enlazadas desde la página de Sonniss)
- BPB: Sonniss GDC 2026: https://bedroomproducersblog.com/2026/03/16/sonniss-gdc-2026-bundle/
- 99Sounds Cinematic Sounds: https://99sounds.org/cinematic-sounds/ · Licencia: https://99sounds.org/license/ · BPB: https://bedroomproducersblog.com/2025/10/23/99sounds-cinematic-sounds/
- BOOM Library Free Cinematic Series: https://www.boomlibrary.com/?p=5183
- OpenGameArt: https://opengameart.org/content/impactsgunsfx · https://opengameart.org/content/muffled-distant-explosion
- SFZ Instruments, catálogo de bajos (licencias y tamaños): https://sfzinstruments.github.io/basses · Organización en GitHub: https://github.com/sfzinstruments
- VCSL (CC0): https://github.com/sgossner/VCSL
- KVR, Meatbass: https://www.kvraudio.com/news/karoryfer-releases-free-meatbass---double-bass-sample-library-29343
- Stargate sample pack: https://github.com/stargatedaw/stargate-sample-pack
- Pixabay FAQ: https://pixabay.com/service/faq/
- Braam, boom y sub drop en tráileres: https://graduateschool.aub.ac.uk/top-news/bwoom-woob-woob-woob-how-a-handful-of-sound-effects-took-over-movie-trailers.html · https://filmlifestyle.com/how-to-choose-the-right-sound-effects-for-your-trailer/
- Graves en parlantes chicos / fundamental faltante: https://www.sonarworks.com/blog/learn/make-your-mix-sound-great-on-small-speakers · https://blog.landr.com/make-bass-audible-phone-speakers · https://www.waves.com/tips-for-great-mixes-on-small-speakers
- Mono en graves: https://violetrecording.com/how-to-mix-low-end/ · https://www.musicradar.com/how-to/how-to-break-the-rules-and-work-with-stereo-bass
- Loudness: Netflix Sound Mix Specs: https://backlothelp.netflix.com/hc/en-us/articles/360001794307-Netflix-Sound-Mix-Specifications-Best-Practices-v1-5 · YouTube −14 LUFS: https://productionadvice.co.uk/youtube-loudness/

---

## 8. Instalado en el estudio (12-nov-2026)

- `tools/samples/graves/sonniss/` — 98 WAV (618 MB) en carpetas "año - proveedor - librería". **No redistribuir** (licencia Sonniss).
- `tools/samples/graves/oga_impacts/` — 52 WAV CC0 (15 impactos + disparos).
- `tools/samples/graves/bajos/` — Growlybass (7 SFZ), Sneakybass (pluck/ghost/mute), Caveman Cosmonaut (mapas Unitra 16'/8'), CC0.
- Catálogo medido: `scripts/fx_catalog.py` → `projects/musica/cache/fx_catalog.json` (150 entradas).
- Verificado: los bajos de Karoryfer suenan una 8va abajo de la tecla (−1200 cents medidos en la tecla 45); VSCO (contrabajo, chelos, tuba) suena exacto. Walking bass tras la corrección: −24…+6 cents. Golpe del teaser a −7 ms del beat; stopdown −240 dB; graves < 120 Hz con lados a −18 dB.
