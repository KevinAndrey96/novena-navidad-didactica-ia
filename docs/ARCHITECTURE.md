# Arquitectura del sistema (`ARCHITECTURE.md`)

Documentación técnica completa del pipeline de producción audiovisual **Novena de Aguinaldos 4K** — diseñado como un sistema **declarativo, reproducible y *browser-first*** que convierte datos JSON estructurados en **9 videos 4K UHD** con animaciones IA, voces clonadas, música original, tipografía curva de libro y publicación automatizada en YouTube.

---

## 1. Vista general de alto nivel

```mermaid
flowchart TD
    subgraph SSoT["1. Fuente única de verdad (JSON en Git)"]
        SB["storyboard.json"]
        DAYS["days/day_01..09.json"]
        CONS["days/consideraciones_tradicionales.json"]
        RP["days/reading_plan.json"]
        STORY["assets/storyboard/s1..s9/story.json"]
        PROMPTS["assets/storyboard/s1..s9/prompts.json"]
        COMMON["assets/common/*.json<br/>(churches, misiones, comidas)"]
        MAN["assets/animation_manifest.json"]
    end

    subgraph GEN["2. Orquestación IA (browser-use + CDP)"]
        IMG["Gemini Nano Banana + ChatGPT<br/>(keyframes 16:9 limpios)"]
        VID["Gemini Create video (gratis/día)<br/>+ Google Flow Veo 3.1 Lite 720p"]
        TTS["ElevenLabs v4<br/>(4 voces familiares + caché SHA-256)"]
        MUS["Suno AI<br/>(beds instrumentales originales)"]
    end

    subgraph COMP["3. Procesamiento local (Python + Pillow + Real-ESRGAN)"]
        UP["upscale.py<br/>(Real-ESRGAN → 1920×1080)"]
        WARP["page_warp.py + typeset_*.py<br/>(homografía 3/4 + modo multiply)"]
        CC["composite_*.py<br/>(texto nítido sobre video + pingpong/crossfade)"]
        BADGE["label_churches.py<br/>(badge TV Safe ≥10%)"]
    end

    subgraph RENDER["4. Renderizado y QA (FFmpeg + Apple Silicon)"]
        VAL["validate.py --sync<br/>(0 errors · 0 warnings)"]
        R1080["render_full_day.py<br/>(1080p 30fps · ducking · 8 capítulos)"]
        R4K["export_youtube_4k.py<br/>(3840×2160 HEVC hevc_videotoolbox)"]
        QA["build_preview.py + galerías HTML"]
    end

    subgraph PUB["5. Distribución YouTube / Smart TV"]
        PKG["build_youtube_package.py<br/>(publish.json, .srt, thumbnails)"]
        YT["youtube_upload_studio.py +<br/>youtube_polish_and_subs.py"]
        LIVE["9/9 Videos Públicos 4K<br/>Playlist PLdapk0_TyBXw"]
    end

    SSoT --> GEN
    SSoT --> COMP
    GEN --> UP
    UP --> WARP
    UP --> BADGE
    WARP --> CC
    VID --> CC
    CC --> R1080
    TTS --> R1080
    MUS --> R1080
    BADGE --> R1080
    VAL --> R1080
    R1080 --> R4K
    SSoT --> QA
    R4K --> PKG
    PKG --> YT
    YT --> LIVE
```

---

## 2. Principios de diseño

1. **Separación estricta entre *Datos*, *Assets* y *Motor*:** ningún texto, tiempo ni prompt vive quemado dentro del renderizador. Todo se declara en JSON y se compila hacia los MP4 y visores HTML.
2. **Arquitectura *Common vs. Per-Day*:** ~80% de los activos (oraciones fijas, los 12 gozos, los 12 estribillos musicales, las camas instrumentales, el sorteo del lector 1–50) se generan **una sola vez**. Por día solo cambia el título/enunciado, la iglesia ancla, la consideración tradicional (3 páginas), las misiones, los platos típicos y las escenas propias.
3. **Orquestación *Browser-First* sin API keys obligatorias:** los proveedores creativos (Gemini, ChatGPT, Google Flow, ElevenLabs, Suno) se automatizan vía `browser-use` + Chrome DevTools Protocol (CDP) sobre sesiones web autenticadas locales.
4. **Idempotencia mediante caché SHA-256:** los clips de audio y medios se registran localmente en `assets/generation_log.json` (gitignored). Si el hash `sha256(voice_id|model|text)` ya existe en disco, se reutiliza sin volver a consumir créditos.
5. **Validación antes de renderizar:** `scripts/validate.py --sync` actúa como *compilador/linter* del guion, verificando continuidad temporal, límites de palabras por página, solapamientos de voz y sincronía de capítulos.
6. **TV-First & Evergreen:** todo se diseña para **16:9**, **zona segura ≥ 10%**, tipografía grande legible desde el sofá y **sin años** en títulos, miniaturas ni descripciones.

