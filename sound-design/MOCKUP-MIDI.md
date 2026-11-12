# Mockups orquestales realistas con MIDI y samples: guía para implementarla en código (11-nov-2026)

Esta guía complementa `ORQUESTA.md` (qué técnicas usar y con qué intención narrativa). Aquí el tema es otro: **cómo programar las notas y el sampler para que suenen tocadas por gente**. Está escrita para un compositor que no puede oír (una IA): cada consejo se traduce a números, fórmulas o pruebas automáticas, y el §6 es un plan concreto para `scripts/sfz_render.py`.

Convenciones (las mismas de `ORQUESTA.md`):
- **[aplicar]** = una decisión concreta para el pipeline del estudio.
- **(confirmado)** = lo dice una fuente enlazada, o lo verifiqué leyendo los `.sfz` o el código del estudio.
- **(inferido)** = criterio propio o práctica común sin fuente verificada. Hay que medirlo (§7).

No se descargó nada. Las librerías se leyeron en modo solo lectura.

---

## 0. Diagnóstico: qué hace hoy `sfz_render.py` y qué piden las librerías

### 0.1 Lo que usan los `.sfz` del estudio (confirmado, conteo de opcodes)

**VSCO 2 CE** (75 `.sfz`, todos WAV de 44.1 kHz y 24 bits):
- Solo usa lo básico: `lokey/hikey/pitch_keycenter`, `lovel/hivel`, `volume`, `ampeg_attack/release`, `seq_length/seq_position`, `lorand/hirand` y keyswitches `sw_*`.
- **No tiene loops ni release samples.** Las sustentadas son largas: el chelo `susvib_A2` dura 8.8 s.
- **Dinámica:** en general 2 capas por velocidad, partidas en `hivel=62`. Por ejemplo, `CelloEnsSusVib.sfz` usa las muestras v1 y v3, sin crossfade: el salto de timbre en la velocidad 63 es abrupto.
- **Round robin:**
  - secuencial con `seq_length=2` (spiccato y pizz de secciones);
  - aleatorio con `lorand=0.0 hirand=0.5` / `lorand=0.5 hirand=1.0` (staccatos de vientos).
- **Keyswitches:** los `*-KS.sfz` usan `sw_lokey=c6 sw_hikey=d#6`, `sw_last` y `sw_default=c6`, con un grupo por articulación (sustain, trémolo, spiccato…).

**Sonatina** (747 `.sfz`; 1626 WAV + 1436 FLAC, 44.1 kHz y 16 bits):
- **Loops:** 1835 regiones con `loop_start/loop_end` y `loop_mode=loop_continuous`, sobre todo solistas y vientos (`Samples-looped/`, loops de Signal Experiments).
- **Sin loops:** las secciones de cuerdas (`1st Violins Sustain` etc.) duran 3.5–4.1 s sin loop.
- **Dinámica continua con CC1** en los patches "Performance". Ejemplo, `1st Violins Sustain.sfz`:
  - `volume=-29 gain_cc1=29`;
  - `fil_type=lpf_1p cutoff=1100 cutoff_cc1=4800 fil_keycenter=a3 fil_keytrack=100`;
  - `set_cc1=96`;
  - `ampeg_attack=0.18 ampeg_vel2attack=-0.18 amp_veltrack=0`.

  Es decir, **CC1 controla volumen y brillo**; la velocidad solo acorta el ataque.
- **Crossfade de "capa oscura"** en `Flutes Sustain.sfz`: la misma muestra se carga dos veces. Una pasa por `lpf_2p cutoff=500` y se apaga con `xfout_locc1=0 xfout_hicc1=127`; la otra, sin filtro, entra con `xfin_*`, con `xf_cccurve=gain`. Es exactamente la técnica del §2.3.
- **Legato** (`*Legato.sfz`): dos grupos con las mismas muestras.
  - `trigger=first` (attack 0.30 s) y `trigger=legato` (attack 0.20 s);
  - ambos con `offset=20000` (salta ~0.45 s del ataque grabado);
  - `group=1 off_by=1 off_mode=time off_time=1`: cada nota nueva apaga la anterior con un fundido de 1 s.

  Es un legato simulado sin muestras de transición: **la receta del §3 ya está escrita dentro de la librería**.
- **Otros:** `offset_random=10000`, `delay_random=0.04`, `trigger=release_key` (solo órgano), vibrato por LFO en CC21 (`includes/vibrato.sfz`) y ADSR completas (`ampeg_hold/decay/sustain`).

### 0.2 Huecos y errores del renderer actual (confirmado, leyendo el código)

| # | Problema | Efecto audible |
|---|---|---|
| 1 | `pick()` descarta todo `trigger != attack` | **Los `*Legato.sfz` de Sonatina suenan en silencio** (solo tienen `first`/`legato`) |
| 2 | Ignora `sw_last`/`sw_default` | En los `*-KS.sfz` siempre sale el primer grupo que coincide (normalmente sustain), sin importar la articulación |
| 3 | Ignora `lorand/hirand` | En los staccatos de VSCO siempre suena la misma toma: efecto ametralladora |
| 4 | Ignora `gain_cc1`/`set_cc1`/`group_volume` | Los patches Performance de Sonatina salen ~22 dB más bajos de lo previsto (−29 dB en vez de −29+29·96/127 ≈ −7 dB) |
| 5 | Sin filtros | Los patches de Sonatina suenan más brillantes de lo previsto, y no hay capa oscura |
| 6 | Sin loops | Una nota más larga que la muestra se corta de golpe al terminar el archivo |
| 7 | Solo lee WAV (`wave`) | Las regiones `.flac` de Sonatina (cello solo en loop, armónicos, col legno, pizz del bajo solista, piano…) fallan |
| 8 | Ataque lineal; ignora `ampeg_hold/decay/sustain` y `ampeg_vel2attack` | La flauta de Sonatina (sustain 35 %, decay de 25 s) suena plana |
| 9 | Interpolación lineal | Aliasing e "imagen" en agudos y transposiciones grandes (§6.6). Además, **toda** nota se remuestrea (44.1 → 48 kHz) |
| 10 | Ignora `offset_random`/`delay_random` | Ataques idénticos, sin dispersión natural |

**[aplicar]** Corrige los puntos 1–4 antes que nada: son errores, no mejoras de realismo, y cuestan poco (§6.1).

---

## 1. Humanización

### 1.1 Por qué la cuantización perfecta suena a máquina

- **Desfase en un conjunto real:**
  - En conjuntos de cámara, la asincronía entre pares de músicos en notas "simultáneas" es de **30–50 ms** (Rasch, citado por estudios posteriores; confirmado de forma secundaria).
  - En el estudio de Rasch, el violín que lleva la voz principal se adelanta al chelo **5–10 ms** en promedio (confirmado, Hove et al. citando a Rasch).
  - Para ordenar dos sonidos en el tiempo hacen falta ~15–20 ms (confirmado).
- **Por qué importa:** un unísono cuantizado al cuadro da cero dispersión, algo que ningún conjunto produce. El oído lo percibe como "un solo instrumento enorme" o como un teclado (inferido).
- **El otro problema son las repeticiones idénticas.** La misma muestra, con la misma velocidad y en el mismo instante relativo, es el "efecto ametralladora" (confirmado, MusicRadar / KVR). Se combate en tres frentes:
  - tiempo (este apartado);
  - muestra (round robin, §4.3);
  - timbre (velocidad, filtro, §2).

### 1.2 Cuánto desviar (tiempos)

Valores de partida **(inferido, calibrados contra Rasch)**. σ es la desviación estándar del desplazamiento de inicio de nota:

