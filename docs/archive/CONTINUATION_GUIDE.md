# Guía de continuación — Novena de Aguinaldos Didáctica

Actualizada: **2026-12-22** (se añadió la sección 0 y se corrigió la tabla de créditos; el resto describe el estado del 18-dic y se marca donde quedó superado). Documento autocontenido para retomar el proyecto exactamente donde quedó, sin perder contexto ni repetir trabajo ya hecho.

---

## 0. Lo que cambió el 22-dic-2026 (léelo primero)

- **Imágenes pulidas:** La Salve con ilustración propia y texto centrado (D-097, D-098); Gloria de San José con capilla (D-098); Gozo 11 con pastorcito (D-099). Receta para repetirlo en [PIPELINE.md](./PIPELINE.md) («Reemplazar una imagen de libro»).
- **Bucles:** el modo por defecto es ping-pong, pero la lluvia, la caída y las chispas necesitan crossfade; se decide por clip (D-100).
- **Plan de animación total:** [ANIMATION_PLAN.md](./ANIMATION_PLAN.md) y [ANIMATION_STATUS.md](./ANIMATION_STATUS.md). **Reemplaza las Fases 0 a 2 de la sección 4** (piloto con `S1-14`, 4 escenas comunes, complemento de Gemini): ya no son la hoja de ruta. 7 clips de páginas colocados, 57 % del tiempo animado, 89 imágenes pendientes.
- **Galería de revisión:** `output/preview.html` → «Revisión de animaciones» (D-105): aprobar, rehacer, elegir bucle; los 12 gozos incluidos. Lo aprobado se oculta.
- **Flow ahora cuesta 12 créditos por clip** (720p) y su interfaz está en español. Saldo: ≈ 990 de 1 038 (confirmar).
- **Gemini gratis:** 3 clips por día; mañana se prueba el reinicio.
- **Siguen vigentes** las reglas de la sección 2 y la Fase 3 (pulido tipográfico: hoy se hace con Pillow, ver `PENDING_VISUAL_FIXES.md`) y Fase 4. Ningún video se re-renderizó.

## 1. Resumen de los últimos ~30 mensajes (estado del 18-dic) (ya completado y verificado)

