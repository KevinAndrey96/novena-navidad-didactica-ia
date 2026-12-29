# Fuente única de verdad (`SOURCE_OF_TRUTH.md`)

En este proyecto **cada dato vive en un solo lugar**. Todo lo demás (capítulos, duraciones, páginas tipografiadas, visores HTML, videos MP4 y paquete YouTube) se **calcula o genera** desde ahí.

---

## Mapa de propiedad de datos

| Dato | Fuente única (editar aquí) | Se deriva automáticamente en |
|---|---|---|
| Planos, tiempos, captions, `speaker`, `day_variants` | `assets/storyboard/s1..s9/story.json` | `storyboard.json`, `docs/STRUCTURE.md`, visores HTML, MP4, `.srt` |
| Prompts visuales por plano | `assets/storyboard/s1..s9/prompts.json` | Keyframes locales en `assets/storyboard/` |
| Textos canónicos de las 9 consideraciones | `days/consideraciones_tradicionales.json` | `days/day_NN.json` y `s4/story.json` |
| Contenido propio por día (título, resumen, iglesia, pregunta) | `days/day_01.json` … `day_09.json` | `story.json` (`{enunciado}`, `{resumen}`), `publish.json` |
| Matriz de reparto de las 4 voces | `days/reading_plan.json` | `scripts/elevenlabs_generate.py` |
| Misiones del día (36 activas + reserva) | `assets/common/misiones_del_dia.json` | **`typeset_day_book_pages.py` (`D{N}-S8-02`)** y `s8/story.json` |
| 9 iglesias ancla y rotación diaria | `assets/common/churches.json` | `churches_labeled/`, intros `S1-01`, miniaturas |
| 16 comidas típicas (3 por día) | `assets/common/comidas_tipicas.json` | Fondos del bloque 9 (`s9`) |
| Coordenadas calibradas del libro abierto | `assets/common/book/layout.json` | `page_warp.py` y `typeset_*.py` |
| Inventario de animación, motor, prompt y bucle | `assets/animation_manifest.json` | `docs/ANIMATION_STATUS.md`, `galeria_animaciones.html` |
| Aprobaciones de clips de gozos | `assets/gozo_review.json` | `galeria_animaciones.html` |
| Estado de publicación YouTube | `assets/youtube/uploaded_state.json` | `docs/STATUS.md`, `docs/YOUTUBE_PUBLISHING.md` |
| Decisiones arquitectónicas y creativas | `docs/DECISION_LOG.md` | Toda la documentación |

> **Regla:** nunca edites a mano duraciones, capítulos ni la tabla de [`STRUCTURE.md`](./STRUCTURE.md). Corre `.venv/bin/python scripts/validate.py --sync`.

---

## Qué se versiona en Git vs. qué vive solo en local

| Ruta | En Git | Motivo |
|---|---|---|
| `*.md`, `scripts/`, `days/`, `storyboard.json`, `pipeline.*.json` | ✅ Sí | Código, specs, textos y documentación (`< 1 MB`) |
| `assets/storyboard/*/story.json` y `prompts.json` | ✅ Sí | Fuente única de verdad del guion |
| `assets/animation_manifest.json`, `assets/common/*.json` | ✅ Sí | Catálogos y manifiesto de animación |
| `assets/youtube/` (JSON, guide, thumbnails, `.srt`) | ✅ Sí | Paquete SEO reproducible y liviano (`~2.2 MB`) |
| `docs/media/*.jpg` | ✅ Sí | Imágenes showcase optimizadas para GitHub (`~1.0 MB`) |
| `assets/storyboard*/*.png/.mp4`, `assets/dia_*/*`, `assets/common/*.mp3/.mp4` | ❌ No en Git público | Respaldados en el **Release privado `v1.0.0`** de `KevinAndrey96/novena-navidad-assets` (restaurar con `scripts/fetch_assets.py`; protege las voces familiares `.mp3`) |
| `output/` | ❌ No (`.gitignore`) | Renders 4K (`~18.4 GB`) y HTML regenerables |
| `assets/generation_log.json`, `.env`, `.venv/`, `tools/` | ❌ No (`.gitignore`) | Secretos locales, cachés con IDs y binarios |
