# Scripts activos (`scripts/`)

Catálogo de los **57 scripts activos** del pipeline v1.0, organizados por capa arquitectónica.  
Los scripts antiguos o de un solo uso ya reemplazados viven en [`legacy/`](./legacy/README.md).

> **Entorno Python:** `.venv/bin/python` (Pillow + NumPy + SciPy).  
> **Scripts de navegador:** corren dentro del arnés `browser-use` (`browser-use < scripts/<archivo>.py`), reutilizando sesiones autenticadas locales sin API keys obligatorias.

---

## 1. Validación, sincronización y manifiesto

| Script | Uso | Qué hace |
|---|---|---|
| `validate.py` | `.venv/bin/python scripts/validate.py --sync` | Valida los 9 bloques, duraciones contiguas, límites de palabras por página (`≤55`), ritmo de lectura, solapamientos de voz y sincroniza `storyboard.json` + `docs/STRUCTURE.md`. |
| `animation_manifest.py` | `.venv/bin/python scripts/animation_manifest.py build\|status\|apply` | Inventario maestro (`assets/animation_manifest.json`) de cada plano animado, motor, prompt de movimiento, bucle y aprobaciones. Regenera `docs/ANIMATION_STATUS.md`. |
| `align_day.py` | `.venv/bin/python scripts/align_day.py` | Alinea textos de consideraciones tradicionales con `days/day_NN.json` y variantes `day_variants` en `s4/story.json`. |
| `reading_plan.py` | `.venv/bin/python scripts/reading_plan.py --verify` | Gestiona el reparto y rotación de las 4 voces familiares en `days/reading_plan.json` (12 gozos + consideraciones + oraciones). |
| `retime_readings.py` | `.venv/bin/python scripts/retime_readings.py` | Ajusta automáticamente las duraciones de planos y cues usando la duración real de los MP3 grabados (`0` estimaciones). |
| `fit_narration.py` | `.venv/bin/python scripts/fit_narration.py` | Utilidad para verificar/ajustar velocidad leve (`atempo`) cuando una narración roza el límite de su ventana. |

## 2. Generación visual e imágenes (`$0` / Browser-First)

| Script | Uso | Qué hace |
|---|---|---|
| `gemini_generate.py` | `SECTION=s1 SHOT=S1-01 browser-use < scripts/gemini_generate.py` | Genera escenas clave en el hilo fijo de Gemini (`GEMINI_URL` en `.env`) con estilo Studio Ghibli 2D y reglas de personajes (`DOG_RULE`). |
| `chatgpt_generate.py` | `SECTION=s6 SHOT=S6-01 browser-use < scripts/chatgpt_generate.py` | Genera o edita ilustraciones en ChatGPT con referencias obligatorias (`REF=ruta1,ruta2`) para evitar deriva amarilla. |
| `generate_churches_gemini.py` | `browser-use < scripts/generate_churches_gemini.py` | Genera las 9 iglesias ancla de `assets/common/churches.json` en estilo acuarela 2D. |
| `generate_covers_gemini.py` | `DAYS=1..9 browser-use < scripts/generate_covers_gemini.py` | Genera portadas base por día con la familia y la iglesia correspondiente. |
| `generate_day_assets_gemini.py` | `MANIFEST=... browser-use < scripts/generate_day_assets_gemini.py` | Lote de ilustraciones específicas por día en Gemini. |
| `generate_day_assets_chatgpt.py` | `MANIFEST=... browser-use < scripts/generate_day_assets_chatgpt.py` | Lote de ilustraciones específicas por día en ChatGPT. |
| `generate_book_pages_gemini.py` | `browser-use < scripts/generate_book_pages_gemini.py` | Generación legacy/alternativa de páginas con texto en Gemini. |
| `generate_book_pages_chatgpt.py` | `browser-use < scripts/generate_book_pages_chatgpt.py` | Generación legacy/alternativa de páginas con texto en ChatGPT. |
| `generate_estribillos_chatgpt.py` | `browser-use < scripts/generate_estribillos_chatgpt.py` | Generó las 12 escenas únicas de instrumentos navideños (`S6-13..S6-13l`). |
| `fix_qa_images_chatgpt.py` | `browser-use < scripts/fix_qa_images_chatgpt.py` | Correcciones quirúrgicas de QA (cola del caniche, pandereta, ojos). |
| `upscale.py` | `.venv/bin/python scripts/upscale.py --target all` | Escala escenas, páginas e iglesias a `1920×1080` con **Real-ESRGAN ncnn-vulkan** (`tools/realesrgan/`). |
| `label_churches.py` | `.venv/bin/python scripts/label_churches.py` | Estampa badge de esquina (`Nombre · Ciudad, País`) en zona segura TV (≥10%). |

## 3. Tipografía en libro curvo (Pillow + Homografía 3/4)