### Estructura, ritmo y tiempos oficiales (`21:25` / `1285 s`, 71 planos, `0 errors · 0 warnings`)
- **Bloque 1 — Bienvenida (`35 s`, Opción B, D-058):** recortado de `1:16` a `0:35` para mejor retención y SEO (4 planos: `S1-01` iglesia ancla `4.5 s`, `S1-06` libro del día `11.5 s`, `S1-10` tarjeta *Intención del día* sobre vela `S1-14` `11.5 s`, `S1-11` vela opcional en familia `7.5 s`). Planos antiguos preservados en disco (`skipped` en `s1/story.json`).
- **Títulos y legibilidad TV (D-056, D-058):** `scripts/build_storyboard_view.py` y `scripts/render_full_day.py` usan tarjetas/cintillos de alto contraste dentro de zona segura TV (`10%`, `x=192..1728, y=108..972`).
- **Señal de la Santa Cruz completa (`S3.00a`, `15 s`, D-060):** texto tradicional exacto (*«Por la señal de la Santa Cruz, de nuestros enemigos líbranos, Señor, Dios nuestro. En el nombre del Padre, y del Hijo, y del Espíritu Santo. Amén.»*) en `s3/story.json`, `docs/LIBRETO.md` y audio `assets/common/narration/S3.00a.mp3`.
- **Pase completo de ritmo (D-061, D-063):**
  - `S3.00c` (*Intención por el mundo*): `20.0 s` → **`12.5 s`** (`-7.5 s`; `S3.00c.mp3` dura `9.48 s`).
  - **Glorias (`S3.08`, `S5.14`, `S7.06`):** **`-4.0 s` exactos** por cada ciclo (`14.0 s` → **`10.0 s`**, respuesta `8.0 s` → `4.0 s`; **`-28.0 s` en total**). `S7.09` se desplazó `-12.0 s`.
  - **Gozos (`s6/story.json`, `-134.5 s` en total):**
    - Intro `S6.01`: `17.0 s` → **`13.0 s`** (`-4.0 s`; `S6.01.mp3` dura `8.75 s`, caption `familia` en `9.5 s`).
    - Lectura Gozos 1–11 (`S6.03..S6.23`): **`-3.0 s` cada uno** (`9.6–12.3 s`).
    - Lectura Gozo 12 (`S6.25`): **`-1.5 s`** (`5.7 s`).
    - Los 12 estribillos (`S6.04..S6.26`): **`-8.0 s` exactos** (`26.1 s` → **`18.1 s`**), **conservando las 7 líneas completas** con tiempos reescalados (`0.4, 2.8, 5.3, 7.8, 10.3, 12.8, 15.3 s`; cierre en `16.5 s`, incluido `S6.26`).
  - **Silencio en «Niño Jesús, ven a nuestra casa» (`S7.09`):** cierre *«Terminamos como empezamos…»* adelantado de `28.0 s` → **`14.0 s`** (`36.0 s` → **`22.0 s`**, `s7 total_s = 122.0`).
  - **Misión del día (`s8/story.json`, D-063):** acortada de `72.0 s` → **`47.0 s`** (`-25.0 s`: `S8.01` `6 s`, `S8.02` `6 s`, `S8.03` `16 s`, `S8.04` `12.5 s`, `S8.05` `6.5 s`). En `S8.03` ya **no se leen las 4 misiones**: se reemplazó por una **única narración corta común** para los 9 días en `assets/common/narration/S8.03.mp3` (`6.348 s`, voz **Kevin Andrey**: *«Aquí tienen las cuatro misiones de hoy. Escojan cualquiera de las que están en pantalla y comprométanse a realizarla.»*). Se retiró `"S8.03"` de `DAY_SPECIFIC_NARRATION_IDS` / `DAY_SPECIFIC_IDS`.

### Día 1 y Día 3
- **Día 1 («El Verbo eterno decide hacerse hombre»):** iglesia ancla propia (`Catedral de Sal` en `S1-01`), 6 ilustraciones + 6 páginas 1080p, comidas típicas (`D1-S9-02`, `D1-S9-03`), **`52/52` narraciones**. *(Falta re-renderizar MP4 cuando el productor lo pida para heredar los tiempos `21:25`.)*
- **Día 3 («El Niño Jesús: alma y cuerpo», D-059, D-060):** `days/day_03.json` alineado a la consideración tradicional de 343 palabras, `day_variants["3"]` en `s4`, `s8`, `s9/story.json`, iglesia ancla `co_medellin` (*Catedral Metropolitana de Medellín*), 8 ilustraciones (`4` en `image-generator` + `4` en Gemini web), 6 páginas tipografiadas (`D3-S8-02` plana), comidas (`tamal`, `cuy asado`, `mañoco`), **`52/52` narraciones**.

### Páginas de libro pulidas hoy y escaladas a `1920×1080`
- `assets/storyboard_text/s3/S3-04.png` (*Gracias por el mejor regalo*, limpia y nítida) + `storyboard_text_hd/`.
- `assets/storyboard_text/s7/S7-02_p1.png` (título *Oración al Niño Jesús*; 2 páginas, D-084: la 1 termina en «nuestra miseria», el Niño dormido en el pesebre) + `storyboard_text_hd/`.
- `assets/storyboard_text/s7/S7-02_p2.png` (desde D-084 empieza en «Ayúdanos»; ilustración del Niño despierto bendiciendo, María y José al fondo, sin familia moderna; respaldo de la familia en `S7-02b_familia_bak.png`) + `storyboard_text_hd/`.
- `assets/storyboard_text/s6/S6-10.png` (Gozo 10 de 12 con **letra grande, capitular `¡D` y perspectiva adaptada a la página**, ortografía perfecta) + `storyboard_text_hd/`.
- `assets/storyboard_text/s7/S3-05_gloria.png` (Gloria de `S7.06`, antes min 20:33) reemplazado por la versión más clara `s3/S3-03_gloria.png` (respaldo en `S3-05_gloria_v1_bak.png`).