| Instrumento / articulación | σ inicio | Sesgo | Notas |
|---|---|---|---|
| Sección de cuerdas, notas largas | 12–20 ms | — | Además, el ataque de la muestra ya "llega tarde" (§1.3) |
| Sección de cuerdas, cortas (spiccato/staccato) | 5–8 ms | — | El ostinato debe seguir siendo rítmico; más de 10 ms suena desprolijo |
| Solista (violín, chelo, flauta) | 8–15 ms | — | Más libertad en notas de paso, menos en tiempos fuertes |
| Metales (secciones) | 8–12 ms | +5 ms para tuba y trombón bajo | Instrumentos graves de ataque lento |
| Timbales y percusión | 2–5 ms | — | La percusión fija la grilla |
| Piano / arpa | 5–10 ms | Bajo 5–15 ms antes que la melodía (inferido, práctica pianística) | Es la "melody lead" invertida: en piano suele adelantarse la melodía |

- **Ruido correlacionado, nunca blanco** (inferido): un músico no tira dados en cada nota, va adelantado o atrasado por tramos. Usa un AR(1) por pista: `d[n] = ρ·d[n−1] + √(1−ρ²)·σ·ε`, con ρ ≈ 0.6–0.8, más un término independiente pequeño (σ/3) por nota.
- **Por voz dentro de la sección:** si haces divisi o capas (§4.4), cada capa lleva su propio proceso AR(1). Esa diferencia entre capas es la que da el "ancho" de sección.
- **Duraciones:** el final de nota también varía, σ ≈ 1.5× la del inicio, porque los finales importan menos al oído (inferido).
- **Swing nulo:** la orquesta no tiene swing. Las corcheas son iguales; la desviación es aleatoria y expresiva, no sistemática (inferido). Al mezclar con el house del estudio, la orquesta va en grilla recta.

### 1.3 Compensación de ataque ("las cuerdas llegan tarde")

- **El problema:** una muestra sostenida o legato tarda en "hablar". El oído ubica la nota en el momento en que su energía cruza el umbral perceptivo, no en el primer sample. Por eso las librerías comerciales piden **delay negativo de pista**:
  - **Spitfire (Legendary Low Strings):** intervalos lentos temporizados a **125 ms** → −125 ms; intervalos duros a **75 ms** (confirmado, soporte de Spitfire).
  - **Cinematic Studio Strings:** usuarios reportan **333 ms** para legato a velocidad < 64 y **100 ms** a > 101. Hay scripts que igualan todas las articulaciones a **−350 ms** (confirmado como reporte de foro, VI-Control / Steinberg).
  - **Notas cortas:** el manual de CSS propone **−60 ms** (confirmado como cita en foro).
- **Para VSCO / Sonatina no hay tabla publicada → mídela.** **[aplicar]** Al cargar cada región, calcula su latencia perceptiva `L_onset`:
  ```python
  def onset_latency(x, sr, thr_db=-20):
      e = np.sqrt(np.convolve((x**2).mean(1), np.ones(256)/256, 'same'))   # RMS de ~6 ms
      pk = e[: int(1.0*sr)].max()                                           # pico del primer segundo
      return np.argmax(e >= pk * 10**(thr_db/20)) / sr                      # cruce de −20 dB del pico
  ```
  Luego arranca la nota en `t0 − L_onset(región, offset, velocidad)`. Cachea el resultado por `(muestra, offset)`.
  - El umbral de −20 dB es (inferido): el ataque "se oye" mucho antes del pico.
  - Valida con §7.4: después de compensar, el cruce de −20 dB de cada nota debe caer a ±5 ms de la grilla (antes del jitter de humanización).
- **El ataque del SFZ también cuenta.** Si `ampeg_attack=0.18` (violines Sonatina), el sampler agrega 180 ms de rampa. Calcula la latencia sobre la señal **ya envuelta**, no sobre el WAV crudo.

### 1.4 Velocidad

- **Variación aleatoria:** σ ≈ 3–5 unidades MIDI sobre el valor escrito, AR(1) como en el tiempo (inferido).
  - En VSCO, con capas partidas en 62/63, **evita que el ruido cruce el umbral de capa** dentro de un ostinato. Si no, se oyen notas con otro timbre al azar. O usa el crossfade del §2.3.
- **Acentos métricos en ostinatos** (inferido, práctica común):
  - +8 a +12 en el tiempo fuerte del compás;
  - +4 en los acentos del patrón (p. ej. 3+3+2, ver `ORQUESTA.md` §1.1);
  - −4 en las semicorcheas débiles.
- **Curva de SFZ:** con `amp_veltrack=100`, la ganancia es **40·log10(v/127) dB** (confirmado, sfzformat): v=64 → −11.9 dB; v=32 → −24 dB. Es una curva muy pronunciada: ±5 de velocidad alrededor de 64 son ±0.7 dB. Basta como variación.

### 1.5 Rubato y fraseo temporal

- **Arco de frase (KTH, "Phrase Arch"):** el tempo y la sonoridad siguen una parábola dentro de cada frase. Se acelera y crece hacia el medio, y se frena y decrece al final. Se aplica también a subfrases (confirmado, sitio de KTH y Friberg & Bresin 1995).
  - **Fórmula de trabajo (inferido, forma parabólica sin las constantes de KTH):** sea `x ∈ [0,1]` la posición en la frase.
    - Tempo: `tempo(x) = T0 · (1 + k_t · (1 − (2x−1)²))`, con `k_t ≈ 0.02–0.05` (±2–5 % de tempo).
    - Sonoridad: `ΔdB(x) = k_l · (1 − (2x−1)²) − c`, con `k_l ≈ 3–6 dB` y `c = k_l/2`.
- **Ritardando final:** Friberg y Sundberg lo modelan como la desaceleración de un corredor que se detiene (confirmado). La forma usada en esa literatura es `v(x) = [1 + (w^q − 1)·x]^(1/q)`, con `w` = tempo final relativo (≈0.5–0.7) y `q ≈ 2–3` (inferido; verificar constantes en el paper de 1999).
- **Cuidado con el house a 124 BPM:** **[aplicar]** cuando la orquesta va sobre la grilla del house, rubato = 0. El rubato solo va en secciones orquestales solas (intro, coda, puentes sin batería). Ahí el tempo map se aplica a todas las pistas antes del jitter.
- **Implementación:** convierte las posiciones musicales (beats) a segundos integrando `60/tempo(t)`. La humanización se suma **después**, en segundos.

### 1.6 Respiración y arcos

- **Vientos y metales:** un hueco de **150–400 ms** cada 4–8 s o cada frase (inferido). **[aplicar]** Valida que ningún tramo continuo de una pista de viento (notas separadas por < 100 ms) supere 8 s.
- **Cuerdas:** el cambio de arco no corta, pero da un bajón de 1–3 dB cada 2–6 s en notas muy largas (inferido): una muesca de CC11 de ~150 ms (§2.2).

---

## 2. Dinámica continua: CC1 y CC11

### 2.1 Roles

- **CC1 (rueda de modulación):** controla la **dinámica tímbrica**. Hace crossfade entre capas grabadas a distintas dinámicas y, en muchas librerías, mueve también el volumen.
- **CC11 (expresión):** es **solo volumen**, para dar forma a la frase.

Varias guías coinciden en esto (confirmado: Production Expert / Panella, beatkitchen, foros de Steinberg). Otros detalles:
- Algunas librerías invierten los papeles. En VSL el crossfade va por **CC2**, con CC28 como interruptor (confirmado, foro VSL).
- Panella da rangos de ejemplo: CC1 90–127 para la dinámica más fuerte y CC11 1–40 para tocar suave. También sugiere que, en un crescendo-decrescendo de metales, CC1 y CC11 **empiecen en momentos ligeramente distintos** (confirmado).
- **Notas cortas:** la mayoría de las librerías usa la velocidad e ignora CC1 en las articulaciones cortas (confirmado, foro).

**[aplicar]** Mismo contrato en el renderer:
- **cortas** → velocidad (capa + volumen);
- **largas** → CC1 (capa + filtro + volumen) × CC11 (volumen);
- la velocidad de una larga solo modula el ataque (como `ampeg_vel2attack` en Sonatina).

### 2.2 Curvas típicas (fórmulas)

`u ∈ [0,1]` es el tiempo normalizado dentro del gesto. Valores en escala 0–127.

