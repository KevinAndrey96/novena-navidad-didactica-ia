# Publicación en YouTube / Smart TV (`YOUTUBE_PUBLISHING.md`)

**Estado:** ✅ **LANZADO Y VERIFICADO (2026-12-29)**  
**Canal:** `Kevin Andrey Herrera Silva` (`UCavsJedBRQqgQjvY7HWUQ3g`)  
**Playlist pública oficial:** **[Novena de Aguinaldos Completa (Días 1 al 9) | Con Voz y Gozos 4K](https://www.youtube.com/playlist?list=PLdapk0_TyBXw)** (`PLdapk0_TyBXw`, orden `Date published (oldest)` → **`Día 1 → Día 9`**)

---

## 1. Tabla maestra de videos en vivo

| Día | URL pública | Duración | Visibilidad | Content ID | Subtítulos | Comentario fijado | Pantalla final |
|---|---|---|---|---|---|---|---|
| 1 | https://youtu.be/4Szx5dj5brU | `19:50` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ → Día 2 |
| 2 | https://youtu.be/-GifloT-7vs | `19:55` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ → Día 3 |
| 3 | https://youtu.be/58UXiPv1K_k | `20:18` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ → Día 4 |
| 4 | https://youtu.be/5MrJRuSk2TE | `19:46` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ → Día 5 |
| 5 | https://youtu.be/a6rIlMK3xYw | `20:19` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ → Día 6 |
| 6 | https://youtu.be/jW3HzC0Qhss | `19:42` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ → Día 7 |
| 7 | https://youtu.be/L-GA3mbwoiw | `18:59` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ → Día 8 |
| 8 | https://youtu.be/Lj9z6-CI4QE | `19:21` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ → Día 9 |
| 9 | https://youtu.be/ZMvKzOS0j2c | `20:28` | `Public` | `—` (`none`) | ✅ | ✅ Fijado | ✅ *Best for viewer* |

*(Cada pantalla final contiene 3 elementos: video siguiente + Playlist `PLdapk0_TyBXw` + Suscribirse.)*

---

## 2. Configuración SEO y elegibilidad YPP (monetización)

- **Evergreen:** cero años en títulos, descripciones, miniaturas ni guion.
- **No Made for Kids:** marcado en los **9/9 videos** (audiencia general familiar; preserva comentarios, pantallas finales, playlists y descubrimiento en Smart TV).
- **Altered content:** `No` (ilustración estilizada claramente no fotorrealista).
- **Idioma y categoría:** `Español (Latinoamérica)` · `Education`.
- **Calidad 4K UHD (`3840×2160` HEVC):** desbloquea codificación **VP9 / AV1** de YouTube para mayor nitidez en Smart TV.
- **Una sola URL por día:** no se duplican videos; los **9/9 videos** mantienen únicamente audio original narrado + subtítulos bilingües **ES / EN**. *(Tras probar `.m4a`, `.mp3` y `.wav` sin comprimir bajo `Latin` y `Spanish (Spain)` con resultado `Processing failed` en YouTube Studio, las pistas secundarias y las menciones a `Latín` fueron retiradas limpiamente — ver `D-125`.)*
- **Canal 100% familiar:** **`@KevinAndrey96`** (`Kevin Andrey`) no menciona IA ni enlaza al repositorio GitHub; el portafolio técnico vive separado en `novena-navidad-didactica-ia`.
- **Miniaturas:** `1280×720` (`200–225 KB`, resolución máxima nativa `maxresdefault.jpg` de YouTube).
- **Capítulos navegables:** `8` capítulos reales desde `00:00` en cada descripción.
- **Audio 100% original:** **`0` reclamos Content ID** en los 9 videos (sin mid-rolls forzados durante la oración).

---

## 3. Paquete y automatización reproducible

- Regenerar paquete (`publish.json`, `UPLOAD_GUIDE.md`, miniaturas `1280×720` y subtítulos `.srt`):
  ```bash
  .venv/bin/python scripts/build_youtube_package.py
  ```
- Estado persistido en [`assets/youtube/uploaded_state.json`](../assets/youtube/uploaded_state.json).
- Scripts de automatización en Studio: `scripts/youtube_upload_studio.py`, `scripts/youtube_polish_and_subs.py`, `scripts/youtube_upload_shorts.py` y `scripts/youtube_upload_english_subs.py`.

---

## 3b. Subtítulos en inglés (`EN`) publicados (`9/9`)

- **Generación (`scripts/build_english_subtitles.py`):** traduce las **450 frases únicas** de `dia_1..9.srt` usando el diccionario litúrgico [`assets/youtube/subtitles/en_translations.json`](../assets/youtube/subtitles/en_translations.json) y genera `assets/youtube/subtitles/dia_1..9_en.srt` preservando **exactamente** los índices y marcas de tiempo (`0` solapamientos, `0` claves faltantes, máx. 2 líneas balanceadas para Smart TV, `0` menciones a IA/GitHub/años).
- **Subida (`scripts/youtube_upload_english_subs.py`):** flujo automatizado sobre el modal unificado de Studio (`Languages → Add language → English → Manual subtitles → Add → Upload file → With timing → Continue → Publish`).
- **Estado verificado:** **`9/9 English – 1 published Published –`** (subtítulos, título y descripción en inglés verificados tras recarga; registrado con `"english_subtitles": true` y `"english_metadata": true` en `assets/youtube/uploaded_state.json`).
- **Títulos y descripciones EN:** generados con `scripts/build_english_metadata.py` (`assets/youtube/english_metadata.json`, con los 8 capítulos traducidos y `0` términos de IA/GitHub/años) y publicados con `scripts/youtube_upload_english_meta.py`.
- **Borradores ES resueltos:** los 5 borradores `Spanish – 1 draft` (D2, D4, D5, D6, D9) fueron publicados vía `Show subtitle options → Edit → Publish`.
- **Post comunitario (`scripts/youtube_post_community.py`):** publicado en `https://www.youtube.com/@KevinAndrey96/posts` con `dia_9.jpg`, 100% familiar y sin mención a IA/GitHub ni años.
- **Resolución pista de audio alternativa (`D-125`):** tras probar `.m4a`, `.mp3` exacto y `.wav` PCM 16-bit (`48 kHz`, estéreo, `1189.512 s`) tanto en `Latin` como en `Spanish (Spain)` con resultado `Processing failed` en YouTube Studio, se ejecutó la **Opción B**: eliminación de las pistas fallidas en `/translations` y limpieza de la mención a `Latín` en la playlist `PLdapk0_TyBXw`, los 9 videos 4K, los 9 Shorts y los manifests locales (`"music_only_audio_track": null`, `"music_only_audio_track_status": "removed_youtube_processing_failed"`).

---

## 4. Pipeline de YouTube Shorts (`9:16` → embudo a 4K)

- **Generación (`scripts/build_youtube_shorts.py`):** 9 Shorts verticales `1080×1920` (`30 fps`, H.264 `yuv420p` `-crf 18`, AAC `48 kHz` `192k`, `23.7–30.0 s`) a partir de los assets canónicos ya aprobados (iglesia ancla + `S4-01` bíblico + 9 escenas únicas `S6-13..S6-13i` con `gozos_estribillo.mp3`, narraciones `S1-06` y `S4.07_2`, camas `bed_recogimiento*` alternadas).
- **Zona segura Shorts:** todo texto y tarjetas viven en `x = 72..910, y = 240..1455` (encabezados centrados en `y = 250..505`, tarjeta inferior a la izquierda de los botones laterales y arriba de la píldora de *Related video*). Textos renderizados con Pillow RGBA + flecha dorada vectorial (sin emojis en Georgia para evitar *tofu*).
- **Separación de playlists y audiencias (`D-120`):** los Shorts **NO** se agregan a la playlist principal `PLdapk0_TyBXw`; cada uno se vincula por **`Related video`** al episodio 4K correspondiente y mantiene metadatos 100% familiares (sin mención a IA ni GitHub).
- **Subida y verificación (`scripts/youtube_upload_shorts.py`):** `No Made for Kids`, `Altered content: No`, `Español (Latinoamérica)`, `Education`, `0` reclamos Content ID (`—`) verificados antes de pasar a **`Public`**.

| Día | Short público | Related video (4K) | Duración | Content ID |
|---|---|---|---|---|
| 1 | https://youtube.com/shorts/Lpkz1mp45gc | `4Szx5dj5brU` | `27.6 s` | `—` (`none`) |
| 2 | https://youtube.com/shorts/P5q8Tcedlxc | `-GifloT-7vs` | `23.7 s` | `—` (`none`) |
| 3 | https://youtube.com/shorts/cRDjKop2OIM | `58UXiPv1K_k` | `30.0 s` | `—` (`none`) |
| 4 | https://youtube.com/shorts/gHEiBxwzg9g | `5MrJRuSk2TE` | `28.9 s` | `—` (`none`) |
| 5 | https://youtube.com/shorts/pjJXncw32mc | `a6rIlMK3xYw` | `27.3 s` | `—` (`none`) |
| 6 | https://youtube.com/shorts/zuhsB1pqtso | `jW3HzC0Qhss` | `26.2 s` | `—` (`none`) |
| 7 | https://youtube.com/shorts/OPbYR4XX-zg | `L-GA3mbwoiw` | `24.6 s` | `—` (`none`) |
| 8 | https://youtube.com/shorts/s-SVTq7dbdU | `Lj9z6-CI4QE` | `25.7 s` | `—` (`none`) |
| 9 | https://youtube.com/shorts/tIJ-Uh5bii0 | `ZMvKzOS0j2c` | `25.3 s` | `—` (`none`) |