---

## 3. Modelo de datos y Fuente Única de Verdad (SSoT)

```
novena-navidad-didactica/
├── README.md                        ← Portada del portafolio e índice SEO
├── AGENTS.md                        ← Autocontexto completo para personas e IAs
├── CONTRIBUTING.md                  ← Guía de contribución y convenciones
├── LICENSE                          ← MIT (código/docs) + nota sobre audio/video
├── requirements.txt                 ← Dependencias Python (Pillow, NumPy, SciPy)
├── .env.example                     ← Plantilla de configuración local
├── storyboard.json                  ← Configuración global + índice 9 días (auto-sync)
├── pipeline.audio.json              ← Proveedores de voz/música y referencias ${ENV}
├── pipeline.browser.json            ← Contratos de generación visual por navegador
├── days/
│   ├── day_01.json … day_09.json    ← Contenido específico por día (título, resumen, iglesia, pregunta)
│   ├── consideraciones_tradicionales.json ← Texto canónico verificado de las 9 consideraciones
│   └── reading_plan.json            ← Matriz de reparto y rotación de las 4 voces
├── scripts/
│   ├── README.md                    ← Índice de los 48 scripts activos por capa
│   ├── *.py                         ← Pipeline activo (validación, UI, tipografía, animación, render, YT)
│   └── legacy/                      ← 11 scripts históricos reemplazados
├── docs/
│   ├── INDEX.md                     ← Índice maestro de toda la documentación
│   ├── ARCHITECTURE.md              ← Este documento
│   ├── HOW_IT_WAS_MADE.md           ← Caso de estudio completo e historial de retos
│   ├── VOICES_AND_AUDIO.md          ← Referencia exhaustiva de voces, música y mezcla
│   ├── PIPELINE.md                  ← Guía operativa del pipeline v1.0
│   ├── STATUS.md                    ← Estado actual v1.0 LIVE (cero pendientes)
│   ├── STRUCTURE.md                 ← Run-of-show (sincronizado por validate.py --sync)
│   ├── ANIMATION_STATUS.md          ← Cobertura animada (sincronizado por animation_manifest.py)
│   ├── YOUTUBE_PUBLISHING.md        ← Estrategia SEO/YPP y URLs en vivo
│   ├── SOURCE_OF_TRUTH.md           ← Mapa de propiedad de datos
│   ├── ROADMAP.md                   ← Evolución futura v2.0
│   ├── DECISION_LOG.md              ← Registro histórico D-001 … D-119
│   ├── media/                       ← Imágenes showcase ligeras para GitHub
│   ├── design/                      ← 12 especificaciones creativas y culturales
│   └── archive/                     ← 8 bitácoras cerradas de producción
├── assets/
│   ├── animation_manifest.json      ← Inventario de planos animados, motor, prompt y bucle
│   ├── gozo_review.json             ← Aprobaciones y notas de revisión de gozos
│   ├── storyboard/s1..s9/
│   │   ├── story.json               ← Planos, tiempos, captions, speaker y day_variants
│   │   └── prompts.json             ← Prompts visuales canónicos por plano
│   ├── common/
│   │   ├── churches.json            ← 9 iglesias ancla (CO + EC/VE) y rotación diaria
│   │   ├── comidas_tipicas.json     ← 16 platos tradicionales (3 por día en el compartir)
│   │   ├── misiones_del_dia.json    ← 36 misiones activas (4/día) + reserva
│   │   ├── gozos.srt                ← Subtítulos base de referencia
│   │   └── book/layout.json         ← Coordenadas calibradas del libro abierto
│   └── youtube/
│       ├── publish.json             ← Metadatos SEO, capítulos reales y comentarios fijados
│       ├── uploaded_state.json      ← IDs publicados, claims, subtítulos, end screens, pins
│       ├── UPLOAD_GUIDE.md          ← Guía copiar/pegar por día
│       ├── thumbnails/dia_1..9.jpg  ← Miniaturas 1280×720 (200–225 KB)
│       └── subtitles/dia_1..9.srt   ← Subtítulos sincronizados (258–279 cues/día)
└── output/                          ← Artefactos locales generados (gitignored)
```