- **Swell (`<>` en una nota):**
  - `cc(u) = lo + (hi − lo) · sin(π·u)^p`;
  - `p ≈ 1.5` en cuerdas (llega pronto y se sostiene) y `p ≈ 2–3` en metales (sube tarde y explota).
  - Típico: lo = 30–45, hi = 100–115.
- **Crescendo largo (2–8 s):** `cc(u) = lo + (hi − lo) · u^γ`, con γ ≈ 1.6–2.5.
  - Una rampa lineal en CC suena a "se apuró al principio", porque la escala del CC ya es casi logarítmica (inferido).
  - Panella pide evitar curvas que no sean naturales (confirmado).
- **Diminuendo de final de frase:** `cc(u) = hi − (hi − lo) · u^0.6`. Cae rápido y luego se aplana; termina 15–25 por debajo del cuerpo.
- **Frase normal (arco):**
  - `cc(u) = base + A · sin(π·u)^1.2 + rampa_final`;
  - `A ≈ 10–20`;
  - `rampa_final = −B · smoothstep(0.8, 1.0, u)`, con B ≈ 15–25.

  Corresponde a "subir dentro de la frase y bajar al final": las cuerdas tienen menos presión de arco al inicio y al final de la frase (confirmado, Panella).
- **Vida en notas largas:** suma ruido lento al CC11, con σ ≈ 2–3 unidades y paso bajo a 0.5–1 Hz (inferido). Una nota de 4 s con CC constante es otro rasgo de máquina.
- **Desfase CC1/CC11:** para el CC11, usa la misma forma que el CC1 retrasada 50–150 ms, con un 70 % de su amplitud relativa (inferido, siguiendo la idea de Panella).

**De CC a ganancia (inferido, convención de trabajo):**
- **CC11:** `g11 = (cc11/127)^2`. Es la misma ley cuadrática de la velocidad: CC11=64 → −11.9 dB.
- **CC1:** en Sonatina, el SFZ define la ganancia: `dB = volume + gain_cc1 · cc1/127`. Supongo una relación lineal en dB entre 0 y 127 (sfzformat no lo precisa; inferido).

### 2.3 Dos capas + crossfade + filtro dependiente de la dinámica

Las notas suaves de un instrumento real tienen **menos armónicos**, no solo menos volumen (inferido: física del arco y del soplo). Por eso un pp hecho bajando el volumen de una muestra ff suena a "ff lejano". Hay tres herramientas, que se combinan.

**a) Crossfade entre capas por CC** (semántica SFZ):
- `xfin_loccN`/`xfin_hiccN`: silencio por debajo de `lo` y volumen pleno por encima de `hi` (confirmado, sfzformat). `xfout_*` hace lo inverso.
- Se calcula `x = clip((cc − lo)/(hi − lo), 0, 1)` y:
  - `xf_cccurve=power` (**por defecto**, potencia constante): `g_in = sin(π/2·x)`, `g_out = cos(π/2·x)`;
  - `xf_cccurve=gain` (lineal, para material en fase): `g_in = x`, `g_out = 1 − x`.

  (Nombres y propósito confirmados, sfzformat; las fórmulas son las estándar, inferido.)
- **Con capas de grabaciones distintas** (VSCO v1/v3) usa `power`: no están en fase.
- **Con la misma muestra filtrada/sin filtrar** (flauta de Sonatina) usa `gain`: están casi en fase, y `power` daría un bulto de +3 dB a mitad de camino.
- **Riesgo de fase:** VSL sostiene que sus capas no se cancelan entre sí porque son tomas distintas, pero hay usuarios que oyen artefactos en solistas cuando suenan varias capas a la vez (confirmado, foro VSL). En solistas, prefiere un crossfade corto (zona de 20–30 unidades de CC), no 0–127.

**b) Filtro pasa-bajos dependiente de la dinámica** (modelo de Sonatina):
- `fc = cutoff · 2^((cutoff_cc1·cc1/127 + fil_keytrack·(nota − fil_keycenter)) / 1200)`.
- Los opcodes `cutoff_ccN` van en cents, de −9600 a 9600 (confirmado, sfzformat).
- Violines de Sonatina:
  - cc1=0 → 1.1 kHz;
  - cc1=64 → 1.1 kHz · 2^(2419/1200) ≈ 4.4 kHz;
  - cc1=127 → 17.6 kHz;
  - más 100 cents/semitono desde la3 (keytrack): una nota una octava arriba abre el filtro una octava.
- `lpf_1p` es suave (6 dB/oct); `lpf_2p`, el tipo por defecto, es de 12 dB/oct (confirmado, sfzformat).

**c) Para librerías sin filtro definido** (VSCO, inferido), fórmula propia:
- `fc(d) = f_min · (f_max/f_min)^(d^0.7)`, con `d` = dinámica efectiva en [0,1] (cc1/127 o vel/127);
- `f_min ≈ 2.5 × f0 de la nota` (mínimo 800 Hz) y `f_max ≈ 18 kHz`;
- 1 polo para cuerdas y maderas; 2 polos (Q = 0.707) para metales, cuyo brillo cambia más con la dinámica.
- **Con dos capas en VSCO:** aplica el filtro **solo a la capa suave**, para "continuarla" hacia abajo. La capa fuerte, sin filtro, entra por crossfade. Así un pp por debajo de la capa más suave no es solo "más bajo".

**Ganancia total por muestra de salida (resumen):**
```
g(t) = g_region · g_vel · g_xf(cc1(t)) · 10^((gain_cc1·cc1(t)/127)/20) · (cc11(t)/127)^2 · env(t)
```
Luego `y = LPF_{fc(cc1(t), nota)}(sample_remuestreada) · g(t)`.

---

## 3. Legato y transiciones sin muestras de transición

Ni VSCO ni Sonatina tienen muestras de intervalo. Sonatina simula el legato con `trigger=legato` + `offset` + `off_time` (§0.1). La receta general (inferido, salvo donde se indica):

### 3.1 Algoritmo de legato simulado

Para cada par de notas consecutivas A→B de una línea legato:
1. **Solapamiento:** A sigue sonando `ov = 30–80 ms` después del inicio de B. Las guías de programación hablan de solapar "un poco" (10–20 ticks), porque mucho solapamiento borronea la transición (confirmado como regla de oficio). Como aquí lo hacemos nosotros, el solapamiento es un crossfade:
   - A: fundido de salida de `ov` ms (coseno), **sin** release completo;
   - B: fundido de entrada del mismo largo.
2. **Saltar el ataque de B:** B arranca desde un `offset` dentro de la muestra, justo después del ataque (como el `offset=20000` ≈ 0.45 s de Sonatina).
   - **[aplicar]** No uses un número fijo. Calcula el offset por región como el primer punto donde la envolvente RMS llega a −3 dB de su meseta (búscalo en los primeros 0.8 s). Así B entra ya "en sostenido".
3. **Fade-in corto de B:** 40–120 ms según la velocidad (velocidad alta = más corto, imitando el intervalo "duro" de 75 ms frente al "lento" de 125 ms de Spitfire; confirmado). Sonatina usa `ampeg_attack=0.2` para la nota legato y 0.3 s para la primera.
4. **Portamento corto (opcional):** en intervalos ≤ 4 semitonos de cuerdas solistas, la tono de B empieza en el de A y llega al destino en 40–90 ms. Usa una curva `1 − (1−u)^3`, que llega rápido y se asienta. En secciones, ≤ 30 ms o nada: en una sección real los glissandos son desparejos y se borran (inferido).
   - **Implementación:** fase variable = integral de `ratio(t)`; con remuestreo sinc variable (§6.6), o renderizando ese tramo aparte con interpolación cúbica (son pocos ms).
5. **Dinámica a través del intervalo:** B hereda el CC1/CC11 de la curva continua de la pista, no una velocidad nueva. Eso es lo que hace "una sola línea".
6. **Compensación:** la primera nota de la frase (como `trigger=first`) se adelanta según la latencia de ataque completa (§1.3). Las notas legato se adelantan solo `fade_in/2` (inferido).

### 3.2 Duraciones relativas por articulación

Valores para el **gate** (duración sonora ÷ duración escrita) cuando el renderer construye la articulación con muestras sostenidas o cortas (inferido, práctica común; el pedido del usuario fija staccato en 30–50 %):

