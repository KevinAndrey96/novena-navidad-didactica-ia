# `AGENTS.md` — Autocontexto Universal del Proyecto

> **Propósito:** permitir que **cualquier persona o agente de IA** entienda, modifique, depure o continúe el proyecto **Novena de Aguinaldos 4K** desde cero, **sin necesidad de contexto previo de chat**.

---

## 1. Resumen ejecutivo

- **Qué es:** pipeline automatizado *browser-first* en Python + FFmpeg + IA generativa que produce **9 videos 4K UHD (`3840×2160` HEVC `30 fps`)** de la tradicional **Novena de Aguinaldos** colombiana (~19–20 min/día, ~178 min totales).
- **Estado actual (`v1.0.0`, 2026-12-29):** **COMPLETO Y EN VIVO** en YouTube (`9/9 Public`, playlist [`PLdapk0_TyBXw`](https://www.youtube.com/playlist?list=PLdapk0_TyBXw), `0` reclamos Content ID, `9/9` subtítulos, `9/9` comentarios fijados, `9/9` pantallas finales encadenadas).
- **Prioridad:** consultar primero [`README.md`](./README.md), [`docs/ARCHITECTURE.md`](./docs/ARCHITECTURE.md), [`docs/VOICES_AND_AUDIO.md`](./docs/VOICES_AND_AUDIO.md) y [`docs/STATUS.md`](./docs/STATUS.md).

---

## 2. Reglas invariantes (NO romper nunca)

1. **Evergreen:** prohibido poner años (`2026`, `2027`, etc.) en títulos, miniaturas, descripciones o guion.
2. **Smart TV Safe ≥ 10%:** todo HUD, badge, tarjeta y karaoke vive dentro de `x=192..1728, y=108..972` en 1080p.
3. **Nunca pedir párrafos de texto a modelos de imagen IA:** el arte se genera con página izquierda **en blanco**; el texto lo dibuja **Pillow** (`typeset_*.py` + `page_warp.py`).
4. **Regla visual canónica (`docs/design/CHARACTERS.md`):** en cualquier generación/edición con la familia adjuntar **siempre** `FAMILIA.png` + una escena canónica, exigir paleta neutra (**sin tinte amarillo**), mamá y niño con ojos verdes, papá sin barba, **exactamente 1 solo pesebre** y caniche blanco con **cola corta en bolita literal** (si todos cierran los ojos, el perrito también).
5. **Voces y privacidad:** los `voice_id` reales y URLs de sesión viven **solo en `.env`** (gitignored), referenciados vía `${ELEVENLABS_VOICE_*}` en `pipeline.audio.json`. Nunca commitear emails, tokens ni IDs privados.
6. **Seguridad YPP / monetización:** mantener **1 sola URL por día** (no subir duplicados «con voz» y «sin voz»), `No Made for Kids`, `Altered content: No` y verificar `0` reclamos Content ID antes de publicar.
7. **No borrar originales:** conservar siempre `assets/` y respaldos `*_bak.*`.
8. **Renderizar solo bajo pedido explícito del usuario** (`render_full_day.py` / `export_youtube_4k.py` consumen tiempo y disco).
9. **Contrato de validación:** tras cualquier cambio en JSON/guion/tiempos, ejecutar `.venv/bin/python scripts/validate.py --sync` y dejar **`0 errors · 0 warnings`**.

---

## 3. Dónde vive cada dato (SSoT)

| Qué cambiar | Archivo fuente único |
|---|---|
| Planos, tiempos, captions, `speaker`, `day_variants` | `assets/storyboard/s1..s9/story.json` |
| Prompts de imagen | `assets/storyboard/s1..s9/prompts.json` |
| Textos de las 9 consideraciones tradicionales | `days/consideraciones_tradicionales.json` |
| Título, resumen, iglesia y pregunta por día | `days/day_01.json` … `day_09.json` |
| Rotación de las 4 voces familiares | `days/reading_plan.json` |
| Texto de las **4 misiones por día** *(¡clave!)* | `assets/common/misiones_del_dia.json` |
| 9 iglesias ancla y rotación | `assets/common/churches.json` |
| 16 comidas típicas (3/día) | `assets/common/comidas_tipicas.json` |
| Coordenadas del libro abierto | `assets/common/book/layout.json` |
| Motor, prompt de movimiento, bucle y estado animado | `assets/animation_manifest.json` |
| IDs y estado de videos publicados en YouTube | `assets/youtube/uploaded_state.json` |

Detalle completo: [`docs/SOURCE_OF_TRUTH.md`](./docs/SOURCE_OF_TRUTH.md).

---

## 4. Playbooks ejecutables (paso a paso)

### Playbook 1 — Corregir un texto o errata en una página de libro
1. Corrige el texto en la **fuente única** (`days/consideraciones_tradicionales.json`, `days/day_NN.json`, `assets/common/misiones_del_dia.json` y/o `assets/storyboard/sN/story.json`).
2. Re-tipografía la página correspondiente:
   ```bash
   .venv/bin/python scripts/typeset_day_book_pages.py --day N   # o typeset_common_pages.py
   ```
3. Si esa página ya tiene clip animado en `assets/storyboard_video/pages/`, **recompón** su `.mp4` para no mostrar el texto viejo:
   ```bash
   .venv/bin/python scripts/composite_page_clips.py
   ```
4. Valida: `.venv/bin/python scripts/validate.py --sync` (`0 errors · 0 warnings`).

### Playbook 2 — Regrabar y retemporizar una voz en ElevenLabs
1. Verifica que `.env` tenga `ELEVENLABS_URL` y `ELEVENLABS_VOICE_*`.
2. Respalda el clip anterior (`*_v1_bak.mp3`).
3. Genera únicamente el clip modificado (con `"O"` sin `"H"` para exclamaciones naturales):
   ```bash
   SECTION=s4 DAY=5 ONLY=S4.02_1 FORCE=1 browser-use < scripts/elevenlabs_generate.py
   ```
4. Recalcula tiempos reales y valida:
   ```bash
   .venv/bin/python scripts/retime_readings.py
   .venv/bin/python scripts/validate.py --sync
   ```

### Playbook 3 — Reemplazar o corregir una ilustración / animación
1. Respalda el `.png` y `.mp4` previos con sufijo `*_bak`.
2. Edita/genera la **ilustración limpia** (sin texto) adjuntando `FAMILIA.png` + escena canónica (`chatgpt_generate.py` o `gemini_generate.py`).
3. Escala a `1920×1080`: `.venv/bin/python scripts/upscale.py --target all`.
4. Re-anima (primero cuota gratuita Gemini, luego Flow si hace falta):
   ```bash
   REF=<png_1080p> OUT=<mp4_salida> PROMPT="..." browser-use < scripts/gemini_animate.py
   ```
5. Si lleva texto de libro, compón con `composite_page_clips.py` (`pingpong` para escenas orgánicas, `crossfade` para lluvia/vapor/chispas).
6. Revisa **3 fotogramas** (`1.0 s`, mitad y final) con `ffmpeg`.

### Playbook 4 — Renderizar un día en 1080p y exportarlo a 4K UHD
```bash
.venv/bin/python scripts/render_full_day.py --day N
.venv/bin/python scripts/export_youtube_4k.py --days N
# Inspección técnica obligatoria:
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -show_chapters output/youtube_4k/dia_${N}_4k.mp4
```

### Playbook 5 — Regenerar paquete SEO, miniaturas y subtítulos `.srt`
```bash
.venv/bin/python scripts/build_youtube_package.py
```
Actualiza `assets/youtube/publish.json`, `UPLOAD_GUIDE.md`, `thumbnails/dia_1..9.jpg` y `subtitles/dia_1..9.srt`.

### Playbook 6 — Reconstruir visores y galerías HTML de QA
```bash
.venv/bin/python scripts/build_storyboard_view.py --day N
.venv/bin/python scripts/build_book_gallery.py
.venv/bin/python scripts/build_animation_gallery.py
.venv/bin/python scripts/build_preview.py
```

### Playbook 7 — Añadir pista de audio alternativa «Sin voz / Lee la familia» (v2.0)
- **NO** subas un segundo video duplicado a YouTube (riesgo de rechazo YPP por *Repetitious Content*).
- Mezcla una pista estéreo solo con música (`recogimiento_alt.wav`, `bed_gozos.mp3`, `gozos_estribillo.mp3`, `outro_*.mp3`) con la misma duración exacta que `dia_N_4k.mp4` y súbela en YouTube Studio → **`Languages → Audio`** sobre la **misma URL**.

### Playbook 8 — Restaurar o empaquetar assets 100% reproducibles (Release privado `v1.0.0`)
- Repo público de código/docs: `KevinAndrey96/novena-navidad-didactica-ia` (`~4.7 MB`).
- Repo privado de respaldo (protege voces familiares `.mp3`): `KevinAndrey96/novena-navidad-assets` (`Release v1.0.0`).
```bash
# Restaurar en una máquina nueva (valida SHA-256 y extrae en assets/):
gh auth login
.venv/bin/python scripts/fetch_assets.py

# Volver a empaquetar tras cambios nuevos (sin tocar originales en assets/):
.venv/bin/python scripts/package_assets.py --out /tmp/novena_release --tag v1.0.1
```

---

## 5. *Gotchas* conocidos (lecciones duras ya resueltas)

1. **`misiones_del_dia.json` manda en `D{N}-S8-02`:** `typeset_day_book_pages.py` lee el texto de misiones desde `assets/common/misiones_del_dia.json`, **no** desde `s8/story.json`. Mantén ambos sincronizados.
2. **Los `.mp4` pisan a los `.png`:** en `render_full_day.py`, si existe `assets/storyboard_video/pages/<ID>.mp4`, ignora el `.png` nuevo. Tras re-tipografiar un PNG, **siempre** recompón su MP4.
3. **Homebrew `ffmpeg` no tiene `drawtext` ni `subtitles`:** todo texto en pantalla se renderiza como PNG RGBA con Pillow y se pega con `overlay`.
4. **`browser-use` ejecuta vía `exec()`:** `__name__` no es `"__main__"`. No uses `if __name__ == "__main__":` dentro de scripts hechos para `browser-use < script.py`.
5. **YouTube Studio `beforeunload` y pestañas duplicadas:** abre siempre **una sola pestaña limpia por día** y cierra la anterior para evitar *throttling* o diálogos que cuelgan la automatización.
6. **Falso positivo de comentario fijado:** `#pinned-comment-badge` existe en el DOM con `display: none` cuando NO está fijado. Verifica siempre `getComputedStyle(badge).display !== 'none'` y texto no vacío.
7. **Orden de playlist:** publicar `1 → 9` con `Date published (newest)` deja la lista invertida (`9 → 1`). Usar **`Date published (oldest)`** en `/playlist/{id}/edit`.

---

## 6. Verificación antes de cualquier commit

```bash
.venv/bin/python scripts/validate.py --sync   # Debe dar: 0 errors · 0 warnings
.venv/bin/python -m py_compile scripts/*.py   # Sin errores de sintaxis
```
Asegúrate de **no** commitear `.env`, `assets/generation_log.json`, binarios de `output/` ni emails/IDs privados.