| Script | Uso | Qué hace |
|---|---|---|
| `page_warp.py` | *(módulo compartido)* | Transformación de perspectiva 3/4 y curvatura suave de página izquierda con fusión `multiply`. |
| `book_pages_spec.py` | *(módulo compartido)* | Especificación unificada de textos, márgenes y referencias por página del libro. |
| `typeset_common_pages.py` | `.venv/bin/python scripts/typeset_common_pages.py` | Tipografía Georgia + capitulares en páginas comunes (La Salve, Oraciones, Gozos). |
| `typeset_day_book_pages.py` | `.venv/bin/python scripts/typeset_day_book_pages.py --day N` | Tipografía de las páginas propias de cada día (`S1-06`, consideraciones `S4-02/04/05`, misiones `S8-02`). |
| `typeset_prayer_pages.py` | `.venv/bin/python scripts/typeset_prayer_pages.py` | Maquetación de oraciones tradicionales extensas. |
| `typeset_reflection_pages.py` | `.venv/bin/python scripts/typeset_reflection_pages.py` | Maquetación de tarjetas de reflexión diaria. |
| `typeset_response_pages.py` | `.venv/bin/python scripts/typeset_response_pages.py` | Páginas responsoriales (Padre Nuestro, Avemaría, Gloria). |
| `typeset_covers.py` | `.venv/bin/python scripts/typeset_covers.py` | Tipografía final de portadas animables por día. |

## 4. Animación IA y composición de bucles

| Script | Uso | Qué hace |
|---|---|---|
| `gemini_animate.py` | `REF=... OUT=... PROMPT=... browser-use < scripts/gemini_animate.py` | Anima un keyframe limpio con Gemini `Create video` (10 s, 720p, cuota diaria gratuita). |
| `flow_animate.py` | `REF=... OUT=... PROMPT=... browser-use < scripts/flow_animate.py` | Anima un keyframe limpio en Google Flow (`Veo 3.1 - Lite`, 720p; soporta `FLOW_HOME` y UI ES/EN). |
| `flow_animate_run.py` | `.venv/bin/python scripts/flow_animate_run.py` | Ejecutor por lotes para tandas controladas de Google Flow con tope de créditos. |
| `animate_pages_gemini.py` | `browser-use < scripts/animate_pages_gemini.py` | Lote diario de páginas comunes en Gemini gratis (`3/día`). |
| `animate_pages_flow.py` | `browser-use < scripts/animate_pages_flow.py` | Lote controlado de páginas en Google Flow con verificación de saldo. |
| `animate_gozos_flow.py` | `browser-use < scripts/animate_gozos_flow.py` | Animación de los 12 gozos en Flow. |
| `animate_covers_flow.py` | `browser-use < scripts/animate_covers_flow.py` | Animación de las 9 portadas en Flow. |
| `composite_page_clips.py` | `.venv/bin/python scripts/composite_page_clips.py` | Compone el texto nítido estático encima del video limpio animado + bucle `pingpong` o `crossfade`. |
| `composite_gozo_videos.py` | `.venv/bin/python scripts/composite_gozo_videos.py` | Compone los 12 gozos con estandarización de color y bucle elegido. |
| `composite_cover_videos.py` | `.venv/bin/python scripts/composite_cover_videos.py` | Compone las 9 portadas animadas finales. |
| `qa_page_clips.py` | `.venv/bin/python scripts/qa_page_clips.py` | Verificaciones automáticas sobre clips crudos antes de aprobar. |

## 5. Audio, voces y renderizado de video (1080p → 4K)

| Script | Uso | Qué hace |
|---|---|---|
| `elevenlabs_generate.py` | `SECTION=s4 DAY=1 browser-use < scripts/elevenlabs_generate.py` | Genera narraciones en ElevenLabs v4 con caché SHA-256 (`sha256(voice_id\|model\|text)`), resolviendo `${ELEVENLABS_VOICE_*}` desde `.env`. |
| `render_counter_frames.py` | `.venv/bin/python scripts/render_counter_frames.py` | Genera 50 fotogramas y `lector_azar_counter.mp4` (`1920×1080`, `30 fps`, sorteo 1–50 para YouTube). |
| `render_full_day.py` | `.venv/bin/python scripts/render_full_day.py --day N` | **Motor principal de render:** ensambla los 8 bloques activos, superpone overlays PNG (HUD, karaoke, tarjetas), mezcla voces (−14 LUFS) + música alternada (`recogimiento_alt.wav`, ducking −20…−25 dB) y embebe capítulos MP4. |
| `export_youtube_4k.py` | `.venv/bin/python scripts/export_youtube_4k.py --all` | Escala masters 1080p a **4K UHD (`3840×2160` HEVC `hvc1`)** con `lanczos + unsharp` acelerado por hardware (**Apple Silicon `hevc_videotoolbox`**), audio copy y `+faststart`. |
| `build_music_only_audio.py` | `.venv/bin/python scripts/build_music_only_audio.py --all` | Genera las 9 pistas estéreo alternativas **«Sin voz / Lee la familia»** (solo música + 12 gozos, `drift ±0.00 s`) para subirlas en la **misma URL** de YouTube (`Languages → Audio → Latín`). |