| Articulación | Gate | Velocidad / acento | Muestra preferida |
|---|---|---|---|
| Legato | 100 % + solapamiento de 30–80 ms | CC continuo | Sustain + algoritmo del §3.1 |
| Tenuto | 92–100 % | +0 | Sustain, release completo |
| Non legato / detaché | 75–85 % | +0 | Sustain con release corto (0.15 s) |
| Marcato | 70–85 % | +15 a +25, ataque a ganancia +3 dB en 80 ms | Marcato (Sonatina) o sustain con "golpe" de envolvente |
| Staccato | 30–50 % | +5 | Staccato |
| Spiccato | Muestra completa (es corta de por sí), nota escrita ≤ corchea | Velocidad con acento métrico | Spiccato |
| Staccatissimo | 15–25 % | +8 | Staccato con release de 60 ms |
| Pizzicato | Muestra completa (one-shot) | Velocidad | Pizz; ignora la duración escrita |

- **Release en cortas:** al cortar una sostenida al 40 %, el release del SFZ (0.8 s en VSCO) da cola de sala y no una nota corta. **[aplicar]** Usa `min(ampeg_release, 0.25·duración_escrita, 0.12 s)` y deja la sala a la reverb (§5).
- **Cortas de verdad mejor que sostenidas recortadas:** si existe la articulación grabada (spiccato o staccato de VSCO/Sonatina), úsala siempre. Una sostenida recortada no tiene el "chuck" del arco (inferido).

---

## 4. Realismo de muestras

### 4.1 Loops de sustain

- **Semántica SFZ** (confirmado, sfzformat):
  - `no_loop`: toca hasta el fin del archivo o hasta el note-off;
  - `one_shot`: ignora el note-off;
  - `loop_continuous`: repite desde que llega al loop hasta que la nota muere, **también durante el release**;
  - `loop_sustain`: repite mientras la tecla está apretada y no en el release.

  Si `loop_mode` no está, manda la metadata del archivo: con loop definido equivale a `loop_continuous`; si no, a `no_loop`.
- **Crossfade del loop:** los loops de Signal Experiments ya vienen cortados en puntos buenos. Aun así, **[aplicar]** aplica un crossfade de `X = 20–50 ms` en la costura (inferido; ARIA tiene `loop_crossfade`, no verificado en la spec). Esto protege contra clics de DC o de fase.
- **Loop "desenrollado"** (simple con numpy): antes de remuestrear, construye la señal fuente con la longitud necesaria y luego remuestrea todo junto:
  ```python
  def unroll(x, ls, le, n_needed, X):
      """x: (n,2) fuente; [ls, le) loop; devuelve al menos n_needed muestras de fuente."""
      L = le - ls
      seg = x[ls:le].copy()
      if X > 0:                       # la cola del loop se funde con lo que precede a ls
          X = min(X, L // 2, ls)
          w = np.sin(0.5*np.pi*np.linspace(0, 1, X))[:, None]
          seg[-X:] = seg[-X:] * np.cos(0.5*np.pi*np.linspace(0, 1, X))[:, None] + x[ls-X:ls] * w
      reps = max(1, int(np.ceil((n_needed - ls) / L)))
      return np.concatenate([x[:ls]] + [seg] * reps)[:n_needed]
  ```
  La primera vuelta es `x[:ls] ⧺ seg`, continua por definición. En cada costura `seg[-1] → seg[0]`, la cola de `seg` ya se convirtió en "lo que había justo antes de `ls`", así que el paso a `x[ls]` también es continuo. Si la nota es corta (`n_needed ≤ le`), usa `x[:n_needed]` sin tocar.
- **Secciones de cuerdas sin loop** (Sonatina, 3.5–4 s), búsqueda automática (inferido): en la ventana estable (RMS dentro de ±1.5 dB), elige `ls`/`le` separados ≥ 1.2 s para que el vibrato de 4–6 Hz no se repita con período audible; maximiza la correlación normalizada de ±10 ms alrededor de ambos puntos con cruce por cero de igual pendiente; crossfade largo (100–250 ms). Guarda los puntos en un caché JSON por muestra, fuera de `tools/`.
- **Alternativa para notas muy largas:** crossfade entre dos tomas (round robins) de la misma nota, en vez de repetir un loop corto (inferido).

### 4.2 Release samples y colas

- `trigger=release` suena en el note-off con la velocidad del note-on. `rt_decay` (dB/s) lo atenúa según el tiempo que estuvo apretada la tecla (confirmado, sfzformat).
- VSCO y Sonatina casi no tienen releases (solo `release_key` en órgano). **[aplicar]** Simula la cola:
  - **cuerdas y vientos:** release exponencial del SFZ; **cortas:** release corto (§3.2), y la sala la pone la reverb (§5);
  - **cuando el archivo termina antes que la nota sin loop:** fundido de 30 ms al final del archivo. Hoy el corte es abrupto: un clic potencial.
- **Detalle de la envolvente:** el SFZ define `ampeg_release` como el tiempo de la etapa de release. El código actual usa `exp(−t/(rel/4.6))`, que llega a −40 dB en `rel`. Es razonable; mantenlo, pero aplica la etapa **desde el nivel actual de la envolvente**, no desde 1 (importa en notas cortas que no completaron el ataque).

### 4.3 Round robin

- **Por qué importa:** en un ostinato de corcheas sobre la misma nota, una sola muestra se oye como ametralladora (confirmado).
  - Se recomiendan **≥ 3 variantes** y nunca la misma dos veces seguidas (confirmado, entrevista en Toontrack).
  - Un ciclo predecible también se vuelve audible (confirmado, KVR).
- **Semántica:**
  - `lorand ≤ r < hirand`, con `r ~ U[0,1)` nuevo en cada note-on (confirmado);
  - `seq_length/seq_position` rotan de forma secuencial;
  - combinados, alternan entre subconjuntos aleatorios (confirmado).
- **VSCO solo tiene 2 RR** en spiccato/pizz de sección. **[aplicar]** Fabrica variantes extra a partir de cada RR (inferido):
  - **micro-desafinación:** `tune` aleatorio de ±3–6 cents (en secciones, ±8);
  - **offset aleatorio:** 0–15 ms dentro del ataque (como `offset_random` de Sonatina, que salta hasta 10000 muestras en algunos patches; confirmado);
  - **ganancia:** ±0.7 dB;
  - **filtro:** ±8 % de fc;
  - **la nota vecina:** tomar la muestra de ±1 semitono y transponerla (un "RR" muy convincente, porque es otra grabación; inferido).

  Cada nota toma (RR real) × (variación sintética), con semilla reproducible. Ninguna combinación se repite dentro de 4 golpes seguidos de la misma tecla.
- **Contador por tecla, no global**, como hace el código actual. Pero el RR **real** debe salir de `seq_position` (y de `lorand` cuando exista), y la variación sintética de un `Generator` con semilla.

### 4.4 Layering de secciones y divisi

- **Duplicar una sección** (VSCO + Sonatina) la agranda, pero hay que desalinear las capas o suenan "faseadas" (inferido): jitter independiente (§1.2), desafinación fija (+4 / −4 cents), offsets distintos y paneo ±5 %.
- **Divisi:** cada nota de un acorde la toca una fracción de la sección. Con muestras de sección completa, un acorde de 3 notas suena a 3 secciones. **[aplicar]** −10·log10(n) dB por nota (−3 dB con 2, −4.8 dB con 3), o solistas/cámara para voces interiores (inferido).
- **Equilibrio entre familias:** dos trompas equivalen a un trombón; se equilibra cuerdas → maderas → metales → percusión (confirmado, beatkitchen).

---

## 5. Espacialización y mezcla del mockup

`ORQUESTA.md` §6.8 y §7 ya cubren niveles bajo voz, el hueco de EQ para la voz, el ducking y la tabla de paneo. Aquí va **cómo construir el escenario** en numpy/scipy.

### 5.1 Paneo de escenario (implementación)