### Scripts mejorados
- `scripts/book_pages_spec.py` y `scripts/generate_book_pages_chatgpt.py`: soporte multi-referencia (`extra_refs`), limpieza de `#prompt-textarea` (`Meta+a` + `Backspace`) y validación `entered_len >= 40`.
- `scripts/gemini_animate.py`: 3 animaciones/día gratis en Gemini (`Create video`, `10 s`, 720p sin marca de agua).
- `scripts/flow_animate.py`: entrada automática al editor desde `flow.google.com` (`Animate image` / `Create video`) y validación estricta de `Video · Frames · 16:9 · Veo 3.1 - Lite · x1 · Generating will use 10 credits`.
- `scripts/render_full_day.py`: hot-swap de videos animados (`storyboard_video/` y `churches/*.mp4`), badge de iglesia superpuesto sobre video, `--only-blocks` y filtro `DAY_SPECIFIC_NARRATION_IDS = {"S1-06", "S4.01", "S9.05"}`.
- `scripts/build_preview.py` y `scripts/build_storyboard_view.py`: accesos dinámicos a todos los días, reproducción `<video>` y `.church-badge`.

### Visores HTML reconstruidos en `21:25`
- [output/storyboard.html](../output/storyboard.html) (Día 2)
- [output/storyboard_dia1.html](../output/storyboard_dia1.html) (Día 1)
- [output/storyboard_dia3.html](../output/storyboard_dia3.html) (Día 3)

### Animaciones ya listas (3 clips gratis de Gemini, `0` créditos de Flow)
- `assets/common/churches/co_medellin.mp4` (`10.03 s`, Día 3 `0:00`)
- `assets/storyboard_video/s1/S1-11.mp4` (`10.03 s`, vela opcional en familia — común en los 9 días; **no confundir con `S1-14`**, la vela de *Intención del día*, que aún es PNG fijo)
- `assets/storyboard_video/s6/S6-13.mp4` (`10.03 s`, familia cantando el estribillo — **12× por video**)

---

## 2. Reglas operativas obligatorias

1. **Render MP4 solo bajo pedido explícito (D-063):** **no** ejecutar `scripts/render_full_day.py` automáticamente tras ajustes de guion, tiempos, imágenes o audios. Renderizar solo cuando el productor lo pida.
2. **Referencias obligatorias en ChatGPT (D-062):** cuando una escena o página de libro incluya a la familia, **siempre** adjuntar `assets/storyboard/characters/FAMILIA.png` y una escena canónica (p. ej. `assets/storyboard/s7/S7-03.png`) junto a la imagen base. Exigir paleta neutra fiel al original (**sin tinte amarillo/sepia** ni ruanas/sombreros inventados).
3. **Sin gasto extra:** nunca pulsar botones de **Upgrade / Buy / Payment** en Flow, Gemini, ChatGPT o ElevenLabs.
4. **No borrar originales:** conservar siempre las imágenes base en `assets/storyboard/` y los respaldos `*_v1_bak.*`.
5. **No crear `README.md`** (D-013) y dejar siempre `.venv/bin/python scripts/validate.py --sync` en **`0 errors · 0 warnings`**.
6. **Sesiones fijas:** respetar las pestañas/hilos fijos documentados en [SESSIONS.md](./SESSIONS.md).

---

## 3. Estado de cuentas y créditos (al 2026-12-18)