---

## 4. Estructura de los 8 bloques activos por video

El bloque `s2` (*Lector al azar*) se diseñó inicialmente en v0.9 (`16 s` con contador MP4 `1–50`), y posteriormente se marcó con `omit_from_day: true` en el master v1.0 para optimizar la retención inicial en YouTube y Smart TV. Los **8 bloques activos** actuales son:

1. **Bienvenida e intención del día (`s1`)** — Iglesia ancla en `0:00`, portada ilustrada del día, tarjeta *Intención del día* sobre vela y momento opcional de encender la vela en familia.
2. **Oración para todos los días (`s3`)** — Señal de la Santa Cruz, La Salve completa, intención por el mundo, oración tradicional y 3 Glorias responsoriales.
3. **Consideración del Día N (`s4`)** — Única lectura narrativa larga que cambia por día (3 páginas de libro con texto tradicional verificado) + reflexión final narrada (`S4.07_2`).
4. **Oración a la Virgen y a San José (`s5`)** — Oración a la Virgen María, 3 Avemarías, Oración a San José, Padre Nuestro, Avemaría y Gloria.
5. **Gozos (`s6`)** — Los 12 gozos completos con voz rotada entre los 4 hablantes, intercalados con **12 escenas únicas** de la familia tocando instrumentos navideños y karaoke `¡Ven, ven, ven!` quemado en pantalla.
6. **Oración al Niño Jesús (`s7`)** — Oración tradicional en 2 páginas, 3 Glorias (con imagen única de coro angelical) y peticiones finales.
7. **Misión del día (`s8`)** — Las 4 misiones específicas del día en una sola página ilustrada; una sola narración invita a escoger una al azar y comprometerse.
8. **Compartir y cierre (`s9`)** — Despedida, ambientación con 3 comidas típicas de fondo por día y cierre musical (`outro_novena_finale.mp3` en Día 9).

Duración exacta y capítulos sincronizados en [`STRUCTURE.md`](./STRUCTURE.md) (`validate.py --sync`).

---

## 5. Capas técnicas clave

### A. Motor de tipografía curva en libro (`page_warp.py` + `typeset_*.py`)
Los modelos de imagen IA suelen cometer erratas o deformar palabras en español dentro de ilustraciones de libros abiertos en perspectiva 3/4. Para lograr **0 erratas tipográficas**, la arquitectura separa arte y texto:
1. La IA genera **solo el libro con página izquierda en blanco** y la escena ilustrada a la derecha.
2. `typeset_common_pages.py` / `typeset_day_book_pages.py` renderizan el texto en **Georgia / Georgia Bold** con capitulares ornamentales sobre un lienzo plano de alta resolución.
3. `page_warp.py` aplica una **transformación homográfica / deformación de curvatura suave** ajustada al trapecio real de la página izquierda y la fusiona con la textura del papel en modo **`multiply`** (preservando fibras, sombras del lomo y bordes florales).

### B. Composición de animación sin texto deformado (`composite_page_clips.py`)
1. La animación en Gemini / Google Flow se ejecuta **siempre sobre la ilustración limpia** (sin texto).
2. `composite_page_clips.py` superpone la página tipografiada nítida encima del video animado y construye un bucle continuo sin cortes bruscos:
   - **`pingpong`** (ida y vuelta suave) para respiración, velas, miradas y movimientos orgánicos.
   - **`crossfade`** (fundido cruzado) para lluvia, humo, vapor o chispas que no deben invertirse.