- **Paneo con ley de potencia:** para `p ∈ [−1, 1]`, `θ = (p+1)·π/4`, `gL = cos θ` y `gR = sin θ` (inferido, estándar).
- **Las muestras ya son estéreo:** VSCO y Sonatina se grabaron en su posición. Primero estrecha el ancho (mezcla M/S con `S·w`, w = 0.3–0.6) y después aplica un **balance**, no un paneo de mono (inferido). Así no se pierde la sala propia ni se duplica la posición.
- **Graves en mono:** todo por debajo de 150 Hz (`ORQUESTA.md` §7.4). Separa con un Linkwitz-Riley de 4.º orden: dos LPF de RBJ en cascada con Q = 0.707.
- **Retardo interaural** opcional de 0.2–0.6 ms en el canal lejano para fuentes laterales, solo sobre 150 Hz (inferido).

### 5.2 Profundidad: pre-demora, reflexiones tempranas y cola

- **Pre-demora:** las fuentes se contradicen. Sonible dice que en salas grandes se lee como distancia y en material seco como cercanía; Practical Audio Lab propone **más** pre-demora adelante y **menos** al fondo; un usuario de VSL recuerda que en salas reales el piso difumina el inicio de la reverb (confirmado, las tres). Modelo coherente con la física (inferido): la pre-demora es la diferencia de recorrido entre directo y primera reflexión, más corta cuanto más al fondo. Cuerdas al frente 20–30 ms; maderas 12–18 ms; metales y percusión 5–10 ms.
- **Separar reflexiones tempranas (ER) y cola** de una sola IR: `ER = ir[0:80 ms]` (ventana Hann en los últimos 10 ms), `cola = ir[80 ms:]` (fade-in de 10 ms). Por sección: más directo + más ER = adelante; menos directo, más ER relativo y menos agudos = atrás.

  | Sección | Directo | Envío ER | Envío cola | High-shelf en el directo (8 kHz) |
  |---|---|---|---|---|
  | Cuerdas | 0 dB | −10 dB | −14 dB | 0 dB |
  | Maderas | −2 dB | −8 dB | −12 dB | −1.5 dB |
  | Trompas | −4 dB | −6 dB | −9 dB | −3 dB |
  | Metales / percusión | −4 dB | −6 dB | −10 dB | −3 dB |

  (Valores de partida, inferidos. Las trompas suenan hacia atrás y van con más sala.)
- **IR:** OpenAIR (Universidad de York) tiene una licencia por cada IR. Ejemplo: la sala Jack Lyons está bajo CC BY 4.0, aunque esa IR proviene de un **modelo computacional**, no de una medición; revisa la ficha (confirmado). Para una sala real, MAIR/St Paul's (CC BY 4.0, ya citada en `ORQUESTA.md`). **Descargar requiere permiso del usuario.**
- **Convolución:** `scipy.signal.fftconvolve(x, ir, axes=0)` o `oaconvolve` para IR largas. Hazla **una vez por bus de envío**, no por pista: 3 convoluciones (ER y cola, más una opcional para percusión) bastan.
- **IR estéreo sobre fuente estéreo:** L→IR_L y R→IR_R (verdadero estéreo, si la IR trae 4 canales) o mono→IR estéreo (suma L+R primero). Lo segundo es más simple y suficiente para mockups (inferido).
- **Retorno de reverb:** pasa-altos de 200 Hz (ya en `ORQUESTA.md`) y un pasa-bajos suave a 9–12 kHz, porque la absorción del aire oscurece las colas (inferido).

### 5.3 EQ por sección (filtros biquad, Audio EQ Cookbook de RBJ)

Fórmulas (confirmado, Audio EQ Cookbook):
- `w0 = 2π·f0/Fs`, `α = sin(w0)/(2Q)`, `A = 10^(dBgain/40)` (en peaking y shelving);
- **LPF:** `b = [(1−cos w0)/2, 1−cos w0, (1−cos w0)/2]`, `a = [1+α, −2cos w0, 1−α]`;
- **HPF:** `b = [(1+cos w0)/2, −(1+cos w0), (1+cos w0)/2]`, mismo `a`;
- **Peaking:** `b = [1+αA, −2cos w0, 1−αA]`, `a = [1+α/A, −2cos w0, 1−α/A]`;
- **Shelves:** fórmulas con `2√A·α`, ver la fuente.

Normaliza dividiendo por `a0` y filtra con `scipy.signal.lfilter` (o `sosfilt` en cascadas).

```python
def biquad(kind, f0, Q=0.707, db=0.0, fs=48000):
    w0 = 2*np.pi*f0/fs; c, s = np.cos(w0), np.sin(w0); al = s/(2*Q); A = 10**(db/40)
    if kind == "lpf": b = [(1-c)/2, 1-c, (1-c)/2]; a = [1+al, -2*c, 1-al]
    elif kind == "hpf": b = [(1+c)/2, -(1+c), (1+c)/2]; a = [1+al, -2*c, 1-al]
    elif kind == "peak": b = [1+al*A, -2*c, 1-al*A]; a = [1+al/A, -2*c, 1-al/A]
    elif kind == "hshelf":
        r = 2*np.sqrt(A)*al
        b = [A*((A+1)+(A-1)*c+r), -2*A*((A-1)+(A+1)*c), A*((A+1)+(A-1)*c-r)]
        a = [(A+1)-(A-1)*c+r, 2*((A-1)-(A+1)*c), (A+1)-(A-1)*c-r]
    b, a = np.array(b)/a[0], np.array(a)/a[0]
    return np.concatenate([b, a])[None]           # fila SOS para scipy.signal.sosfilt
```

EQ de partida por sección (inferido; se suma al hueco para la voz de `ORQUESTA.md` §7.2):
- **Violines:** HPF 180 Hz; −2 dB a 2.5–3.5 kHz (Q = 1.5) para quitar el "chillido" de muestra cercana; high-shelf −1.5 dB a 10 kHz.
- **Violas:** HPF 120 Hz; −2 dB a 400–500 Hz (sonido nasal y acartonado).
- **Chelos:** HPF 55 Hz; −2 dB a 250 Hz.
- **Contrabajos:** HPF 30 Hz; LPF 6 kHz.
- **Metales:** −2 dB a 1–1.5 kHz para quitar dureza si suenan "cerca".
- **Bus de cuerdas:** sin compresión de nivel, solo EQ y un envío común a la reverb.

### 5.4 Compresión y niveles

- La orquesta casi no se comprime: un compresor suave en el maestro (1.5–2:1) más limitador; los problemas se arreglan en el arreglo (confirmado, beatkitchen).
- **[aplicar]** En numpy no hace falta compresor: nivel con CC11 y ganancia de sección, loudnorm de dos pasadas del estudio y chequeo de true peak.
- **Ganancias relativas de partida** (inferido; ajustar con el §7.5): cuerdas 0 dB · maderas −3 · trompas −4 · trompetas y trombones −6 · timbales −6 dB.

---

## 6. Plan de implementación para `sfz_render.py`, por impacto/esfuerzo

Todo con numpy/scipy. `soxr` y `soundfile` están en `tools/media/.venv` (junto con scipy). **[aplicar]** Ejecuta el renderer con ese entorno.

### 6.1 Fase 1: corregir lo roto (1 día de trabajo, gran impacto)

1. **Carga de FLAC/WAV con `soundfile`** (`sf.read(path, dtype='float32', always_2d=True)`). Mantén `wave` como respaldo.
2. **Keyswitches:** estado `sw_last` por pista.
   - El formato de entrada lleva `articulation`, que se traduce a la nota `sw_last` correspondiente mediante `sw_label` (VSCO: "C6 Sustain Vibrato", "C#6 Tremolo", "D6 Spiccato").
   - Una región con `sw_last` solo suena si el keyswitch activo es igual.
   - Si nada está activo, usa `sw_default` (confirmado, sfzformat: `sw_last` es pegajoso; `sw_default` es la extensión de ARIA para tener una articulación preseleccionada).
