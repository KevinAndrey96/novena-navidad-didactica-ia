# Voces, música y mezcla de audio (`VOICES_AND_AUDIO.md`)

Documentación maestra del diseño sonoro de la **Novena de Aguinaldos 4K**: las 4 voces familiares clonadas en **ElevenLabs v4**, la matriz de reparto y rotación, el sistema de caché por hash SHA-256, las pistas instrumentales originales de **Suno AI**, los parámetros de mezcla para sala/Smart TV y la garantía de **0 reclamos de Content ID**.

---

## 1. Las 4 voces familiares (ElevenLabs v4)

Para que la novena se sienta **cercana, cálida y auténticamente familiar**, la narración se reparte entre 4 voces reales clonadas en ElevenLabs (modelo `eleven_v4`, con IDs protegidos en `.env` e inyectados mediante `${ENV_VAR}` en [`pipeline.audio.json`](../pipeline.audio.json)):

| Clave | Hablante | Rol familiar | Variable en `.env` | Estado |
|---|---|---|---|---|
| `alexander` | **Alexander** | Padre | `ELEVENLABS_VOICE_ALEXANDER` | ✅ 100% grabada |
| `luz_mery` | **Luz Mery** | Madre | `ELEVENLABS_VOICE_LUZ_MERY` | ✅ 100% grabada |
| `kevin_andrey` | **Kevin Andrey** | Hijo | `ELEVENLABS_VOICE_KEVIN_ANDREY` | ✅ 100% grabada |
| `paula_vanessa` | **Paula Vanessa** | Hija | `ELEVENLABS_VOICE_PAULA_VANESSA` | ✅ 100% grabada |

> **Privacidad y seguridad:** ningún `voice_id` real se versiona en Git. `scripts/elevenlabs_generate.py` y `scripts/reading_plan.py` resuelven `${ELEVENLABS_VOICE_*}` desde el `.env` local (gitignored).

---

## 2. Arquitectura de reparto y rotación (`days/reading_plan.json`)

El reparto busca variedad vocal real durante ~20 minutos de oración para evitar monotonía en Smart TV:

### A. Bloques y oraciones principales
- **Bienvenida e intención (`s1`):** narración guiada y cálida para abrir la vela e intención del día.
- **Oración para todos los días (`s3`):** Señal de la Santa Cruz, La Salve, intención por el mundo, oración y 3 Glorias responsoriales.
- **Consideración del Día N (`s4`):** rotación equilibrada entre los 4 hablantes a lo largo de los 9 días; **Reflexión del día (`S4.07_2`)** narrada en los **9/9 días** (Días `4–8` Luz Mery; Días `1, 2, 3, 9` Paula Vanessa).
- **Oración a la Virgen María y a San José (`s5`):** bloques diferenciados con pausa de respuesta familiar en Avemarías, Padre Nuestro y Gloria.
- **Oración al Niño Jesús (`s7`):** 2 páginas narradas + 3 Glorias + peticiones.
- **Misión del día (`s8`):** una única narración concisa común (`S8.03`) que invita a elegir cualquiera de las 4 misiones mostradas en pantalla (*ahorra tiempo y mejora retención*).
- **Compartir y cierre (`s9`):** invitación final a compartir en familia.

### B. Rotación fija de los 12 Gozos (`s6`)
Los 12 gozos se asignan **3 a cada voz familiar** en orden mezclado para que nunca repita la misma voz en dos gozos seguidos:

| Gozo | Voz | Gozo | Voz | Gozo | Voz |
|---|---|---|---|---|---|
| **Gozo 1** | Alexander | **Gozo 5** | Luz Mery | **Gozo 9** | Alexander |
| **Gozo 2** | Luz Mery | **Gozo 6** | Alexander | **Gozo 10** | Kevin Andrey |
| **Gozo 3** | Paula Vanessa | **Gozo 7** | Kevin Andrey | **Gozo 11** | Luz Mery |
| **Gozo 4** | Kevin Andrey | **Gozo 8** | Paula Vanessa | **Gozo 12** | Paula Vanessa |

El plan completo por día y clip vive en [`days/reading_plan.json`](../days/reading_plan.json) y se verifica con `scripts/reading_plan.py --verify`.

---

## 3. Generación, caché SHA-256 y alineación real

### Caché idempotente (`scripts/elevenlabs_generate.py`)
Cada clip se identifica por un hash determinista:

```python
prompt_sha256 = sha256(f"{voice_id}|{model}|{text}")
```

- Si el par exacto `(voz, modelo, texto)` ya existe en disco y en `assets/generation_log.json`, se **copia/reutiliza** (`REUSE`) sin gastar créditos.
- Al regrabar un clip puntual (p. ej. una errata corregida), se respalda el archivo previo como `*_v1_bak.mp3` y se regenera únicamente ese fragmento.