## 6. Visores QA, paquete YouTube y publicación

| Script | Uso | Qué hace |
|---|---|---|
| `build_storyboard_view.py` | `.venv/bin/python scripts/build_storyboard_view.py --day N` | Genera visor interactivo HTML (`output/storyboard_diaN.html`) con pantalla completa y preview de audio/video. |
| `build_book_gallery.py` | `.venv/bin/python scripts/build_book_gallery.py` | Genera `output/galeria_paginas.html` (aprobar/rehacer páginas con texto). |
| `build_animation_gallery.py` | `.venv/bin/python scripts/build_animation_gallery.py` | Genera `output/galeria_animaciones.html` (aprobar/rehacer clips y elegir bucle). |
| `build_preview.py` | `.venv/bin/python scripts/build_preview.py` | Genera tablero central `output/preview.html` con ambas galerías embebidas. |
| `build_youtube_package.py` | `.venv/bin/python scripts/build_youtube_package.py` | Genera `assets/youtube/publish.json`, `UPLOAD_GUIDE.md`, miniaturas `1280×720` y subtítulos `.srt` sincronizados (`0` solapamientos). |
| `build_english_subtitles.py` | `.venv/bin/python scripts/build_english_subtitles.py` | Traduce las 450 frases únicas vía `en_translations.json` y genera `assets/youtube/subtitles/dia_1..9_en.srt` preservando timestamps exactos (`0` solapamientos). |
| `build_english_metadata.py` | `.venv/bin/python scripts/build_english_metadata.py` | Genera títulos y descripciones en inglés (con 8 capítulos traducidos y `0` términos prohibidos) en `assets/youtube/english_metadata.json`. |
| `build_storybook_pdf.py` | `.venv/bin/python scripts/build_storybook_pdf.py` | Compila el **Libro Familiar Ilustrado PDF** de 92 páginas (portada, oraciones, 9 días, 12 gozos y contraportada) para impresión o descarga. |
| `preseason_check.py` | `.venv/bin/python scripts/preseason_check.py` | Auditoría anual pre-temporada: `validate.py`, los 18 SRT (`ES` + `EN`), ausencia de términos prohibidos/años y estado de `uploaded_state.json`. |
| `build_youtube_shorts.py` | `.venv/bin/python scripts/build_youtube_shorts.py` | Renderiza los 9 YouTube Shorts verticales `9:16` (`1080×1920`, `30 fps`, `23.7–30.0 s`) con overlays Pillow en zona segura Shorts y genera `assets/youtube/shorts_publish.json`. |
| `youtube_upload_studio.py` | `browser-use < scripts/youtube_upload_studio.py` | Sube videos 4K a YouTube Studio en modo borrador/oculto con pestaña limpia por día. |
| `youtube_polish_and_subs.py` | `browser-use < scripts/youtube_polish_and_subs.py` | Aplica metadatos SEO, `No Made for Kids`, idioma, categoría, verifica `0` Content ID y sube subtítulos `.srt`. |
| `youtube_upload_english_subs.py` | `DAYS=1..9 browser-use < scripts/youtube_upload_english_subs.py` | Publica `dia_1..9_en.srt` en el modal unificado `Languages → English → Manual subtitles` y verifica `Published` en recarga. |
| `youtube_upload_english_meta.py` | `DAYS=1..9 browser-use < scripts/youtube_upload_english_meta.py` | Publica títulos y descripciones traducidos al inglés en `Languages → English` y verifica `Published`. |
| `youtube_upload_shorts.py` | `DAYS=1..9 browser-use < scripts/youtube_upload_shorts.py` | Sube Shorts, vincula `Related video` al episodio 4K correspondiente, verifica `0` Content ID y publica en `@KevinAndrey96`. |
| `youtube_post_community.py` | `browser-use < scripts/youtube_post_community.py` | Publica el post comunitario familiar (sin mención a IA/GitHub/años) con imagen adjunta en `@KevinAndrey96/posts`. |
| `package_assets.py` | `.venv/bin/python scripts/package_assets.py --out <dir> --tag v1.0.0` | Empaqueta los assets exactos de runtime (excluyendo `*_bak*`, crudos y temporales) en `.tar.gz` < 1.9 GiB + `SHA256SUMS.txt` + manifiesto para el Release privado. |
| `fetch_assets.py` | `.venv/bin/python scripts/fetch_assets.py` | Descarga desde el Release privado (`ASSETS_REPO` en `.env`), valida `SHA-256`, extrae de forma segura en `assets/` y ejecuta `validate.py --sync`. |