3. **`trigger`:**
   - `first` → solo si la pista no tiene notas sonando;
   - `legato` → solo si hay otra sonando (confirmado, sfzformat);
   - `release`/`release_key` → se programa en el note-off con la velocidad original;
   - `attack` → siempre.
4. **`lorand/hirand`:** `r = rng.random()` por nota; la región suena si `lorand ≤ r < hirand` (confirmado).
5. **Opcodes de ganancia:**
   - `group_volume`, `master_volume`, `amplitude` (%);
   - `gain_ccN`/`volume_ccN` (dB, sumados según el valor del CC; alias confirmados en sfzformat);
   - `set_ccN` en `<control>` como valor inicial del CC.
6. **Fade de seguridad** de 5 ms al final de toda voz que se quede sin muestra.
7. **`group` + `off_by` + `off_mode`:**
   - una voz nueva del grupo G apaga las voces con `off_by=G`;
   - `fast` → 6 ms; `normal` → release; `time` → `off_time` (confirmado; el default de `off_mode` es `fast`).

   Con esto, los `*Legato.sfz` de Sonatina funcionan tal como están escritos.

### 6.2 Fase 2: la arquitectura de voces (base de todo lo demás)

Hoy cada nota se calcula de forma aislada. Pasa a un modelo de **voces** con curvas por pista:

```python
@dataclass
class Voice:
    region: dict; pitch: int; vel: int; t_on: float; t_off: float   # segundos de salida
    offset: int; tune_c: float; gain_db: float; pan: float
    track: "Track"                                                  # para leer CC1/CC11 y estado

def render_track(track, regions, rng):
    voices = schedule(track, regions, rng)        # aplica keyswitch, trigger, RR, legato, humanización
    out = np.zeros((N, 2), np.float32)
    for v in voices:
        src = load(v.region)                      # caché
        src = unroll_loop(src, v.region, need=...)        # §4.1
        y = resample(src[v.offset:], ratio(v))            # §6.6, con caché por (muestra, cents)
        y = dyn_filter(y, fc_curve(v))                    # §6.5
        y *= amp_curve(v)[:, None]                        # env × CC1 × CC11 × xfade (§2.3)
        mix_into(out, y, v.t_on_sample)
    return out
```

Curvas de CC: arrays a una **resolución de control de 1 ms** (48 muestras), interpolados linealmente a la tasa de audio solo sobre el tramo de cada voz. Con ganancias en dB y suavizado (paso bajo de 10 ms) para que no haya "escalones" (inferido; ver los opcodes `*_smoothccN` de SFZ).

### 6.3 Fase 3: envolvente ADSR completa (medio día)

- Etapas `delay → attack → hold → decay → sustain → release` (`ampeg_*` en segundos; `ampeg_sustain` en %), con `attack += ampeg_vel2attack·vel/127 + ampeg_attackcc1·cc1/127`.
- Ataque lineal en amplitud; decay y release exponenciales (inferido; las curvas exactas dependen del reproductor). Release **desde el nivel actual** (§4.2).
- `ampeg_dynamic=1` recalcula tiempos al cambiar un CC (confirmado); en un mockup puede ignorarse.

### 6.4 Fase 4: crossfade de capas (1 día, gran impacto en el realismo)

- **Selección:** con `xfin_*/xfout_*` (CC o vel) **no se elige una región**, se activan **todas** las que coinciden con la tecla y el rango, y cada una con su ganancia `g_xf(t)` (confirmado: en SFZ, todas las regiones del crossfade suenan aunque estén a volumen cero).
  - Si `g_xf` es menor que −60 dB en todo el tramo, se omite la voz (optimización).
- **Crossfade "sintético" para VSCO** (dos capas partidas en 62/63, sin opcodes de crossfade): la opción `--xfade-vel W` convierte `lovel/hivel` contiguos en `xfin_lovel/xfout_hivel` con una zona de ±W (p. ej. 16).
  - **Notas largas:** el "vel" efectivo es `cc1(t)`. Las dos capas suenan a la vez y se reparten la ganancia con la curva `power`.
  - **Notas cortas:** se usa la velocidad estática.
- **Fórmula:** `x = clip((d − lo)/(hi − lo), 0, 1)`, con `g = sin(πx/2)` o `x` según `xf_cccurve` (default `power`, confirmado).

### 6.5 Fase 5: filtro dinámico (1 día)

- **Tipos:** `fil_type` `lpf_1p` / `lpf_2p` / `hpf_2p` (los que usa Sonatina), más `cutoff`, `cutoff_ccN`, `fil_keytrack`, `fil_keycenter` y `fil_veltrack` (cents).
- **El filtro varía en el tiempo**, así que los coeficientes cambian. En numpy:
  - **Por bloques de 64 muestras** (1.3 ms) con `scipy.signal.lfilter(b, a, x_blk, zi=zi)`, pasando el estado `zi` de bloque a bloque. Los coeficientes del biquad se recalculan con `fc` en el centro del bloque. Es barato: 48000/64 = 750 llamadas por segundo de voz.
  - **1 polo:** `a = exp(−2π·fc/Fs)`, `y[n] = (1−a)·x[n] + a·y[n−1]`. Es estable con coeficientes variables y permite el mismo esquema por bloques.
  - **Biquad (2 polos):** usa la forma de variables de estado (SVF de Chamberlin/Simper) si el barrido de `fc` es rápido; el biquad directo puede dar "zipper" o transitorios al cambiar los coeficientes (inferido).
- **Default para librerías sin filtro** (VSCO): el modelo del §2.3 c, activado con `--dyn-filter`.

### 6.6 Fase 6: mejor remuestreo (medio día, impacto en agudos y transposiciones)

- **Por qué la interpolación lineal falla:** equivale a un filtro triangular de atenuación lenta: deja **aliasing** al subir el tono (armónicos plegados, inarmónicos) e **imágenes** al bajarlo; se considera apta solo para vistas previas (confirmado). Con transposiciones de ±2–3 semitonos y fuentes de 44.1 kHz, el pliegue cae en 15–22 kHz: poco audible en cuerdas graves, más en violines y vientos agudos (inferido).
- **Alternativas:**
  1. **`soxr`** (en `tools/media/.venv`): `soxr.resample(x, in_rate, out_rate, quality='HQ')` acepta tasas no enteras, así que la transposición se expresa como `in_rate = sr · 2^(−cents/1200)`, `out_rate = 48000` (inferido; verificar que acepte floats en la versión 1.1 instalada). Es rápido (C) y de alta calidad. **[aplicar]** Opción por defecto para voces de tono fijo.
  2. **`scipy.signal.resample_poly(x, up, down, window=('kaiser', 10))`** con `Fraction(ratio).limit_denominator(2000)`. La ventana por defecto puede dejar aliasing: usa una Kaiser larga (confirmado, prueba de barrido publicada).
  3. **Sinc con ventana a ratio variable** (para portamento y vibrato por LFO): kernel Kaiser de 16–32 taps, con el corte en `min(1, 1/ratio)·0.45·Fs`. Implementación vectorizada: para cada muestra de salida, `idx = floor(pos) + k`, `w = kaiser(k − frac) · sinc(...)`. Cuesta unos 32 MAC por muestra: aceptable en numpy por bloques.
- **Caché:** muchas notas repiten `(muestra, cents)`. Remuestrea una vez la fuente completa (desenrollada si hay loop) y guárdala en un LRU en RAM. Las variaciones de `tune` del §4.3 rompen el caché: redondea a pasos de 1 cent.

### 6.7 Fase 7: humanización y legato en el "scheduler" (1 día)

```python
def humanize(notes, track, seed):
    rng = np.random.default_rng([seed, hash(track.name) & 0xffffffff])   # reproducible por pista
    p = HUMAN[track.family][track.articulation]       # σ_t, σ_v, ρ (tablas del §1.2 y §1.4)
    d = 0.0; dv = 0.0
    for n in notes:                                   # ordenadas por inicio
        d  = p.rho*d  + np.sqrt(1-p.rho**2)*rng.normal(0, p.sig_t)
        dv = p.rho*dv + np.sqrt(1-p.rho**2)*rng.normal(0, p.sig_v)
        n.t_on  += d + rng.normal(0, p.sig_t/3) - onset_latency(n)     # §1.3
        n.t_off += 1.5*rng.normal(0, p.sig_t)
        n.vel    = int(np.clip(round(n.vel + dv + accent(n)), 1, 127))
        n.tune  += rng.normal(0, p.sig_cents)
    return notes
```

