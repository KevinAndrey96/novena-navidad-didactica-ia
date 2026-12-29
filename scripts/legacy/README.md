# Scripts históricos (`scripts/legacy/`)

Scripts de prototipado temprano o migraciones puntuales ya completadas. Se conservan **solo como referencia histórica** de cómo evolucionó el pipeline.

| Script | Qué hacía | Reemplazado por |
|---|---|---|
| `assemble_day.sh` | Primer ensamblador bash/ffmpeg (7 bloques, antes de `story.json`). | `scripts/render_full_day.py` |
| `render_block_pilot.py` | Piloto de renderizado de un solo bloque con subtítulos iniciales. | `scripts/render_full_day.py --only-blocks` |
| `render_overlays.py` | Generador temprano de PNG overlays estáticos para `assemble_day.sh`. | Overlays integrados en `scripts/render_full_day.py` |
| `merge_reading_pages.py` | Migración única que fusionó planos cortos en páginas largas de hasta 55 palabras (D-041). | Ya aplicado en `assets/storyboard/s*/story.json` |
| `make_cover.py` | Generador inicial de portadas v1 con texto plano. | `scripts/typeset_covers.py` + `scripts/composite_cover_videos.py` |
| `prepare_cover_base.py` | Preparaba base `1920×1080` para `make_cover.py`. | `scripts/upscale.py` + `scripts/typeset_covers.py` |
| `tighten_pauses.py` | Pase puntual de recorte de pausas entre oraciones (D-061). | Ya aplicado + `scripts/retime_readings.py` |
| `tighten_ending.py` | Pase puntual de recorte de cierre (`S7.09`, `S8`). | Ya aplicado en `story.json` |
| `queue_gozos_chatgpt.sh` | Cola shell inicial para generar gozos v1 en ChatGPT. | `scripts/generate_estribillos_chatgpt.py` |
| `queue_visual_fixes.sh` | Cola shell inicial de correcciones del caniche en Gemini. | `scripts/fix_qa_images_chatgpt.py` |
| `queue_visual_fixes_chatgpt.sh` | Cola shell inicial de correcciones de estilo en ChatGPT. | `scripts/fix_qa_images_chatgpt.py` |