### Lecciones aprendidas de pronunciación en español (`ElevenLabs v4`)
- **«O» natural sin «H»:** escribir `"¡Oh!"` provocó exclamaciones excesivamente teatrales en los gozos y oraciones. Sustituir por `"O"` natural (sin `"H"`) produjo una dicción serena, natural y reverente.
- **Puntuación y comas:** signos de interrogación (`¿...?`) y puntos suspensivos cortos ayudan a controlar cadencia en preguntas reflexivas (`S4.07_2`, `D5 S4.05_3`).
- **Alineación real (`scripts/retime_readings.py`):** una vez grabados los MP3, se miden las duraciones reales con `ffprobe` y se actualizan los tiempos de `story.json` / `day_variants` (`0` estimaciones) garantizando un margen mínimo de **`0.3 s`** antes de la siguiente locución o fin de plano.

---

## 4. Música original (Suno AI) y prevención de Content ID

Todas las camas musicales y cierres son **composiciones instrumentales originales** con aire andino-colombiano navideño suave (sin voces ni coros que compitan con quien reza, y sin usar grabaciones comerciales):

| Archivo (`assets/common/`) | Uso en el video | Carácter |
|---|---|---|
| `bed_recogimiento.mp3` | Oraciones y consideraciones (parte A) | Contemplativa, ~60–70 BPM, sin percusión marcada |
| `bed_recogimiento_b.mp3` | Oraciones y consideraciones (parte B) | Alternada con la pista A mediante **crossfade de `2.0 s`** (`recogimiento_alt.wav`, `338.01 s`) para evitar monotonía |
| `bed_gozos.mp3` | Fondo bajo la lectura de los 12 gozos | Misma familia sonora, más luminosa y expectante |
| `gozos_estribillo.mp3` | Cama instrumental para el coro `¡Ven, ven, ven!` | Festiva y cantable encima en sala (sin letra protegida) |
| `outro_cierre.mp3` | Cierre del compartir (Días 1–8) | Cálida, alegre y acogedora |
| `outro_novena_finale.mp3` | Cierre especial de Navidad (Día 9) | Final festivo de la serie |

### Resultado en YouTube Content ID
Los **9/9 videos publicados en 4K** pasaron el chequeo completo de YouTube Studio con **`0` reclamos (`—`)**, eliminando el riesgo de anuncios automáticos indeseados (mid-rolls) en medio de las oraciones y habilitando el camino limpio hacia la monetización (YPP).

### Pista alternativa «Sin voz / Lee la familia» (Multi-Language Audio en la misma URL)
- Los **9/9 videos** incluyen una **segunda pista de audio solo instrumental + 12 gozos** (`drift ±0.00 s`), generada por [`scripts/build_music_only_audio.py`](../scripts/build_music_only_audio.py) y cargada en `YouTube Studio → Languages → Audio` bajo el idioma **`Latín`** (elegido porque ningún espectador en español/inglés lo tiene como idioma predeterminado en Smart TV).
- **Cómo activarla al ver el video:** `⚙️ Configuración → Pista de audio → Latín`.
- **100% YPP-safe:** cero videos duplicados; las horas de visualización se concentran en **1 sola URL por día**.

---

## 5. Estándares de mezcla para sala / Smart TV

| Parámetro | Valor objetivo | Motivo |
|---|---|---|
| **Loudness de voz** | **`≈ −14 LUFS`** | Volumen consistente en televisores y barras de sonido |
| **Nivel musical bajo voz** | **`−20 a −25 dB`** | La música acompaña el recogimiento sin competir con la lectura |
| **Ducking** | Automático en `render_full_day.py` | La cama baja al entrar la narración o respuestas a coro |
| **Pausas de respuesta familiar** | **`1–2 s` + indicador visual** | Tiempo real para responder en coro en sala (*Padre Nuestro, Avemaría, Gloria*) |
| **Audio final en 4K** | **`AAC 48 kHz estéreo` (`-c:a copy`)** | Preservación bit-exacta del máster 1080p al exportar a 4K |

---

## 6. Reemplazar o mejorar un audio en el futuro

Consulta el playbook paso a paso en [`/AGENTS.md`](../AGENTS.md) («Playbook 2: Regrabar y retemporizar una voz»), o ejecuta:

```bash
# 1. Regenerar un clip específico (con variables en .env)
SECTION=s4 DAY=5 ONLY=S4.02_1 FORCE=1 browser-use < scripts/elevenlabs_generate.py

# 2. Reajustar tiempos reales en story.json
.venv/bin/python scripts/retime_readings.py

# 3. Validar cero solapamientos
.venv/bin/python scripts/validate.py --sync
```
