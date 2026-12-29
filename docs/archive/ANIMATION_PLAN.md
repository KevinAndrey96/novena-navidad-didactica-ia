# Plan de animación total (todas las imágenes de los 9 días)

Creado: 2026-12-22. Meta: que **cada plano de la novena tenga movimiento**, revisado por el productor y ya colocado en los 9 videos finales. Estado al 22-dic-2026: la infraestructura está lista, hay 7 clips de páginas colocados (3 de Gemini, 4 de Flow) y se han gastado **48 créditos de Flow** con este plan (piloto D-104). Los números exactos están en [ANIMATION_STATUS.md](./ANIMATION_STATUS.md).


## 0. Presupuesto real, estrategia elegida y avance (actualizado 2026-12-22)

Saldo de Flow: **1 038 créditos**. El plan a 720p (≈1 164) no alcanza. Costos y datos medidos:

| Motor | Costo | Calidad / límite |
|---|---|---|
| Flow Veo 3.1 Lite 720p | **12 créditos** por clip de 4 s | 720p, cámara quieta, la mejor opción para libros con texto |
| Flow Omni 360p | **4 créditos** por clip de 4 s (Día 9) | Se ve más suave en 1080p |
| Gemini «Create video» | **0 créditos** | **1280×720, 24 fps, 10 s.** Cámara quieta (verificado: escala 1,000 y desplazamiento 0 contra la imagen original). Límite de **3 clips por día** (plan Plus) |

**Estrategia elegida por el productor: Gemini primero.**

| Grupo | Motor | Imágenes pendientes | Créditos Flow |
|---|---|---|---|
| A. Comunes a los 9 días | Gemini gratis, 10 s, 3 por día | 21 de 24 | 0 |
| B. Consideración del día (5 por día) | Flow 720p | 45 | 540 |
| C. Misión y cierre | Flow 360p | 27 | 108 |
| Reserva para rehacer | | | ≈390 |

### Avance (cuenta real en `docs/ANIMATION_STATUS.md`)
- **Tanda piloto de Flow (D-104):** 4 consideraciones a 720p (`D5-S4-04`, `D3-S4-02`, `D4-S4-05`, `D1-S4-05`), 48 créditos. Compuestas y revisadas técnicamente; falta tu aprobación y medir la repetición del bucle en páginas largas.
- **Hoy, 3 clips de Gemini** (el cupo del día): Ave María (76 s por día), La Salve (45 s) y Oración a la Virgen (42 s). **Con solo esos 3 el tiempo animado de la novena pasó de 42 % a 55 %.**
- **Tanda grande (D-108):** 37 consideraciones a 720p, 444 créditos, con las plantillas `STILL_FIGURES`, color estándar y control automático. Saldo estimado ≈ 546.
- **Estado actual: 87 clips de páginas colocados (99,9 % del tiempo animado; quedan 9 escenas de comidas de 4 s cada una), 53 aprobados (D-111). Las 7 de D-112 ya están animadas. Quedan las 9 escenas de comidas (4 s cada una, 0,4 % del tiempo). Las 7 de D-112 ya están animadas. Flow principal: 18 créditos tras la tanda. Flow: 102 créditos.** Lección de D-111: movimiento claramente visible, crossfade para lo que avanza en un sentido y ping-pong solo para lo que oscila (de 130; 34 ya tenían clip por otra vía).
- **Dónde se aprueban:** `output/preview.html` → «Revisión de animaciones» (o `output/galeria_animaciones.html`). Muestra los clips de páginas y los 12 gozos en bucle. Aprobar oculta el clip; Rehacer admite nota; el selector «Bucle» pide ping-pong o crossfade; «Exportar revisión» da el texto que se pega en el chat o se pasa a `animation_manifest.py apply` (D-105).
- Revisión técnica hecha: página izquierda totalmente quieta (diferencia 0,01), movimiento visible a la derecha, sin texto dibujado por la IA, mismo libro. **Falta la aprobación del productor** (estado «colocado», no «aprobado»).
- **Confirmado (D-109):** el límite de Gemini se reinicia cada día. Se animaron `S3-03_gloria` (que también sirve a `S3-05_gloria`), `S3-03` y `S3-05`: 5 páginas con 3 generaciones.
- Cada día: `.venv/bin/python scripts/animate_pages_gemini.py --max 3` (toma las siguientes comunes del manifiesto, de más a menos tiempo en pantalla; falta escribir su prompt de movimiento en el manifiesto) → `scripts/composite_page_clips.py --ids ...` → `scripts/animation_manifest.py status`.