- **Usa `hash` estable** (`zlib.crc32`), no `hash()`: en Python, `hash` de un `str` cambia entre procesos.
- **Legato:** si `articulation == "legato"` y la nota siguiente empieza antes del fin de la actual + 20 ms, aplica el §3.1 (solapamiento, offset por región, fade-in y portamento opcional).
- **Orden de aplicación:**
  1. tempo map (rubato);
  2. gate de articulación;
  3. legato;
  4. humanización;
  5. compensación de ataque.

### 6.8 Formato de entrada sugerido

JSON (o un dict de Python) **por pista**, en **beats** o segundos, con articulación y curvas de CC por puntos:

```json
{
  "tempo": [[0, 124], [64, 124], [72, 98]],
  "seed": 7,
  "tracks": [
    {
      "name": "celli_ostinato",
      "sfz": "tools/samples/vsco2ce/CelloEns-KS.sfz",
      "family": "strings_section",
      "pan": 0.35, "width": 0.5, "send_er": -10, "send_tail": -14,
      "notes": [
        {"pitch": "d2", "beat": 0.0, "dur": 0.25, "vel": 96, "art": "spiccato"},
        {"pitch": "d2", "beat": 0.25, "dur": 0.25, "vel": 80, "art": "spiccato"}
      ],
      "cc": {
        "1":  {"points": [[0, 70], [16, 110]], "shape": "pow:1.8"},
        "11": {"points": [[0, 100], [15, 105], [16, 80]], "shape": "linear", "wobble": 2}
      }
    },
    {
      "name": "violins_melody",
      "sfz": "tools/samples/sso/Sonatina Symphonic Orchestra/Strings - Performance/1st Violins Legato.sfz",
      "family": "strings_section",
      "notes": [
        {"pitch": "a4", "beat": 16, "dur": 2, "art": "legato", "vel": 70},
        {"pitch": "d5", "beat": 18, "dur": 4, "art": "legato", "vel": 70}
      ],
      "cc": {"1": {"phrase": [[16, 22]], "base": 75, "arch": 18, "end_drop": 22}}
    }
  ]
}
```

- `art` se traduce, con una tabla por `.sfz`, a keyswitch (`sw_label`) o a archivo distinto, más el gate del §3.2.
- `cc.*.phrase` genera la curva de arco del §2.2 a partir de los límites de frase. Así el compositor (IA) escribe **intención**, no 2000 puntos.
- La salida también es por pista (stems en WAV): la mezcla del §5 y las métricas del §7 trabajan por sección.
- Mantén `render(sfz, notes=[(pitch, t0, t1, vel)])` como API de bajo nivel, por compatibilidad con `demo_cuerdas.py`.

### 6.9 Orden recomendado (impacto/esfuerzo)

| Prioridad | Tarea | Esfuerzo | Impacto |
|---|---|---|---|
| 1 | FLAC, `sw_last`, `trigger`, `lorand`, `gain_cc`/`set_cc`, fade final | Bajo | Muy alto (hoy hay patches mudos o equivocados) |
| 2 | Compensación de ataque medida + humanización con semilla | Bajo | Alto |
| 3 | Crossfade de capas por CC1 (y sintético para VSCO) + CC11 | Medio | Muy alto en notas largas |
| 4 | Loops (SFZ + autodetección para secciones de Sonatina) | Medio | Alto en pads y pedales |
| 5 | `soxr` para el remuestreo | Bajo | Medio (agudos) |
| 6 | Filtro dinámico | Medio | Medio-alto (pp creíble) |
| 7 | Legato simulado + `off_by` | Medio | Alto en melodías |
| 8 | Escenario: ER/cola, paneo y EQ por sección | Medio | Alto en el conjunto |
| 9 | Sinc variable para portamento/vibrato | Alto | Bajo-medio |

---

## 7. Cómo evaluar el realismo sin escuchar

El compositor no oye, pero **sí puede leer números y mirar imágenes** (espectrogramas en PNG). Cada render debe producir un informe automático. Las métricas y los umbrales son (inferido) salvo donde se indica, y se calibran una vez con las propias muestras (que son grabaciones reales) como referencia.

### 7.1 Clics, discontinuidades y uniones

- **Detector de clics:** HPF a 8 kHz (RBJ, 4.º orden) y luego `z = |y| / mediana_móvil(|y|, 20 ms)`. Marca un clic si `z > 12` en < 2 ms, **en un instante sin inicio de nota programado**.
  - Revisa obligatoriamente cada inicio y final de voz, cada costura de loop (`t_on + (le − off + k·L)/ratio`) y cada borde de crossfade de legato.
- **Discontinuidad de loop:** en la fuente, `|x[le−1] − x[ls−1]|` comparado con el paso típico `mediana(|diff(x)|)`. Si el cociente es > 4 sin crossfade → crossfade obligatorio.
  - **Similitud espectral en la costura:** correlación de los espectros de magnitud (2048 puntos) a ambos lados > 0.9.
- **Pendiente de energía:** la RMS en ventanas de 5 ms no puede saltar más de 6 dB entre ventanas consecutivas, salvo en inicios de nota.
- **DC:** la media de cada voz debe estar por debajo de 1e−4. Si no, aplica un pasa-altos de 10 Hz por voz; si queda DC, cada costura hace clic.

### 7.2 Aliasing

- **Prueba sintética:** "renderiza" un barrido senoidal 20 Hz–20 kHz como si fuera una muestra (región ficticia con `pitch_keycenter=60`) en `pitch = 60 + k` (k = −12…+12). Mide la energía fuera de la línea esperada en el espectrograma: una relación señal/aliasing de ≥ 90 dB con soxr HQ, frente a ~40–60 dB con lineal (esperable; inferido).
- **En renders reales:** compara el espectro largo de una nota transpuesta +3 semitonos con el de la muestra vecina **sin** transponer, en la banda de 16–20 kHz. Un exceso de > 6 dB indica pliegue.

### 7.3 Repetición (efecto ametralladora)

- Para cada par de notas consecutivas de la misma tecla en una pista, calcula la **correlación cruzada normalizada máxima** de los primeros 80 ms renderizados.
  - **Umbral:** > 0.98 → "idénticas". Ningún tramo de 4 golpes seguidos puede tener más de 1 par idéntico.
  - Las variaciones del §4.3 deberían bajar a 0.85–0.95 incluso con 2 RR reales (inferido; calibrar).
- **Histograma de RR:** frecuencia de cada `seq_position`/variante. No debe haber dos iguales seguidas cuando hay ≥ 2.

### 7.4 Tiempo y envolventes

- **Grilla:** detecta inicios en cada stem (librosa `onset_detect` con backtrack, o el cruce de −20 dB del §1.3 por voz conocida). Compara contra los tiempos de partitura:
  - la **mediana** del error debe estar en ±5 ms (compensación correcta);
  - la **σ** dentro del rango de la tabla del §1.2 (humanización efectiva);
  - la **autocorrelación de lag 1** de los errores debe estar en 0.4–0.8 (ruido correlacionado, no blanco).
- **Asincronía entre secciones:** para inicios simultáneos de cuerdas, mide la dispersión entre stems. Debe caer en 10–50 ms (rango de Rasch, confirmado), nunca en 0 ni por encima de 60.
- **Envolvente contra la grabación:** compara la envolvente RMS (5 ms) de la muestra cruda con la de la misma nota renderizada (legato, loop, filtro): tiempo de ataque 10→90 %, pendiente del release (dB/s) y σ de la meseta en dB. La nota legato debe atacar en ≤ 50 % del tiempo de la nota inicial; la meseta con loop, tener una σ dentro de ±50 % de la original (σ≈0 = loop "muerto"; picos periódicos = salto).
- **Periodicidad del loop:** la autocorrelación de la envolvente RMS de una nota larga **no** debe tener un pico > 0.6 en el lag = período del loop. Si lo tiene, el loop "late" y hay que alargarlo o aumentar el crossfade.

