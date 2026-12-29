# Tablero maestro de pendientes — Novena de Aguinaldos Didáctica

Actualizado: **2026-12-29**. Concentra **todos los pendientes exactos** de voces, imágenes, animaciones, renders y mantenimiento técnico, verificados directamente en disco.

> **Regla activa (D-063):** NO re-renderizar ningún MP4 automáticamente; solo cuando el productor lo pida explícitamente.  
> **Regla visual (D-062):** En ChatGPT adjuntar **siempre** `assets/storyboard/characters/FAMILIA.png` + una escena canónica, exigir paleta neutra (**sin tinte amarillo/sepia**), perrito caniche con **cola corta en bolita** y **exactamente 1 solo pesebre**.

---

## 1. Pendientes de VOCES: **CERRADO (`0` pendientes, 2026-12-24)**

- **Saldo restante en ElevenLabs:** **`24,850` créditos** (verificado el 28-dic tras regrabar `D9 S4.02_2`, `D5 S4.02_1`, `D5 S4.05_3` y `D8 S4.02_1` en el barrido ortográfico).
- **Los 4 hablantes al 100% (`0` clips pendientes en los 9 días):** ✅ **Alexander**, ✅ **Luz Mery**, ✅ **Kevin Andrey** y ✅ **Paula Vanessa**.
- **Consideraciones (Días 1–9):** ✅ **9/9 al 100%**, con `retime_readings.py` ejecutado sobre **duraciones reales de clip (`0` estimaciones)**.
- **Reflexiones del día `S4.07_2` (Días 1–9):** ✅ **9/9 narradas** (Días `4–8` Luz Mery, Días `1,2,3,9` Paula Vanessa).
- **«O» natural sin «H» (`S3.00b_2`, `S5.03_2`, `S5.10_1`, `S7.02_{1..3}`, Gozos `1–5`):** ✅ **100% regrabado y propagado** a todos los días (clips previos en `*_v1_bak.mp3`).
- **`validate.py --sync`:** **`total 19:54 (1194 s) · 0 errors · 0 warnings`** (`S8.03` → `8.5 s`, `S8.04` → `12.5 s`, **0 avisos y 0 solapamientos de voz en los 9 días**).

---

## 2. Pendientes de IMÁGENES (`$0`, ChatGPT hilo fijo + Real-ESRGAN `1920×1080`)

### A. 12 escenas únicas de estribillos musicales (`S6.04..S6.26`, **12/12 imágenes listas en `1920×1080`**, cero repeticiones)
| # | Estribillo | Archivo (`assets/storyboard_hd/s6/`) | Estado imagen | Instrumentos / escena |
|---|---|---|---|---|
| 1 | `S6.04` | `S6-13.png` | ✅ Lista y animada | Familia cantando y aplaudiendo |
| 2 | `S6.06` | `S6-13b.png` | ✅ Lista (`1920×1080`, 10/10, 28-dic) | Guitarra/tiple, maracas, pandereta firmemente sujeta por ambas manos, cascabeles (1 solo pesebre) |
| 3 | `S6.08` | `S6-13c.png` | ✅ Lista (`1920×1080`, 10/10) | Plano cercano: claves, triángulo, pandereta con cintas |
| 4 | `S6.10` | `S6-13d.png` | ✅ Lista (`1920×1080`, 10/10) | Abuela y niña con maracas, niño con tambor, papá con guitarra |
| 5 | `S6.12` | `S6-13e.png` | ✅ Lista (`1920×1080`, 10/10) | Niña tocando xilófono/metalófono colorido junto al perrito |
| 6 | `S6.14` | `S6-13f.png` | ✅ Lista (`1920×1080`, 10/10) | Papá con guitarra y niño con guacharaca, mamá con pandereta |
| 7 | `S6.16` | `S6-13g.png` | ✅ Lista (`1920×1080`, 10/10) | Semicírculo de pie con farolitos, panderetas y maracas |
| 8 | `S6.18` | `S6-13h.png` | ✅ Lista (`1920×1080`, 10/10) | Mamá tocando guitarra y niña con cascabeles junto al perrito |
| 9 | `S6.20` | `S6-13i.png` | ✅ Lista (`1920×1080`, 10/10) | Niño con flauta dulce, niña con pandereta, abuela con triángulo |
| 10 | `S6.22` | `S6-13j.png` | ✅ Lista (`1920×1080`, 10/10) | Sentados en alfombra tocando cucharas de palo, pandereta y maracas |
| 11 | `S6.24` | `S6-13k.png` | ✅ Lista (`1920×1080`, 10/10) | Plano elevado en coro alegre bajo guirnaldas y faroles |
| 12 | `S6.26` | `S6-13l.png` | ✅ Lista (`1920×1080`, 10/10) | Cierre festivo de pie mirando con ternura al pesebre brillante |

*(Todas verificadas visualmente: familia canónica exacta, perrito caniche con cola corta en bolita, 1 solo pesebre y paleta neutra sin tinte amarillo. Al animarlas, asignar `S6-13`..`S6-13l` a `S6.04..S6.26` en `assets/storyboard/s6/story.json`.)*