### Etapa 0 (infraestructura): qué está hecho
- [x] **Resolver por día / por página** (D-103): el render busca `assets/storyboard_video/pages/<nombre de la imagen>.mp4` antes que por `img_id`. Necesario porque el `img_id` se repite (La Salve y la Oración a la Virgen son ambas `S5-01`; `S4-02` está en los 9 días).
- [x] **Manifiesto** `assets/animation_manifest.json` (130 imágenes con tipo, grupo, días, s/día, imagen base limpia, motor, prompt, bucle, aprobado) y **estado** `docs/ANIMATION_STATUS.md` (`scripts/animation_manifest.py build|status`).
- [x] **Gemini por lotes** `scripts/animate_pages_gemini.py` (se detiene al llegar al límite) y **compositor general** `scripts/composite_page_clips.py` (texto nítido a la izquierda, bucle por clip).
- [x] Base limpia de las 6 páginas de libro encontrada y registrada, y animadas (D-112).
- [x] **Galería de revisión** `output/galeria_animaciones.html` (`scripts/build_animation_gallery.py`), incrustada en `output/preview.html` como «Revisión de animaciones»: video en bucle, Aprobar / Rehacer con nota, selector de bucle y «Exportar revisión». El texto exportado se aplica con `scripts/animation_manifest.py apply` (D-105).
- [x] Lanzador por lotes de Flow con tope de créditos (`scripts/animate_pages_flow.py`, solo `flow720`; `flow360` pendiente de conectar al modo 360p).
- [ ] Falta la auditoría de los 54 clips que ya existían con el modo A/B de bucle.

## 1. Punto de partida (medido con `render_full_day.load_blocks`)

- 9 días × ≈19,6 min = **621 planos**. Hoy **42 %** del tiempo tiene clip animado (8,2 de 19,6 min por día).
- Ya animado: Bienvenida (portadas + iglesias), los 12 Gozos (216 de 225 planos del bloque 6) y 9 planos del bloque 7.
- Al empezar el día quedaban **97 imágenes estáticas** (zoom lento de ffmpeg); tras los 3 clips de Gemini quedaron **93** y tras los 4 de Flow del piloto **89** (las tablas de abajo son las del punto de partida):

| Grupo | Imágenes | Qué es | Se reutiliza | Tiempo estático por día | Créditos (12 c/u) |
|---|---|---|---|---|---|
| **A. Comunes** | 24 | Oraciones del bloque 3, 5, 7, 8, 9 (Salve, Gloria, Padre Nuestro, Ave María, San José, Niño Jesús, escenas de la familia, cielo con estrella) | **×9 días** | ≈8,7 min | 288 |
| **B. Consideración del día** (bloque 4) | 45 (5 por día) | Páginas propias de cada día (`D{N}-S4-0x`) | 1 día | ≈2,4 min | 540 |
| **C. Misión y cierre** (bloques 8 y 9) | 28 (≈3 por día) | `D{N}-S8-02`, `D{N}-S9-02`, comidas, etc. | 1 día | ≈0,5 min | 336 |
| **Total** | **97** | | | ≈11,6 min | **1 164** (+ ≈30 % repeticiones ≈ 1 500) |

Después del grupo A el tiempo animado pasa de **42 % a ≈86 %**, con solo 24 clips. Por eso va primero.

Tipos de imagen (cambian el procedimiento):
- **Escena a pantalla completa** (familia, pesebre, cielo, tarjetas): el clip de Flow se usa tal cual. Riesgo: que cambien las caras de la familia o el perrito.
- **Libro con texto** (todas las páginas de `storyboard_text_hd` y `book_pages_hd`): Flow anima el libro limpio (página izquierda en blanco) y `composite_*` pega encima la página tipografiada. La IA nunca dibuja texto.

## 2. Hallazgos técnicos que hay que resolver antes de generar

