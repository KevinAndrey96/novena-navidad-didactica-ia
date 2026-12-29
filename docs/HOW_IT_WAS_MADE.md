# Cómo se hizo todo con Inteligencia Artificial (`HOW_IT_WAS_MADE.md`)

Caso de estudio completo de ingeniería creativa e IA aplicada: cómo una sola persona diseñó, produjo, auditó, renderizó en **4K UHD** y publicó en YouTube una serie completa de **9 videos de ~20 minutos (~3 horas de contenido original)** con estética de libro ilustrado acuarela 2D, 4 voces familiares clonadas y **0 reclamos de Content ID**, en solo **13 días** (17 al 29 de diciembre de 2026).

---

## 1. Indicadores finales de producción

| Métrica | Resultado verificado |
|---|---|
| Videos publicados en YouTube | **9 / 9 (`Public`, 4K UHD `3840×2160` HEVC)** |
| Duración total publicada | **~178 min (~2 h 58 min)** · ~19:00–20:28 por día |
| Estética visual | Acuarela 2D pintada a mano (estilo *Studio Ghibli*), 100% consistente |
| Clips de video animados | **110 clips compuestos** (`100%` de cobertura animada, `0` pendientes) |
| Escenas únicas de instrumentos en Gozos | **12 / 12 únicas** (cero repeticiones en los 12 estribillos) |
| Iglesias ancla representadas | **9 / 9 únicas** (Colombia + Ecuador/Venezuela en rotación fija) |
| Voces familiares clonadas | **4 / 4** (Alexander, Luz Mery, Kevin Andrey, Paula Vanessa) |
| Capítulos YouTube embebidos | **72 totales** (`8` capítulos reales desde `00:00` en cada video) |
| Subtítulos sincronizados `.srt` | **9 / 9 archivos** (`258–279` cues por día, `0` solapamientos) |
| Reclamos de Content ID / Copyright | **`0` (`—`)** en los 9 videos |
| Comentarios fijados y pantallas finales | **`9 / 9` fijados** · **`9 / 9` pantallas finales encadenadas** |
| Tamaño total masters 4K locales | **`18.38 GB`** (`~2.04 GB`/video, exportados con Apple M2 Pro) |
| Errores/advertencias de validación | **`0 errors · 0 warnings`** (`scripts/validate.py --sync`) |

---

## 2. Stack de herramientas IA y automatización

| Capa | Herramienta | Rol exacto | Estrategia de costo |
|---|---|---|---|
| **Guion, QA y código** | Antigravity / Cursor + ChatGPT | Arquitectura JSON, scripts Python, correcciones ortográficas, metadatos SEO | Reutilización en hilo fijo |
| **Ilustración base** | **Gemini (Nano Banana)** + **ChatGPT Image Gen** | Keyframes 16:9 acuarela 2D, 9 iglesias ancla, 12 escenas de instrumentos, 9 portadas | Cuota web incluida (`$0` API) |
| **Escalado HD** | **Real-ESRGAN ncnn-vulkan** | Escalado local `→ 1920×1080` sin artefactos de compresión | 100% local (`$0`) |
| **Animación IA** | **Gemini (`Create video`, 720p 10 s)** + **Google Flow (`Veo 3.1 - Lite`, 720p)** | Movimiento sutil de velas, miradas, humo, vapor, instrumentos y personajes | **Gemini gratis primero (3/día)** + tandas medidas en Flow |
| **Voces familiares** | **ElevenLabs v4** | Clonación de las 4 voces reales de la familia para oraciones, consideraciones y gozos | Caché SHA-256 + reutilización entre días |
| **Música original** | **Suno AI** | 3 camas instrumentales andino-colombianas + cierres musicales originales | Audio 100% propio (`0` Content ID) |
| **Tipografía y warping** | **Python + Pillow + NumPy** | Texto en español nítido con capitulares y curvatura 3/4 en modo `multiply` | 100% local (`$0`) |
| **Orquestación web** | **`browser-use` + Chrome DevTools Protocol (CDP)** | Automatización de generación, descarga, QA y publicación en YouTube Studio | Sin API keys obligatorias |
| **Render y 4K** | **FFmpeg + Apple Silicon `hevc_videotoolbox`** | Ensamblaje 1080p, ducking, overlays PNG, capítulos MP4 y máster 4K HEVC | 100% local (`~2 min`/video en 4K) |

---

## 3. Línea de tiempo de ingeniería (17 → 29 dic 2026)

