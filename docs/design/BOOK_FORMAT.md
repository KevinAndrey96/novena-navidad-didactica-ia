# El libro ilustrado y tarjetas en pantalla (sistema visual)

La lectura guiada ocurre dentro de un **libro infantil ilustrado** abierto sobre la mesa (página izquierda con texto nativo y página derecha ilustrada), combinado con escenas de la familia, tarjetas editoriales fuera del libro para dinámicas (*Intención del día*, *¿Quién lee hoy?*) y distintivos en zona segura de TV.

## Cómo se construye cada doble página

1. **Fondo base con libro limpio (IA):** Gemini / ChatGPT genera el keyframe con la página izquierda en blanco (solo papel crema y borde floral) y la ilustración a la derecha (`assets/storyboard/` → `assets/storyboard_hd/`).
2. **Texto impreso en papel** *(hasta D-074 con IA; hoy lo dibuja `typeset_*_pages.py` con Pillow sobre la ilustración limpia, y la IA nunca escribe texto)*: sobre esa imagen base, `scripts/generate_book_pages_gemini.py` y `scripts/generate_book_pages_chatgpt.py` (con especificación única en `scripts/book_pages_spec.py`) imprimen el texto español con aspecto de tipografía clásica sobre papel crema, capitulares ornamentales, curvatura de lomo y **congruencia de perspectiva 3/4** en libros inclinados.
   - Salida cruda: `assets/storyboard_text/`
   - Copias escaladas a `1920×1080`: `assets/storyboard_text_hd/` (`scripts/upscale.py --target text`)
   - Control de calidad: verificación visual palabra por palabra en español (tildes, `¡`, `¿`) para garantizar **0 errores ortográficos**.
3. **Respaldo programático (Pillow):** `scripts/render_overlays.py` y `assets/common/book/layout.json` dibujan overlays de UI o texto de reserva cuando ffmpeg no dispone de `drawtext`/`subtitles`.

## Reglas tipográficas y responsoriales

- **Límite por bloque en `story.json`:** entradas `libro` ≤ 55 palabras para validación automática (salvo Avemaría) y textos consolidados para evitar cambios de página innecesarios (Consideración del Día 2 en 3 páginas con ilustración distinta en cada una).
- **Oraciones responsoriales (Avemaría, Padre Nuestro completo, Glorias):**
  - Párrafo superior en tinta marrón oscura (`#3b2a1a`) con letra capitular.
  - Espacio en blanco + divisor horizontal ornamental.
  - Subtítulo *«Responde la familia:»* en terracota cursiva y respuesta en marrón burdeos (`#6b2919`) para diferenciar al instante qué lee la familia.
  - Cierre con `· Amén. ·` centrado abajo (también aplicado en *Oración a San José*).
- **Gozos (`S6-01`..`S6-12`):** primera letra capitular ornamental (`¡` seguido de inicial capitular cuando inicia con exclamación).

## Tarjetas fuera del libro y badges sin solapamiento (TV safe ≥ 10 %)

- **HUD superior izquierdo (`#hud`):** `DÍA N • BLOQUE` (p. ej., `ORACIÓN A LA VIRGEN MARÍA` y `ORACIÓN A SAN JOSÉ` por separado).
- **Tarjetas de reflexión (`kind: "reflexion"` → `#reflectcard`):** tarjetas oscuras translúcidas con borde dorado usadas en *Intención del día* (sobre vela `S1-14`) y *¿Quién lee hoy?* (acoplada a la izquierda junto al medallón dorado en `S2-03`).
- **Contadores de repetición (`#repbadge`):** `Avemaría · 1/3..3/3` y `Gloria · 1/3..3/3` ubicados en la **esquina inferior derecha** (mismo estilo editorial que las iglesias ancla).
- **Indicador de turno (`#turncue`):** píldora terracota *«Ahora responde la familia»* ubicada debajo de la página izquierda, sin tapar el texto ni chocar con el HUD.
- **Subtítulos negros (`#subs`):** ocultos por defecto en el visor para no ensuciar la lectura sobre el libro.

## Archivos relacionados

- `scripts/book_pages_spec.py` — textos y prompts compartidos (con regla de perspectiva 3/4)
- `scripts/generate_book_pages_gemini.py` / `scripts/generate_book_pages_chatgpt.py` — tipografía nativa en páginas del libro
- `scripts/build_storyboard_view.py` — compilador del visor interactivo `output/storyboard.html`
- `scripts/render_counter_frames.py` — generador de los 50 fotogramas y MP4 del contador 1–50
- `assets/common/book/layout.json` y `scripts/render_overlays.py` — overlays PNG 1080p para ensamblaje

## Animación del libro (D-100 a D-105)

- Se anima la **ilustración limpia** (página izquierda en blanco y quieta); después `composite_page_clips.py` (o `composite_gozo_videos.py`) pega encima la página tipografiada. Así el texto siempre queda nítido y sin errores.
- El clip se repite en bucle durante toda la lectura. Ping-pong por defecto; crossfade para movimiento de un solo sentido (lluvia, caída). Reglas completas en [PIPELINE.md](./PIPELINE.md).
- Para cambiar una ilustración que ya tiene clip hay que regenerar el clip (el anterior muestra la imagen vieja).
- Los clips se revisan en `output/galeria_animaciones.html`.