1. **El render busca el clip por `img_id`, sin el día.** Las páginas propias de un día comparten id entre días (`S4-02`, `S8-02`, `S9-02`…). Con la regla actual, el clip del Día 3 se vería también en los Días 1 y 2. Hay que resolver primero por nombre de archivo de la imagen (`D3-S4-02.mp4` en `assets/storyboard_video/d3/`) y luego por `img_id` (comunes).
2. **Páginas largas repiten el bucle.** Un clip de 4 s queda en ≈7,9 s con ping-pong. El Ave María dura 76 s (≈10 vueltas) y las páginas de consideración 41–49 s. Opciones a probar en el piloto: (a) clip de 8 s si Flow lo permite y el costo es razonable, (b) dos clips distintos de la misma imagen (A/B) alternados con disolvencia, (c) Gemini 10 s cuando se levante su límite.
3. **Bucle por clip, no global.** Ping-pong o crossfade según el clip (D-100). La galería de revisión muestra los dos y el productor elige.
4. Flow ya funciona en español (`flow_animate.py` bilingüe). Hay que registrar el saldo de créditos antes de cada tanda.

## 3. Etapas

### Etapa 0 · Infraestructura (0 créditos): hecha, con tres pendientes
Se hizo con otros nombres que el borrador inicial. Equivalencias:

| Borrador | Real |
|---|---|
| `animate_manifest.json` | `assets/animation_manifest.json` (`animation_manifest.py build|status|apply`) |
| `animate_batch.py` | `animate_pages_gemini.py` y `animate_pages_flow.py` (tope de créditos, se detienen al fallar o al límite diario) |
| `composite_book_clips.py` | `composite_page_clips.py` (+ `composite_gozo_videos.py`, `composite_cover_videos.py`) |
| Galería de revisión | `build_animation_gallery.py` → `output/galeria_animaciones.html` |
| Resolver por día | `render_full_day.resolve_page_video` (D-103) |

Pendientes de esta etapa: base limpia de 6 páginas de libro, conectar Flow 360p (`flow360`) y la auditoría de los 54 clips que ya existían con el modo A/B de bucle (gratis). Catálogo de prompts: plantilla `BOOK_PROMPT` en `animate_pages_gemini.py` más el campo `prompt` del manifiesto; movimientos permitidos (respirar, llamas, brillos, telas y pasto que se mecen, luz suave) y prohibidos (lluvia, nieve, caídas, chispas que suben, agua que corre, giro de cámara, cambios de cara).

### Etapa 1 · Piloto de 4 clips (≈48 créditos) — hecho de otra forma (D-104)
Se ejecutó como una tanda de 4 consideraciones a 720p (`D5-S4-04`, `D3-S4-02`, `D4-S4-05`, `D1-S4-05`) más 3 páginas comunes con Gemini. El texto de abajo es el diseño original; lo que sigue pendiente de él es medir 4 s vs 8 s vs A/B en páginas largas y probar una escena con la familia.
Uno de cada tipo: página de libro corta (Gloria), página de libro larga (Ave María), escena con familia (S3-01), escena de paisaje con estrella (S1-04). Sirve para fijar plantillas de prompt, decidir 4 s vs 8 s vs A/B, medir tasa de rehacer y confirmar el costo real. **Puerta:** el productor aprueba el look.

### Etapa 2 · Grupo A, comunes (24 clips, ≈288 créditos + repeticiones)
En tandas de 6, por orden de tiempo en pantalla: Ave María (76 s), Salve (45), S5-01 (42), San José (34), S3-03 / Gloria / Gloria 7 / Niño Jesús (≈30), y el resto. Cada tanda: generar → composición → galería → aprobar. Al terminar, **los 9 días suben a ≈86 %** sin gastar nada más.

### Etapa 3 · Día 1 completo, de punta a punta (≈8 clips, ≈100 créditos)
Grupo B y C del Día 1 → render real `dia_1_final.mp4` con todo animado → el productor lo ve entero. Es la prueba del resultado final: transiciones, ritmo, bucles largos, audio. Aquí se corrige el proceso antes de repetirlo ocho veces.

### Etapa 4 · Días 2 a 9 (≈8 clips por día, ≈100 créditos por día)
De 2 en 2 o 3 en 3 días. Cada día: generar B y C → composición → galería → aprobar → render. Orden sugerido: 2, 3, 4 · 5, 6, 7 · 8, 9.