1. **17 dic — Fundación arquitectónica (`D-001`…`D-052`):**
   - Definición de formato evergreen Smart TV 16:9, zona segura ≥ 10%, estructura en libro ilustrado, catálogo de 9 iglesias ancla (`churches.json`), 36 misiones (`misiones_del_dia.json`) y 16 comidas típicas (`comidas_tipicas.json`).
   - Ficha definitiva de la familia y el perrito caniche (`FAMILIA.png`).
   - Creación de `validate.py`, `gemini_generate.py`, `chatgpt_generate.py`, `build_storyboard_view.py` y el piloto del Día 2.
2. **18 dic — Día 1, Día 3, textos tradicionales y tipografía 3/4 (`D-053`…`D-063`):**
   - Corrección del texto tradicional de las 9 consideraciones (`days/consideraciones_tradicionales.json`).
   - Generación de las 9 iglesias ancla etiquetadas en 1080p y del contador pre-renderizado para YouTube (`lector_azar_counter.mp4`).
   - Recortes quirúrgicos de ritmo (bienvenida `35 s`, Glorias `-4 s`, estribillos `-8 s`, misión concisa).
3. **19–21 dic — Voces familiares, música y escalado a los 9 días (`D-064`…`D-096`):**
   - Clonación de las 4 voces en ElevenLabs v4 y rotación de 12 gozos sin repetir hablante seguido.
   - Creación de las camas instrumentales originales en Suno (alternadas con crossfade de `2 s`).
   - Desarrollo de `page_warp.py` para dibujar texto curvo nítido con Pillow en todos los libros.
4. **22–23 dic — Plan de animación total (100% animado, `D-097`…`D-114`):**
   - Construcción de `animation_manifest.json` + galería de aprobación interactiva (`galeria_animaciones.html`).
   - Combinación estratégica de Gemini gratis (3 clips/día) + 4 tandas controladas en Google Flow 720p (`12` créditos/clip).
   - Generación y animación de las **12 escenas únicas de instrumentos navideños** (`S6-13..S6-13l`).
   - Aplicación de la revisión visual del productor (ojos en el espejo, cola en bolita literal, cabaña sin llamas, Gozos 4 y 9 sin doble imagen).
5. **24 dic — Cierre total de voces (`0` pendientes):**
   - Regrabación del «O» natural sin «H», reflexiones del día `S4.07_2` en los 9 días y alineación real con `retime_readings.py` (`0` estimaciones).
6. **28 dic — Pulido QA pre-render y paquete YouTube:**
   - Edición quirúrgica de la pandereta flotante en `S6-13b` y re-animación en Gemini Plus (`19.92 s`, `pingpong`).
   - Barrido ortográfico completo: 6 erratas/OCR corregidas (`cuidad → ciudad`, `Necesidad hoy → hay`, `deshace → deseche`, `Más → Mas`, `aún → aun`, `video llamada → videollamada`) y 3 audios regrabados.
   - Ajuste final `S8.03/S8.04` → **`0 errors · 0 warnings`**.
   - Creación de `build_youtube_package.py` y `export_youtube_4k.py`.
7. **29 dic — Renderizado 9×4K y lanzamiento en vivo en YouTube:**
   - Renderizado secuencial `1080p → 4K HEVC` (liberando temporales por día para cuidar el espacio en disco): **`18.38 GB`**, 9/9 verificados con `ffprobe` y QA visual.
   - Subida automatizada a YouTube Studio (`Unlisted` → verificación `0` Content ID → `Public`), subtítulos `.srt` × 9, ordenamiento de playlist `Date published (oldest)`, **`9/9` comentarios fijados** y **`9/9` pantallas finales encadenadas**.

---

## 4. Problemas reales de ingeniería y cómo se resolvieron

