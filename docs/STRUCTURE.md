# Estructura del video (orden de cada día)

Un video por día (Día 1 … Día 9), siempre con el mismo orden. Contenido **evergreen** (sin año).

Lo reutilizable vive en `assets/common/`. Por día cambian la **consideración** (con su pregunta), las **4 misiones** y el **cierre** narrado. El Día 9 tiene un cierre especial (ver abajo).

La duración es libre: no hay mínimo ni máximo. Se mide y se ajusta mirando cómo se siente el video (decisión D-047).

## Orden de emisión (run of show)

El orden coincide con el de las fuentes consultadas (ver [LIBRETO.md](./LIBRETO.md), sección «Validación del orden»): señal de la cruz → oración para todos los días → consideración → Virgen → San José → gozos → Niño Jesús → invocación final → villancicos.

<!-- AUTO:RUNSHOW -->
Duración actual del Día 2: **19:54** (suma de los planos; se actualiza con `validate.py --sync`).

| # | Bloque | Duración | Capítulo YouTube | Planos |
|---|--------|----------|------------------|--------|
| 1 | Bienvenida | 0:33 | `00:00` | 4 |
| 2 | Lector al azar | quitado | — | — |
| 3 | Oración para todos los días | 2:40 | `00:33` | 8 |
| 4 | Consideración del día | 2:42 | `03:14` | 6 |
| 5 | Oración a la Virgen y a San José | 3:14 | `05:56` | 10 |
| 6 | Gozos | 7:47 | `09:10` | 25 |
| 7 | Oración al Niño Jesús | 1:48 | `16:57` | 4 |
| 8 | Misión del día | 0:37 | `18:46` | 5 |
| 9 | Compartir y cierre | 0:30 | `19:23` | 6 |
<!-- /AUTO:RUNSHOW -->

| # | Bloque | Origen | Qué hace la familia |
|---|--------|--------|----------------------|
| 1 | **Bienvenida** (montaje, libro del día, tarjeta *Intención del día* sobre vela `S1-14`, vela opcional) | común + **día** | Cada quien dedica la novena de hoy con fe; opcionalmente encienden una vela en familia |
| 2 | **Lector al azar** (1 escena única de `16 s`, sin libro) | común | Los números 1–50 corren desde el inicio (`lector_azar_counter.mp4`); pausan el video y lee quien eligió el más cercano |
| 3 | **Oración para todos los días** (Cruz, La Salve, intención por el mundo, oración y 3 Glorias) | común | Rezan La Salve juntos, acompañan la oración y responden *«Como era en un principio…»* (`Gloria · 1/3..3/3`) |
| 4 | **Consideración del Día N** (título en 3 niveles, 3 páginas con ilustración propia c/u y reflexión) | **día** | Lee la persona sorteada y conversan ~30 s sobre la pregunta para reflexionar (sin villancico intermedio) |
| 5 | **Oración a la Virgen y a San José** (HUDs separados) | común | Voluntarios colocan las figuras en el pesebre; responden 3 Avemarías (`1/3..3/3`), Padre Nuestro completo, Avemaría y Gloria |
| 6 | **Gozos** (12 gozos con letra capitular y estribillo completo en `S6-13`) | común | Empieza una persona al azar; al terminar cada gozo cantan el estribillo completo y pasan el libro |
| 7 | **Oración al Niño Jesús** (2 páginas, 3 Glorias y peticiones) | común | Petición breve ante el pesebre y respuesta a los Glorias |
| 8 | **Misión del día** | común + **día** (4 opciones) | Las 4 misiones en una página; cada quien escoge una al azar (compartida o guardada) |
| 9 | **Compartir y cierre** (sin villancico desde D-082: platos típicos del día → familia compartiendo → hasta mañana → gracias → pantalla final) | común + cierre del **día** | Buñuelos, natilla y chocolate (`S1-03`) en *«Compartamos en familia»*, mesa con platos del día (`S9-02`), villancico y avance del día siguiente |

## Decisiones por bloque