### B. Pulido tipográfico de páginas: **CERRADO (`0` pendientes, 2026-12-22)**
Verificadas visualmente `S4-04_p1.png`, `S4-02_p1.png`, `S1-06.png` y `D2-S4-07.png` (reemplazo de `S4-06.png`) con el tipografiado curvo de **D-074**: **100% impecables**, no hace falta regenerar ninguna imagen en todo el proyecto.

---

## 3. Pendientes de ANIMACIONES: **CERRADO (`0` pendientes, 2026-12-23)**

> **Importante:** En `render_full_day.py`, si existe un `.mp4` viejo en `assets/storyboard_video/pages/`, tiene prioridad sobre el `.png` nuevo. Los `6` clips rechazados quedaron en `rechazados_v2/` y las **`5` imágenes base corregidas** (`S6-13g`, `S6-13h`, `S6-13l`, `D5-S8-02`, `D6-S8-02`) ya están en `1920×1080` RGB y re-animadas con QA aprobado.

### A. Correcciones prioritarias: **CERRADAS (`6/6` listas, 2026-12-23)**
- ✅ **`D7-S9-comidas`** — Gemini Plus (`19.92 s`, `pingpong`, velas y vapor, sin personas). **Día 7 100% animado.**
- ✅ **`S6-06`** (*Gozo 6*) — Gemini Plus (`19.92 s`, `pingpong`, **ojos SIEMPRE abiertos** arriba y en el reflejo).
- ✅ **`S6-00`** — Gemini Plus (`19.92 s`, `pingpong`, **cola corta en bolita** intacta).
- ✅ **`S7-02_p2`** — Google Flow 720p (`7.92 s`, `pingpong`, `12` créditos, **ojitos del Niño Jesús cerrados y simétricos**).
- ✅ **`S3-05_gloria`** — Google Flow 720p (`7.92 s`, `pingpong`, `12` créditos, **coro de angelitos** único para `S7.06`).
- ✅ **`D7-S8-02`** — Google Flow 720p (`7.92 s`, `pingpong`, `12` créditos, **niña pequeña de ~4 años** bañando al perrito).

### B. Estribillos únicos: **CERRADOS (`12/12` animados con QA final y cableados en `s6/story.json`)**
- ✅ **`S6-13`** (Gemini Plus) y ✅ **`S6-13b`** *(corregida en ChatGPT + re-animada el 28-dic en Gemini Plus, `19.92 s`, `pingpong`, pandereta firmemente sujeta sin flotar)*.
- ✅ **`S6-13c`, `S6-13d`, `S6-13e`** (Flow 720p, `7.92 s`, `12` cr c/u) y ✅ **`S6-13f`** (Flow 720p, `11.92 s`, `18` cr) — `54/56` créditos en `Cuenta Flow #1 (PRO)`.
- ✅ **`S6-13i`, `S6-13j`** (Flow 720p, `7.92 s`, `12` cr c/u — `Cuenta Flow #3`).
- ✅ **`S6-13k`, `S6-13l`** *(13l corregida en ChatGPT + re-animada)* — Gemini Plus (`19.92 s`, `pingpong`).
- ✅ **`S6-13g`, `S6-13h`** *(corregidas en ChatGPT + re-animadas el 23-dic)* — Flow 720p (`7.92 s`, `pingpong`, `12` pts c/u en `Cuenta Flow #4`, cola de bolita literal sin tallo).
- ✅ **Cableado completo (`S6.04..S6.26` → `S6-13..S6-13l`)** verificado con `validate.py --sync` (`0 errors`) y `render_full_day.resolve_video_override` (`12/12` únicos).

### C. Correcciones de revisión del productor: **CERRADAS (`6/6`, 2026-12-23)**
- ✅ **`S1-13`** (*cabaña nocturna*) — re-animada en Gemini Plus (`19.92 s`, `pingpong`, luz cálida serena en ventana **sin llamas** ni columna gruesa de humo).
- ✅ **Gozo 4** (`S6-04`): rehecho con Gemini Plus (`19.92 s`, `pingpong` **en el sitio**, sin caminar en reversa ni teletransporte).
- ✅ **Gozo 9** (`S6-09`): rehecho con Gemini Plus (`19.92 s`, `pingpong` suave, pesebre vacío, sin imagen doble).
- ✅ **`D5-S8-02`** y **`D6-S8-02`** *(re-animadas el 23-dic)* — hojas limpias corregidas en ChatGPT + Real-ESRGAN (`1920×1080`, **caniche blanco rizado con cola cortica de bolita**), re-tipografiadas en `book_pages_hd/` y re-animadas en Flow 720p (`7.92 s`, `pingpong`, `12` pts c/u en `Cuenta Flow #4`).

**Total pendiente en animaciones:** **`0` clips** (`animated 103% · pending 0`).

---

## 4. Renders MP4 y mantenimiento técnico

