# Estado del proyecto (`STATUS.md`)

**Versión:** `v1.0.0 — LIVE EN YOUTUBE (4K UHD)`  
**Actualizado:** `2026-12-29` · **Pendientes bloqueantes:** **`0`**

La serie completa **Novena de Aguinaldos 4K** (9 videos, ~178 minutos en total) está **terminada, validada, renderizada en 4K UHD y publicada como `Public`** en YouTube con **`0` reclamos de Content ID**.

---

## Resumen por área

| Área | Estado | Detalle verificado |
|---|---|---|
| **Estructura y validación** | ✅ Cerrado | `validate.py --sync` → **`0 errors · 0 warnings`** (8 bloques activos por día, ver [`STRUCTURE.md`](./STRUCTURE.md)) |
| **Guion y textos tradicionales** | ✅ Cerrado | 9 consideraciones verificadas, oraciones completas, barrido ortográfico final (6 erratas/OCR corregidas) |
| **Voces familiares (ElevenLabs v4)** | ✅ Cerrado | **4/4 voces** (Alexander, Luz Mery, Kevin Andrey, Paula Vanessa) en los 9 días; `retime_readings.py` real (`0` estimaciones); `0` solapamientos |
| **Música original (Suno AI)** | ✅ Cerrado | Camas instrumentales andino-colombianas originales alternadas con crossfade de `2 s`; **0 Content ID** |
| **Ilustraciones y páginas 1080p** | ✅ Cerrado | 9 iglesias ancla únicas, **12/12 escenas únicas** de instrumentos musicales, páginas tipografiadas en homografía 3/4 (Pillow) |
| **Animación IA** | ✅ Cerrado | **110 clips compuestos** (`animated 103% · pending 0` en [`ANIMATION_STATUS.md`](./ANIMATION_STATUS.md)) |
| **Renders finales 4K UHD** | ✅ Cerrado | **9/9** en `output/youtube_4k/dia_1..9_4k.mp4` (`3840×2160` HEVC `hvc1`, `30 fps`, `AAC 48 kHz`, `8/8` capítulos, **`18.38 GB`** totales) |
| **Publicación en YouTube** | ✅ **EN VIVO** | **9/9 `Public`**, playlist [`PLdapk0_TyBXw`](https://www.youtube.com/playlist?list=PLdapk0_TyBXw) (`Día 1 → Día 9`), `9/9` subtítulos ES (borradores D2/D4/D5/D6/D9 publicados) + **`9/9` subtítulos, títulos y descripciones EN publicados**, `9/9` comentarios fijados, `9/9` pantallas finales encadenadas, **`9/9` YouTube Shorts `9:16` (`Public`, `0` claims, `Related video` → 4K)**, **Post comunitario activo** y **Libro Ilustrado PDF (92 págs., Release `v1.1.0`)**. *(⚠️ Pista alternativa `Latin`: YouTube reporta `Processing failed` tanto en `.m4a` como en `.mp3` exacto; pendiente decidir prueba `.wav`/otro idioma o retirar mención.)* |
| **Portafolio GitHub y docs** | ✅ **EN VIVO** | [GitHub Pages](https://kevinandrey96.github.io/novena-navidad-didactica-ia/) + Release [`v1.1.0`](https://github.com/KevinAndrey96/novena-navidad-didactica-ia/releases/tag/v1.1.0) (PDF 92 págs.) + `scripts/preseason_check.py` + `README.md`, `AGENTS.md`, `docs/ARCHITECTURE.md`, cero PII/secretos |

---

## Videos en vivo

Playlist oficial: **[Novena de Aguinaldos Completa (Días 1 al 9) | Con Voz y Gozos 4K](https://www.youtube.com/playlist?list=PLdapk0_TyBXw)**

| Día | URL | Duración | Iglesia ancla | Estado |
|---|---|---|---|---|
| 1 | https://youtu.be/4Szx5dj5brU | `19:50` | Catedral de Sal, Zipaquirá | `Public` · `0` claims · End Screen → D2 |
| 2 | https://youtu.be/-GifloT-7vs | `19:55` | Iglesia Ntra. Sra. del Rosario, Villa de Leyva | `Public` · `0` claims · End Screen → D3 |
| 3 | https://youtu.be/58UXiPv1K_k | `20:18` | Catedral Metropolitana, Medellín | `Public` · `0` claims · End Screen → D4 |
| 4 | https://youtu.be/5MrJRuSk2TE | `19:46` | Catedral Basílica, Santa Marta | `Public` · `0` claims · End Screen → D5 |
| 5 | https://youtu.be/a6rIlMK3xYw | `20:19` | La Ermita, Cali | `Public` · `0` claims · End Screen → D6 |
| 6 | https://youtu.be/jW3HzC0Qhss | `19:42` | Santuario de Las Lajas, Ipiales | `Public` · `0` claims · End Screen → D7 |
| 7 | https://youtu.be/L-GA3mbwoiw | `18:59` | Basílica del Voto Nacional, Quito | `Public` · `0` claims · End Screen → D8 |
| 8 | https://youtu.be/Lj9z6-CI4QE | `19:21` | Catedral Metropolitana, Caracas | `Public` · `0` claims · End Screen → D9 |
| 9 | https://youtu.be/ZMvKzOS0j2c | `20:28` | Santuario de Monserrate, Bogotá | `Public` · `0` claims · End Screen → Best |

---

## YouTube Shorts en vivo (`9:16` → embudo a 4K)

Todos los Shorts viven fuera de la playlist principal `PLdapk0_TyBXw` (exclusiva para Smart TV) y enlazan por **`Related video`** directamente a su video completo 4K:

| Día | Short público | Related video (4K) | Estado |
|---|---|---|---|
| 1 | https://youtube.com/shorts/Lpkz1mp45gc | `4Szx5dj5brU` | `Public` · `0` claims |
| 2 | https://youtube.com/shorts/P5q8Tcedlxc | `-GifloT-7vs` | `Public` · `0` claims |
| 3 | https://youtube.com/shorts/cRDjKop2OIM | `58UXiPv1K_k` | `Public` · `0` claims |
| 4 | https://youtube.com/shorts/gHEiBxwzg9g | `5MrJRuSk2TE` | `Public` · `0` claims |
| 5 | https://youtube.com/shorts/pjJXncw32mc | `a6rIlMK3xYw` | `Public` · `0` claims |
| 6 | https://youtube.com/shorts/zuhsB1pqtso | `jW3HzC0Qhss` | `Public` · `0` claims |
| 7 | https://youtube.com/shorts/OPbYR4XX-zg | `L-GA3mbwoiw` | `Public` · `0` claims |
| 8 | https://youtube.com/shorts/s-SVTq7dbdU | `Lj9z6-CI4QE` | `Public` · `0` claims |
| 9 | https://youtube.com/shorts/tIJ-Uh5bii0 | `ZMvKzOS0j2c` | `Public` · `0` claims |

---

## Próximos pasos opcionales (v2.0)

Ver [`ROADMAP.md`](./ROADMAP.md). Destacan:
- Añadir pista de audio alternativa «solo música / lee la familia» sobre las **mismas 9 URLs** (sin duplicar videos).
- Subtítulos opcionales en inglés / bilingües.
- Libro infantil ilustrado imprimible derivado de las páginas 1080p.
- Limpieza local opcional de `output/youtube_4k/` (`18.38 GB`) una vez confirmada la reproducción pública.