3. En `render_full_day.py`, si existe un `.mp4` en `assets/storyboard_video/pages/`, **tiene prioridad automática** sobre su `.png` estático.

### C. Escalado con Real-ESRGAN (`upscale.py`)
Las imágenes generadas en navegador (`~1344×756` o `~1672×941`) se escalan localmente con `realesrgan-ncnn-vulkan` (`tools/realesrgan/`, modelo anime/ilustración) a **`1920×1080`**, preservando líneas de acuarela y bordes nítidos antes de componer o animar.

### D. Renderizador principal FFmpeg (`render_full_day.py`)
Dado que la build de `ffmpeg` en Homebrew macOS **no incluye `libfreetype` (`drawtext`) ni `libass` (`subtitles`)**, todos los textos dinámicos (HUD superior `DÍA N • BLOQUE`, tarjetas de intención, badges de iglesia, contadores `Avemaría 1/3` y karaoke de los gozos) se dibujan con **Pillow** en PNG RGBA y se superponen con `overlay`.
- Audio: narraciones normalizadas a **`−14 LUFS`**; cama musical alternada (`bed_recogimiento.mp3` + `bed_recogimiento_b.mp3` con crossfade de `2 s`) mezclada a **`−20…−25 dB`** bajo voz mediante ducking.
- Salida: `1920×1080`, `30 fps`, H.264 + AAC `48 kHz` estéreo, con metadatos FFMETADATA de los **8 capítulos YouTube**.

### E. Exportación 4K UHD en Apple Silicon (`export_youtube_4k.py`)
Para desbloquear los códecs superiores de YouTube (**VP9 / AV1**) y nitidez en Smart TV:
- Escalado **`lanczos`** a **`3840×2160`**.
- Micro-enfoque sutil **`unsharp=3:3:0.35:3:3:0.0`** (sin halo).
- Codificación por hardware **`hevc_videotoolbox -q:v 62 -tag:v hvc1 -allow_sw 1`**.
- **`-c:a copy`** (cero pérdida/recodificación de audio) y **`-movflags +faststart`** (reproducción inmediata en streaming).
- Resultado: `~2.00–2.10 GB` por video de ~20 minutos (`18.38 GB` totales para los 9 días).

### F. Validación automática (`validate.py --sync`)
Verifica de forma estricta:
- Sintaxis JSON válida en todos los archivos de datos.
- Planos contiguos (`shot[i].end_s == shot[i+1].start_s`) y `total_s` exacto.
- Cobertura exacta de `parts` sobre `shots` e IDs únicos.
- Límite de palabras por página (`≤ 55`, con excepción documentada `S7.02: 80` en D-080).
- Velocidad de lectura (`≤ 3.2` palabras/s).
- Solapamiento de audios reales (`margen ≥ 0.3 s` contra el siguiente clip o fin de bloque).
- Sincronización automática de `storyboard.json` y la tabla de [`STRUCTURE.md`](./STRUCTURE.md).

---

## 6. Orquestación segura de YouTube Studio

Los scripts `youtube_upload_studio.py` y `youtube_polish_and_subs.py` automatizan la publicación en lote usando `browser-use` + CDP:
- **Una pestaña limpia por día** (evita diálogos `beforeunload` y *throttling* de pestañas duplicadas en Chrome).
- **Inyección de archivo por `objectId` (`DOM.setFileInputFiles`)** acotada al modal de carga (`ytcp-uploads-file-picker, ytcp-uploads-dialog`) para evitar colisiones con inputs ocultos de la tabla.
- **Publicación segura con gate de Content ID:** todos los videos se suben como `Unlisted`, se confirman **`0` reclamos (`—`)**, se configuran metadatos SEO/YPP (`No Made for Kids`, `Altered content: No`, `Español (Latinoamérica)`, `Education`, subtítulos `.srt`), y solo después se pasan a `Public`.
- **Ordenamiento canónico de playlist:** se cambia `Default video order` en Studio a `Date published (oldest)` para asegurar el orden `Día 1 → Día 9` en todos los dispositivos.
- **Pantallas finales encadenadas:** uso de `Import from video → Día 1` en los Días 2–8, cambiando el elemento de video mediante clic JS en el icono de lápiz (`#choose-video yt-icon`) para evitar clics fantasma en el selector.