| Herramienta | Estado / Saldo | Notas |
|---|---|---|
| **Google Flow** (`flow.google.com`) | **≈ `990` créditos** (22-dic: 1 038 al empezar el día, menos 48 del piloto; confirmar en la web; plan PLUS) | `Veo 3.1 - Lite` 720p = **`12 créditos/clip`** de 4 s (Omni 360p = `4`). Interfaz en español. `Visible watermarking` apagado. El aviso **«Rights to use this image» («Acepto»)** se acepta una vez; el cuadro de confirmación de costo hay que responderlo o la generación se cancela sin cobro. *(El 18-dic eran 250 créditos a 10 por clip.)* |
| **Gemini web** (`Create video`) | 3 clips gratis/día | 1280×720, 24 fps, `10 s`, sin marca de agua, cámara quieta. Se deshabilita al llegar al 3.º clip del día; el reinicio diario está confirmado (22-dic). |
| **ElevenLabs** (`eleven_v4`) | `~8.8k` créditos visibles (D-069) | 4 voces clonadas; `52 × 9` clips por día grabados según `docs/READING_PLAN.md`. |
| **ChatGPT web** | Activo en hilo fijo (`CHATGPT_URL`) | Solo texto/imágenes (no genera video, Sora cerró en abril 2026). |
| **Suno** | Pendiente decisión estribillo *«¡Ven, ven, ven!»* | Suno bloqueó la letra tradicional por filtro de copyright (D-054). |

---

## 4. Hoja de ruta paso a paso (con comandos listos para ejecutar)

### Paso 0 — Master del Día 3 (`21:25`) COMPLETADO ✅
`output/dia_3_final.mp4` quedó renderizado y verificado (`1.2 GB`, **`1285.900 s` / `21:25`**, `1920×1080`, `30 fps`, H.264 + AAC 48 kHz estéreo, `52/52` narraciones, 9 capítulos YouTube) junto con `output/preview.html` actualizado.

---

### Fase 0 — Piloto en Google Flow *(superada por ANIMATION_PLAN.md; se deja como referencia histórica)*
Probar **`S1-14`** (*vela de Intención del día* — común en los 9 días; **distinta de `S1-11`** que ya está animada) para validar la calidad de `Veo 3.1 - Lite` antes de gastar más créditos:

```bash
REF=assets/storyboard_hd/s1/S1-14.png \
OUT=assets/storyboard_video/s1/S1-14.mp4 \
LOG_KEY=storyboard_video/s1/S1-14 \
PROMPT="Animate this exact Studio Ghibli 2D hand-painted watercolor illustration without changing the composition, colors, or style. The warm candle flame flickers gently, tiny golden sparks float slowly upward, subtle warm candlelight dances across the wooden table and red berries, the blurred nativity manger glows softly in the background, and stars twinkle quietly through the arched window. Very slow gentle camera push-in. Serene, reverent Christmas night atmosphere. NO text, NO letters, NO added objects." \
/Users/kevinandrey/.local/bin/browser-use < scripts/flow_animate.py
```

Al terminar:
1. Revisar con `ffprobe` y extraer un frame intermedio (`ffmpeg -ss 2 -i assets/storyboard_video/s1/S1-14.mp4 -frames:v 1 /tmp/s1_14_mid.jpg`).
2. Reconstruir solo el visor HTML (sin renderizar MP4):
   `.venv/bin/python scripts/build_storyboard_view.py --day 3 --out output/storyboard_dia3.html`
3. Revisar juntos el clip en `output/storyboard_dia3.html`. Si convence la calidad, pasar a Fase 1; si no, ajustar prompt antes de gastar más.

---

### Fase 1 — 4 escenas comunes de alto impacto en Flow (`40` créditos → quedan `200`)
Generar **de 2 en 2**, actualizando solo el visor HTML y revisando cada par antes de continuar:

| Orden | Escena (`assets/storyboard_hd/`) | Salida (`assets/storyboard_video/`) | Qué animar |
|---|---|---|---|
| 1 | `s7/S7-01.png` | `s7/S7-01.mp4` | Niño Jesús en el pesebre, halo dorado, parpadeo de velas y faroles, María y José respirando suavemente. |
| 2 | `s1/S1-03.png` | `s1/S1-03.mp4` | Vapor saliendo del chocolate caliente, llama de vela y farol, estrellas/luces del pueblo por la ventana. |
| 3 | `s9/S9-01.png` | `s9/S9-01.mp4` | Familia canónica aplaudiendo y cantando con el perrito moviendo su cola corta; luces del pesebre parpadeando. |
| 4 | `s5/S5-01.png` *(o `s3/S3-01.png`)* | `s5/S5-01.mp4` *(o `s3/S3-01.mp4`)* | En `S5-01`: dejar la página izquierda **completamente quieta y en blanco**; animar solo la vela, estrellas de la ventana y respiración suave de María. |

*(Conservar siempre el mismo comando `scripts/flow_animate.py` con `REF`, `OUT`, `LOG_KEY` y `PROMPT`.)*

---

### Fase 2 — Complemento gratuito diario en Gemini (`0` créditos de Flow)
Cada día que se reinicie la cuota gratuita de Gemini (`Create video`, **3 clips/día gratis**), usar `scripts/gemini_animate.py` para:
1. **Iglesias ancla** de los demás días (`co_zipaquira`, `co_las_lajas`, etc. en `assets/common/churches_hd/` → `assets/common/churches/*.mp4`).
2. **Escenas comunes secundarias** (`S1-05`, `S1-12`, `S7-03`).

Así los `200` créditos restantes de Flow rinden para toda la serie de 9 días.

---

### Fase 3 — 4 páginas comunes de pulido tipográfico restantes
Ver detalles en [PENDING_VISUAL_FIXES.md](./PENDING_VISUAL_FIXES.md). Pendientes: `s4/S4-04_p1.png`, `s4/S4-02_p1.png`, `s1/S1-06.png`, `s4/S4-06.png`:

```bash
FORCE=1 ONLY="s4/S4-04_p1.png,s4/S4-02_p1.png,s1/S1-06.png,s4/S4-06.png" \
  /Users/kevinandrey/.local/bin/browser-use < scripts/generate_book_pages_chatgpt.py
.venv/bin/python scripts/upscale.py --target text
```

---

### Fase 4 — Cierre de serie (estribillo, voces, Días 4–9 y renders)
1. Decidir alternativa para el estribillo *«¡Ven, ven, ven!»* (Suno instrumental de 20 s vs. letra propia vs. coro grabado en casa).
2. ~~Clonar Paula Vanessa~~ Hecho (D-069). Escuchar los clips sin «Oh» y los primeros de Paula; `scripts/reading_plan.py --verify` valida el plan.
3. Alinear `days/day_04.json`..`day_09.json` a `days/consideraciones_tradicionales.json`, generar sus activos por día y páginas tipografiadas (`typeset_day_book_pages.py --day N`).
4. **Solo cuando el productor lo pida**, renderizar cada día con:
   ```bash
   .venv/bin/python scripts/render_full_day.py --day N
   .venv/bin/python scripts/build_preview.py
   ```

---

## 5. Documentos relacionados

- [STATUS.md](./STATUS.md) — estado actual por área
- [STRUCTURE.md](./STRUCTURE.md) — tabla de bloques y tiempos sincronizada por `validate.py --sync`
- [DECISION_LOG.md](./DECISION_LOG.md) — historial completo (`D-001`..`D-106`)
- [ANIMATION_PLAN.md](./ANIMATION_PLAN.md) y [ANIMATION_STATUS.md](./ANIMATION_STATUS.md) — plan, presupuesto y estado de la animación
- [PENDING_VISUAL_FIXES.md](./PENDING_VISUAL_FIXES.md) — cola de 4 páginas + reglas visuales y `extra_refs`
- [PIPELINE.md](./PIPELINE.md) — scripts y rutas canónicas
- [SESSIONS.md](./SESSIONS.md) — hilos y pestañas fijas de Gemini, ChatGPT, ElevenLabs y Flow