| Problema encontrado | Causa raíz | Solución de ingeniería |
|---|---|---|
| **Deriva de color amarilla/sepia en ChatGPT** | Sin imagen de referencia, el generador tiende a filtros cálidos/ámbar. | Adjuntar **siempre** `FAMILIA.png` + una escena canónica (`extra_refs`) exigiendo paleta neutra fiel al original. |
| **Erratas y letras derretidas dentro del libro** | Los modelos de imagen fallan con párrafos largos en español. | Separar arte y texto: página izquierda en blanco → tipografía **Georgia + Pillow** con homografía 3/4 y fusión **`multiply`** (`page_warp.py`). |
| **Homebrew `ffmpeg` sin `drawtext` ni `subtitles`** | Build estándar de macOS no incluye `libfreetype` ni `libass`. | Todo texto dinámico (HUD, karaoke, badges, tarjetas) se genera como **PNG RGBA con Pillow** y se compone con `overlay`. |
| **Pandereta flotando (`S6-13b`)** | Artefacto de manos en generación inicial. | Edición quirúrgica aislada en un hilo limpio + Real-ESRGAN `1920×1080` RGB + re-animación en Gemini Plus y QA en 3 fotogramas (`1.0, 5.0, 9.5 s`). |
| **Cola larga en el perrito caniche** | Los modelos asocian «perrito blanco» con cola larga plumosa. | Regla automática `DOG_RULE` en `gemini_generate.py` + ediciones puntuales en `S6-00`, `S6-13g/h/l`, `D5-S8-02`, `D6-S8-02` (cola corta de bolita literal). |
| **Exclamación «Oh!» exagerada en ElevenLabs v4** | La grafía `"¡Oh!"` dispara entonaciones demasiado teatrales en TTS. | Reemplazo por `"O"` natural (sin `"H"`) y regrabación selectiva propagada a todos los días (conservando los clips anteriores como respaldo). |
| **Ojos incoherentes en el espejo (Gozo 6)** | En `S6-06` animado, el muñeco cerraba los ojos mientras su reflejo los dejaba abiertos. | Re-animación dirigida en Gemini Plus con instrucción explícita de ojos siempre abiertos arriba y en el reflejo. |
| **Bucles de video «en reversa» o con doble imagen** | Un `pingpong` sobre humo/lluvia se ve artificial; un `crossfade` sobre personajes crea fantasmas. | Regla por clip en `animation_manifest.json`: `pingpong` para escenas orgánicas, `crossfade` para lluvia/vapor/chispas. |
| **Filtro de copyright en Suno con letra de dominio público** | Suno bloqueó la letra tradicional *«¡Ven, ven, ven!»* por heurística de copyright. | Uso de bases instrumentales 100% originales de Suno para evitar cualquier reclamo de Content ID en YouTube. |
| **Typo persistente en `D1-S8-02` tras editar `story.json`** | `typeset_day_book_pages.py` lee el texto de misiones desde `assets/common/misiones_del_dia.json`, no de `s8/story.json`. | Sincronización de ambas fuentes (`misiones_del_dia.json` + `s8/story.json`), re-tipografiado y QA visual. |
| **Bloqueos `beforeunload` y inputs fantasma en YouTube Studio** | Reutilizar una misma pestaña con cambios sin guardar y buscar `input[type=file]` globalmente. | Abrir una **pestaña fresca por día** (cerrando la anterior) y acotar `find_filedata_oid()` estrictamente a `ytcp-uploads-file-picker, ytcp-uploads-dialog`. |
| **Playlist invertida (`Día 9 → Día 1`)** | YouTube ordena por defecto `Date published (newest)` al publicar en secuencia `1 → 9`. | Cambio en Studio (`/playlist/{id}/edit`) de `Default video order` a **`Date published (oldest)`**, verificado en la URL pública. |
| **Falso positivo al verificar comentario fijado** | `#pinned-comment-badge` existe en el DOM con `display: none` incluso sin fijar. | Validación estricta de visibilidad real (`getComputedStyle(badge).display !== 'none'` y texto no vacío `'Pinned by ...'`) + clic de coordenadas reales en el botón `confirm-button`. |

---

## 5. Estrategia de optimización de costos y créditos

1. **Deduplicación por diseño (*Common vs. Per-Day*):** las partes comunes no se regeneran 9 veces; solo la consideración diaria y las escenas ancla cambian.
2. **Caché SHA-256 en ElevenLabs:** `sha256(voice_id|model|text)` evita pagar dos veces por la misma frase al compartir clips entre días.
3. **Primero cuota gratuita, luego pago:** Gemini gratis (`3 clips/día`) absorbió iglesias, escenas comunes, estribillos y correcciones; Google Flow (`12` créditos/clip 720p) se reservó para tandas por lotes donde la precisión de movimiento era crítica.
4. **Cero gasto en renders ni tipografía:** el escalado (Real-ESRGAN), el warping curvo (Pillow), el ensamblaje 1080p (FFmpeg) y la exportación 4K (VideoToolbox) corren **100% en local**.
5. **Monetización YPP segura:** **1 sola URL por día** (no subir duplicados «con voz» y «sin voz» que disparen políticas de *Repetitious Content* y dividan horas de reproducción). La arquitectura del canal ya permite añadir pistas de audio adicionales sobre la misma URL en el futuro.
