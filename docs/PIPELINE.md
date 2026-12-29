# Pipeline técnico v1.0 (`PIPELINE.md`)

Guía operativa del flujo completo de punta a punta para reproducir, ajustar o extender cualquier día de la **Novena de Aguinaldos 4K**. Para los comandos de uso diario por tarea concreta, revisa también [`/AGENTS.md`](../AGENTS.md) y [`/scripts/README.md`](../scripts/README.md).

---

## Flujo completo (8 etapas)

```
1. Guion y datos JSON      →  days/*.json, assets/storyboard/s*/story.json
2. Validación previa       →  scripts/validate.py --sync (0 errors · 0 warnings)
3. Arte base 16:9          →  Gemini / ChatGPT (browser-use, 1 hilo fijo por proveedor)
4. Escalado y tipografía   →  upscale.py (Real-ESRGAN) + page_warp.py / typeset_*.py
5. Animación y composición →  gemini_animate.py / flow_animate.py + composite_*.py
6. Voces y música          →  elevenlabs_generate.py (SHA-256) + retime_readings.py
7. Render 1080p → 4K UHD   →  render_full_day.py --day N  →  export_youtube_4k.py
8. Paquete y YouTube       →  build_youtube_package.py  →  youtube_upload_studio.py
```

---

## Requisitos locales

- **Python 3.12+** en `.venv/` con `requirements.txt` (`pillow`, `numpy`, `scipy`).
- **FFmpeg / FFprobe** (`brew install ffmpeg`; en Apple Silicon incluye `hevc_videotoolbox` para 4K rápido).
- **Real-ESRGAN ncnn-vulkan** en `tools/realesrgan/` (para `scripts/upscale.py`).
- **`browser-use` CLI** + Chrome con depuración remota (solo necesario para generación en navegador y automatización de YouTube Studio).
- **`.env`** copiado desde [`.env.example`](../.env.example) con tus URLs de sesión y `ELEVENLABS_VOICE_*`.

---

## Comandos canónicos por etapa

### 1. Validar y sincronizar fuentes de verdad
```bash
.venv/bin/python scripts/validate.py --sync
.venv/bin/python scripts/animation_manifest.py status
```

### 2. Generar y escalar imágenes (si creas o corriges una escena)
```bash
# Gemini (hilo fijo GEMINI_URL en .env)
SECTION=s6 SHOT=S6-13b browser-use < scripts/gemini_generate.py

# ChatGPT (siempre con FAMILIA.png + escena canónica como referencias)
REF=assets/storyboard/characters/FAMILIA.png,assets/storyboard_hd/s7/S7-03.png \
  browser-use < scripts/chatgpt_generate.py

# Escalar a 1920x1080 (Real-ESRGAN)
.venv/bin/python scripts/upscale.py --target all
.venv/bin/python scripts/label_churches.py
```

### 3. Re-tipografiar páginas de libro (0 erratas, curvatura 3/4)
```bash
.venv/bin/python scripts/typeset_common_pages.py
.venv/bin/python scripts/typeset_day_book_pages.py --day 1
```

### 4. Animar y componer bucles (sin texto deformado)
```bash
# Gratis diario en Gemini (10 s, 720p)
REF=assets/storyboard_hd/s6/S6-13b.png \
OUT=assets/storyboard_video/s6/S6-13b.mp4 \
PROMPT="..." browser-use < scripts/gemini_animate.py

# O en Google Flow (Veo 3.1 Lite, 12 créditos/clip)
REF=... OUT=... PROMPT=... browser-use < scripts/flow_animate.py

# Pegar texto nítido estático encima del clip animado (pingpong o crossfade)
.venv/bin/python scripts/composite_page_clips.py
```

### 5. Generar / regrabar voz y retemporizar
```bash
SECTION=s4 DAY=5 ONLY=S4.02_1 FORCE=1 browser-use < scripts/elevenlabs_generate.py
.venv/bin/python scripts/retime_readings.py
.venv/bin/python scripts/validate.py --sync
```

### 6. Visores QA interactivos (sin renderizar MP4)
```bash
.venv/bin/python scripts/build_storyboard_view.py --day 1
.venv/bin/python scripts/build_book_gallery.py
.venv/bin/python scripts/build_animation_gallery.py
.venv/bin/python scripts/build_preview.py
```

### 7. Renderizar 1080p y exportar 4K UHD (Apple Silicon)
```bash
.venv/bin/python scripts/render_full_day.py --day 1
.venv/bin/python scripts/export_youtube_4k.py --days 1
# O los 9 días:
.venv/bin/python scripts/export_youtube_4k.py --all
```

### 8. Generar paquete SEO de YouTube y subir
```bash
.venv/bin/python scripts/build_youtube_package.py
# Sube y aplica SEO/subtítulos via browser-use:
browser-use < scripts/youtube_upload_studio.py
browser-use < scripts/youtube_polish_and_subs.py
```

---

## Receta rápida: reemplazar una imagen de libro ya animada
1. Respaldar la imagen/clip anterior con sufijo `*_bak`.
2. Regenerar o editar **la ilustración limpia** (sin texto) y escalarla a `1920×1080`.
3. Re-tipografiar con `typeset_day_book_pages.py --day N` (o `typeset_common_pages.py`).
4. Re-animar o recomponer el `.mp4` en `assets/storyboard_video/pages/` (*recuerda: el `.mp4` tiene prioridad sobre el `.png` en `render_full_day.py`!*).
5. Verificar 3 fotogramas (`1.0 s`, mitad, final) y correr `validate.py --sync`.