### 7.5 Timbre y dinámica

- **Coherencia brillo-dinámica:** en cada stem de notas largas, la correlación de Spearman entre el CC1 programado y el **centroide espectral** medido (ventanas de 50 ms) debe ser > 0.5. Si es ≈ 0, el crossfade y el filtro no están actuando.
- **Rugosidad / "fase":** en crossfades de capas, mide el **flujo espectral** y la planitud en la zona de mezcla. Un aumento de > 30 % frente a cada capa sola sugiere cancelaciones por fase. En ese caso, cambia a la curva `gain` o acorta la zona.
- **Sonoridad por sección:** LUFS integrado y de corto plazo (3 s) de cada stem, con ponderación K: dos biquads (shelf de +4 dB a 1.5 kHz y HPF de 38 Hz) y media cuadrática con compuertas, según ITU-R BS.1770. `pyloudnorm` no está instalado; se implementa en ~30 líneas con el `biquad()` del §5.3. Reglas (inferido): diferencias por sección parecidas a la tabla del §5.4, y ningún stem de acompañamiento por encima del de la melodía en los tramos donde esta suena.
- **Rango dinámico:** el percentil 95 − percentil 10 de la sonoridad de corto plazo de toda la pieza debe ser ≥ 8 LU en una pieza orquestal expresiva. Un valor < 4 LU indica CC planos.
- **Bajo voz:** las métricas de enmascaramiento de `ORQUESTA.md` §7 (voz ~17 dB por encima en la mediana) siguen mandando.

### 7.6 Pruebas automáticas (pytest sobre el renderer)

1. **Tono:** cada tecla de cada `.sfz` usado da el MIDI esperado ±5 cents (`librosa.pyin`).
2. **Keyswitch:** `art=spiccato` y `art=sustain` en la misma tecla difieren en duración efectiva (> −40 dB) por un factor > 3.
3. **Legato:** en una línea de 8 notas no hay tramos de > 20 ms 12 dB bajo la meseta, ni clics (§7.1).
4. **Loop:** una nota de 20 s con loop dura 20 s + release, sin clics y con meseta estable (§7.4).
5. **Reproducibilidad:** misma semilla → render idéntico bit a bit; otra semilla → correlación < 0.99.
6. **Crossfade:** al barrer CC1 de 0 a 127 en 8 s, sonoridad y centroide suben de forma monótona (sin escalones de > 1.5 dB en 50 ms).
7. **Ganancia de Sonatina:** con `set_cc1=96`, la RMS del patch Performance queda a ±2 dB de lo teórico (−29 + 29·96/127 dB).
8. **Informe visual:** espectrogramas PNG (log-frecuencia, 0–16 kHz) por stem y de la mezcla, con marcas de inicios, costuras de loop y bordes de legato. La IA los revisa: líneas verticales finas en costuras = clics; bandas espejadas cerca de 16–22 kHz = aliasing; un "peine" idéntico en cada golpe = falta de RR.

### 7.7 Lo que no se puede medir

La musicalidad (si la frase "canta", si el crescendo convence) no tiene una métrica confiable. **[aplicar]** El primer render de cada mockup lo escucha el usuario, con un informe breve de las métricas, antes de usarlo en un video. Luego se ajustan las tablas de los §1.2, §2.2 y §5.2 con su opinión, y quedan como valores del estudio.

---

## Fuentes

**Especificación SFZ (sfzformat.com):**
- `loop_mode`: https://sfzformat.com/opcodes/loop_mode/
- `trigger`: https://sfzformat.com/opcodes/trigger/
- `xfin_loccN`: https://sfzformat.com/opcodes/xfin_loccN/
- `xf_cccurve`: https://sfzformat.com/opcodes/xf_cccurve/
- `off_mode`: https://sfzformat.com/opcodes/off_mode/
- `amp_veltrack`: https://sfzformat.com/opcodes/amp_veltrack/
- `cutoff`: https://sfzformat.com/opcodes/cutoff/
- `fil_type`: https://sfzformat.com/opcodes/fil_type/
- `sw_last`: https://sfzformat.com/opcodes/sw_last/
- `lorand`: https://sfzformat.com/opcodes/lorand/
- `volume`: https://sfzformat.com/opcodes/volume/
- `rt_decay`: https://sfzformat.com/opcodes/rt_decay/
- `ampeg_dynamic`: https://sfzformat.com/opcodes/ampeg_dynamic/

**Librerías y programación:**
- Spitfire, "Legato insights" (Legendary Low Strings): https://support.spitfireaudio.com/en/articles/11815898-legato-insights-legendary-low-strings-and-sparkling-woodwinds
- VI-Control, compensador de retardo para CSS: https://vi-control.net/community/threads/the-variable-delay-compensator-v1-0-another-multi-script-for-css-but-for-any-others-too.135104/
- Steinberg, compensación de ataque en Cubase 15: https://forums.steinberg.net/t/cubase-15-expression-maps-attack-compensation-problem/1013737
- Production Expert (A. Panella), realismo en mockups: https://www.production-expert.com/production-expert-1/how-to-improve-realism-in-orchestral-mock-ups
- Beatkitchen, guía orquestal: https://beatkitchen.io/guides/orchestral/12-from-score-to-mix/ y https://beatkitchen.io/guides/orchestral/06-programming-strings/
- Foro VSL (crossfade de velocidad en CC2, fase entre capas): https://forum.vsl.co.at/post/213852 · https://forum.vsl.co.at/post/289083
- Thinkspace, Sampled Orchestration (curso de Guy Michelmore sobre CCs): https://thinkspace.ac.uk/?p=107747
- MusicRadar, efecto ametralladora: https://musicradar.com/tuition/tech/how-to-avoid-the-machine-gun-effect-using-round-robin-sampling-632302
- KVR, "Too much round robin?": https://www.kvraudio.com/forum/viewtopic.php?p=5360528

**Investigación sobre interpretación:**
- Chafe, Cáceres y Gurevich (2010), citando a Rasch: https://ccrma.stanford.edu/~jcaceres/publications/PDFs/journals/2010-chafe_caceres_gurevich-Perception-effect_sync_rhythm-p6465.pdf
- Estudio de sincronización (White Rose): https://eprints.whiterose.ac.uk/90909/1/Synchronization.pdf
- KTH, "Phrase Arch": https://www.speech.kth.se/music/performance/Texts/phrasing.htm
- Friberg y Sundberg, ritardando final: https://www.continuum-hypothesis.com/music/final_ritardando.pdf

**DSP y mezcla:**
- Audio EQ Cookbook (RBJ, W3C): https://webaudio.github.io/Audio-EQ-Cookbook/audio-eq-cookbook.html
- Remuestreo (miniDSP, aliasing de la interpolación lineal): https://wooters.github.io/miniDSP/resampling.html
- Sonible, profundidad y pre-demora: https://www.sonible.com/blog/rules-of-depth/
- Practical Audio Lab, mezcla tridimensional: https://practicalaudiolab.substack.com/p/three-dimensional-mixing
- OpenAIR, Jack Lyons Concert Hall (CC BY 4.0, modelo computacional): https://www.openair.hosted.york.ac.uk/?p=571

**Limitaciones de la investigación:**
- No encontré material citable de Mike Verta, Guy Bacos ni Daniel James sobre estos parámetros; los valores atribuibles vienen de Spitfire, foros y guías.
- Tampoco verifiqué `loop_crossfade` ni las curvas exactas de envolvente en la spec.

**Locales (leídos, solo lectura):**
- `tools/samples/vsco2ce/*.sfz`
- `tools/samples/sso/Sonatina Symphonic Orchestra/**/*.sfz` (en particular `Strings - Performance/1st Violins {Sustain,Legato}.sfz`, `includes/vibrato.sfz`, `Woodwinds - Performance/Flutes Sustain.sfz`, `Organ/*.sfz`)
- `scripts/sfz_render.py`