### A. Renders finales 4K (`output/youtube_4k/dia_1..9_4k.mp4`): **CERRADOS (`9/9` verificados, 2026-12-29)**
- **9/9 videos finales en `4K` (`3840×2160` HEVC `hvc1`, `30 fps`, `aac 48 kHz 2ch`, `8/8` capítulos desde `00:00`, drift máx. `±0.04 s`):**
  - `dia_1_4k.mp4` (`19:49.5`, `2.03 GB`), `dia_2_4k.mp4` (`19:54.1`, `2.06 GB`), `dia_3_4k.mp4` (`20:17.2`, `2.06 GB`), `dia_4_4k.mp4` (`19:45.3`, `2.00 GB`), `dia_5_4k.mp4` (`20:18.5`, `2.07 GB`), `dia_6_4k.mp4` (`19:41.7`, `2.03 GB`), `dia_7_4k.mp4` (`18:58.4`, `2.01 GB`), `dia_8_4k.mp4` (`19:20.7`, `2.02 GB`), `dia_9_4k.mp4` (`20:27.5`, `2.10 GB`).
- **Peso total:** **`18.38 GB` (`17.12 GiB`)** · temporales `.work_*`, respaldos `*_anterior.mp4` y `1080p` intermedios limpiados (**`13 GiB` libres en disco**).
- **Incluye el 100% de las correcciones:** `S6-13b` sin pandereta flotante, `D9-S4-02` `"ciudad"`, barrido ortográfico de los 9 días (6 typos + 3 audios regrabados), ritmo nuevo `S8.03/S8.04`, `12/12` estribillos únicos, 4 voces × 9 días y música alternada.

### B. Lanzamiento en YouTube / Smart TV (Fase 3): **EN VIVO (`9/9` públicos, 2026-12-29)**
- **Canal:** `Kevin Andrey Herrera Silva` (`UCavsJedBRQqgQjvY7HWUQ3g`) — elegibilidad Standard / Intermediate / Advanced activa.
- **Playlist pública oficial (`Día 1 → Día 9`, orden `Date published (oldest)`):** [`Novena de Aguinaldos Completa (Días 1 al 9) | Con Voz y Gozos 4K`](https://www.youtube.com/playlist?list=PLdapk0_TyBXw) (`PLdapk0_TyBXw`).
- **Metadatos YPP / SEO aplicados en los 9 videos:** `4K`, `Public`, **`0` reclamos Content ID (`—`)**, `No Made for Kids`, `Altered content: No`, `Español (Latinoamérica)`, categoría `Education`, `8` capítulos reales desde `00:00`, miniatura `1280×720`, subtítulos publicados × 9, **comentarios familiares con enlace a la playlist publicados y fijados (`9/9` verificados visualmente)** y **pantallas finales guardadas (`9/9`, encadenadas `Día 1 → Día 2 → … → Día 9` + Playlist completa + Suscribirse)**.

| Día | URL pública en vivo | Duración | Visibilidad | Content ID | Subtítulos | Comentario fijado | Pantalla final |
|---|---|---|---|---|---|---|---|
| 1 | https://youtu.be/4Szx5dj5brU | `19:50` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ Guardada (`→ Día 2`) |
| 2 | https://youtu.be/-GifloT-7vs | `19:55` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ Guardada (`→ Día 3`) |
| 3 | https://youtu.be/58UXiPv1K_k | `20:18` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ Guardada (`→ Día 4`) |
| 4 | https://youtu.be/5MrJRuSk2TE | `19:46` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ Guardada (`→ Día 5`) |
| 5 | https://youtu.be/a6rIlMK3xYw | `20:19` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ Guardada (`→ Día 6`) |
| 6 | https://youtu.be/jW3HzC0Qhss | `19:42` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ Guardada (`→ Día 7`) |
| 7 | https://youtu.be/L-GA3mbwoiw | `18:59` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ Guardada (`→ Día 8`) |
| 8 | https://youtu.be/Lj9z6-CI4QE | `19:21` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ Guardada (`→ Día 9`) |
| 9 | https://youtu.be/ZMvKzOS0j2c | `20:28` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ Guardada (`Best for viewer`) |

> *(Nota opcional Fase 4: en los Días 2, 4, 5, 6, 8 y 9 YouTube creó subtítulos automáticos publicados junto a un borrador `Spanish`; todos tienen subtítulos publicados SEO-safe.)*

### C. Deuda técnica menor / Fase 4 opcional
- `scripts/reading_plan.py --verify`: ya se retiraron `S5.02` y `S5.09` y se dividió `S4.07` en `S4.07_1`/`S4.07_2` (con `S4.07_1.mp3` copiado en `common` y `dia_1..9`). Aviso preexistente pendiente de revisar: `no voice fits the window for day 5 group S7.*`.
- Registrar `S4.04_2` (`atempo ×1.03`) en `assets/generation_log.json`.
- Commit inicial en `git` (`main` aún no tiene commits).
- Una vez confirmada la reproducción pública en YouTube/Smart TV, opcionalmente archivar o borrar `output/youtube_4k/` (`18.38 GB`) para liberar espacio en disco (mantener siempre `assets/`).