### Etapa 5 · Render final y control de calidad
- Re-render de los 9 días (incluye D-072…D-074 y las animaciones).
- Revisión por video: saltos de bucle, fotogramas negros, caras de la familia y perrito, texto dibujado por la IA, HUD «DÍA N • BLOQUE», márgenes de TV (≥10 %), audio (−14 LUFS voz, música −20…−25 dB).
- `scripts/validate.py`, `preview.html` y visores reconstruidos.

### Etapa 6 · Publicación (fuera de este plan)
Miniaturas, capítulos, Content ID, YouTube. Ver `docs/YOUTUBE_PUBLISHING.md`.

## 4. Criterios de revisión (cada clip)
1. La composición, los colores y el estilo no cambian respecto a la imagen.
2. La página izquierda del libro queda quieta y en blanco (el texto lo pone el compositor).
3. Sin texto dibujado, sin objetos ni personajes nuevos.
4. Familia fija (`docs/CHARACTERS.md`): ojos verdes de mamá y niño, papá sin barba, caniche con cola en bolita; sin deformaciones. Si todos cierran los ojos, el perrito también.
5. Sin movimiento de un solo sentido a menos que se use crossfade (lluvia, caída, chispas).
6. El bucle no se nota (se mira justo el punto de vuelta, en los dos modos).
7. Movimiento sutil y reverente; nada de cámara que se mueva.

**Regla de rehacer:** hasta 2 repeticiones por imagen. Si falla, vuelve el zoom lento de ffmpeg para esa imagen, anotado como pendiente. Así nada bloquea el render.

## 5. Presupuesto y control
- Costo medido: **12 créditos por clip de 4 s** (Veo 3.1 Lite en Flow, 720p). Gastado con este plan: 48 (piloto D-104). El historial de clips anteriores está en `assets/generation_log.json`.
- Total: ≈1 164 para las 97 imágenes (≈1 500 con repeticiones). Cada tanda declara su tope antes de empezar y se detiene si el saldo no alcanza.
- El saldo de Flow no aparece en la página de inicio: 1 038 al empezar el 22-dic y ≈ 990 estimado tras el piloto. Confirmarlo en la web antes de cada tanda y anotarlo aquí.
- Aparte: ElevenLabs sigue sin saldo para las consideraciones de los Días 1–3 y 5–9 (`docs/STATUS.md`). No frena la animación, pero el video «final de verdad» necesita esas voces; después de grabarlas se corre `retime_readings.py` y se re-renderiza.

## 6. Riesgos
| Riesgo | Mitigación |
|---|---|
| La IA cambia caras o el perrito | Prompt corto de movimiento mínimo, revisión por fotograma, rehacer, fallback a zoom |
| Bucles largos repetitivos | Piloto 8 s / A-B; Gemini 10 s si se libera |
| El clip de un día aparece en otro día | Etapa 0, resolver por nombre de archivo |
| Interfaz de Flow cambia otra vez | Scripts con textos en español e inglés y captura de pantalla al fallar |
| Saldo insuficiente a mitad de tanda | Tope por tanda, parada limpia y reanudación |
| Fantasmas del crossfade | Se elige por clip en la galería; por defecto ping-pong |

## 7. Orden recomendado
Etapa 0 → Etapa 1 (piloto) → Etapa 2 (A) → Etapa 3 (Día 1 completo) → Etapa 4 (Días 2–9) → Etapa 5.

## 8. Cómo revisar y aprobar (flujo de cada tanda)

1. Generar (`animate_pages_gemini.py` o `animate_pages_flow.py`) y componer (`composite_page_clips.py --ids ...`).
2. `animation_manifest.py status` → `docs/ANIMATION_STATUS.md`; `build_animation_gallery.py` y `build_preview.py`.
3. El productor abre la galería, aprueba o rehace y pulsa «Exportar revisión». Formato del texto: `APROBAR: id1, id2`, `REHACER:` con líneas `id | nota`, `BUCLE:` con líneas `id = crossfade`. Los gozos usan ids `gozo_S6-NN`.
4. `animation_manifest.py apply < export.txt` guarda `approved`, `notes` y `loop` (los gozos en `assets/gozo_review.json`).
5. Los clips a rehacer se regeneran (máximo 2 repeticiones, sección 4); los de cambio de bucle se vuelven a componer con `--loop`.
6. Solo cuando el productor lo pida se re-renderiza el día (D-063).