- **Bloque 1 (`0:35`):** 4 planos (Opción B, D-058: iglesia ancla → libro del día → intención centrada sobre vela → vela opcional). Abre en `S1-01` (`0:00`) con la **iglesia ancla de cada día** (Día 1: *Catedral de Sal*, Día 2: *Villa de Leyva*… vía `churches.json`, D-056); `S1-03` de buñuelos y natilla pasa exclusivamente al compartir final en el Bloque 9; *Intención del día* sale del libro como tarjeta editorial centrada sobre `S1-14`.
- **Bloque 2 (`0:16`):** una sola escena sin libro (`S2-03`), números 1–50 corriendo desde `t=0` y archivo MP4 listo para YouTube (`assets/common/lector_azar_counter.mp4`).
- **Bloque 3 (`3:16`):** inicia con Señal de la Santa Cruz completa (*«Por la señal de la Santa Cruz…»*), La Salve completa e intención general por el mundo (D-051, `12.5 s`); sin silencio tras la oración (D-054).
- **Bloque 4 (`3:19`):** apertura con tarjeta en 3 niveles (`Día N` + título + resumen); lectura tradicional en 3 páginas con ilustración distinta (`S4-02`, `S4-04`, `S4-03`); sin villancico intermedio (D-053).
- **Bloque 6 (`8:05`):** arranca directo con el Gozo 1 (sin *¡Ven, ven, ven!* introductorio); los 12 estribillos usan la escena de la familia cantando (`S6-13`), con duración reducida un 10% por gozo (`485.9 s`).
- **Bloque 9, Día 9:** foto familiar sobre el fondo festivo `S9-09` (ya generado en `assets/storyboard_hd/s9/S9-09.png`).

## Versiones de audio (misma imagen, distinto sonido)

Cada día se publica en dos versiones con el mismo video y distinto audio:

| Versión | Título | Qué se oye |
|---------|--------|------------|
| **Lee la familia** (se hace primero) | `Novena de Aguinaldos | Día N — {título} (Lee la familia)` | Música, pausas con indicador visual y texto en el libro. La voz solo guía (bienvenida, transiciones, misión). |
| **Con voz** (después) | `Novena de Aguinaldos | Día N — {título} (Con voz)` | Una voz también lee las oraciones, la consideración y los gozos; la familia solo responde y canta. |

Se empieza con «Lee la familia» para no saturar ElevenLabs. En el storyboard, las líneas `lector` se leen en voz alta solo en «Con voz». Más adelante se probará subir ambas como pistas de audio de un mismo video.

## Detalle del bloque 6: Gozos

Primero **una lectura** del gozo (el lector). Luego **todos cantan** el estribillo original (Suno):

```text
¡Ven, ven, ven!
Ven a nuestras almas, Jesús
¡Ven, ven, ven, ven!
Ven a nuestras almas, Jesús
¡Ven, ven a nuestras almas!
No tardes tanto, no tardes tanto
Jesús, ven, ven, ven, ven
```

`gozos.srt` es una plantilla; hay que re-sincronizarla cuando exista el audio real del estribillo.

## Qué cambia por día

- `days/day_NN.json`: título, enunciado, resumen de una frase, pregunta familiar y cierre.
- `days/consideraciones_tradicionales.json`: texto de la consideración de los 9 días.
- `assets/common/misiones_del_dia.json`: 4 misiones por día, sorteo dentro del día.
- `assets/common/churches.json` y `comidas_tipicas.json`: iglesia y alimentos del día (fondo sutil).

## Archivos de escena

| Bloque | Video |
|--------|-------|
| 1 | `escena_01a`, `01b`, `01d` en `common/`; `01c` en `dia_N/` (se unen en el ensamblaje) |
| 2 | `assets/common/escena_02_lector_azar.mp4` |
| 3 | `assets/common/escena_03_oracion.mp4` |
| 4 | `assets/dia_N/escena_04_consideracion.mp4` |
| 5 | `assets/common/escena_05_virgen_jose.mp4` |
| 6 | `assets/common/escena_06_gozos.mp4` |
| 7 | `assets/common/escena_07_nino.mp4` |
| 8 | `assets/common/escena_08_mision.mp4` (+ overlay de misiones del día) |
| 9 | `assets/common/escena_09_villancico.mp4` |

Narraciones: `narration_NN_*.mp3`. Comunes: `narration_01_bienvenida`, `narration_01_intencion`, `gozos_estribillo` (canto Suno), `narration_09_compartir`. Por día, en `assets/dia_N/`: `narration_01_enunciado`, `narration_04_consideracion` y `narration_09_cierre`.

## HUD por bloque

`DÍA N • BIENVENIDA`, `LECTOR AL AZAR`, `ORACIÓN`, `CONSIDERACIÓN`, `VIRGEN Y SAN JOSÉ`, `GOZOS`, `NIÑO JESÚS`, `MISIÓN DEL DÍA`, `VILLANCICO Y COMPARTIR`.

## Playlist YouTube

Nombre: **Novena de Aguinaldos**. Orden Día 1 → Día 9. Títulos evergreen: `Novena de Aguinaldos | Día N — {título}`.
