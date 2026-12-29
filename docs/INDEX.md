# Índice maestro de documentación (`docs/INDEX.md`)

Punto de entrada a toda la documentación del proyecto **Novena de Aguinaldos 4K**.  
El proyecto está completamente documentado para que **cualquier persona o agente de IA** pueda entenderlo, modificarlo o continuarlo sin contexto previo.

---

## 🚀 Empieza aquí (raíz del repositorio)

| Archivo | Propósito |
|---|---|
| [`/README.md`](../README.md) | **Portafolio principal:** presentación SEO, enlaces a los 9 videos 4K en vivo, galería visual, métricas y guía rápida. |
| [`/AGENTS.md`](../AGENTS.md) | **Autocontexto universal (IA / humanos):** reglas invariantes, 7 playbooks ejecutables paso a paso y *gotchas* conocidos. |
| [`/scripts/README.md`](../scripts/README.md) | **Catálogo de los 48 scripts activos**, agrupados por capa arquitectónica con ejemplos CLI. |
| [`/CONTRIBUTING.md`](../CONTRIBUTING.md) | Convenciones de contribución, validación y privacidad. |

---

## 🏗️ Documentación técnica principal (`docs/`)

| Documento | Qué explica |
|---|---|
| [`ARCHITECTURE.md`](./ARCHITECTURE.md) | Arquitectura completa, diagramas Mermaid, SSoT, warping 3/4, FFmpeg, 4K VideoToolbox y YouTube Studio. |
| [`HOW_IT_WAS_MADE.md`](./HOW_IT_WAS_MADE.md) | **Caso de estudio completo:** cómo se construyó todo con IA, línea de tiempo, stack, retos reales y optimización de créditos. |
| [`VOICES_AND_AUDIO.md`](./VOICES_AND_AUDIO.md) | Las 4 voces clonadas (ElevenLabs v4), rotación de los 12 gozos, caché SHA-256, música Suno y mezcla −14 LUFS. |
| [`PIPELINE.md`](./PIPELINE.md) | Guía operativa paso a paso del pipeline v1.0 (imágenes → animación → tipografía → 1080p → 4K → YouTube). |
| [`STATUS.md`](./STATUS.md) | Estado actual **v1.0 LIVE** (9/9 publicados, 0 pendientes, métricas reales). |
| [`STRUCTURE.md`](./STRUCTURE.md) | Tabla oficial de bloques, duraciones y capítulos (*auto-sincronizada por `validate.py --sync`*). |
| [`ANIMATION_STATUS.md`](./ANIMATION_STATUS.md) | Inventario y cobertura de los 110 clips animados (*auto-generado por `animation_manifest.py status`*). |
| [`YOUTUBE_PUBLISHING.md`](./YOUTUBE_PUBLISHING.md) | Estrategia SEO/YPP, playlist oficial, los 9 enlaces públicos y configuración verificada. |
| [`SOURCE_OF_TRUTH.md`](./SOURCE_OF_TRUTH.md) | Qué dato vive dónde y qué archivos son derivados. |
| [`ROADMAP.md`](./ROADMAP.md) | Ideas futuras para v2.0 (audio alternativo sin voz en la misma URL, subtítulos EN, libro impreso, Shorts). |
| [`DECISION_LOG.md`](./DECISION_LOG.md) | Registro histórico completo de decisiones (`D-001` → `D-119`). |

---

## 🎨 Diseño, contenido y cultura (`docs/design/`)

| Documento | Qué define |
|---|---|
| [`design/VISUAL_STYLE.md`](./design/VISUAL_STYLE.md) | Dirección de arte acuarela 2D (*Studio Ghibli*), paleta y prompts constantes. |
| [`design/CHARACTERS.md`](./design/CHARACTERS.md) | Ficha canónica de la familia (ojos verdes, papá sin barba) y el caniche (cola corta en bolita). |
| [`design/BOOK_FORMAT.md`](./design/BOOK_FORMAT.md) | Concepto de libro infantil ilustrado (izquierda texto, derecha escena animada). |
| [`design/TV_FORMAT.md`](./design/TV_FORMAT.md) | 16:9, Smart TV, zona segura ≥ 10%, tipografía grande y karaoke hardsub. |
| [`design/CHURCHES.md`](./design/CHURCHES.md) | Las 9 iglesias ancla representativas (Colombia + Ecuador/Venezuela). |
| [`design/COMIDAS_TIPICAS.md`](./design/COMIDAS_TIPICAS.md) | Catálogo de 16 platos típicos tradicionales (3 por día en el compartir). |
| [`design/CULTURE_AND_AUDIENCE.md`](./design/CULTURE_AND_AUDIENCE.md) | Tradición andina, enfoque *Colombia first* y diáspora. |
| [`design/FAMILY_DIDACTICS.md`](./design/FAMILY_DIDACTICS.md) | Dinámicas de participación familiar, misiones y turnos. |
| [`design/QUALITY_MANIFESTO.md`](./design/QUALITY_MANIFESTO.md) | Estándar de calidad «novena definitiva» y sostenibilidad. |
| [`design/LIBRETO.md`](./design/LIBRETO.md) | Textos tradicionales de oraciones, Salve, Padre Nuestro y 12 gozos. |
| [`design/STORYBOARD.md`](./design/STORYBOARD.md) | Metodología de storyboard plano por plano. |
| [`design/DO_AND_DONT.md`](./design/DO_AND_DONT.md) | Checklist rápida operativa. |

---

## 🗄️ Archivo y trazabilidad (`docs/archive/` y `scripts/legacy/`)

- [`archive/README.md`](./archive/README.md) — 8 bitácoras y planes de producción ya cerrados (`CONTINUATION_GUIDE.md`, `PENDIENTES.md`, `ANIMATION_PLAN.md`, etc.).
- [`/scripts/legacy/README.md`](../scripts/legacy/README.md) — 11 scripts de prototipado temprano ya reemplazados.

---

## 📺 Paquete YouTube (`assets/youtube/`)

- [`assets/youtube/publish.json`](../assets/youtube/publish.json) — Títulos SEO, descripciones, tags, capítulos reales y comentarios fijados.
- [`assets/youtube/uploaded_state.json`](../assets/youtube/uploaded_state.json) — Registro exacto de IDs publicados, claims, subtítulos, end screens y pins.
- [`assets/youtube/UPLOAD_GUIDE.md`](../assets/youtube/UPLOAD_GUIDE.md) — Guía lista para copiar/pegar por día.
- `assets/youtube/thumbnails/dia_1..9.jpg` — Miniaturas `1280×720`.
- `assets/youtube/subtitles/dia_1..9.srt` — Subtítulos sincronizados.
