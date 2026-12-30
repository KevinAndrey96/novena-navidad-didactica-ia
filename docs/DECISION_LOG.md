# Log de decisiones

Registro de decisiones de producto y técnica. Formato: **fecha · decisión · por qué · implica**.

---

## D-001 · 2026-12-17 · Novena evergreen (no amarrada a un año)

**Decisión:** El contenido es para **todos los años**. No usar “Novena 2026”, ni fechas de calendario en títulos, thumbnails, intros ni descripciones.

**Por qué:** Una novena didáctica se reutiliza cada Adviento/Navidad; amarrarla a un año obliga a regenerar o reeditar copy.

**Implica:**
- Hacer: “Novena Navideña Didáctica — Día 3”, “Para ver en familia cada año”.
- No hacer: “Edición 2026”, countdowns a una fecha concreta del año, “este diciembre 2026”.

---

## D-002 · 2026-12-17 · Formato TV: 16:9 estricto, 1080p (o 4K), 24/30 fps

**Decisión:** Salida horizontal **16:9**. Target principal **1920×1080 @ 30 fps**. Permitido **3840×2160 @ 24 o 30 fps** si se genera master 4K.

**Por qué:** Smart TV y YouTube TV esperan landscape; vertical desperdicia pantalla.

**Implica:**
- Hacer: prompts y renders en 16:9; normalizar en ffmpeg a 1920×1080 (o 4K).
- No hacer: 9:16, 1:1, “stories”, letterbox raro sin pad consciente.

Detalle: [TV_FORMAT.md](./TV_FORMAT.md)

---

## D-003 · 2026-12-17 · Title Safe ≥ 10% por borde

**Decisión:** Textos, gozos y UI didáctica a **≥ 10%** del borde (aprox. 192 px horizontal y 108 px vertical en 1080p).

**Por qué:** Overscan de TV + controles de YouTube al pausar tapan bordes inferiores.

**Implica:**
- Hacere: `MarginV` / cajas de texto dentro del rectángulo seguro.
- No hacer: subtítulos pegados al borde inferior o títulos a full-bleed.

---

## D-004 · 2026-12-17 · Tipografía gigante TV + contraste forzado

**Decisión:** Texto on-screen mínimo **55–65 px** en 1080p; sans-serif gruesa; contorno oscuro o caja semitransparente.

**Por qué:** Lectura desde el sofá; fondos animados brillantes matan texto fino.

**Implica:**
- Hacer: ASS/SRT con estilo forzado; karaoke legible.
- No hacer: tipografía elegante fina, <40 px, sin outline.

---

## D-005 · 2026-12-17 · Gozos hardsub karaoke (no CC de YouTube)

**Decisión:** Quemar letra de gozos **en el video** (hardcoded), estilo karaoke (estrofa activa resaltada). **No** depender de subtítulos CC de YouTube para gozos.

**Por qué:** En Smart TV mucha gente no activa CC; el control remoto es fricción.

**Implica:**
- Hacer: `ffmpeg subtitles=` / ASS karaoke en ensamblaje.
- No hacer: subir solo `.srt` como track blando para la parte pedagógica de gozos.

---

## D-006 · 2026-12-17 · Capítulos YouTube con timestamps fijos en descripción

**Decisión:** Cada video incluye capítulos en descripción desde `00:00` con la estructura didáctica completa (intro → … → villancico).

**Por qué:** YouTube en Smart TV navega bien por capítulos.

**Implica:** Ajustar duraciones reales al exportar y **actualizar timestamps** si el corte cambia. Ver [STRUCTURE.md](./STRUCTURE.md) y [YOUTUBE_PUBLISHING.md](./YOUTUBE_PUBLISHING.md).

---

## D-007 · 2026-12-17 · Playlist única de 9 días

**Decisión:** Publicar playlist **“Novena Navideña Didáctica”** (Día 1 → Día 9).

**Por qué:** En TV es más fácil abrir una playlist que buscar 9 videos sueltos.

**Implica:** Un video por día, títulos consistentes, orden fijo.

---

## D-008 · 2026-12-17 · Common vs per-day (ahorro de generación)

**Decisión:** Generar **una vez** lo común (oración fija, oraciones a Virgen/José/Niño, gozos, villancico visual/música). Por día solo **consideración / oración del día** (+ cierre narrado).

**Por qué:** Nano Banana / Omni Flash / Zuno / ElevenLabs cuestan tiempo y cuota; regenerar 9× lo mismo es desperdicio.

**Implica:**
- Hacer: `assets/common/` + `days/day_NN.json` + `assets/dia_N/escena` del día.
- No hacer: regenerar gozos o villancico base por cada día sin cambio creativo.

---

## D-009 · 2026-12-17 · Generación creativa solo por navegador

**Decisión:** Gemini (Nano Banana → Omni Flash), ElevenLabs y Zuno se usan con **sesión abierta en el browser**. No API obligatoria.

**Por qué:** Pedido explícito del productor; reutiliza cuotas de cuenta personal.

**Implica:** Playwright / operador humano en tabs; `.env` sin keys requeridas; `generation_log.json` para no repetir pagos.

---

## D-010 · 2026-12-17 · Flujo visual: keyframe primero, luego animar

**Decisión:** 1) Nano Banana → PNG keyframe. 2) Aprobar. 3) Omni Flash con esa imagen de referencia → MP4.

**Por qué:** Control creativo y menos clips fallidos.

**Implica:** Nunca animar desde texto si el keyframe aún no está aprobado.

---

## D-011 · 2026-12-17 · Ensamblaje con ffmpeg + ducking

**Decisión:** `scripts/assemble_day.sh` concatena, quema gozos, mezcla narración + villancico con **sidechain ducking** y loudnorm.

**Por qué:** Remotion es opcional; ffmpeg ya está en máquina y es reproducible.

**Implica:** Preferir bash/ffmpeg hasta que exista proyecto Remotion formal.

---

## D-012 · 2026-12-17 · Estructura didáctica ampliada (7 bloques) — reemplazada por D-029

**Decisión:** Timeline canónica por video:

1. Introducción / Bienvenida  
2. Oración para todos los días  
3. Consideración del Día X *(única parte narrativa principal que cambia)*  
4. Oración a la Virgen / San José  
5. Gozos (letra en pantalla)  
6. Oración al Niño Jesús  
7. Villancico final  

**Por qué:** Coincide con la novena tradicional y con capítulos TV-friendly.

**Implica:** Ampliar `composition.order` y assets common; el día solo aporta el bloque 3 (+ cierre).

---

## D-013 · 2026-12-17 · Documentación en `docs/` (no README.md)

**Decisión:** Documentación amplia vive en `docs/`. No añadir `README.MD` por convención del productor.

**Por qué:** Regla de proyecto del usuario.

**Implica:** Entrada: `docs/INDEX.md`.

---

## D-014 · 2026-12-17 · Audio de sala: voz −14 LUFS, música −20…−25 dB

**Decisión:** Narración normalizada ≈ **−14 LUFS**; música de fondo bajo oraciones/consideraciones entre **−20 y −25 dB** respecto a la voz, con ducking.

**Por qué:** Se reza en sala con gente hablando; la música no debe competir.

**Implica:** Actualizar `assemble_day.sh` y checklist de QA de audio. Ver [AUDIO.md](./AUDIO.md).

---

## D-015 · 2026-12-17 · Pausas 1–2 s + indicador visual en respuestas

**Decisión:** En Padre Nuestro, Ave María, Gloria, estribillos de gozos, etc.: **1–2 s** de respiro entre frases + barra/indicador “responde la familia”.

**Por qué:** Producto didáctico para coro/familia, no solo para escuchar.

**Implica:** Modelar `response_cues` en storyboard/días; no atropellar el ritmo.

---

## D-016 · 2026-12-17 · Villancicos originales vía Zuno

**Decisión:** Villancicos y beds se generan en **Zuno online** como obras **propias** (inspiradas en el espíritu tradicional, no rip de originales).

**Por qué:** Evitar Content ID y anuncios a mitad en Smart TV.

**Implica:** No usar tracks comerciales conocidos; guardar prompts en log.

---

## D-017 · 2026-12-17 · YouTube: No Made for Kids

**Decisión:** Al subir, responder **No, no es contenido creado para niños** (audiencia general familiar).

**Por qué:** Made for Kids limita funciones, playlists e interacción en TV.

**Implica:** Checklist obligatoria en [YOUTUBE_PUBLISHING.md](./YOUTUBE_PUBLISHING.md).

---

## D-018 · 2026-12-17 · Revisar Content ID antes de temporada (16 dic)

**Decisión:** Antes de publicar/usar en temporada de novena (inicio tradicional **16 de diciembre**), verificar ausencia de reclamos Content ID que inserten mid-rolls.

**Por qué:** Los reclamos meten anuncios a mitad y rompen el rezo en Smart TV.

**Implica:** Visibilidad Público/Unlisted según plan; audio original Zuno; QA pre-temporada. La fecha es operativa, no branding de año.

---

## D-019 · 2026-12-17 · Público desde el día uno + camino a monetizar

**Decisión:** Videos en **Público**. El canal puede tener poca audiencia hoy; la apuesta es calidad definitiva y monetización futura.

**Por qué:** Unlisted limita descubrimiento en TV/búsqueda. Público + playlist de 9 días es el producto.

**Implica:** No MFK, audio original, retención didáctica, QA de nitidez. Ver [QUALITY_MANIFESTO.md](./QUALITY_MANIFESTO.md).

---

## D-020 · 2026-12-17 · Barra “novena definitiva”

**Decisión:** Competir corrigiendo lo típico: pixelación, mala didáctica, canciones flojas/con reclamo, tipografía ilegible. No publicar un día que falle el checklist de calidad.

**Por qué:** Muchas novenas “no son cheveres”; esta debe ser la versión de referencia.

**Implica:** Manifiesto de calidad obligatorio antes de upload.

---

## D-021 · 2026-12-17 · HUD de estado fijo (DÍA N • BLOQUE)

**Decisión:** En cada bloque, quemar arriba-izquierda un estado pequeño y limpio: `DÍA 1 • CONSIDERACIÓN`, `DÍA 1 • GOZOS`, etc., dentro del title safe.

**Por qué:** Quien se distrae o llega tarde sabe en qué van sin pausar ni preguntar.

**Implica:** `scripts/assemble_day.sh` aplica `drawtext` en todos los clips. No tapar gozos/karaoke (HUD arriba, letra abajo).

---

## D-022 · 2026-12-17 · Tradición andina; producto Colombia first

**Decisión:** Reconocer origen quiteño y uso en CO/EC/VE (+ diáspora), pero adaptar el producto **principalmente al público colombiano** (textos, gozos, tono).

**Por qué:** El arraigo más masivo/festivo está en Colombia; Ecuador comparte formato; YouTube también sirve diáspora.

**Implica:** Copy evergreen sin negar hermandad andina; intro puede mencionar origen sin alargar. Ver [CULTURE_AND_AUDIENCE.md](./CULTURE_AND_AUDIENCE.md).

---

## D-023 · 2026-12-17 · Animaciones de iglesias representativas

**Decisión:** Intercalar animaciones de iglesias hermosas de Colombia (Monserrate, Villa de Leyva, Santa Marta, Medellín, Bucaramanga, Cali/Ermita, Las Lajas, etc.) más **Basílica del Voto Nacional (Quito)** y **Catedral Metropolitana de Caracas**.

**Por qué:** Identidad territorial, belleza, lazo andino; evita monotonía del pesebre solo.

**Implica:** Catálogo `assets/common/churches.json`; 1 ancla fuerte por bloque; mismo pipeline Nano Banana → Omni Flash. Ver [CHURCHES.md](./CHURCHES.md).

---

## D-024 · 2026-12-17 · Una sola sesión Gemini y una sola ChatGPT

**Decisión:** Toda la generación visual/copy del proyecto usa **un** hilo Gemini (`…/<SET_IN_ENV>`) y **un** hilo ChatGPT (creado con context pack). Prohibido abrir chat nuevo por prompt.

**Por qué:** Mantener contexto de estilo, iglesias y tono.

**Implica:** [SESSIONS.md](./SESSIONS.md); `GEMINI_URL` / `CHATGPT_URL` en `.env`.

---

## D-025 · 2026-12-17 · Duración 15–25 min por día

**Decisión:** Cada video día puede durar **15–25 minutos** (calidad y pausas familiares > compactar).

**Por qué:** Espacio para didáctica, lector al azar, iglesias y respuestas en sala.

**Implica:** Recalcular capítulos YouTube al exportar; no rellenar con paja.

---

## D-026 · 2026-12-17 · Didáctica de participación familiar

**Decisión:** Incluir mecánicas de sala: lector al azar, turnos, misión del día, acciones con el pesebre/vela.

**Por qué:** Diferenciarse de novenas pasivas; motivar compartir en familia frente al TV.

**Implica:** [FAMILY_DIDACTICS.md](./FAMILY_DIDACTICS.md); cues on-screen + pausas.

---

## D-027 · 2026-12-17 · Misión del día = banco grande + elección al azar

**Decisión:** Mantener un banco amplio de misiones; al cierre el público/familia **elige una al azar** (no misión fija por día).

**Por qué:** Más participación, más rewatch, cada hogar personaliza sin rehacer el master.

**Implica:** `assets/common/misiones_del_dia.json`; en video: ruleta/sorteo o “cierren los ojos y digan un número”.

---

## D-028 · 2026-12-17 · Misiones por día: máx. 4, sorteo dentro del día

**Decisión:** Las misiones se reparten por día (Día 1 enganche, Día 9 Navidad), **máximo 4 por día**, sorteo al azar solo entre las de ese día. 36 asignadas + 5 en reserva. Descartadas por el productor: ids 3, 14, 16, 32, 37, 40, 45, 47, 48. La misión 50 queda como “foto de toda la familia junto con el pesebre familiar” (Día 9).

**Por qué:** Más de 4 opciones cansan al final de 15–25 min en TV; el sorteo corto es claro (“número del 1 al 4”).

**Implica:** Fuente única `assets/common/misiones_del_dia.json` (v3). Sin misiones repetidas entre días. Cambios = mover desde `reserva`.

---

## D-029 · 2026-12-17 · Orden de cada día (9 bloques; total actualizado en D-030)

**Decisión:** Orden fijo: 1 Bienvenida · 2 Lector al azar · 3 Oración para todos los días · 4 Consideración · 5 Virgen / San José · 6 Gozos · 7 Niño Jesús · 8 Misión del día · 9 Villancico final.

Elegido por el productor:
- Sorteo del lector **antes** de la oración para todos los días.
- Gozos **después** de Virgen/José y antes del Niño Jesús.
- Cierre: **misión y luego villancico**.

**Por qué:** El lector queda listo desde el inicio; el villancico deja un cierre festivo; la misión no queda enterrada al final.

**Implica:** Reemplaza la estructura de 7 bloques (D-012). Escenas renumeradas 01–09, `assemble_day.sh` y pipelines alineados, capítulos de YouTube recalculados. Ver [STRUCTURE.md](./STRUCTURE.md). Pendiente: cotejar el orden de oraciones con el libreto oficial.

---

## D-030 · 2026-12-17 · Bienvenida con intención, día resumido, 9 iglesias, gozos "Ven, ven, ven", compartir

**Decisiones del productor:**
- **Bienvenida:** animación de introducción neutra. **No** se nombra Colombia ni se usan banderas. Incluye la **intención del día** (dedicar la novena a algo o alguien, con fe, 9 días) y la **vela en familia**.
- **Enunciado del día + resumen en una frase** de qué pasó ese día, al inicio de cada video (`resumen_una_frase`).
- **Iglesia del día:** fondo **sutil**, no protagonista. Lista de **9 iglesias** con rotación fija; **Monserrate** es la principal (Día 9) y se incluye **Zipaquirá** (Día 1). Bucaramanga sale a reserva por ser la menos representativa (elegida por el asistente, a pedido del productor).
- **Gozos:** primero una lectura, luego todos cantan el estribillo "Ven, ven, ven…", generado con Zuno (original).
- **Cierre:** invitar a **compartir un alimento** u otro detalle en familia.

**Implica:** bienvenida 2:00, villancico y compartir 2:30, total ≈ 22:45. Capítulos recalculados. `assemble_day.sh` superpone tarjeta del día e intención. Nuevos assets: `narration_01_intencion`, `narration_01_enunciado` (por día), `gozos_estribillo`, `narration_09_compartir`. Pendiente: re-sincronizar `gozos.srt` con el audio real de Zuno y cotejar los textos de los gozos con el libreto oficial.

---

## D-031 · 2026-12-17 · El libro ilustrado y apertura cielo → casa → libro

**Decisión del productor:**
- La apertura es un **montaje de lugares y tradiciones navideñas**; al terminar, la cámara **baja desde el cielo a la casa de una familia** que reza la novena y se acerca hasta quedar **sobre el libro abierto**.
- Todo el video ocurre **dentro de un libro infantil ilustrado**: **página izquierda con el texto** (fuente bonita y legible), **página derecha con imágenes animadas** de lo que pasa. Se **pasa de página** al cambiar de escena.

**Decisiones técnicas:**
- **El texto lo dibujamos nosotros, no la IA** (la IA deletrea mal). La IA genera libro con página izquierda en blanco y la derecha ilustrada.
- Este `ffmpeg` (Homebrew 8.1) **no trae `drawtext` ni `subtitles`**. Por eso **todo el texto** (HUD, páginas, misiones, karaoke) se renderiza como PNG con Pillow (`scripts/render_overlays.py`, `.venv`) y se superpone con `overlay`. Esto reemplaza lo dicho en D-021 (HUD con `drawtext`) y en el hardsub con `subtitles=`.
- **Máximo 45 palabras por página**, 56 px cuerpo / 64 px título (Georgia Bold). El render falla si el texto no cabe.
- **Bloque 1 se parte en 4 clips:** 01a montaje, 01b cielo→casa→libro, 01c libro del día (por día), 01d intención. Total 2:00.
- **Control de costos:** imagen fija con `zoompan` por defecto y Omni Flash solo en páginas clave.
- **Giro de página v1** dentro del clip generado; **v2** con HTML/CSS 3D o Remotion (a decidir después).

**Pendiente:** calibrar `assets/common/book/layout.json` con el último fotograma de 01b; definir las dobles páginas (`spreads`) de cada bloque; alinear la duración de cada narración con su bloque (hoy se unen en secuencia).

---

## D-032 · 2026-12-17 · Estilo visual tipo Ghibli y prompts constantes

**Decisión del productor:** estética de fondos pintados a mano (gouache y acuarela), línea marrón oscuro, paleta nostálgica con luz dorada, personajes expresivos y sencillos, objetos cotidianos con vida, y animación lenta con movimiento ambiental (principio de Ma).

**Implica:**
- Prompts constantes en `storyboard.json` → `project.visual_style` y en `style_suffix_*`. Se pegan a todas las escenas.
- Versión **sin el nombre del estudio** como respaldo, porque los generadores pueden bloquear ese nombre. Se describe por rasgos.
- Detalle en [VISUAL_STYLE.md](./VISUAL_STYLE.md).

**Estado:** documentado. Sin generación todavía.

---

## D-033 · 2026-12-17 · Comidas típicas en el momento del compartir

**Decisión del productor:** los platos típicos aparecen cuando se anuncia **la hora del compartir** (bloque 9), no en otro momento.

**Implica:** catálogo en `assets/common/comidas_tipicas.json` y [COMIDAS_TIPICAS.md](./COMIDAS_TIPICAS.md). Pendiente: cuántos platos por día.

---

## D-034 · 2026-12-17 · Selección de comidas en el compartir: 3 por día

**Decisión del productor:** mostrar 3 platos al azar en el compartir, pero con un azar controlado: primero uno conocido y luego otros menos conocidos.

**Implica:**
- Slot 1 conocido, slot 2 regional, slot 3 regional o vecino (hornado el Día 7, hallaca el Día 8).
- Tabla fija en `comidas_tipicas.json` → `seleccion.por_dia`, elegida una vez para que el video sea reproducible.
- Los 16 platos aparecen al menos una vez en los 9 días.

---

## D-035 · 2026-12-17 · Gozos completos con animación propia

**Decisión del productor:** los 12 gozos se leen y se cantan como en la tradición. Cada gozo tiene su propia animación para entender de qué habla.

**Implica:** bloque 6 pasa a ~6 min (total ≈ 24 min, dentro de 15–25). Son 12 escenas propias (costo alto). El `gozos.srt` de prueba se reemplaza por los 12 gozos de [LIBRETO.md](./LIBRETO.md).

---

## D-036 · 2026-12-17 · Producción por secciones con storyboard previo

**Decisión del productor:** no se genera el video de punta a punta. Se trabaja por secciones, con storyboard aprobado antes de cualquier generación. El plan básico de Gemini y ChatGPT limita la cuota.

**Implica:** máximo 8 s por clip de Omni Flash; cada sección se aprueba antes de pasar a la siguiente. Storyboard en [STORYBOARD.md](./STORYBOARD.md). Pendiente: decidir entre Omni Flash en todo, mixto (recomendado) o still con ffmpeg; y confirmar cuota diaria.

---

## D-037 · 2026-12-17 · Video solo con Gemini Omni Flash; ChatGPT sin video; cuota medida

**Hallazgo:** ChatGPT Go no genera video. Sora cerró (app en abril de 2026, API en septiembre de 2026). Gemini Plus (Omni Flash en el navegador) es la única vía de clips.

**Hallazgo 2:** Google no publica cuántos videos da Plus. El límite es por cómputo, se renueva cada 5 horas hasta un tope semanal, y el video consume lo más. Clips de 3 a 10 s en Plus.

**Decisión del productor:** usar Omni Flash en el navegador para todos los clips, sin apurarnos. Se mide la cuota con la primera generación antes de planear secciones.

**Implica:** [SESSIONS.md](./SESSIONS.md) define a ChatGPT solo para texto y prompts. [STATUS.md](./STATUS.md) (antes PLAN_PRODUCCION) incluye el paso de medición de cuota. El ritmo lo marca la cuota, no el calendario.

---

## Cómo añadir una decisión nueva

1. Siguiente ID `D-0xx`
2. Fecha ISO
3. Decisión en una frase
4. Por qué
5. Implica (hacer / no hacer)
6. Si cambia pipeline: actualizar también `PIPELINE.md` y `.cursor/rules/novena-video.mdc`

## D-038 · 2026-12-17 · Storyboard visual por imágenes y control del navegador

**Decisión del productor:** antes de animar, se generan imágenes fijas por sección para ver cómo se vería. La plaza del montaje lleva un árbol de navidad (no un pesebre), para no repetir el plano S1-02. El avance se ve en `output/preview.html`.

**Cómo:** `scripts/gemini_generate.py` (corre con `browser-use`) envía el prompt de cada plano a la conversación fija de Gemini, espera la imagen y la guarda en `assets/storyboard/<sección>/<ID>.png`. Solo usa la pestaña de Gemini; si no está abierta, la abre. Los prompts viven en `assets/storyboard/<sección>/prompts.json` (se versionan; las imágenes no).

**Implica:** las imágenes del storyboard son de revisión (1344×756). Los keyframes finales se descargarán en tamaño completo tras la aprobación. Los planos con la familia esperan a la ficha fija de personajes.

## D-039 · 2026-12-17 · Storyboard detallado de los 9 bloques y duraciones reales

**Decisión del productor:** todos los bloques se storyboardean tan detallados como la bienvenida (plano por plano), aunque se reutilice la misma imagen.

**Cómo:** `assets/storyboard/s1..s9/story.json` define partes, planos, tiempos, movimiento, sonido y subtítulos; `scripts/build_storyboard_view.py` los junta en `output/storyboard.html` (animática completa con letra mínima verificada).

**Implica:** la duración del Día 2 queda en 22:38 (antes 21:45 estimado): Virgen/San José 3:30, Gozos 5:48. Gozos 1–11 con estribillo corto; estribillo completo tras el gozo 12. Capítulos y `duration_s` de `storyboard.json` actualizados. Falta el texto real de la consideración (páginas 2–5), la pregunta familiar y la letra de los villancicos.

## D-040 · 2026-12-17 · Nombre, sorteo con contador y versiones de audio

**Decisión del productor:** (1) el nombre pasa a **Novena de Aguinaldos** (reemplaza «Novena Navideña Didáctica» en pantalla, títulos y lista; el historial anterior se deja tal cual). (2) El lector se elige con un número del 1 al 50: un contador rápido corre en pantalla, la familia pausa el video y el número que queda es el número meta; lee quien eligió el más cercano. (3) Habrá dos versiones de audio por día: «Lee la familia» y «Con voz».

**Por qué:** un video de YouTube no puede mostrar un número distinto en cada vista; pausar el contador lo hace aleatorio de verdad. Las pistas de audio de YouTube se etiquetan por idioma, así que dos versiones es lo más seguro; se probarán pistas después.

**Implica:** bloque 2 pasa a 1:03 y el día a 22:50. El contador se dibuja con Pillow (números mezclados, 10 por segundo, siempre igual). Imagen S2-01 ahora es un medallón vacío (sin números). Si se publican dos versiones, el render del audio se hace dos veces con el mismo video.

## D-041 · 2026-12-17 · Lectura en páginas largas y orden de generación

**Decisión del productor:** la lectura no debe ir en fragmentos pequeños ni con cortes seguidos; cada texto puede ser una página larga o repartirse en 2–3 páginas.

**Cómo:** cada oración o consideración larga es ahora un solo plano con una ilustración fija a la derecha y de 1 a 3 páginas a la izquierda (hasta 55 palabras, cuerpo ≥ 50 px, caja de texto más ancha), con cambio de página suave en un final de frase (`scripts/merge_reading_pages.py`). Se dejan separados los turnos de respuesta (Ave María, Glorias). Esto reduce el storyboard de 103 a 88 planos y de 40 a 35 imágenes nuevas.

**Generación de imágenes:** primero las más reutilizadas (cielo, libro del sorteo, familia, Ave María, cruz, Niño Jesús, misión, cierre); al final las específicas de cada gozo.

**Implica:** `max_words_per_page` pasa de 45 a 55. Una página de 55 palabras a 50 px llena casi toda la página izquierda; si en el render real no cabe, se divide en una página más.

## D-042 · 2026-12-17 · Gozos al azar, misiones por escoger y cierre con compartir

**Decisión del productor:** (1) En los gozos empieza a leer una persona al azar y, al terminar cada gozo, pasa el libro a otra persona al azar. (2) Las 4 misiones del día se ven en una sola página; cada persona escoge una al azar y puede compartirla o guardarla para sí; el video nunca dice cuál tocó. (3) Al final se anuncia el fin de la novena y empieza el compartir (aquí se mencionan la comida y las ideas); se agradece a todos y el villancico suena de fondo mientras la gente comparte; el video cierra pidiendo que compartan la novena para apoyar el canal.

**Implica:** Gozos 5:58, Misión 1:12, Cierre 2:08; el día queda en 23:20. S8-02 pasa a ser un libro con las 4 misiones (ya no hay tarjeta elegida). El villancico es música de fondo (volumen bajo, sin voz del video) y la letra se muestra suave. La pantalla final lleva el pedido de compartir el video.

## D-043 · 2026-12-17 · Alimentos de fondo y refuerzo del estilo Ghibli

**Decisión del productor:** (1) Los alimentos del día no se mencionan ni se muestran en tomas propias: aparecen pequeños y suaves en el fondo de la escena de compartir, igual que las iglesias en la consideración. (2) Las imágenes deben respetar siempre el estilo Studio Ghibli pintado a mano.

**Cómo:** se quitan los planos de platos (S9-03/04/05 antiguos) y los alimentos de `assets/common/comidas_tipicas.json` entran como detalle de fondo en S9-02 y S9-03. En `scripts/gemini_generate.py` el estilo va ahora al inicio y al final del prompt, con la orden de no usar foto ni 3D. Se revisaron las 20 imágenes: S7-01, S8-01 y S1-02 salían fotográficas o 3D y se regeneran (versiones anteriores guardadas como `_v1_realista`).

**Implica:** el bloque 9 dura 2:02 y el día 23:14. Para cada día, el fondo cambia con los alimentos de ese día.

## D-044 · 2026-12-17 · Voluntario en el pesebre y candidata de familia con perrito

**Decisión del productor:** (1) Quien coloca las figuras en el pesebre no es siempre el hermano mayor: se pide un voluntario, de cualquier edad. (2) La mascota de la familia es un perrito poodle francés blanco de pelo rizado (no un gato). (3) La abuela puede tener menos canas.

**Cómo:** textos del bloque 5 y documentos actualizados a «persona voluntaria». Se generó `assets/storyboard/characters/FAMILIA_B.png` (abuela de pelo castaño con pocas canas + poodle blanco) como candidata; la ficha oficial `FAMILIA.png` no cambia hasta que el productor apruebe.

**Implica:** si se aprueba FAMILIA_B, hay que actualizar la descripción de la familia en los prompts y regenerar las imágenes con la familia (S1-05, S1-12, S2-02, S3-01, S5-03, S7-03, S9-01, S9-02, S9-03 y las futuras). S5-03 se rehace con un voluntario distinto del hermano mayor.

## D-045 · 2026-12-17 · Ficha final de la familia (con perrito)

**Decisión del productor:** se aprueba la familia con estos rasgos: abuela de pelo corto castaño con pocas canas, gafas redondas y cárdigan lila; mamá con cola de caballo castaño claro, **ojos verdes** y suéter mostaza; papá de pelo corto oscuro, **sin barba**, camisa de franela verde a cuadros; niño de unos 10 años con pelo corto oscuro, **ojos verdes** y buzo vino; niña de unos 5 años con dos coletas y buzo rosado con arcoíris; y un **perrito poodle francés blanco de pelo rizado**, que aparece en varias escenas.

**Cómo:** `assets/storyboard/characters/FAMILIA.png` es ahora la ficha final (la anterior queda como `FAMILIA_v2_abuela_canosa.png`). Todos los prompts con la familia llevan la nueva descripción y una frase del perrito. Se regeneran S1-05, S1-12, S2-02, S3-01, S4-05, S5-03, S7-03, S9-01, S9-02, S9-03 y se genera S6-00 ya con la ficha nueva (versiones anteriores guardadas como `_v2_familia_anterior`). En S5-03 la voluntaria es la mamá.

**Implica:** no hay gatos ni mascotas distintas al poodle. Los ojos verdes solo se aprecian en planos cercanos.


## D-046 · 2026-12-17 · Reglas del perrito y lista de arreglos pendientes

**Decisión del productor:** (1) Mamá y niño tienen ojos verdes en toda la documentación. (2) Si todas las personas tienen los ojos cerrados, el perrito también. (3) El caniche tiene la cola corta en bolita (pompón), como el colombiano, nunca cola larga. (4) Estos ajustes de estilo no se regeneran ahora: se dejan en un checklist para aplicarlos cuando haga falta.

**Cómo:** nuevo `docs/CHARACTERS.md` con la ficha de la familia y las reglas del perrito. `scripts/gemini_generate.py` añade `DOG_RULE` a cualquier prompt que mencione al poodle, así que las imágenes nuevas ya salen bien. `docs/PENDING_VISUAL_FIXES.md` lista las 11 imágenes y la ficha a revisar.

**Implica:** las imágenes actuales con la familia pueden tener cola larga o ojos abiertos. Se revisan y regeneran solo si molestan. No se gastó cuota en esto.

## D-046b · 2026-12-17 · Perrito con gafas cuando todos leen

**Decisión del productor:** en las imágenes donde todos leen, el perrito usa gafas y también «lee». Se ejecutan todos los arreglos visuales del perrito ahora, no después.

**Cómo:** `docs/CHARACTERS.md` y los prompts de S6-00, S7-03, S3-01 y S1-05 se actualizaron (gafas y librito al leer; ojos cerrados al rezar; cola en bolita en todos). `scripts/queue_visual_fixes.sh` regenera la cola. La ficha `FAMILIA.png` ya se regeneró con la cola en bolita.

**Implica:** la cuota de imágenes de Gemini se agotó hoy (se renueva a las 21:16); el resto de la cola queda pendiente. Ver `docs/PENDING_VISUAL_FIXES.md`.

## D-047 · 2026-12-17 · Duración libre, estructura revisada y piloto del Día 2

**Decisión del productor:** (1) Sin límite de 15–25 min: el video dura lo que necesite. (2) Después de la consideración va una pregunta corta para reflexionar y un villancico corto de respiro. (3) El tutorial de pausar se dice en cada video. (4) Bloque 1 más corto. (5) Bloque 6 se lee completo y se canta. (6) El Día 9 cierra con una foto familiar con la pantalla «¡Feliz Navidad!». (7) Primero se hace la versión «Lee la familia». (8) «Zuno» era **Suno**: los villancicos son remakes de letras de dominio público. (9) No se lleva bitácora de costos. (10) Hoy la familia hace el piloto del Día 2 con el visor.

**Cómo:** bloque 1 pasa de 120 a 89 s; bloque 4 gana la pregunta y el villancico corto; se añadió la invocación final a la Trinidad al bloque 7; `scripts/validate.py` revisa los datos sin límites de duración; `storyboard.json` ya no fija mínimo ni máximo; el visor tiene pantalla completa; las imágenes se escalan con Real-ESRGAN.

**Implica:** `docs/STRUCTURE.md` toma la duración automáticamente de `story.json` (`validate.py --sync`). Se documentó `output/` y la fuente de verdad en `docs/SOURCE_OF_TRUTH.md`.

## D-048 · 2026-12-17 · Día 2 es «El sí de María» (consideraciones tradicionales)

**Hallazgo:** al validar con fuentes (El Tiempo, Pulzo, colombia.com, Novenas en Audio) la consideración del Día 2 (17 de diciembre) trata la Anunciación: el ángel Gabriel y el «sí» de María, no la Visitación. Los temas de los otros días de nuestros JSON (Pastores, Magos, Huida a Egipto…) tampoco corresponden a la novena tradicional.

**Decisión:** el Día 2 pasa a «El sí de María» con el texto tradicional (`days/consideraciones_tradicionales.json`). Los otros 8 días quedan **pendientes de tu OK** para alinearlos igual (ver `docs/STATUS.md`). La iglesia de fondo (Villa de Leyva) y los alimentos no cambian.

**Implica:** se rehacen S1-06, S1-07, S4-01, S4-02 y S4-04. El Día 2 gana 6–7 páginas largas en el libro (~4 min el bloque 4). Se guardó el texto de los 9 días con fuentes y variantes elegidas.

## D-049 · 2026-12-17 · Imágenes en ChatGPT y revisión del Día 2

**Contexto:** Gemini agotó su cuota de imágenes; el Día 2 se revisó plano por plano en el visor (83 planos).

**Decisión:** las imágenes pendientes se generan en el hilo fijo de ChatGPT con referencias de Gemini (sin referencia sale amarillo). Se corrigieron cuatro planos con texto de libro sobre imágenes que no eran libro (S3.02, S3.08, S4.07 con la nueva `S4-06`, S7.06) y los contadores de pantalla pasan a pastilla pequeña sobre las páginas. El Día 9 gana la variante con foto familiar (`S9.07`).

**Implica:** `docs/SESSIONS.md`, `docs/PENDING_VISUAL_FIXES.md` y `docs/BOOK_FORMAT.md` actualizados; scripts `chatgpt_generate.py`, `queue_gozos_chatgpt.sh` y `queue_visual_fixes_chatgpt.sh`.

## D-050 · 2026-12-17 · Música de fondo en Suno: 3 piezas andinas instrumentales

**Decisión:** Generar **3 piezas instrumentales** de ambientación en Suno, comunes para los 9 días (crean ritual y ahorran generación):
1. **Recogimiento** (`bed_recogimiento.mp3`): oraciones y consideración (~60–70 BPM, contemplativa, sin percusión marcada).
2. **Gozos** (`bed_gozos.mp3`): bajo la lectura de cada gozo (misma familia de sonidos, con un poco más de luz y expectativa).
3. **Hogar** (`bed_hogar.mp3`): bienvenida, sorteo del lector, misión y compartir (~70–75 BPM, cálida y alegre).

**Criterios:**
- Carácter andino navideño suave, **solo instrumental** (sin voces ni coros que compitan con quien lee), lento y sin percusión marcada; Suno propone los instrumentos y la melodía es **original** para evitar reclamos de Content ID.
- Mezcla a **−20…−25 dB** por debajo de la voz; baja casi a silencio cuando la familia responde a coro (Padre Nuestro, Ave María, Gloria) y vuelve después.
- **Licencia:** el plan gratis de Suno sirve solo para pruebas; antes de publicar o monetizar se regeneran las piezas elegidas en plan Pro.
- **Validación:** probar la música sonando en el visor del Día 2 (`output/storyboard.html`) antes de integrarla al ensamblaje final.

**Implica:** [AUDIO.md](./AUDIO.md) y `pipeline.audio.json` actualizados (incluyendo corrección de «zuno» a «suno» y registro de los 3 beds).

## D-051 · 2026-12-17 · Ajustes tras piloto familiar del Día 2

**Decisión:** Aplicar las correcciones recogidas en el primer piloto familiar (dejando las voces de ElevenLabs, el ajuste de esperas y los villancicos de Suno para etapas posteriores):
1. **Virgen y San José por separado:** aunque viven en `assets/storyboard/s5/story.json`, el HUD y las partes se dividen en `ORACIÓN A LA VIRGEN MARÍA` (5.1–5.2) y `ORACIÓN A SAN JOSÉ` (5.3).
2. **Apertura de oraciones tras el Lector al azar:** el bloque 3 abre con **Señal de la Santa Cruz**, **La Salve** completa en el libro y una **intención general por el mundo** (por quienes pasan hambre, soledad o necesidad).
3. **Texto del Gloria:** *«Gloria al Padre, Gloria al Hijo, Gloria al Espíritu Santo. Como era en un principio, ahora y siempre, por los siglos de los siglos. Amén.»*
4. **Gozos completos en los 12 gozos:** los 12 estribillos llevan la letra completa de 7 líneas (`¡Ven, ven, ven! / Ven a nuestras almas, Jesús / …`), sin recortar los de los gozos 1–11.
5. **Visor:** los planos con página nativa en `assets/storyboard_text/` se muestran sin texto superpuesto; las páginas aún superpuestas ajustan márgenes seguros (`[0.13, 0.14, 0.34, 0.72]`) y escalado para no salirse del libro; y la caja negra de subtítulos (`#subs`) queda oculta por defecto (checkbox `Subtítulos`).

**Implica:** `s3/story.json`, `s5/story.json`, `s6/story.json`, `s7/story.json`, `docs/LIBRETO.md` y `scripts/build_storyboard_view.py` actualizados; `validate.py --sync` re-sincroniza duraciones y capítulos. Las 3 imágenes de Gloria en `assets/storyboard_text/` quedan pendientes de regenerar con el texto nuevo.

## D-052 · 2026-12-17 · Reparto de narración entre las 4 voces familiares (ElevenLabs)

**Decisión:** La narración se turna entre las **4 voces clonadas de la familia** en ElevenLabs (modelo `Eleven Multilingual v2`):
- **Alexander (`alexander`)** — Padre (`voice_id: <ELEVENLABS_VOICE_ALEXANDER en .env>`, clonada y verificada)
- **Luz Mery (`luz_mery`)** — Madre (clonada)
- **Kevin Andrey (`kevin_andrey`)** — Hijo (clonada)
- **Paula Vanessa (`paula_vanessa`)** — Hija (pendiente de clonar)

**Reparto por bloque:**
- **Bloque 1 (Bienvenida):** Paula Vanessa (`paula_vanessa`)
- **Bloque 2 (Lector al azar):** Kevin Andrey (`kevin_andrey`)
- **Bloque 3.0 (Señal de la Cruz, La Salve e intención por el mundo):** Alexander en Señal de la Santa Cruz (`S3.00a`); Paula Vanessa en La Salve e Intención por el mundo (`S3.00b`, `S3.00c`)
- **Bloque 3.1–3.4 (Oración para todos los días + 3 Glorias):** Paula Vanessa (`paula_vanessa`)
- **Bloque 4.1, 4.3, 4.4, 4.5 (Guías de Consideración y «Para reflexionar»):** Luz Mery (`luz_mery`)
- **Bloque 4.2 (Lectura de la Consideración, solo versión «Con voz»):** rotación por día (Día 1 Alexander · Día 2 Paula Vanessa · Día 3 Luz Mery · Día 4 Kevin Andrey · Día 5 Alexander · Día 6 Paula Vanessa · Día 7 Luz Mery · Día 8 Kevin Andrey · Día 9 Alexander)
- **Bloque 5.1–5.2 (Oración a la Virgen María + 3 Avemarías):** Luz Mery (`luz_mery`)
- **Bloque 5.3 (Oración a San José + Padre Nuestro, Avemaría y Gloria):** Alexander (`alexander`)
- **Bloque 6.1 (Presentación de Gozos):** Kevin Andrey (`kevin_andrey`)
- **Bloque 6.2–6.4 (12 Gozos, 3 cada uno en orden mezclado sin repetir seguido):** 1 Alexander · 2 Luz Mery · 3 Paula Vanessa · 4 Kevin Andrey · 5 Luz Mery · 6 Alexander · 7 Kevin Andrey · 8 Paula Vanessa · 9 Alexander · 10 Kevin Andrey · 11 Luz Mery · 12 Paula Vanessa
- **Bloque 7 (Oración al Niño Jesús + 3 Glorias + peticiones):** Kevin Andrey (`kevin_andrey`)
- **Bloque 8 (Misión del día):** Paula Vanessa (`paula_vanessa`)
- **Bloque 9 (Cierre, compartir y despedida):** Alexander (`alexander`)

**Implica:** campo `"speaker"` etiquetado en todos los planos con voz de `assets/storyboard/s1..s9/story.json`, y documentación en [AUDIO.md](./AUDIO.md), `pipeline.audio.json` y [STATUS.md](./STATUS.md).

---

## D-053 · 2026-12-18 · Revisión integral del Día 2 tras segunda prueba en visor

**Decisión del productor:** Ajustar ritmo, legibilidad y coherencia visual del Día 2 en los bloques 1, 2, 3, 4, 5, 6 y 9:
1. **Bloque 1 (`S1-10`, `S1-11`):** sacar la intención del libro y mostrarla como tarjeta de reflexión (*«Intención del día»*: *«¿A quién o a qué le dedicas la novena de hoy? / Ten presente tu intención de hoy, con fe.»*, sin tilde en `fe`). En `S1-11` el texto en pantalla pasa a `(Opcional) / Encendamos una vela en familia`. Se elimina el corte de página `S1-08`.
2. **Bloque 2 (*Lector al azar*):** acortar de `63 s` a `26 s`, sacar la dinámica del libro (`S2-03` medallón nocturno sin libro) y dejar funcional el contador aleatorio vivo del 1 al 50 dentro del visor.
3. **Bloque 3 (`S3-02`):** regenerar la escena de las manos junto a la vela para corregir anatomía (manos de adulto y de niña, sin manos extra).
4. **Bloque 4 (Consideración):** cambiar el título de apertura a `Día {day}` (`S4.01`), reducir a **3 páginas** la consideración (`S4.02`, `S4.04`, `S4.05` con ilustración propia `S4-03` en la página 3) y eliminar el villancico intermedio (`4.4 / S4.08`, `-45 s`).
5. **Oraciones responsoriales y badges sin solapamiento (`S3`, `S5`, `S7`):** completar la segunda mitad del Padre Nuestro en `S5.12`, añadir título *«Oración a San José»* y capitular ornamental en `S5.10`, cerrar oraciones con `· Amén. ·` centrado y separar visualmente la parte del narrador y de la familia (`Responde la familia:`). Mover el contador (`Avemaría · 1/3`, `Gloria · 1/3`) a esquina inferior derecha y `Ahora responde la familia` debajo de la página izquierda.
6. **Bloque 6 (Gozos):** quitar el estribillo previo al Gozo 1 (`S6.02`), usar en los 12 estribillos la escena de la familia cantando (`S6-13`) y aplicar letra capitular en las 12 páginas de Gozos (regeneración en ChatGPT pendiente de cuota para los 12 Gozos y el Gloria del Bloque 7).
7. **Bloque 9 (Compartir):** mostrar la imagen de buñuelos, natilla y chocolate caliente (`S1-03`) en `S9.02` cuando aparece *«Compartamos en familia»*.

**Implica:** `s1..s7`, `s9`, `prompts.json`, `scripts/generate_book_pages_chatgpt.py`, `scripts/build_storyboard_view.py` y `docs/STRUCTURE.md` actualizados; 4 escenas nuevas en Gemini (`S2-03`, `S3-02`, `S4-03`, `S6-13`) y 8 páginas nuevas en ChatGPT escaladas a 1080p.

---

## D-054 · 2026-12-18 · Pulido del Día 2, contador pre-renderizado para YouTube y 9 iglesias ancla

**Decisión del productor y producción ejecutada:**
1. **Bloque 1 — Vela e Intención fuera del libro (`S1-14`):** nueva escena en Gemini de una vela en primer plano (`S1-14`) para la tarjeta de reflexión *«Intención del día»* (sin libro). Se eliminan los silencios dedicados (`S1-12` y `S3.07`) para mantener un ritmo fluido (`26:28` total en el Día 2).
2. **Bloque 2 — Plano único (`16 s`) + MP4 para YouTube (`S2.01`):** todo el sorteo se concentra en una sola escena con números del `1` al `50` moviéndose desde el segundo 0 y la explicación completa desde el inicio. Para que funcione igual en YouTube (sin JavaScript), `scripts/render_counter_frames.py` genera los 50 fotogramas (`assets/common/counter_frames/frame_01..50.png`) y compila `assets/common/lector_azar_counter.mp4` (`1920×1080`, `30 fps`, `16.0 s`, `~9 números/s`).
3. **Bloque 4 — Título de apertura en 3 niveles:** `Día {day}` + `{day_title}` + `{resumen}` en tarjeta translúcida sobre `S4-01`.
4. **9/9 iglesias ancla en Gemini + badge TV:** generadas las 9 iglesias de `novena_nine` en estilo Studio Ghibli 2D (`assets/common/churches/`), escaladas a `1920×1080` (`churches_hd/`) y etiquetadas en la esquina inferior derecha dentro de la zona segura de TV (`churches_labeled/` vía `scripts/label_churches.py`), más galería en `output/storyboard.html`.
5. **Páginas del libro con perspectiva congruente (`scripts/book_pages_spec.py` + `generate_book_pages_gemini.py`):** regla compartida entre Gemini y ChatGPT para ajustar el texto al trapecio y curvatura 3/4 del libro. Gemini generó `S7/S3-05_gloria.png` y `S6-01..S6-07` con capitulares antes de alcanzar cuota; las 12 páginas restantes de pulido quedan en `docs/PENDING_VISUAL_FIXES.md`.
6. **Suno («¡Ven, ven, ven!»):** investigado el arreglo tradicional de novena de barrio en `AUDIO.md` y configurada la duración Custom a `0:20`; Suno bloqueó la letra textual por filtro de copyright (*«Your lyrics contain copyrighted material»*). Queda pendiente elegir entre base instrumental (para cantar encima), letra original o coro grabado en familia.

**Implica:** `s1..s4`, `scripts/book_pages_spec.py`, `scripts/generate_book_pages_gemini.py`, `scripts/generate_churches_gemini.py`, `scripts/label_churches.py`, `scripts/render_counter_frames.py`, `scripts/upscale.py` y documentación completa en `docs/` actualizados.

---

## D-055 · 2026-12-18 · Armado completo del Día 1 («El Verbo eterno decide hacerse hombre»), maquetación tipográfica 3/4 y render de 9 bloques

**Decisión del productor y producción ejecutada:**
1. **Alineación tradicional del Día 1:** se corrigió la errata (`jamás han comenzando` → `jamás han comenzado`) en `days/consideraciones_tradicionales.json`, se actualizó `days/day_01.json` al texto tradicional de 292 palabras y a las 4 misiones del Día 1 (`assets/common/misiones_del_dia.json#by_day.1`), y se generalizó `«DÍA {day} • ...»` más `day_variants["1"]` en `s3..s9/story.json` (respetando la eliminación de `S1-03` en Bloque 1, de silencios, del villancico intermedio, del árbol en `S1-01` y reduciendo cada gozo en 10%, total `25:32`).
2. **Ilustraciones y páginas nativas del Día 1 (`assets/dia_1/`):** se generaron en estilo Studio Ghibli 2D (`image-generator`) las 6 escenas/ilustraciones nuevas (`D1-S1-06`, `D1-S1-07`, `D1-S4-02`, `D1-S4-04`, `D1-S4-05`, `D1-S8-02`), se escalaron a `1920×1080` con Real-ESRGAN, y `scripts/typeset_day_book_pages.py` maquetó las 6 páginas del libro con tipografía Georgia, capitulares terracota y deformación de perspectiva 3/4 en modo *multiply* dentro del borde floral (`assets/dia_1/book_pages_hd/`).
3. **Render completo de 9 bloques (`scripts/render_full_day.py --day 1`):** compilado `output/dia_1_final.mp4` (`1532.9 s`, `1920×1080`, `30 fps`, H.264 + AAC 48 kHz estéreo, 9 capítulos YouTube embebidos, versión «Lee la familia» con `bed_recogimiento.mp3`, `lector_azar_counter.mp4` en Bloque 2, `Catedral de Sal` en Bloque 4 y karaoke inferior de Gozos sin tapar rostros en Bloque 6). Voces de ElevenLabs permanecen en pausa para ahorrar créditos.

**Implica:** `days/day_01.json`, `days/consideraciones_tradicionales.json`, `assets/storyboard/s3..s9/story.json`, `scripts/typeset_day_book_pages.py`, `scripts/build_storyboard_view.py`, `scripts/render_full_day.py`, `output/storyboard_dia1.html` y `output/dia_1_final.mp4`.

---

## D-056 · 2026-12-18 · Iglesia ancla desde el segundo `0:00` (`S1-01`), TV Safe ≥ 10%, comidas Día 1 y Gozos 8–12 uniformes

**Decisión del productor tras auditoría:**
1. **Iglesia distinta en el intro (`S1-01`, `0:00`):** cada día abre directamente con su iglesia ancla etiquetada de `assets/common/churches.json` (`day_rotation_consideracion`: Día 1 = `co_zipaquira`, Día 2 = `co_villa_leyva`, …, Día 9 = `co_monserrate`). En `S4.01` el Día 1 usa una escena propia (`D1-S4-01.png`, colinas de Belén de noche) para no repetir la iglesia.
2. **Formato TV estrictamente seguro (`TV_FORMAT.md`):** `scripts/render_full_day.py` ubica HUD, badges, cintillos y tarjetas dentro de `x=192…1728, y=108…972` (≥ 10%), sube el karaoke *¡Ven, ven, ven!* a `58 px`, los badges a `38 px` y centra la tarjeta *Intención del día* (`62/42 px`, estilo aprobado sobre `S1-14`) y la tarjeta de 3 niveles en `S4.01`.
3. **Comidas del Día 1 y Gozos 8–12:** generadas `D1-S9-02.png` y `D1-S9-03.png` con **natilla, mute santandereano y arroz con coco** en la mesa de fondo del Día 1 (`COMIDAS_TIPICAS.md`). Maquetados Gozos 8–12 (`S6-08..S6-12`) con capitulares terracota `¡Á/¡V/¡D/¡V/¡V` y perspectiva 3/4 mediante `scripts/typeset_day_book_pages.py --gozos 8 9 10 11 12`.
4. **Limpieza documental:** alineados `CHURCHES.md`, `VISUAL_STYLE.md`, `AUDIO.md`, `PENDING_VISUAL_FIXES.md`, `STRUCTURE.md` y `STATUS.md`.

**Implica:** `scripts/build_storyboard_view.py`, `scripts/render_full_day.py`, `scripts/typeset_day_book_pages.py`, `assets/storyboard/s1/story.json`, `assets/storyboard/s4/story.json`, `assets/dia_1/scenes_hd/`, `assets/storyboard_text_hd/s6/S6-08..12.png`, `output/dia_1_final.mp4`, `output/storyboard_dia1.html`, `output/storyboard.html` y `output/preview.html`.

---

## D-057 · 2026-12-18 · Narración del Bloque 1 (Día 1) con voz de Alexander vía navegador y ducking en `render_full_day.py`

**Decisión del productor y producción ejecutada:**
1. **Voz temporal del Bloque 1:** mientras se clona `Paula Vanessa`, las 5 frases guía de la Bienvenida (`S1-01`, `S1-02`, `S1-06`, `S1-10`, `S1-11`) se asignan temporalmente a `Alexander` (`eleven_v4`, estabilidad `50%`, similitud `75%`).
2. **Generación por navegador (`scripts/elevenlabs_generate.py`):** corre en `browser-use` sobre la pestaña de `ELEVENLABS_URL`, valida login/captcha/cuota, captura el MP3 directo desde `<audio src="data:audio/mpeg;base64,...">`, verifica decodificación con `ffmpeg`, mide duración con `ffprobe` y registra hash `sha256` en `assets/generation_log.json`. **Consumo real:** `478` créditos para `478` caracteres (**1.0 crédito/carácter**; `29,785` → `29,307`).
3. **Un MP3 por frase y paths canónicos:** frases comunes en `assets/common/narration/<ID>.mp3` (`S1-01`, `S1-02`, `S1-10`, `S1-11`); frases con placeholders del día en `assets/dia_<N>/narration/<ID>.mp3` (`dia_1/narration/S1-06.mp3`).
4. **Regla de encaje de narración:** cada audio debe terminar ≥ `0.3 s` antes del inicio de la **siguiente narración del mismo bloque** (o del fin del bloque si no hay otra). Así, `S1-06` (`10.449 s`, `29.00..39.45 s`) puede extenderse `1.45 s` sobre `S1-07` (misma doble página del libro, sin narración), quedando con `+5.25 s` de holgura antes de `S1-10` (`45.0 s`). Aplicada en `elevenlabs_generate.py`, `validate.py` y `render_full_day.py`.
5. **Mezcla y ducking en `scripts/render_full_day.py`:** pre-normaliza cada clip con `aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11`, construye el stem de voz con `adelay` + `amix normalize=0`, aplica `sidechaincompress=threshold=0.02:ratio=8:attack=40:release=350` sobre `bed_recogimiento.mp3` y limita el master con `alimiter=limit=0.841:level=disabled`.

**Implica:** `assets/storyboard/s1/story.json`, `pipeline.audio.json`, `scripts/elevenlabs_generate.py`, `scripts/validate.py`, `scripts/render_full_day.py`, `assets/common/narration/S1-{01,02,10,11}.mp3`, `assets/dia_1/narration/S1-06.mp3`, `assets/generation_log.json`, `docs/AUDIO.md`, `docs/PIPELINE.md` y `docs/STATUS.md`.

---

## D-058 · 2026-12-18 · Optimización del Bloque 1 a 35 s (Opción B, retención y SEO)

**Decisión del productor y ajuste de encaje:**
1. **Recorte de Bienvenida (`1:16` → `0:35`):** se reduce el Bloque 1 de 9 planos (`76 s`) a 4 planos directos: `S1-01` (`4.5 s`, iglesia ancla del día) → `S1-06` (`11.5 s`, libro del día) → `S1-10` (`11.5 s`, tarjeta *Intención del día* centrada sobre vela `S1-14`) → `S1-11` (`7.5 s`, vela opcional en familia).
2. **Sin recorte de audio real:** se añadieron `+5 s` respecto al objetivo inicial de `30 s` para que los MP3 de narración existentes (`S1-01`, `S1-06`, `S1-10`, `S1-11`) terminen completos con margen de seguridad (`0 errors · 0 warnings` en `validate.py`).
3. **Planos preservados en disco:** `S1-02`, `S1-04`, `S1-05`, `S1-07` y `S1-13` no se eliminan de `assets/storyboard/`; quedan documentados en `skipped` dentro de `assets/storyboard/s1/story.json`.
4. **Duración total:** el video queda en **`24:51`** (`1491 s`, `71` planos) con los 9 capítulos actualizados en `output/dia_1_final.mp4` (`52/52` clips de narración con ducking).

**Implica:** `assets/storyboard/s1/story.json`, `storyboard.json`, `output/dia_1_final.mp4`, `output/storyboard_dia1.html`, `output/storyboard.html`, `output/preview.html`, `docs/STRUCTURE.md` y `docs/STATUS.md`.

---

## D-059 · 2026-12-18 · Armado completo del Día 3 («El Niño Jesús: alma y cuerpo») y guard de narración por día

**Decisión del productor y producción ejecutada:**
1. **Alineación tradicional del Día 3:** actualizado `days/day_03.json` al texto tradicional de 343 palabras (`days/consideraciones_tradicionales.json#dias.3`), a las 4 misiones del Día 3 (`assets/common/misiones_del_dia.json#by_day.3`) y a las comidas del Día 3 (`tamal`, `cuy asado`, `mañoco`). Añadido `day_variants["3"]` en `s4`, `s8` y `s9/story.json`, y corregido el avance base del Día 2 (`S9.05` → *«Mañana: Día 3 · El Niño Jesús: alma y cuerpo»*). Iglesia ancla en `S1-01` (`0:00`): `co_medellin` (*Catedral Metropolitana de Medellín*).
2. **8 ilustraciones nuevas + 6 páginas tipografiadas (`assets/dia_3/`):** generadas 4 en `image-generator` (`D3-S1-06`, `D3-S4-01`, `D3-S4-04`, `D3-S4-05`) y 4 en el hilo fijo de Gemini vía `scripts/generate_day_assets_gemini.py` (`D3-S4-02`, `D3-S8-02`, `D3-S9-02`, `D3-S9-03`), escaladas a `1920×1080` con Real-ESRGAN x4 anime, más `D3-S4-07` desde `S4-06.png`. Maquetadas las 6 páginas del libro con `scripts/typeset_day_book_pages.py --day 3` (incluyendo `QUAD_S8_02_FLAT` para la vista cenital plana de `D3-S8-02.png`).
3. **Narración segura entre días (`DAY_SPECIFIC_NARRATION_IDS`):** añadido filtro en `scripts/render_full_day.py` para que los días distintos al Día 2 no hereden las 4 frases propias del Día 2 (`S1-06`, `S4.01`, `S8.03`, `S9.05`) desde `assets/common/narration/`. Así el Día 3 reutiliza las **48 narraciones comunes** con ducking y deja solo esas 4 líneas listas para cuando se autorice ElevenLabs.
4. **Render y QA final:** compilado `output/dia_3_final.mp4` (`1491.900 s`, `24:51`, `1920×1080`, `30 fps`, H.264 + AAC 48 kHz estéreo, 9 capítulos YouTube embebidos, títulos de alto contraste), regenerados `output/storyboard_dia3.html`, `output/storyboard_dia1.html`, `output/storyboard.html` y `output/preview.html` (accesos dinámicos a todos los días), y verificados visualmente los 11 fotogramas de QA (`0 errors · 0 warnings`).

**Implica:** `days/day_03.json`, `assets/storyboard/s4/s8/s9/story.json`, `assets/dia_3/`, `scripts/generate_day_assets_gemini.py`, `scripts/typeset_day_book_pages.py`, `scripts/build_storyboard_view.py`, `scripts/render_full_day.py`, `scripts/build_preview.py`, `output/dia_3_final.mp4`, `output/storyboard_dia3.html`, `output/preview.html`, `docs/STATUS.md` y `docs/DECISION_LOG.md`.

---

## D-060 · 2026-12-18 · Día 3 completo (`52/52` voces, Señal de la Cruz completa y 3 animaciones Gemini)

**Decisión del productor y producción ejecutada:**
1. **Señal de la Santa Cruz completa (`S3.00a`, `15 s`):** actualizada al texto tradicional exacto (*«Por la señal de la Santa Cruz, de nuestros enemigos líbranos, Señor, Dios nuestro. En el nombre del Padre, y del Hijo, y del Espíritu Santo. Amén.»*) en `assets/storyboard/s3/story.json`, `docs/LIBRETO.md` y `docs/STRUCTURE.md` (total del video: `24:54` / `1494 s`).
2. **5 clips esenciales en ElevenLabs (`eleven_v4`, saldo visible `23,508` → `23,179`):** parcheado `scripts/elevenlabs_generate.py` para respetar `day_variants` y `DAY_SPECIFIC_IDS`. Generados `assets/dia_3/narration/S1-06.mp3` (Alex), `assets/common/narration/S3.00a.mp3` (Alex, regrabada completa), `assets/dia_3/narration/S4.01.mp3` (Mery), `assets/dia_3/narration/S8.03.mp3` (Kevin, temporal hasta clonar a Paula Vanessa) y `assets/dia_3/narration/S9.05.mp3` (Alex).
3. **3 animaciones gratuitas diarias en Gemini (`Create video`, `0` créditos de Flow):** integradas mediante `scripts/gemini_animate.py`, hot-swap en `scripts/render_full_day.py` (con badge nítido superpuesto sobre `co_medellin.mp4`) y reproducción `<video>` en `scripts/build_storyboard_view.py`:
   - `assets/common/churches/co_medellin.mp4` (`0:00` del Día 3, `10.03 s`)
   - `assets/storyboard_video/s1/S1-11.mp4` (llama entre velas, los 9 días, `10.03 s`)
   - `assets/storyboard_video/s6/S6-13.mp4` (familia cantando los Gozos, **12× por video**, `10.03 s`)
   *(Gemini deshabilitó `Create video` tras el 3.er clip del día por límite diario del plan Plus; los 250 créditos de Flow permanecen intactos).*
4. **Master final Día 3 (`output/dia_3_final.mp4`):** renderizados los bloques 1, 3 y 6 (reutilizando 2, 4, 5, 7, 8, 9) con **`52/52` narraciones** con ducking sidechain, `1494.900 s` (`24:54`), `1920×1080`, `30 fps`, H.264 + AAC 48 kHz estéreo, 9 capítulos YouTube y `0 errors · 0 warnings`.

**Implica:** `assets/dia_3/narration/`, `assets/common/narration/S3.00a.mp3`, `assets/common/churches/co_medellin.mp4`, `assets/storyboard_video/s1/S1-11.mp4`, `assets/storyboard_video/s6/S6-13.mp4`, `scripts/elevenlabs_generate.py`, `scripts/gemini_animate.py`, `scripts/render_full_day.py`, `scripts/build_storyboard_view.py`, `output/dia_3_final.mp4`, `output/storyboard_dia3.html`, `output/preview.html`, `docs/STATUS.md` y `docs/DECISION_LOG.md`.

---

## D-061 · 2026-12-18 · Ajustes finos de ritmo a `21:50`, cambio de Gloria `S7.06` y pulido de 4 páginas

**Decisión del productor tras revisión del Día 3:**
1. **Recorte de `S3.00c` (*Intención por el mundo*):** `20.0 s` → `12.5 s` (`-7.5 s`; `S3.00c.mp3` dura `9.48 s`).
2. **Recorte exacto de `-4.0 s` en cada Gloria (`-28.0 s` en total):** cada ciclo pasa de `14.0 s` (respuesta de `8.0 s`) a **`10.0 s`** (`0.0` badge, `1.0` narración `4.05–4.44 s`, `6.0..10.0` respuesta de `4.0 s`). Aplicado en `S3.08` (`42→30 s`), `S5.14` (`14→10 s`) y `S7.06` (`42→30 s`, desplazando `S7.09` `-12 s`).
3. **Ajustes en Gozos (`s6/story.json`, `-134.5 s` en total):**
   - Intro `S6.01`: `17.0 s` → `13.0 s` (`-4.0 s`; locución `8.75 s` conserva `3.25 s` limpios; caption `familia` en `9.5 s`).
   - Lectura Gozos 1–11 (`S6.03..S6.23`): `-3.0 s` cada uno (`9.6–12.3 s`). Gozo 12 (`S6.25`): `-1.5 s` (`5.7 s`).
   - Estribillos (`S6.04..S6.26`): **`-8.0 s` exactos** (`26.1 s` → `18.1 s`), conservando las **7 líneas completas de la letra** con tiempos reescalados (`0.4, 2.8, 5.3, 7.8, 10.3, 12.8, 15.3 s`; cierre en `16.5 s`, incluido `S6.26`).
4. **Silencio incómodo en `S7.09` (*«Niño Jesús, ven a nuestra casa»*):** el cierre *«Terminamos como empezamos…»* se adelanta de `at=28.0` a `at=14.0` (`S7.09_2.mp3` dura `5.88 s`), acortando `S7.09` de `36.0 s` → `22.0 s` (`s7 total_s`: `136.0 → 122.0`).
5. **Gloria del minuto 20:33 (`S7.06`):** se reemplaza `s7/S3-05_gloria.png` por la versión más clara del Gloria (`s3/S3-03_gloria.png`, en `storyboard_text/` y `storyboard_text_hd/`; respaldo previo en `S3-05_gloria_v1_bak.png`).
6. **Páginas regeneradas y escaladas a `1920×1080`:** `s3/S3-04.png` (*Gracias por el mejor regalo*), `s7/S7-02_p1.png` (título *Oración al Niño Jesús*), `s7/S7-02_p2.png` (nueva ilustración derecha con nuestra familia canónica y `· Amén. ·` centrado) y `s6/S6-10.png` (Gozo 10 con letra grande, capitular `¡D` y perspectiva adaptada a la página).
7. **Duración oficial resultante:** **`21:50` (`1310 s`, 71 planos, `0 errors · 0 warnings`)**.

**Implica:** `assets/storyboard/s3/s5/s6/s7/story.json`, `assets/storyboard_text/{s3,s6,s7}/`, `assets/storyboard_text_hd/{s3,s6,s7}/`, `storyboard.json`, `output/storyboard*.html`, `output/dia_3_final.mp4`, `docs/STRUCTURE.md` y `docs/STATUS.md`.

---

## D-062 · 2026-12-18 · Regla de referencias canónicas en ChatGPT y automatización de Google Flow (`Veo 3.1 - Lite`)

**Decisión del productor y mejora de pipeline:**
1. **Referencias obligatorias en ChatGPT (`extra_refs`):** para evitar que ChatGPT invente personajes ajenos (p. ej. ruanas/sombreros) o aplique un tinte amarillo/sepia, `scripts/book_pages_spec.py` y `scripts/generate_book_pages_chatgpt.py` soportan múltiples imágenes adjuntas. Cuando una página incluya a la familia, **siempre** se adjuntan `characters/FAMILIA.png` y una escena canónica (p. ej. `s7/S7-03.png`) junto al libro base, exigiendo explícitamente paleta neutra fiel al original.
2. **Robustez de envío en ChatGPT:** `generate_book_pages_chatgpt.py` limpia `#prompt-textarea` (`Meta+a` + `Backspace`) y valida `entered_len >= 40` antes de enviar, evitando textos residuales y timeouts.
3. **Estrategia de animación común en Google Flow (sin pago extra):** `scripts/flow_animate.py` automatiza el ingreso al editor desde `flow.google.com` (`Animate image` / `Create video`) y valida estrictamente `Video · Frames · 16:9 · Veo 3.1 - Lite · x1 · Generating will use 10 credits` antes de enviar (nunca pulsa Upgrade/Buy). Las 5 escenas comunes seleccionadas (`S1-14`, `S5-01`, `S7-01`, `S1-03`, `S9-01`) consumirán `50` de los `250` créditos disponibles. Primer envío detenido de forma segura en el diálogo legal «Rights to use this image» (`250/250` créditos intactos) a la espera de que el usuario pulse `I agree` en Chrome.

**Implica:** `scripts/book_pages_spec.py`, `scripts/generate_book_pages_chatgpt.py`, `scripts/flow_animate.py`, `docs/PENDING_VISUAL_FIXES.md`, `docs/PIPELINE.md` y `docs/STATUS.md`.

---

## D-063 · 2026-12-18 · Misión del día acortada a `47 s` con narración común corta y render solo bajo pedido

**Decisión del productor:**
1. **Ahorro de tiempo en Bloque 8 (`72.0 s` → `47.0 s`, `-25.0 s`, total `21:25` / `1285 s`):**
   - `S8.01`: `0.0..6.0` (`6.0 s`)
   - `S8.02`: `6.0..12.0` (`6.0 s`)
   - `S8.03`: `12.0..28.0` (`16.0 s`; en `day_variants["1"]` y `day_variants["3"]` las 4 misiones se muestran juntas desde `at=1.0`)
   - `S8.04`: `28.0..40.5` (`12.5 s`)
   - `S8.05`: `40.5..47.0` (`6.5 s`)
2. **Narración corta y común en `S8.03` (sin leer cada misión):** se reemplaza la lectura de las 4 misiones por una sola frase común para los 9 días (*«Aquí tienen las cuatro misiones de hoy. Escojan cualquiera de las que están en pantalla y comprométanse a realizarla.»*), grabada con voz **Kevin Andrey** en `assets/common/narration/S8.03.mp3` (**`6.348 s`**, margen `+27.35 s`). Se retira `"S8.03"` de `DAY_SPECIFIC_NARRATION_IDS` / `DAY_SPECIFIC_IDS` (solo `S1-06`, `S4.01`, `S9.05` siguen siendo por día) y se respaldan los audios largos en `S8.03_v1_bak.mp3`.
3. **Regla permanente de renderizado:** **no** ejecutar `scripts/render_full_day.py` automáticamente tras ajustes de guion, tiempos o imágenes; renderizar **únicamente** cuando el productor lo pida explícitamente.

**Implica:** `assets/storyboard/s8/story.json`, `scripts/render_full_day.py`, `scripts/elevenlabs_generate.py`, `assets/common/narration/S8.03.mp3`, `storyboard.json`, `output/storyboard*.html`, `docs/STRUCTURE.md`, `docs/STATUS.md` y `docs/DECISION_LOG.md`.

## D-064 · 2026-12-18 · Día 4 («El Niño Jesús ora en el seno de María») armado completo, sin renderizar MP4

**Decisión del productor y producción ejecutada:**
1. **Alineación tradicional del Día 4:** `days/day_04.json` reescrito al título y texto tradicional (`days/consideraciones_tradicionales.json#dias.4`, 304 palabras; el título anterior «La noche de Belén» era inventado), a las 4 misiones del Día 4 (recogimiento frente al pesebre) y a las comidas (`ajiaco santafereño`, `arroz con coco`, `mute santandereano`). Añadido `day_variants["4"]` en `s4`, `s8` y `s9/story.json` (3 páginas × 3 fragmentos de lectura, lector Kevin Andrey, avance al Día 5). Iglesia ancla en `S1-01`: `co_santa_marta`.
2. **Nuevo `scripts/align_day.py`:** genera el JSON del día y sus `day_variants` desde la consideración, misiones y comidas; la configuración propia de cada día (reparto de páginas, preguntas, prompts) vive en `DAY_CONFIG`. `typeset_day_book_pages.py` lee de ahí el reparto de páginas. `build_storyboard_view.py` y `render_full_day.py` ya reconocen los Días 4–9 sin código por día.
3. **8 ilustraciones + 6 páginas (`assets/dia_4/`):** generadas con `image-generator` usando como referencia el Día 3 y `FAMILIA.png` (familia canónica, sin tinte amarillo, perrito con ojos cerrados al orar). Se regeneraron 5 por defectos (`S4-04` repetía `S1-06`; `S4-05` con personas de más y niña sin coletas; `S8-02` con dibujos en la página izquierda; `S9-02` con tamal y cuy del Día 3); los respaldos quedan como `*_v1_bak.png`. Escaladas a `1920×1080` (Real-ESRGAN) y maquetadas con `typeset_day_book_pages.py --day 4`.
4. **3 voces del día en ElevenLabs (`eleven_v4`, saldo `22,718` → `22,516`):** `S1-06` (Alexander, `11.0 s`), `S4.01` (Luz Mery, `5.5 s`) y `S9.05` (Alexander, `3.0 s`) en `assets/dia_4/narration/`. Cobertura **`52/52`**, sin desbordes.
5. **Sin render MP4 (D-063).** Visor `output/storyboard_dia4.html` y `preview.html` reconstruidos; `validate.py --sync` en `0 errors · 0 warnings`. La animación de `co_santa_marta` queda pendiente de la cuota gratis de Gemini.

**Implica:** `days/day_04.json`, `assets/storyboard/s4/s8/s9/story.json`, `assets/dia_4/`, `scripts/align_day.py`, `scripts/typeset_day_book_pages.py`, `scripts/build_storyboard_view.py`, `scripts/render_full_day.py`, `output/storyboard_dia4.html`, `output/preview.html`, `docs/STATUS.md`.

---

## D-065 · 2026-12-18 · Piloto Flow `S1-14` (Veo 3.1 Lite): 12 créditos por clip

**Resultado:** `assets/storyboard_video/s1/S1-14.mp4` (`4.03 s`, `1280×720`, `24 fps`, con pista de audio). Estilo Ghibli 2D conservado, sin deformaciones, texto ni marca de agua. Flow muestra ahora una confirmación de costo (**«Generate 1 video, costing 12 credits?»**) antes de generar; se aprobó con la autorización del productor. Saldo `250` → **`238`**. Registrado en `generation_log.json` (`storyboard_video/s1/S1-14`, `credits: 12`).
**Pendiente:** revisión del productor antes de la Fase 1 (≈`12` créditos por clip, no `10`). Se envía desde Home («Animate image») adjuntando la imagen por intercepción CDP del selector de archivos; `scripts/flow_animate.py` no está actualizado a esta interfaz.

**Implica:** `assets/storyboard_video/s1/S1-14.mp4`, `assets/generation_log.json`, `output/storyboard_dia3.html`, `docs/STATUS.md`.

---

## D-066 · 2026-12-18 · +1 s por lectura de Gozo, «ruega por nosotros los pecadores» y páginas Avemaría/Gloria en estilo Ghibli

**Decisión del productor y producción ejecutada:**
1. **+1 s a cada lectura de Gozo** (`S6.03`, `S6.05` … `S6.25`, 12 lecturas; el segundo extra va al final de cada lectura). Los estribillos (`S6.04` … `S6.26`) no cambian. Bloque 6: `351.4 s` → **`363.4 s`**; el video pasa de `21:25` a **`21:37` (`1297 s`)**, `0 errors · 0 warnings`.
2. **Avemaría corregido en todas partes:** «ruega por nosotros **los** pecadores» en `assets/storyboard/s5/story.json` (4 captions), `docs/LIBRETO.md` y `scripts/book_pages_spec.py`. La página `s5/S5-04_avemaria.png` (texto pintado dentro de la imagen) se rehízo.
3. **Páginas de respuesta Gloria ×3 y Avemaría en estilo Ghibli:** el fondo semirrealista y la «G» ornamental exagerada se reemplazaron por 3 fondos pintados en Ghibli con la página izquierda en blanco (`assets/common/book_clean_hd/`: `gloria_pesebre`, `gloria_jose`, `avemaria_anunciacion`) y texto escrito por Pillow con el nuevo `scripts/typeset_response_pages.py` (inicial discreta en rojo, cuerpo grande para TV, «Responde la familia:» y «· Amén. ·»). Páginas: `s3/S3-03_gloria` (`S3.08`), `s7/S3-05_gloria` (`S7.06`), `s5/S5-02_gloria` (`S5.14`) y `s5/S5-04_avemaria` (`S5.06/.07/.08/.13`). Originales como `*_v1_bak.png` en `storyboard_text/` y `storyboard_text_hd/`.
4. **Sin render MP4 (D-063):** `output/dia_3_final.mp4` quedó desactualizado respecto a estos cambios. Visores `storyboard*.html` y `preview.html` reconstruidos.

**Implica:** `assets/storyboard/s6/story.json`, `assets/storyboard/s5/story.json`, `assets/storyboard_text*/s3,s5,s7`, `assets/common/book_clean_*`, `scripts/typeset_response_pages.py`, `scripts/book_pages_spec.py`, `storyboard.json`, `docs/STRUCTURE.md`, `docs/LIBRETO.md`, `docs/STATUS.md`, `output/storyboard*.html`, `output/preview.html`.

---

## D-067 · 2026-12-18 · Gozos en verso centrado, páginas con curvatura, oración sincronizada, misiones/cierre más ágiles

**Decisión del productor y producción ejecutada:**
1. **Gozos (12 páginas):** se rehacen todas con Pillow, **sin letra capital**, **centradas y en verso** (dos coplas de cuatro versos, como se canta; `GOZO_VERSES` en `scripts/typeset_day_book_pages.py`, con verificación contra el texto del libro). Cuerpo ≈ 46–50 px en pantalla; llenan la guarda de la página. Originales como `S6-NN_v*_bak.png`.
2. **Curvatura de página:** nuevo `warp_curved()` (perspectiva + arco suave del centro, como la hoja abombada de la guarda floral). Se usa en gozos, consideración, reflexión y misiones (menos el libro plano de misiones).
3. **Consideración (días 1, 3, 4):** texto ajustado a la forma de la página; **sin capitular en las páginas 2 y 3** (la página 1 la conserva).
4. **Para reflexionar:** letra mucho más grande (≈48 px) y centrada; **la conversación baja de 30 s a 5 s** (`S4.07` 36 s → 15 s; bloque 4: `199` → `178 s`). Contador `5 s`.
5. **Misiones:** letra más grande (≈32 px de pantalla, autoajustada); narración `S8.01–S8.05` acelerada ×1.15 (`atempo`, originales `*_pre_tempo.mp3`) y pausas recortadas: bloque 8 `47` → `38.5 s`.
6. **Oración al Niño Jesús (`S7.02`):** la voz son 3 clips pero había 2 páginas con el texto partido a mitad. Ahora hay **3 páginas, una por clip** (`scripts/typeset_prayer_pages.py`), y cada página cambia justo cuando empieza su voz (`1.0`, `16.0`, `34.5 s`; páginas `0`, `15.7`, `34.2 s`). Se eliminan pausas muertas: bloque 7 `122` → `115.5 s`.
7. **Cierre (bloque 9):** **primero se despide y luego el villancico.** Orden nuevo: fin → compartir → *Hasta mañana* → *Gracias, que suene el villancico* → villancico → pantalla final. Narración común `S9.01–S9.03` ×1.1. Bloque 9 `122` → `107 s`. Día 9: la despedida («Gracias… nueve días») queda antes del villancico y la foto familiar sigue después; revisar al generar el Día 9.
8. **Total:** `21:37` → **`20:46` (`1246 s`)**, `0 errors · 0 warnings`. **Sin render MP4 (D-063).** `output/dia_3_final.mp4` queda desactualizado.
9. **Pendiente:** Día 2 (consideración con páginas comunes horneadas, 2 páginas por plano) y re-render cuando se pida.

**Implica:** `assets/storyboard/s4/s7/s8/s9/story.json`, `assets/storyboard_text*/s6,s7,s4,s8`, `assets/dia_1,3,4/book_pages_hd`, `assets/common/narration/S8.*,S9.01–03`, `assets/generation_log.json`, `scripts/typeset_day_book_pages.py`, `scripts/typeset_prayer_pages.py`, `scripts/align_day.py`, `scripts/build_storyboard_view.py`, `scripts/render_full_day.py`, `storyboard.json`, `docs/STRUCTURE.md`, `docs/STATUS.md`.

---

## D-068 · 2026-12-19 · Señal de la cruz, intención por día y copia de YouTube

**Decisión del productor:**
1. **Señal de la cruz (`S3.00a`):** el cierre queda «En el nombre del Padre, del Hijo y del Espíritu Santo. Amén.» Se mantienen las tildes. El audio `S3.00a.mp3` todavía dice la frase anterior y hay que regrabarlo.
2. **Intención por el mundo (`S3.00c`):** una frase distinta en `day_variants` de los días 1 a 9. `S3.00c` pasa a narración por día. Falta grabar las 9 voces.
3. **Libro de `S1-05`:** la lámina del libro abierto estaba al revés. La versión nueva está en `S1-05.png` y en `storyboard_hd`. El respaldo es `S1-05_v3_libro_reves.png`.
4. **YouTube:** títulos, descripciones y capítulos de los 9 días en `assets/youtube/publish.json`. Audiencia general, no Made for Kids, visibilidad pública. No se sube nada hasta cerrar el estribillo «Ven, ven, ven».

**Implica:** `assets/storyboard/s3/story.json`, `assets/storyboard/s1/S1-05.png`, `docs/LIBRETO.md`, `scripts/elevenlabs_generate.py`, `scripts/render_full_day.py`, `assets/youtube/publish.json`.

---

## D-069 · 2026-12-19 · Plan de lectura equitativo, voz de Paula y audio sobrio

**Decisión del productor:**
1. **Equidad de voces:** cada capítulo (día) reparte la lectura casi por igual entre Alexander, Luz Mery, Kevin Andrey y Paula Vanessa, y cada día cambia quién lee qué. Plan en `days/reading_plan.json` y `docs/READING_PLAN.md` (`scripts/reading_plan.py`, recocido simulado: equilibrio, diversidad entre días, costo).
2. **Paula Vanessa clonada** (`<ELEVENLABS_VOICE_PAULA_VANESSA en .env>`). Se acabaron las voces temporales (D-057).
3. **Sin duplicar créditos:** el hash de cada clip es `sha256(voice_id|eleven_v4|texto)`; si el par ya existe, el clip se copia (`REUSE`). Se grabaron 468 clips por día en `assets/dia_N/narration/` (52 × 9, incluido el Día 2), usando ~12.6k de ~21.4k créditos visibles.
4. **Sin «Oh» exaltado:** `tts_text()` quita las interjecciones solo del audio (Oración a la Virgen y similares); el texto del libro no cambia. Clips afectados: `S3.00b_2`, `S5.03_2`, `S5.10_1`, `S7.02_1/2/3`.
5. **Señal de la cruz (`S3.00a`)** regrabada con el texto nuevo y **9 intenciones por el mundo (`S3.00c`)** grabadas, una por día.
6. **Ajuste de ventanas:** `scripts/fit_narration.py` (tempo fijo Bloque 8 ×1.15, `S9.01–03` ×1.10, ajuste ≤1.12); respaldos `*_pre_tempo` / `*_pre_fit`.
7. **Incidente `S5.09` (Paula, 115 s):** quedó texto sobrante en el editor de ElevenLabs. El clip se apartó como `*_bad_leftover_text.mp3`, `elevenlabs_generate.py` ahora compara el contador de caracteres con el texto antes de generar, y se regrabó.
8. **Día 2 no se perdió:** vive como base en las carpetas comunes y ahora también tiene `assets/dia_2/narration/`; no se regeneró nada.
9. **Imágenes con ChatGPT (Gemini sin cuota):** `scripts/generate_day_assets_chatgpt.py`. Con 3 referencias ChatGPT tardaba ~10 min por imagen; con la referencia del trabajo + `FAMILIA.png` tarda ~2–4 min y mantiene la familia canónica.

**Pendiente de oído (no verificable por mí):** escuchar los clips sin «Oh» y los primeros clips de Paula.

**Implica:** `pipeline.audio.json`, `scripts/reading_plan.py`, `scripts/fit_narration.py`, `scripts/elevenlabs_generate.py`, `scripts/generate_day_assets_chatgpt.py`, `days/reading_plan.json`, `docs/READING_PLAN.md`, `docs/AUDIO.md`, `assets/dia_*/narration`, `assets/generation_log.json`.

---

## D-070 · 2026-12-19 · Gozos grabados, estribillo instrumental y renders completos

**Decisión del productor:**
1. **Gozos grabados (12 por día, 108 clips):** cada gozo tiene una voz fija de la familia (`days/reading_plan.json` → `gozos`), la misma en los 9 días. El reparto es aleatorio pero equilibrado, sin rotar. Clips `S6.*.mp3` en `assets/dia_N/narration/`.
2. **Estribillos sin voz:** el «¡Ven, ven, ven!» y los demás estribillos **no se graban**. Quedan solo con la cama instrumental `bed_recogimiento.mp3`. Esto cierra la decisión abierta de D-054 y la pista de Suno.
3. **Consideración del día (`S4.02`, `S4.04`, `S4.05`):** lectura con voz de la familia (`lector`). El Día 4 ya la tiene (9 clips). Días 1–3 y 5–9 quedan **pendientes de créditos de ElevenLabs** (≈14k caracteres; saldo restante ≈5.2k).
4. **Render:** `scripts/render_full_day.py` toma los gozos y las consideraciones como `lector` (una voz por gozo), y `scripts/elevenlabs_generate.py` hace lo mismo al generar.
5. **Ajuste de ritmo `S4.04_2`:** `atempo` ×1.03 para que entre en la ventana (respaldo `S4.04_2_pre_fit.mp3`). Pendiente de registrar en `generation_log.json`.
6. **Imágenes Día 9 completas (9/9 `raw`):** `D9-S4-05`, `D9-S4-07`, `D9-S8-02`, `D9-S9-02`, `D9-S9-03` generadas en ChatGPT; `D9-S9-02/03` con prompt anti-libro (verificadas: escena completa de la habitación). Escaladas y tipografiadas (`book_pages_hd/`, `scenes_hd/`).
7. **Animaciones de iglesia (Gemini gratis):** `co_santa_marta` (10 s, 720p) el día 19; `co_cali_ermita` y `co_monserrate` el día 20 tras reiniciar la cuota diaria (el día 19 "Create video" estaba deshabilitado). Las tres en `assets/common/churches/*.mp4`.
8. **Clip Flow recuperado:** `S7-01` (Veo 3.1 Lite, 12 créditos ya gastados) copiado a `assets/storyboard_video/s7/S7-01.mp4`. No se gastó nada más en Flow.
9. **Renders:** `output/dia_N_final.mp4` se rehacen con gozos y consideraciones. Los anteriores quedan como `*_v1_anterior.mp4`. Día 4: `1246.9 s`, 73 clips. El resto se renderiza en serie.

**Implica:** `scripts/render_full_day.py`, `scripts/elevenlabs_generate.py`, `scripts/gemini_animate.py` (envío por clic en el botón), `days/reading_plan.json`, `assets/dia_9/*`, `assets/common/churches/*.mp4`, `assets/storyboard_video/s7/S7-01.mp4`, `output/dia_*_final.mp4`, `output/preview.html`.

---

## D-071 · 2026-12-20 · Animación de las 5 iglesias que faltaban

**Decisión:** animar las iglesias ancla que seguían fijas, con gente caminando y luces vivas, sin un giro 360 (un giro completo inventa la parte de atrás y deforma el edificio). Cada clip es un recorrido lento anclado a la pintura.

- Gemini (gratis, 10 s, 720p): `co_zipaquira`, `co_villa_leyva`, `co_las_lajas`.
- La cuota de «Create video» se agotó ahí. Flow (12 créditos c/u, 4 s, 720p): `ec_quito_basilica`, `ve_caracas_catedral`.
- El render hace loop silencioso si el plano dura más que el clip.

**Implica:** `assets/common/churches/*.mp4`, `assets/common/churches.json` (`video_done`). Hay que re-renderizar los días 1, 2, 6, 7 y 8 para que entren en `output/dia_N_final.mp4`.

---

## D-072 · 2026-12-20 · Estribillo de los gozos con «Colombia Navideña»

**Decisión del productor:** el estribillo «¡Ven, ven, ven!» usa la pista generada en ElevenLabs Music, «Colombia Navideña» (23 s, acoustic/folk), guardada en `assets/common/gozos_estribillo.mp3`. No se graban voces de la familia encima.

**Cómo entra:** `scripts/render_full_day.py` la pone 0.6 s después de que termina la lectura de cada gozo (no al inicio del plano, porque ahí la voz todavía suena) y la deja completa, sin recorte (`S6.04` … `S6.26`). Dura 23 s y el hueco entre lecturas es ~18 s, así que el final sigue un poco por debajo de la lectura siguiente.

**Implica:** re-render de cada día para oírla. El Día 5 es el primero con esta pista.

---

## D-073 · 2026-12-20 · Sin número al azar, sin figuras del pesebre, gozos con tiempo

**Decisión del productor:**
1. Quitar el bloque «Lector al azar» (números del 1 al 50). `s2/story.json` queda con `omit_from_day`, así que no entra en la duración ni en el próximo render.
2. Quitar los planos que pedían colocar la figura de María (`S5.02`) y la de San José (`S5.09` ya no lo dice; solo queda el título de la oración).
3. Cada lectura de gozo dura hasta que termina el audio, y cada estribillo dura 24.5 s para que «Colombia Navideña» (23 s) acabe unos 2 s antes de la lectura siguiente.

**No se renderizó.** Los MP4 actuales siguen con la versión anterior. La duración nueva del día, cuando se vuelva a armar, es **22:02**.

**Implica:** `assets/storyboard/s2`, `s5`, `s6`, `scripts/build_storyboard_view.py`, `scripts/validate.py`. `validate.py --sync`: 0 errores, 0 advertencias.

---

## D-074 · 2026-12-21 · Páginas del libro definitivas y consideración sin silencios

**Decisión del productor:** la consideración sigue en 3 páginas por día, pero es una sola lectura: no debe haber silencios entre páginas. Corregir la curvatura del texto en todas las páginas de prosa. No se regenera ninguna ilustración (Gemini/ChatGPT): todo es tipografía con Pillow.

**Tiempos (`scripts/retime_readings.py`):** cada fragmento del lector empieza cuando termina el anterior (0.4 s de respiro dentro de la página, 0.9 s al pasar de página) y cada página dura lo que dura su voz. Usa los MP3 grabados (hoy solo el Día 4) y estima el resto con las palabras por segundo medidas (2.68). Guarda `duration_s` en los `day_variants` de `s4/story.json` (el Día 2 en los planos base). **Hay que volver a correrlo después de grabar cada consideración.** Día 4: los silencios de 5–10 s entre páginas pasan a 0.9 s y la consideración baja de 2:36 a 2:08.

**Curvatura (`scripts/page_warp.py`):**
- `regular=True` usa una sola pendiente y un arco suave para el borde de arriba y el de abajo: las líneas ya no se abren en abanico cuando la enredadera de arriba está más inclinada que la de abajo.
- La hoja de texto toma la forma de la ventana de cada página (`fitted_sheet`), así que las letras ya no se comprimen. La Salve, las oraciones a la Virgen y San José, el Padre Nuestro y la Oración al Niño Jesús estaban hasta 30 % más angostas.

**Maquetación:** texto alineado a la izquierda (sin los huecos de la justificación), interlineado 1.32, márgenes más cerca de las enredaderas y tope de tamaño para que una página corta no se vea gigante junto a las otras. El texto de las páginas de la consideración sale de los subtítulos `libro` (fuente de verdad) con los párrafos tradicionales.

**Textos corregidos:**
- Misión 3 del Día 7: «Elegir a alguien para que mañana lea la consideración en voz alta.»
- Comillas « » en las misiones de los Días 1 y 8 y en la consideración de los Días 2 y 9.
- Día 5: «… ¡cuán», «día!», «beatífica», «eternidad. Iba».
- Quitadas las referencias al sorteo («Lee la persona sorteada», «El lector sorteado») en s1, s4, s6, `align_day.py` y el visor.

**No se renderizó.** Respaldos: `assets/dia_N/book_pages_hd_v2_bak/`, `*_vN_bak.png` en `storyboard_text*/` y `s4/story_pre_retime_bak.json`.

**Implica:** `scripts/page_warp.py`, `typeset_day_book_pages.py`, `typeset_common_pages.py`, `typeset_response_pages.py`, `typeset_prayer_pages.py`, `retime_readings.py`, `render_full_day.py` (la consideración ya no cae a `common/` en días distintos al 2). `validate.py --sync`: 0 errores, 0 advertencias.

---

## D-075 · 2026-12-21 · Los 12 gozos animados con Google Flow

**Decisión del productor:** animar los 12 gozos (páginas `S6-01`…`S6-12`) con Flow.

**Proceso:** `scripts/animate_gozos_flow.py` anima la ilustración limpia `assets/storyboard_hd/s6/S6-NN.png` (hoja izquierda en blanco) con Veo 3.1 Lite, 4 s, 720p, 12 créditos por clip (144 en total, sin tocar Upgrade/Buy). Crudos en `assets/storyboard_video/s6/flow_raw/S6-NN.mp4`. El prompt prohíbe texto y deja la cámara fija; la IA nunca dibuja texto.

**Texto:** `scripts/composite_gozo_videos.py` pega la página izquierda tipografiada (`assets/storyboard_text_hd/s6/S6-NN.png`) sobre cada clip con un borde suave en el lomo del libro, escala a 1080p y alarga el clip con ping-pong (7.9 s). Resultado en `assets/storyboard_video/s6/S6-NN.mp4`; `render_full_day.resolve_video_override` lo toma y hace loop hasta el final de la lectura. El visor (`build_storyboard_view.py`) ahora también usa clips animados en planos con texto nativo.

**Arreglo en `flow_animate.py`:** solo toma el video cuando la fuente es `flow-content.google` (antes tomaba un marcador de posición y el `fetch` fallaba).

**Registro:** `generation_log.json` → `storyboard_video/s6/flow_raw/S6-NN` y `storyboard_video/s6/S6-NN`. **No se renderizaron los 9 días** (D-063); el próximo render ya incluye los clips. Los estribillos siguen con `S6-13`.

**Implica:** `animate_gozos_flow.py`, `composite_gozo_videos.py`, `flow_animate.py`, `build_storyboard_view.py`. `validate.py --sync`: 0 errores, 0 advertencias.

---

## D-076 · 2026-12-21 · Día 2: página 2 de la consideración con ilustración propia

**Problema:** en el Día 2, la portada del día (`S1-06`) y la página 2 de la consideración (`S4-04`) usaban la misma ilustración (el ángel con María). Además, el texto de la página 2 no seguía las enredaderas, dejaba un hueco en blanco arriba y salía pequeño.

**Imagen:** se generó una nueva `S4-04` en el hilo fijo de ChatGPT, con el libro de `S6-01` y a María de `S4-03` como referencia: retrato de María en el momento del «sí», sin ángel, con una pluma que cae, lirios y una lamparita. La anterior queda como `S4-04_v2_angel_repetido.png` en `storyboard/`, `storyboard_hd/` y `storyboard_chatgpt/`; el prompt anterior, en `prompts_pre_d076_bak.json`. Escalada a 1080p con Real-ESRGAN.

**Maquetación (`typeset_common_pages.py`, `EXACT_FIT`):** esta página usa el parche exacto de las enredaderas (sin la regularización de una sola pendiente), márgenes más ajustados, interlineado 1.28 y letra 59 (antes 57), sin hueco arriba. El respaldo es `S4-04_p1_v4_bak.png` en `storyboard_text_hd/s4/`.

**Cambios de código:** `chatgpt_generate.py` ahora también encuentra el botón «Enviar» cuando ChatGPT está en español o portugués (sin eso la imagen no se enviaba). No se renderizó ningún día.

**Implica:** `assets/storyboard/s4/prompts.json`, `S4-04*`, `typeset_common_pages.py`, `typeset_day_book_pages.py`, `chatgpt_generate.py`. `validate.py --sync`: 0 errores, 0 advertencias.

---

## D-077 · 2026-12-21 · Portadas de los 9 días

**Nombre:** «portada» es la página «Día N: título» (`S1-06`, `D{N}-S1-06`).

**Revisión:** títulos con palabras sueltas o cortes malos («hombre», «María», «por / qué Belén»), «Día N:» sin jerarquía y papel de la página izquierda muy distinto entre días (los días 5, 6 y 7 más pálidos y grisáceos). La paleta de las ilustraciones quedó dentro de un rango parecido en los 9 días (el Día 1 es el más frío); no se regeneró nada con Gemini.

**Cambios (`scripts/typeset_covers.py`, `balanced_lines` en `typeset_day_book_pages.py`):**
- Títulos y resumen en líneas equilibradas (primero se corta después de los dos puntos) y título al 1.1× del cuerpo.
- «Día N:» en el rojo de las capitulares (`INK_ACCENT`).
- El papel de la izquierda se lleva al tono del Día 3. Las versiones con el tono unificado se guardan en `assets/covers_tone_hd/`; los `book_clean_hd` originales no se tocan.
- Cuerpo de 98–100 px de hoja (≈ 49–50 px en pantalla), igual en todas las portadas.

**Respaldos:** `D{N}-S1-06_vN_bak.png` (y `storyboard_text/s1/S1-06_vN_bak.png` para el Día 2). **No se renderizó ningún día.**

**Implica:** `typeset_covers.py`, `typeset_day_book_pages.py`. `validate.py --sync`: 0 errores, 0 advertencias.

---

## D-078 · 2026-12-21 · Las 9 portadas animadas

**Decisión del productor:** animar las 9 portadas con Flow, y que el libro se abra.

**Cómo:** Flow anima la ilustración limpia (hoja izquierda en blanco): la escena de la derecha cobra vida y la vela de la mesa parpadea. La cámara no se mueve y la IA no escribe texto. `scripts/composite_cover_videos.py` pone encima la página tipografiada y, al inicio, abre un libro cerrado sobre la mesa (~1.2 s) hasta llegar a la portada. El clip dura 17 s, así que dentro del plano de 11.5 s el libro se abre una sola vez.

**Créditos:** Días 1–8 con Veo / Omni a 720p (12 créditos; el Día 8 costó 18). El Día 9 salió a 360p (4 créditos), que era lo que quedaba; a 720p pedía 12. No se tocó Upgrade. El saldo quedó en 0; se renueva el 2027-01-01. El Día 9 se puede rehacer entonces.

**Dónde:** crudos en `assets/storyboard_video/covers/flow_raw/`, finales en `assets/storyboard_video/covers/D{N}-S1-06.mp4`. El visor y `render_full_day.py` los usan en el plano `S1-06`. **No se renderizó ningún día.**

**Implica:** `animate_covers_flow.py`, `composite_cover_videos.py`, `build_storyboard_view.py`, `render_full_day.py`. `validate.py --sync`: 0 errores, 0 advertencias.

## D-079 · 2026-12-21 · Se quita la apertura falsa de las portadas

**Decisión del productor:** la apertura del libro hecha por código se veía horrible (rectángulo rojo plano, páginas aplastadas). Nada de animaciones hechas por código: se cortan esos fotogramas.

**Cambio:** `scripts/composite_cover_videos.py` ya no genera apertura. Las 9 portadas (`assets/storyboard_video/covers/D{N}-S1-06.mp4`) empiezan directo en el libro abierto con la animación de Flow (15.8 s; el Día 8, 23.8 s). Corrige D-078 en ese punto.

**Respaldos:** `D{N}-S1-06_con_apertura_bak.mp4` en la misma carpeta; el script anterior quedó en `/tmp` (no versionado). Una apertura real del libro con IA, si se quiere, se pide a Flow cuando se renueven los créditos (2027-01-01).

**Render:** `dia_6_final.mp4` se re-renderizó con la portada nueva. Los demás días siguen con la portada anterior hasta que se pida su re-render.

## D-080 · 2026-12-21 · Oración al Niño Jesús pasa de 3 a 2 páginas

**Decisión del productor:** convertir las 3 páginas de `S7.02` en 2, cada una con una ilustración de referencia distinta, generadas con Gemini en el hilo fijo.

**Cambio:**
- `S7-02a.png`: Niño Jesús en el pesebre con María y José (refs `S7-02.png` + `S7-01.png`).
- `S7-02b.png`: la familia canónica rezando ante el nacimiento, perrito con los ojos cerrados (refs `S7-02.png` + `FAMILIA.png` + `S7-03.png`).
- Ambas escaladas a `1920×1080` (`storyboard_hd/s7/`) y maquetadas con Pillow por `typeset_prayer_pages.py` (una base por página). Trabajos de Gemini en `assets/storyboard/s7/prayer_jobs.json`.
- `story.json` de S7: los dos primeros libros se fusionaron (79 palabras, `at` 1.0); la página 2 queda en `at` 34.5. Las 3 voces `S7.02_1/2/3` no cambian.
- `validate.py`: `PAGE_WORD_LIMIT_BY_SHOT = {"S7.02": 80}` (la página 1 supera las 55 palabras; letra más pequeña aceptada por el productor).
- `generate_day_assets_gemini.py` acepta `refs` (varias imágenes por trabajo).
- Visor: páginas en 0.0 y 34.2 s. La página 3 anterior quedó como `S7-02_p3_retirada_3pag_bak.png`; `book_pages_spec.py` ya no genera estas páginas con texto de IA.

**Render:** no se renderizó ningún video; el próximo render de cada día usará las 2 páginas.

## D-081 · 2026-12-21 · 9 imágenes de «Para reflexionar» y pausas más cortas al inicio

**Decisión del productor:** la imagen de «Para reflexionar» era siempre la misma, y había tiempos muertos entre las primeras escenas.

**Imágenes:** 9 ilustraciones distintas (una por día) generadas con Gemini en el hilo fijo, con la familia canónica en un lugar y una acción propios según la pregunta del día (trabajos en `assets/storyboard/s4/reflection_jobs.json`). Quedan en `assets/dia_N/book_clean_hd/DN-S4-07.png` (respaldos `_v1_bak`). El Día 2 ahora tiene la suya (`dia_2/…`, registrada en `build_storyboard_view.py`). El texto lo maqueta `scripts/typeset_reflection_pages.py`.

**Tiempos:** `scripts/tighten_pauses.py` ajusta `S1-10`, `S1-11`, `S3.00a`, `S3.00c`, `S3.01` y `S3.02`: la voz entra a 0,5 s (0,3 s en la vela) y la escena termina 0,6–0,9 s después de que acaba la voz. El Día 2 fija la duración base en `story.json`; los demás días usan `duration_s` en sus `day_variants` según la duración real de su voz. Cada día queda entre 13,6 y 16,4 s más corto.

**Render:** no se renderizó ningún video; el siguiente render de cada día usa las pausas nuevas y las imágenes nuevas.

## D-082 · 2026-12-21 · Quien lee la oración lidera el rezo, pausas y final más ágiles

**Decisión del productor:** (1) quien lee una oración dice también lo que sigue; (2) quitar silencios incómodos en Benignísimo Dios; (3) título en esa página; (4) final más ágil y sin villancico; (5) planear nuevas pistas en Suno.

**Voces:** `reading_plan.py` agrupa por día: Benignísimo (`S3.03_*`, `S3.05`) → Glorias `S3.08_*`; Virgen (`S5.03_*`) → Avemarías `S5.06–08`; San José (`S5.10_*`) → `S5.09`, Padre Nuestro, Avemaría y Gloria (`S5.12–14`); Niño Jesús (`S7.02_*`) → Glorias `S7.06_*` y petición `S7.09_*`. `days/reading_plan.json` actualizado (106 clips reasignados). 98 clips se reutilizaron por hash (gratis); 3 clips nuevos de Paula (≈300 caracteres). Copia previa: `/tmp/reading_plan_pre_leaders.json` (no versionada).

**Pausas:** `scripts/tighten_ending.py` calcula por día el segundo tramo de Benignísimo (`yo, en nombre…` entra 0,35 s después de acabar el primero), la continuación `suplicándote…` (0,3 s), la petición al Niño (4 s de silencio, respuesta «Escúchanos, Niño Jesús» en lugar de «ven a nuestra casa»), las misiones (sin silencio entre las escenas y sin el subtítulo «1 · 2 · 3 · 4») y el bloque de compartir.

**Título:** la página de Benignísimo Dios dice *Oración para todos los días* (`typeset_common_pages.py`, respaldo `S3-03_v4_bak.png`).

**Final (bloque 9, ahora «Compartir y cierre»):** la narración «si alguien tiene algo para compartir… compartan algo en familia» se parte en dos escenas: platos típicos del día (9 imágenes nuevas con los 3 platos de `comidas_tipicas.json`, `assets/dia_N/scenes_hd/DN-S9-comidas.png`, título en pantalla) y después la familia compartiendo. Luego «Hasta mañana», «Gracias a todos por acompañarnos.» (sin nombrar el villancico; clips nuevos) y una pantalla final de 10 s. Se quitó `S9.04` (60 s en silencio). El bloque pasa de 1:47 a 0:30.

**Validador:** `validate.py` revisa cada día contra sus propios tiempos y voces; `PAGE_WORD_LIMIT_BY_SHOT` y `SPLIT_NARRATION_SHOTS` documentan las excepciones.

**Música:** `docs/MUSIC_PLAN.md` (la siguiente pista de Suno: *Gozos alegre* con xilófono).

**Render:** no se renderizó ningún video; el siguiente render de cada día usa todo lo anterior.

## D-083 · 2026-12-21 · Oración al Niño Jesús con letra más grande y botón Aprobar que oculta

**Texto:** las dos páginas de la oración (`typeset_prayer_pages.py`) usan ahora la ventana completa del papel (márgenes 0, relleno 40 px, tope 72 px): la página 1 pasa de ≈50 a 65 px y el texto llega hasta las guías de la viña, sin hueco arriba. Respaldos `S7-02_p*_vN_bak.png`.

**Ajuste posterior:** cada línea de la oración se centra horizontalmente (`center_lines` en `render_dropcap_prose`, desactivado por defecto) y se usa interlineado 1,26 y margen lateral 42 px: la página 1 queda en 67 px.

**Preview:** cada imagen de `galeria_paginas.html` tiene **Aprobar**; la aprobada se oculta (también las secciones que quedan vacías). La sección «Storyboard visual» de `preview.html` también oculta lo aprobado. Ambas tienen el interruptor **Mostrar aprobadas** para deshacer. Estado en `localStorage` del navegador (`novena_galeria_aprobadas_v1`, `novena_aprobadas_v1`).

**Render:** no se renderizó ningún video.

## D-084 · 2026-12-21 · La oración al Niño Jesús cambia de página en «Ayúdanos»

**Decisión del productor:** la página 1 llega solo hasta «nuestra miseria» y la página 2 empieza en «Ayúdanos». La ilustración de la página 2 no es la familia: tiene que ver con la oración.

**Texto:** `story.json` de S7. Página 1, 68 palabras, termina en «nuestra miseria.» Página 2, 60 palabras, abre con «Ayúdanos a llevar una vida santa…» y sigue con «Concédenos…». Las tres voces no cambian. El cambio de página queda en 28,5 s (imagen) y 28,8 s (texto), que es cuando la segunda voz dice «Ayúdanos» (pausa medida en `S7.02_2.mp3` a los 12,9 s de ese clip, que entra a los 16 s). Las dos páginas quedan en 72 px, centradas.

**Imagen:** Gemini, hilo fijo, trabajo `S7-02b-nino-bendice` en `prayer_jobs.json`. Referencias `S7-02.png` y `S7-01.png`. El Niño despierto en el pesebre, una mano en bendición, la estrella y María y José pequeños al fondo. Sin familia moderna. La ilustración anterior quedó en `S7-02b_familia_bak.png` (también en `storyboard_hd`). Escalada a 1920×1080 y maquetada con `typeset_prayer_pages.py`.

**Render:** no se renderizó ningún video.

## D-085 · 2026-12-21 · El Padre Nuestro deja la ilustración de San José

**Decisión del productor:** cambiar la imagen de referencia del Padre Nuestro. La de San José carpintero se queda para la oración a San José (`S5-02.png` no se tocó).

**Imagen:** Gemini, hilo fijo, trabajo `S5-02-padrenuestro-cielo` en `assets/storyboard/s5/padrenuestro_job.json`. Referencia del libro: `S5-02.png`. Página derecha nueva: el cielo abierto en luz suave, y abajo el pan de cada día, una copa, una vela y espigas. Sin personas. Quedó en `storyboard/s5/S5-02_cielo.png` y escalada a `storyboard_hd/s5/S5-02_cielo.png`.

**Texto:** `typeset_response_pages.py` maqueta el Padre Nuestro sobre esa base. La página anterior quedó como `S5-02_padrenuestro_v3_bak.png`.

**Render:** no se renderizó ningún video.

**Ajuste de centrado (21-dic, después de D-085):** el Padre Nuestro corre el texto 85 px hacia la derecha (`CENTER_DX` en `typeset_response_pages.py`, solo para esa página), porque la línea de texto quedaba un poco a la izquierda entre las viñas. Gloria y Avemaría no cambian.

## D-086 · 2026-12-21 · Comentarios de la galería: centrar Oración para todos los días y Oración a la Virgen

**Decisión del productor (comentarios en `galeria_paginas.html`):** centrar el texto de `S3.03` (Benignísimo) y de `S5.03` (Virgen), y colocar título a la oración de la Virgen. `S3.05` y `S5.10` no tenían comentario y no cambian.

**Título:** `S5.03` no tenía título en el libro. Ahora dice *Oración a la Virgen María* (`assets/storyboard/s5/story.json`, mismo formato que *Oración a San José*).

**Centrado:** `render_dropcap_prose` tiene `center_lines` y `center_dx`. Con `center_lines`, cada línea va centrada y la inicial pasa a ser una letra más grande dentro de la primera línea (sin capitular, igual que el Padre Nuestro). `center_dx` corre el bloque y el título hacia la derecha para quedar entre las viñas. Valor 60 px en ambas páginas (`CENTER_DX` en `typeset_common_pages.py`); solo `S3-03.png` y `S5-01.png` usan `CENTERED_LINES`.

**Respaldos:** `S3-03_vN_bak.png` y `S5-01_vN_bak.png` en `storyboard_text_hd`.

**Render:** no se renderizó ningún video.
**Validador:** el límite de 55 palabras por página (`BOOK_FORMAT.md`) cuenta solo el cuerpo del libro; el título no. Sin este cambio, la Virgen (52 palabras de cuerpo + 5 de título) fallaba la validación.
**Ajuste de la Virgen (21-dic, después de D-086):** `S5-01` corre el bloque 85 px a la derecha y lo nivela con una rotación de +1° del pliego de texto antes de deformarlo sobre la página (`TILT_DEG`). Para que la línea más larga no toque el borde de la página, esa página usa un margen lateral de 100 px (`CENTER_MARGIN`), y por eso el título pasa a dos líneas («Oración a la / Virgen María»). El texto no se generó con IA: lo dibuja Pillow.

## D-087 · 2026-12-21 · Oración a San José centrada como la de la Virgen

**Decisión del productor:** centrar cada línea de la oración a San José (`S5.10`), con el título y el «· Amén. ·» centrados, igual que la de la Virgen.

**Cambio:** `s5/S5-02_sanjose.png` entra en `CENTERED_LINES` y en `CENTER_DX` (60 px) de `typeset_common_pages.py`. Texto y título sin cambios. Respaldo `S5-02_sanjose_vN_bak.png`.

**Render:** no se renderizó ningún video.
**Amén centrado (después de D-087):** en `render_dropcap_prose` el «· Amén. ·» ahora usa el mismo `center_dx` que las líneas, así queda bajo «en el cielo». Se regeneraron San José y la Virgen (`S5-01`) con ese criterio.

## D-088 · 2026-12-21 · Oración para todos los días: continuación centrada

**Decisión del productor (galería):** «Centrar texto» también en `S3.05` (continuación de Benignísimo, «suplicándote…» y «· Amén. ·»). `S3.03` ya estaba centrada (D-086).

**Cambio:** `s3/S3-05.png` entra en `CENTERED_LINES` y en `CENTER_DX` (60 px) de `typeset_common_pages.py`. Texto sin cambios. Respaldo `S3-05_vN_bak.png`.

**Render:** no se renderizó ningún video.

## D-089 · 2026-12-21 · Enderezar el texto de Benignísimo (S3.03 y S3.05)

**Decisión del productor:** las dos páginas centradas se veían inclinadas.

**Causa:** la ventana de texto del pliego base de cada página está girada (medida con `page_warp.detect_patch` y `regular_patch`): unos −1,9° en `S3-03` y −2,7° en `S3-05`. El texto sigue esa ventana.

**Cambio:** `TILT_DEG` de `typeset_common_pages.py` gira el pliego de texto antes de deformarlo: −1,9° en `s3/S3-03.png` y −2,7° en `s3/S3-05.png`. `S5-01` y `S5-02_sanjose` no cambiaron: su ventana ya está casi nivelada.

**Render:** no se renderizó ningún video.

**Corrección de D-089 (mismo día):** el giro de −1,9° nivelaba las líneas pero inclinaba más las columnas (la ventana de `S3-03` está deformada: borde horizontal −1,9° y borde vertical −2,1°). Se reemplazó por `LEVEL_WINDOW` en `typeset_common_pages.py`: `level_sheet()` pre-deforma el pliego con la inversa de la parte lineal de la ventana (`detect_patch` + `regular_patch`), así las líneas quedan niveladas (≈0,2° medidos) y el bloque vertical. `S3-03` y `S3-05` usan `LEVEL_WINDOW`. `S3-03`: corrimiento 95 px y margen 150 px (letra 66 px); `S3-05`: 60 px y margen 90 px. `TILT_DEG` queda solo para `S5-01`.

**Márgenes de la página 1 (S3.03):** margen lateral de 150 a 120 px (`CENTER_MARGIN`), letra 70 px. Revisado: ninguna línea toca el borde.
**Página 1 (S3.03), ajuste final:** margen lateral 90 px (líneas más anchas, letra 72 px) y corrimiento 60 px, para que ninguna línea toque el borde derecho.
**Página 2 (S3.05):** letra igualada a la página 1 (tope de 72 px con `MAX_SIZE`); margen 90 px y corrimiento 60 px sin cambios.

## D-090 · 2026-12-22 · Recogimiento A/B por día y finale de la novena

**Decisión del productor:** (1) alternar la cama de recogimiento entre la original y una variación muy parecida para que los días no suenen todos iguales; (2) usar los **finales** de ambas pistas para cerrar la novena en el Día 9; (3) documentarlo.

**Recogimiento:**
- **A** `bed_recogimiento.mp3` → días impares (1, 3, 5, 7, 9).
- **B** `bed_recogimiento_b.mp3` (desde `Movies/2026-12-22 00-10-18.mkv`, ≈ −18 LUFS) → días pares (2, 4, 6, 8).
- Selección en `scripts/render_full_day.py` → `resolve_recogimiento_bed(day)`.

**Cierre:**
- Días 1–8: `outro_cierre.mp3` (MKV 22-12-42).
- **Día 9:** `outro_novena_finale.mp3` = final A (144–168 s) + final B (152–169 s), una sola vez en el bloque 9 → `resolve_cierre_bed(9)`.

**Docs:** `docs/MUSIC_PLAN.md`, `assets/common/recogimiento_bed_work/CUTS.txt`, entradas en `assets/generation_log.json`.

**Render:** el siguiente `render_full_day.py --day N` aplica la rotación; el Día 9 usa el finale de novena.

## D-091 · 2026-12-22 · Consideración 1 del Día 1 con nueva ilustración celeste

**Decisión del productor:** la página 1 de la consideración del Día 1 (`D1-S4-02`) se veía casi igual a la página 2 y al título. Se cambia la ilustración por una escena celeste sin montañas, río ni personas (cielo estrellado, nubes y una luz central).

**Cómo:** `assets/dia_1/reflection_fix_jobs.json` → ChatGPT (Gemini seguía con límite) → `assets/dia_1/raw/D1-S4-02_v2_gen.png` → Real-ESRGAN 1920×1080 → `book_clean_hd/D1-S4-02.png` → `typeset_day_book_pages.py --day 1`. Respaldos: `book_clean_hd/D1-S4-02_pre_celeste_bak.png`, `book_pages_hd_pre_celeste_bak/`.

**También:** `book_pages_hd/D1-S4-04.png` estaba truncado; quedó regenerado y verificado. Galería `output/galeria_paginas.html` reconstruida.

## D-092 · 2026-12-22 · Consideraciones 1 de los Días 2 y 3 con ilustraciones distintas

**Decisión del productor:** en el Día 2 la página 1 de la consideración era casi igual a la del título; en el Día 3 las primeras cuatro páginas se parecían (bebé en el pesebre). Se cambian: Día 2 `S4-02_p1` (ahora casa de Nazaret de noche, sin personas) y Día 3 `D3-S4-02` (colinas de Belén con estrella y ovejas) y `D3-S4-04` (interior de establo con puerta abierta, sin personas).

**Cómo:** ChatGPT con referencia del libro (Gemini seguía con límite) → Real-ESRGAN 1920×1080 → `typeset_common_pages.py` (Día 2, galería común) y `typeset_day_book_pages.py --day 3`. Respaldos: `*_pre_nazaret_*` / `*_pre_belen_bak.png` / `*_pre_establo_bak.png` y `book_pages_hd_pre_belen_bak/`.

**Render:** no se renderizó ningún video. Galería `output/galeria_paginas.html` reconstruida.

## D-093 · 2026-12-22 · Consideración 1 del Día 5 con ilustración distinta

**Decisión del productor:** en el Día 5 la página 1 de la consideración era casi igual al título (María en la habitación con ventana). Se cambia por un pozo de piedra en un pueblo al amanecer, sin personas (`D5-S4-02`).

**Cómo:** ChatGPT con referencia del libro (`assets/dia_5/reflection_fix_jobs.json`) → Real-ESRGAN 1920×1080 → `typeset_day_book_pages.py --day 5`. Respaldos: `book_clean_hd/D5-S4-02_pre_pozo_bak.png` y `book_pages_hd_pre_pozo_bak/`.

**Render:** no se renderizó ningún video. Galería `output/galeria_paginas.html` reconstruida.

## D-094 · 2026-12-22 · Consideración 1 del Día 7 con ilustración distinta

**Decisión del productor:** en el Día 7 la página 1 de la consideración se parecía al título (María y José con el burro). Se cambia por un camino vacío hacia Belén al atardecer, con olivos, muro de piedra, rueda de carreta y huellas, sin personas ni animales (`D7-S4-02`).

**Cómo:** ChatGPT con referencia del libro (`assets/dia_7/reflection_fix_jobs.json`) → Real-ESRGAN 1920×1080 → `typeset_day_book_pages.py --day 7`. Respaldos: `book_clean_hd/D7-S4-02_pre_camino_bak.png` y `book_pages_hd_pre_camino_bak/`.

**Render:** no se renderizó ningún video. Galería `output/galeria_paginas.html` reconstruida.

## D-095 · 2026-12-22 · Consideraciones 2 y 3 del Día 8 con ilustraciones distintas

**Decisión del productor:** en el Día 8 casi las cuatro primeras páginas se parecían (José y María en la puerta de la posada). Se cambian la página 2 (`D8-S4-04`: entrada de una cueva-establo en la colina de Belén, sin personas) y la página 3 (`D8-S4-05`: tejados de Belén al atardecer con tiendas lejanas, sin personas).

**Cómo:** ChatGPT con referencia del libro (`assets/dia_8/reflection_fix_jobs.json`) → Real-ESRGAN 1920×1080 → `typeset_day_book_pages.py --day 8`. Respaldos: `book_clean_hd/D8-S4-04_pre_cueva_bak.png`, `book_clean_hd/D8-S4-05_pre_tejados_bak.png` y `book_pages_hd_pre_cueva_bak/`.

**Render:** no se renderizó ningún video. Galería `output/galeria_paginas.html` reconstruida.

## D-096 · 2026-12-22 · Consideraciones 1 y 2 del Día 9 con ilustraciones distintas

**Decisión del productor:** en el Día 9 las primeras tres páginas se parecían mucho (el Niño en el pesebre). Se cambian la página 1 (`D9-S4-02`: coro de ángeles sobre las colinas de Belén, sin personas) y la página 2 (`D9-S4-04`: mesa de Nochebuena con pan, higos y vela junto a una ventana con estrella, sin personas).

**Pendiente:** el texto de la página 2 describe el pesebre y a María en oración; la mesa de Nochebuena no lo ilustra. Si se quiere que coincida, regenerar con el pesebre vacío de paja y la luz de la linterna.

**Cómo:** ChatGPT con referencia del libro (`assets/dia_9/reflection_fix_jobs.json`) → Real-ESRGAN 1920×1080 → `typeset_day_book_pages.py --day 9`. Respaldos: `book_clean_hd/D9-S4-02_pre_angeles_bak.png`, `book_clean_hd/D9-S4-04_pre_mesa_bak.png` y `book_pages_hd_pre_angeles_bak/`.

**Render:** no se renderizó ningún video. Galería `output/galeria_paginas.html` reconstruida.

## D-097 · 2026-12-22 · La Salve con ilustración propia

**Decisión del productor:** La Salve y la oración a la Virgen se veían iguales porque las dos se tipografiaban sobre `s5/S5-01.png` (María arrodillada). Se deja esa imagen en la oración a la Virgen, que habla de recogimiento, y La Salve pasa a una ilustración propia: María de pie, mirando hacia nosotros, con las manos abiertas, una estrella y un pueblo lejano.

**Cómo:** ChatGPT (`assets/storyboard/s5/salve_fix_job.json`) → `storyboard_hd/s5/S5-salve.png` → `book_pages_spec.py` apunta `s3/S3-00b_salve.png` a esa referencia → `typeset_common_pages.py --only s3/S3-00b_salve.png`.

**Render:** no se renderizó ningún video. Galería reconstruida.

## D-098 · 2026-12-22 · Texto de La Salve centrado y Gloria de San José con capilla

**Decisión del productor:** (1) en La Salve el texto debe ir centrado, 40 px más arriba y girado un poco a la izquierda; (2) el «Gloria al Padre» de la oración a San José repetía la escena del carpintero, así que se cambia la ilustración.

**Cómo:** (1) `typeset_common_pages.py`: `s3/S3-00b_salve.png` en `CENTERED_LINES`, `CENTER_DX` 30 (ajustado de 60 en dos pasos: −20 px y luego −10 px a la izquierda), `CENTER_MARGIN` 90, letra 52 (`MAX_SIZE` 52, `FILL_PAD` 40; subió 2 px sobre 50), bloque 20 px más arriba (`TOP_MIN` 5, nuevo parámetro `top_min` en `render_dropcap_prose` porque el bloque ya estaba pegado al tope de 40 px de la hoja), `CENTER_DY` −165 (15 px más arriba) (la rama de prosa ahora pasa `center_dy`) y `TILT_DEG` 1.0. (2) ChatGPT (`assets/storyboard/s5/gloria_jose_fix_job.json`): capilla de piedra con rayo de luz, paloma blanca y altar con lirios, sin personas → Real-ESRGAN → `book_clean_hd/gloria_jose.png`, respaldo `gloria_jose_pre_capilla_bak.png` → `typeset_response_pages.py --only s5/S5-02_gloria.png`.

**Render:** no se renderizó ningún video. Galería reconstruida.

## D-099 · 2026-12-22 · Gozo 11 con ilustración propia

**Decisión del productor:** los Gozos 11 y 12 se parecían (José/pastor arrodillado ante el pesebre frente a la escena con todos alrededor del pesebre). Se cambia el Gozo 11. Se descartaron dos intentos: una naturaleza muerta (capa, cayado, sandalias; no contaba el texto) y un primer plano de manitas (no se veía tan Studio Ghibli).

**Versión final:** un pastorcito arrodillado en una colina de noche, con los brazos abiertos y lágrimas de alegría, mirando el establo lejano bajo una estrella enorme; ovejas dormidas, luciérnagas, sin pesebre, sin Niño y sin grupo. Ilustra «prosternado en tierra te tiendo los brazos… te dice mi llanto».

**Cómo:** ChatGPT (`assets/storyboard/s6/gozo11_fix_job3.json`) → Real-ESRGAN → `storyboard_hd/s6/S6-11.png` → `typeset_day_book_pages.py --gozos 11`. Respaldos en `storyboard_hd/s6/`: `S6-11_pre_ofrenda_bak.png` (original), `S6-11_pre_manitas_bak.png` (naturaleza muerta), `S6-11_pre_pastorcito_bak.png` (manitas) y `storyboard_text_hd/s6/S6-11_pre_ofrenda_bak.png`.

**Animación:** regenerada en Flow (12 créditos) con la imagen del pastorcito → `storyboard_video/s6/flow_raw/S6-11.mp4` y compuesta con el texto en `storyboard_video/s6/S6-11.mp4` (ping-pong, 7.9 s). Clips anteriores guardados como `*_pre_pastorcito_bak.mp4`.

**Render:** no se renderizó ningún video. Galería reconstruida.

## D-100 · 2026-12-22 · Bucles sin movimiento al revés

**Decisión del productor:** los clips en boomerang (ping-pong) hacen que la lluvia y otros movimientos de un solo sentido se vean al revés («llueve hacia arriba»). Hay que tenerlo en cuenta en animaciones futuras.

**Cómo:** `composite_gozo_videos.py` ahora tiene `make_loop` con dos modos: `pingpong` (por defecto) y `crossfade` (solo hacia adelante, con fundido de ~1,2 s entre el final y el inicio). Se elige por Gozo con `LOOP_MODE` o con `--loop`. `composite_cover_videos.py` usa la misma función (`--loop`). `animate_gozos_flow.py` lleva la regla de escribir prompts reversibles. Prueba con lluvia sintética: ping-pong 94 pasos hacia atrás, crossfade 0. Regla completa en `docs/PIPELINE.md`.

**Pendiente:** ningún clip existente cambió (todos siguen en ping-pong). Candidatos con partículas que caen o suben, por sus prompts: Gozos 1, 3, 9 y 11 (polvo dorado, luciérnagas). Revisarlos y pasarlos a crossfade si se nota.

**Render:** no se renderizó ningún video.

**Nota D-100 (Gozo 11):** se probó el bucle `crossfade` en el Gozo 11 y se descartó: al fundir el final con el inicio, los brazos del pastorcito salían doblados (imagen fantasma). Queda en ping-pong. `crossfade` se reserva para escenas de lluvia o caída sin figuras que se muevan mucho.

**Nota Flow:** la interfaz de Flow ahora está en español. `scripts/flow_animate.py` se hizo bilingüe (botón «Animar imagen», aviso de derechos «Acepto», «Iniciar generación», «¿Quieres generar 1 video por 12 créditos?» con «Aprobar») y el mosaico del clip terminado ahora es un `video` además de `img`.

## D-101 · 2026-12-22 · Plan de animación total

**Decisión del productor:** animar el resto de las imágenes por etapas, revisarlas y colocarlas en los 9 videos, pensando ya en el resultado final. El bucle (ping-pong o crossfade) depende de cada clip.

**Plan:** `docs/ANIMATION_PLAN.md`. Medición: 97 imágenes siguen estáticas (24 comunes ×9 días, 45 de consideración, 28 de misión y cierre); hoy 42 % del tiempo tiene movimiento y tras los 24 comunes sube a ≈86 %. Costo ≈1 164 créditos (≈1 500 con repeticiones). Etapas: 0 infraestructura, 1 piloto de 4 clips, 2 comunes, 3 Día 1 completo, 4 Días 2–9, 5 render final y control de calidad.

**Hallazgo:** el render resuelve clips por `img_id` sin el día (`S4-02`, `S8-02`, `S9-02` se repiten entre días); hay que resolver por nombre de archivo antes de animar páginas propias de un día.

**Render:** no se renderizó ningún video ni se gastaron créditos.

## D-102 · 2026-12-22 · Presupuesto de animación: Gemini primero

**Hallazgo:** el saldo de Flow es de 1 038 créditos; el plan a 720p pedía 1 164. Opciones medidas: Flow 720p = 12 créditos por clip; Flow 360p = 4 créditos por clip; Gemini «Create video» = 0 créditos, 10 s, 3 por día.

**Decisión del productor:** Gemini primero para el grupo A (24 comunes, en el lugar de Flow 720p), Flow 720p para la consideración (45) y Flow 360p para misión y cierre (28). Reserva de unos 386 créditos para rehacer.

**Pendiente:** confirmar que el límite de Gemini se reinicia por día y la resolución de sus clips. Detalle en `docs/ANIMATION_PLAN.md` (sección 0).

**Render:** no se renderizó ningún video ni se gastaron créditos.

## D-103 · 2026-12-22 · Primeros 3 clips de Gemini, resolver por página y manifiesto

**Decisión del productor:** documentar todo y animar ya 3 imágenes con Gemini gratis (3 por día).

**Resolver por página:** `render_full_day.resolve_page_video` busca `assets/storyboard_video/pages/<nombre de la imagen>.mp4` antes que por `img_id`, porque el `img_id` se repite entre páginas distintas (La Salve y la Oración a la Virgen son ambas `S5-01`) y entre días (`S4-02`, `S8-02`, `S9-02`). Los clips antiguos por `img_id` (portadas, gozos, iglesias, `S1-11`, `S1-14`, `S7-01`) siguen funcionando.

**Manifiesto y estado:** `assets/animation_manifest.json` (130 imágenes) y `docs/ANIMATION_STATUS.md`, generados con `scripts/animation_manifest.py build|status`. Grupos: A comunes (24), B consideración (45), C misión y cierre (27); 34 ya tenían clip por otra vía.

**Clips generados hoy (Gemini «Create video», 0 créditos):** `S5-04_avemaria` (Ave María, 76 s por día), `S3-00b_salve` (La Salve, 45 s) y `S5-01` (Oración a la Virgen, 42 s). Datos del motor: 1280×720, 24 fps, 10 s, cámara quieta (registro contra la imagen original: escala 1,000, desplazamiento 0). Crudos en `assets/storyboard_video/pages/gemini_raw/`; compuestos con el texto (ping-pong, 19,9 s) en `assets/storyboard_video/pages/`. Prompts de movimiento reversible guardados en el manifiesto. Verificado: página izquierda quieta (diferencia 0,01), derecha con movimiento visible.

**Efecto:** los 3 clips resuelven en los 9 días (Salve ×9 = 405 s, Oración a la Virgen ×9 = 378 s, Ave María ×36 planos = 684 s). El tiempo animado de la novena pasa de 42 % a **55 %**.

**Pendiente:** aprobación del productor; confirmar que el límite de Gemini se reinicia por día (se prueba con el clip de mañana); galería de revisión; base limpia de 6 páginas; lanzador por lotes de Flow para los grupos B y C.

**Render:** no se renderizó ningún video completo; solo se comprobó la resolución de clips en los 9 días.

## D-104 · 2026-12-22 · Tanda piloto de Flow: 4 consideraciones a 720p

**Decisión del productor:** empezar la animación con Google Flow por una tanda piloto de 4 consideraciones antes de gastar en el resto.

**Páginas:** `D5-S4-04` (55 s por día), `D3-S4-02` (49 s), `D4-S4-05` (48 s) y `D1-S4-05` (45 s). Se descartó `D9-S4-04` porque su ilustración no coincide con el texto del pesebre (pendiente de D-096) y `S4-03_p1` porque no tiene imagen base limpia.

**Cómo:** prompts de movimiento reversible guardados en `assets/animation_manifest.json`; generación con `scripts/animate_pages_flow.py` (Veo 3.1 Lite, 720p, 4 s, 12 créditos por clip, tope de 48 para el lote). Crudos en `assets/storyboard_video/pages/flow_raw/`; compuestos con el texto (ping-pong, 7,9 s) en `assets/storyboard_video/pages/`.

**Gasto:** 48 créditos (4 × 12). Saldo estimado: 990 de 1 038; confirmar en Flow.

**Revisión técnica:** página izquierda quieta (deriva 0,01 en los 4), movimiento visible a la derecha (6 a 11 de diferencia media por 3 s), figuras y caras sin cambios en `D5-S4-04` y `D4-S4-05`.

**Pendiente:** aprobación del productor; medir si el bucle de 7,9 s se nota en páginas de 45–55 s (7 repeticiones por día); decidir entre ping-pong y una segunda variante antes de la tanda de 8. El lanzador de lotes de Flow ya existe (`animate_pages_flow.py`, solo `flow720`, con tope de créditos); el de 360p (`flow360`) no está conectado.

**Render:** no se renderizó ningún video completo.

## D-105 · 2026-12-22 · Galería de revisión de animaciones

**Decisión:** los clips de páginas se aprueban o rechazan en `output/galeria_animaciones.html`, incrustada en `output/preview.html` (sección «Revisión de animaciones», junto a la de páginas con letras).

**Cómo funciona:** cada clip se ve en bucle con Aprobar, Rehacer (con nota) y selector de bucle (ping-pong o crossfade). Las marcas se guardan en el navegador. «Exportar revisión» produce tres bloques (`APROBAR`, `REHACER`, `BUCLE`) que se pegan en el chat o se pasan a `animation_manifest.py apply`, que actualiza el manifiesto.

**Límite:** cambiar el bucle en la galería solo registra la petición; el clip se vuelve a componer con `composite_page_clips.py --loop`. Solo se muestran los clips que ya están en disco (hoy 7).

**Actualización (mismo día):** las clips aprobadas se ocultan de la galería (casillero «Mostrar aprobadas», como en la de páginas) y se agregó la sección **Gozos** con los 12 clips de `assets/storyboard_video/s6/S6-NN.mp4`. Sus ids son `gozo_S6-NN`; `animation_manifest.py apply` guarda sus aprobaciones, notas y bucle en `assets/gozo_review.json`. Cambiar el bucle de un gozo se aplica después con `composite_gozo_videos.py --loop` o `LOOP_MODE`.

## D-106 · 2026-12-22 · Actualización completa de la documentación

**Decisión del productor:** poner la documentación al día con todo lo hecho el 22-dic.

**Qué se actualizó:** `STATUS.md` (estado, validación real `19:39`, `0 errors · 2 warnings`, decisiones abiertas y próximos pasos), `INDEX.md` (mapa de scripts, assets y páginas de revisión), `SOURCE_OF_TRUTH.md` (manifiesto, `gozo_review.json`, galerías), `PIPELINE.md` (Flow a 12 créditos, scripts nuevos, receta para reemplazar una imagen, parámetros del texto de La Salve, resolución de clips por página), `ANIMATION_PLAN.md` (estado real, equivalencia de nombres de scripts, flujo de revisión), `CONTINUATION_GUIDE.md` (sección 0 y créditos corregidos), `BOOK_FORMAT.md`, `STORYBOARD.md` (Gozo 11), `PENDING_VISUAL_FIXES.md`, `DO_AND_DONT.md`, `SESSIONS.md` y la regla `.cursor/rules/novena-video.mdc`.

**Discrepancias que quedan abiertas (no se inventó nada):** el `STATUS` anterior decía `21:34` para el Día 2 y hoy `validate.py` mide `19:39`; `reading_plan.py --verify` sigue fallando por `S5.02`; el saldo de Flow (≈ 990) y el reinicio diario de Gemini son estimaciones por confirmar.

**Render:** no se renderizó ningún video.

## D-107 · 2026-12-22 · Color estándar en los clips de gozos y bucles elegidos por el productor

**Decisión del productor:** los gozos se veían opacos comparados con el Gozo 11 (regenerado al final); había que estandarizar el estilo de todos. Además dejó en la galería de animaciones el bucle `crossfade` en los Gozos 4, 5, 6, 8 y 9, con notas («va en reversa el muchacho», «la paja se devuelve», «se ve raro la reversa»).

**Diagnóstico (medido en la mitad derecha, 22-dic):** el clip crudo de Flow conserva el color de su imagen, así que la diferencia nace en las ilustraciones. Gozo 11: saturación media 0,49 y negros profundos (percentil 2 de luminancia 0,10). Los demás: saturación 0,29 a 0,39 (el 4 llega a 0,45) y negros levantados (0,16 a 0,32). La página izquierda (papel) es casi igual en los 12.

**Cómo:** `composite_gozo_videos.py` ahora aplica un ajuste de color solo a la mitad derecha (transición suave en el lomo), calculado a partir de la imagen de cada gozo: bajar el punto negro hasta 0,10 (máximo 0,08), gamma suave en escenas claras (máximo 1,12) y ganancia de saturación hacia 0,46 (máximo 1,5). El Gozo 11 queda igual. Constantes `BLACK_TARGET`, `BLACK_MAX_LIFT`, `TARGET_SAT`, `MAX_SAT_GAIN`; se desactiva con `--no-grade`. Resultado: saturación 0,42 a 0,53 y negros 0,11 a 0,14 en los 11 gozos (el Gozo 8 queda en 0,21 porque es un cielo claro). Respaldos de los clips anteriores: `assets/storyboard_video/s6/S6-NN_pre_color_bak.mp4`. Las imágenes fijas (`storyboard_hd/s6`) no se tocaron.

**Bucles:** `LOOP_MODE` quedó con `crossfade` en los gozos 4, 5, 6, 8 y 9. El crossfade acorta el ciclo a 2,8 s. Revisado en el punto de fundido: bien en 5, 6 y 8; con imagen doble visible en el 4 (la llave y el muchacho) y en el 9 (el Niño y los rostros). Pendiente decidir el 4 y el 9.

**Pendiente:** el productor dejó más notas en la galería que no se leyeron (viven en su navegador); hay que usar «Exportar revisión».

**Render:** no se renderizó ningún video completo.

## D-108 · 2026-12-22 · Tanda grande de Flow: 37 consideraciones, sin repetir errores

**Decisión del productor:** hacer una tanda grande ya, sin regenerar todavía los Gozos 4 y 9, guardando créditos para animaciones extra.

**Qué entró (37 clips, Veo 3.1 Lite 720p, 12 créditos c/u = 444 créditos):** todas las páginas pendientes del bloque 4 (consideración, «Para reflexionar» y escena de apertura de los 9 días) salvo `D9-S4-04` (ilustración que no coincide con el texto, D-096) y `S4-02_p1`, `S4-03_p1`, `S4-04_p1` (sin base limpia). Orden: de más a menos tiempo en pantalla. Saldo estimado: ≈ 546 de los 990 previos (confirmar en Flow).

**Errores que no se repitieron:**
1. Figuras que caminan o gesticulan (Gozos 4 y 9): nueva cláusula `STILL_FIGURES` en las plantillas `BOOK_PROMPT` y `SCENE_PROMPT`. Revisión visual de los 37: nadie camina; María, José y el burro quietos; familia y perrito en su lugar.
2. Movimiento de un solo sentido (lluvia, chispas, nubes, vapor, agua): prohibido en las plantillas; los ríos de las escenas de iglesia solo brillan en su sitio.
3. Colores dispares entre tandas: el compositor de páginas aplica el ajuste de color de D-107. También se recompusieron los 7 clips anteriores (respaldos `*_pre_color_bak.mp4` en `assets/storyboard_video/pages/`).
4. Control automático `qa_page_clips.py` (página izquierda, movimiento, desplazamiento) con umbrales calibrados en los gozos. Ningún clip pasó el umbral de desplazamiento; 8 quedaron marcados con «casi sin movimiento» (escenas de apertura de 9 s, `D1-S4-02`, `D4-S4-04`), que son tomas tranquilas a propósito.

**Incidentes:** la tanda se detuvo dos veces por tiempos de espera del navegador (descarga de `D3-S4-07` y escritura del prompt de `D7-S4-07`), ambas sin cobro extra. Desde ahora `flow_animate_run.py` reintenta la preparación y la descarga (no cobran); el envío no se reintenta nunca.

**Resultado:** 44 clips de páginas en la galería (37 nuevos + 7 anteriores), tiempo animado de la novena **57 % → 66 %**, 52 imágenes pendientes (21 comunes para Gemini, 27 de misión y cierre, 4 bloqueadas). Ninguno aprobado todavía.

**Observación:** `assets/dia_9/scenes_hd/D9-S4-01.png` es un libro con la página izquierda en blanco y sin texto; ya era así en el video antes de animarla.

**Render:** no se renderizó ningún video completo.

## D-109 · 2026-12-22 · Tres páginas comunes con Gemini (cupo diario confirmado)

**Decisión del productor:** con el cupo de Gemini disponible, elegir y animar 3 páginas comunes directamente en Gemini.

**Elegidas** (por tiempo en pantalla en los 9 días, con base limpia): `S3-03_gloria` (la Gloria del pesebre, 270 s), `S3-03` (pesebre con la estrella, 270 s) y `S3-05` (la Sagrada Familia, 212 s). La ilustración `gloria_pesebre` también la usa `S3-05_gloria` (Gloria del bloque 7, 270 s): se copió el mismo clip crudo y se compuso con su propio texto. **Cubre 5 páginas distintas con 3 generaciones** y 1 022 s en pantalla.

**Cómo:** prompts de movimiento en el manifiesto con la plantilla `BOOK_PROMPT` + `STILL_FIGURES` (estrella que late, brillo cálido, animales que respiran; figuras quietas). `animate_pages_gemini.py` generó los 3 sin fallos: 1280×720, 24 fps, 10 s. Compuestos con el color estándar (D-107), ping-pong, 19,9 s.

**Confirmado:** el cupo de Gemini se reinicia por día (3 clips generados hoy sin límite alcanzado; ayer ya se habían hecho 3).

**Control automático:** `qa_page_clips.py` marca «casi sin movimiento» en los 3 (movimiento 0,5; en Gemini el movimiento por fotograma es menor porque son 10 s). Revisión visual de primer, medio y último fotograma: la estrella y el resplandor se mueven, los animales y las figuras se quedan en su sitio. Sin créditos de Flow.

**Pendiente:** aprobación del productor. Las 4 páginas siguientes por tiempo en pantalla con base: `S5-02_padrenuestro` (207 s), `S1-05` (168 s), `S7-03` (143 s) y `S8-01` (143 s). `S5-02_sanjose`, `S7-02_p1` y `S7-02_p2` (las de más tiempo) siguen sin base limpia.

**Render:** no se renderizó ningún video completo.

## D-110 · 2026-12-22 · Cuatro comunes con una cuenta de Flow de 50 créditos

**Decisión del productor:** usar 50 créditos de otra cuenta de Flow animando lo que se pueda.

**Cuenta:** la sesión de Flow abierta en Chrome era `Cuenta Flow #2 (Plus)` (plan Plus) y mostraba exactamente **50 créditos** (reinicio el 1 de enero). No se cambió de cuenta ni se tocaron credenciales. Después de la tanda mostró **2 créditos** (50 − 48).

**Elegidas** (mayor tiempo en pantalla entre las comunes con base limpia que no dependen de Gemini): `S5-02_padrenuestro` (207 s), `S1-05` (168 s), `S7-03` (143 s) y `S8-01` (143 s) = 661 s en pantalla por los 9 días. 4 clips a 720p, 12 créditos cada uno, tope 48.

**Cómo:** `animate_pages_flow.py` con `BOOK_PROMPT` / `SCENE_PROMPT` + `STILL_FIGURES`; en `S1-05` se evitó cualquier movimiento de la nieve de la ventana. Compuestos con el color estándar y ping-pong (7,9 s). Control automático: sin problemas de página izquierda ni de desplazamiento; `S5-02_padrenuestro` y `S8-01` marcados «casi sin movimiento» (velas y estrellas, movimiento sutil). Revisión visual: figuras y perrito quietos, caras iguales.

**Resultado:** 52 clips de páginas, tiempo animado de la novena **76 % → 82 %**.

**Saldo de Flow:** el productor confirmó que esta es una segunda cuenta con 50 créditos, distinta de la principal. La cuenta principal conserva la estimación de ≈ 546 créditos (sin confirmar en la web). La segunda cuenta quedó en 2.

**Render:** no se renderizó ningún video completo.

## D-111 · 2026-12-22 · Revisión del productor + tanda de 37 clips con la cuenta principal (444 créditos)

**Revisión aplicada** (leída del almacenamiento de la galería y pasada por `animation_manifest.py apply`): 53 clips aprobados; rechazados `D3-S4-02`, `D5-S4-02`, `D6-S4-01`, `D6-S4-02`, `D6-S4-05`, `D7-S4-01`, `D7-S4-04`, `D8-S4-05`, `D9-S4-01` y el gozo 4. Gozo 9 queda en crossfade (nota «dejar en crossfade»).

**Lección (no repetir):**
- Los paisajes con prompts tenues («las hojas se mecen, las luces brillan») salen casi estáticos. Hay que pedir movimiento **claramente visible y continuo**: nubes que se desplazan, luces de ciudad que titilan, aves lejanas, humo de chimenea.
- El movimiento que avanza en un solo sentido (caminar, nubes) se ve mal en reversa con ping-pong. Para eso se usa **crossfade**, y las figuras cercanas no se desplazan (el borrego de `D3-S4-02` se teletransportaba). El ping-pong queda solo para lo que oscila: respirar, velas, mecerse.
- Los prompts nuevos son completos (empiezan con «Animate», sin la plantilla `STILL_FIGURES`) y terminan con «The motion must be clearly visible from the first second and continuous».
- Los clips rechazados están respaldados en `assets/storyboard_video/pages/rechazados_v1/`.

**Cuenta:** la cuenta principal es titular de Cuenta Flow #1 (`Cuenta Flow #1 (PRO)`, PRO). Al empezar tenía 546 créditos y al terminar **102** (verificado en la web; se reinicia el 3 de enero).

**Generado (37 clips × 12 = 444 créditos):**
- Prueba de 3 rechazados: `D6-S4-01`, `D7-S4-01`, `D3-S4-02`.
- 10 comunes que aparecen en los 9 días: `S1-02`, `S1-04`, `S1-12`, `S1-13`, `S3-01`, `S3-04`, `S5-02_gloria`, `S5-03`, `S6-00`, `S9-01`.
- 6 rechazados restantes.
- 18 de misión y cierre: `D*-S8-02`, `S8-02`, `D*-S9-02`, `S9-02` (ping-pong, sin que las viñetas se mezclen).

Todo en 720p, por decisión del productor. El control automático marcó «poco movimiento» en algunos paisajes (`D6-S4-01`, `D7-S4-01`, `D9-S4-01`, `S1-02`, `S1-04`, `S1-12`) y desplazamiento en `D7-S4-04`, `S9-01` y `D7-S8-02`. En la revisión visual se ven bien; `D6-S4-01` sigue siendo el más suave (no aparecieron peregrinos).

**Pendiente:** las 9 escenas de comidas (`D*-S9-comidas`, 108 créditos a 720p; 36 a 360p, que todavía no está conectado), el gozo 4. Sin render completo.

## D-112 · 2026-12-22 · Bases limpias de 6 páginas y nueva ilustración de `D9-S4-04`

**Decisión del productor:** resolver la ilustración de `D9-S4-04` y las 6 páginas «sin base limpia».

**Las 6 bases sí existían.** El manifiesto no las encontraba porque su nombre no coincide con el de la página tipografiada. Se registraron en `BASE_OVERRIDES` de `animation_manifest.py` (así `build` no las pierde) y se comprobó a ojo que la página izquierda está en blanco: `S4-02_p1` ← `storyboard_hd/s4/S4-02.png`, `S4-03_p1` ← `S4-03.png`, `S4-04_p1` ← `S4-04.png`, `S5-02_sanjose` ← `storyboard_hd/s5/S5-02.png`, `S7-02_p1` ← `storyboard_hd/s7/S7-02a.png`, `S7-02_p2` ← `S7-02b.png`. Regla: el nombre de la base sale de `book_pages_spec.py` (`ref`) o de `typeset_prayer_pages.py`.

**`D9-S4-04` regenerada.** El texto habla de la linterna de José y del pesebre de paja, y la imagen era una mesa de Nochebuena. Nueva ilustración (ChatGPT, hilo fijo, `assets/dia_9/d9_s4_04_cueva_job.json`): gruta de piedra, pesebre de paja vacío, linterna roja encendida, estrella en la abertura, sin personas. Escalada a 1920×1080 en `book_clean_hd/` y tipografiada con `typeset_day_book_pages.py --day 9` (respaldos `D9-S4-04_pre_cueva_bak.png` en `book_clean_hd/` y `book_pages_hd/`). Al re-tipografiar el día 9 se reescriben todas sus páginas.

**Prompts de movimiento escritos** para las 7 (`flow720`): `S5-02_sanjose`, `S7-02_p2`, `S7-02_p1`, `D9-S4-04`, `S4-03_p1`, `S4-02_p1`, `S4-04_p1`. Costo previsto: 84 créditos de 102.

**Incidente:** al lanzar la tanda, la sesión de Flow estaba en la cuenta de 2 créditos (`Cuenta Flow #2 (Plus)`) y Flow rechazó el envío por falta de créditos. **No se cobró nada.** La cuenta principal (Cuenta Flow #1) ya no aparece iniciada en este Chrome. La tanda se detuvo y no se generó ningún clip de estas 7. Después, el productor inició sesión con la cuenta de Cuenta Flow #1 (102 créditos verificados) y se lanzó de nuevo: **7 clips generados (84 créditos; quedan 18)**, compuestos y revisados a ojo. Loops según el manifiesto: `S4-02_p1` crossfade; `S5-02_sanjose`, `S7-02_p1`, `S7-02_p2`, `D9-S4-04`, `S4-03_p1` y `S4-04_p1` ping-pong. Revisión a ojo: texto a la izquierda intacto y figuras en su lugar. Los clips de crossfade duran 2,8 s por ciclo, como el resto de crossfades.

## D-113 · 2026-12-22 · Escenas de comidas: 7 de 9 animadas

**Decisión del productor:** usar la segunda cuenta de Flow (50 créditos, Kevin Andrey Herrera Silva) a 720p y después Gemini.

**Flow (4 clips, 48 créditos; quedan 2):** `D1-S9-comidas`, `D2-S9-comidas`, `D3-S9-comidas` y `D8-S9-comidas`. Ping-pong, 7,9 s.

**Gemini (3 clips, cuota de hoy):** `D4-S9-comidas`, `D5-S9-comidas` y `D6-S9-comidas`. Ping-pong de un clip de 10 s, 20 s en total.

**Pendientes:** `D7-S9-comidas` y `D9-S9-comidas`. Se pueden hacer en Gemini mañana (3 por día, gratis) o en Flow 720p (12 créditos cada uno) en la cuenta de Cuenta Flow #1 (18 créditos) cuando el productor lo pida.

**Error corregido:** el prompt de las comidas describía una familia sentada a la mesa. Las escenas no tienen personas (son mesas con platos, velas y la ventana), así que el movimiento real es velas y vapor. Revisado a ojo: correcto; el control automático marca «casi sin movimiento» en `D4`, `D5` y `D6`, que es lo habitual en Gemini.

**Herramientas:**
- `flow_animate.py` buscaba el botón «Animate image» con mayúsculas exactas. En esta cuenta, con interfaz en inglés, dice «Animate Image», y el paso de preparación fallaba sin cobrar. Ahora la búsqueda ignora mayúsculas.
- Antes de lanzar Flow, la pestaña de Cuenta Flow #1 se mandó a google.com. El script toma la primera pestaña de Flow que encuentra, y una cuenta equivocada habría recibido el envío.

**Gemini:** la cuenta del hilo fijo es Kevin Andrey Herrera Silva (Plus). La cuota de hoy se usó completa.

## D-114 · 2026-12-22 · `D9-S9-comidas` con la Cuenta Flow #1

**Hecho:** `D9-S9-comidas` en Flow 720p con la Cuenta Flow #1, por 12 créditos (quedan **6**). Ping-pong, 7,9 s. Revisado a ojo: vela y vapor, sin cambios en la escena.

**Incidentes, sin cobro:**
- En el primer intento Flow pidió 18 créditos y el tope de seguridad (12) lo rechazó. El productor aprobó los 18, pero el diálogo caducó antes de la aprobación y no se generó nada. En el segundo intento completo, con el tope en 18, Flow cobró 12.
- La cuenta gratuita de Gemini tiene «Create video» con candado. Solo la cuenta Plus del hilo fijo puede generar video.

**Herramienta:** `flow_animate.py` acepta `FLOW_HOME` (por ejemplo `https://flow.google.com/?authuser=name@example.com`) para fijar la cuenta cuando hay varias abiertas. Sin esa variable, Flow abre la cuenta predeterminada del perfil.

**Pendiente:** `D7-S9-comidas`, la última imagen sin animar. Se hará en Gemini Plus mañana, gratis.

---

## D-115 · 2026-12-24 · Cierre 100% de voces (4 hablantes) y 12 estribillos únicos animados

**Decisión:** Completar los 4 hablantes (Alexander, Luz Mery, Kevin Andrey, Paula Vanessa) en los 9 días (incluyendo reflexiones `S4.07_2` y «O» natural sin «H») y animar las **12/12 escenas únicas de instrumentos** (`S6-13..S6-13l`), cableadas en `s6/story.json`.

**Resultado:** `animation_manifest.py status` → `animated 103% · pending 0` (`110` clips compuestos); `retime_readings.py` ejecutado sobre duraciones reales (`0` estimaciones).

---

## D-116 · 2026-12-28 · QA pre-render: pandereta `S6-13b`, 6 erratas y `0 errors · 0 warnings`

**Decisión:** Editar quirúrgicamente `S6-13b` (manos sujetando firmemente la pandereta) y re-animarla en Gemini Plus; corregir 6 erratas/OCR en textos (`D9 ciudad`, `D5 hay/suya?`, `D8 deseche`, `D6 Mas/aun`, `D1 videollamada` en `misiones_del_dia.json` + `s8/story.json`), re-tipografiar y recomponer `$0`, regrabar solo los 3 audios modificados y ajustar `S8.03/S8.04`.

**Resultado:** `validate.py --sync` → **`0 errors · 0 warnings`**.

---

## D-117 · 2026-12-29 · 9/9 renders finales 4K UHD (Apple Silicon VideoToolbox)

**Decisión:** Renderizar secuencialmente `1080p → 3840×2160 HEVC (hvc1, q=62, lanczos + unsharp, -c:a copy, +faststart)` vía `scripts/export_youtube_4k.py`, limpiando temporales por día para preservar espacio en disco.

**Resultado:** `output/youtube_4k/dia_1..9_4k.mp4` (`18.38 GB` totales, `8/8` capítulos reales desde `00:00`, drift máx. `±0.04 s`).

---

## D-118 · 2026-12-29 · Lanzamiento completo en vivo en YouTube (`v1.0.0`)

**Decisión:** Publicar los 9/9 videos como **`Public`** tras verificar **`0` reclamos Content ID (`—`)**, en una sola URL por día (YPP-safe, `No Made for Kids`, `Altered content: No`, `Español (Latinoamérica)`, `Education`), playlist [`PLdapk0_TyBXw`](https://www.youtube.com/playlist?list=PLdapk0_TyBXw) en orden `Date published (oldest)` (`Día 1 → Día 9`), `9/9` subtítulos `.srt`, `9/9` comentarios familiares fijados y `9/9` pantallas finales encadenadas (`Día N → Día N+1`).

---

## D-119 · 2026-12-29 · Reestructuración para portafolio GitHub y reemplazo de `D-013`

**Decisión:** Reemplaza **D-013** (que omitía `README.md`). Se prepara el repositorio como **portafolio público SEO-optimizado de ingeniería IA** con `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `LICENSE` (MIT), `.env.example`, `requirements.txt`, `docs/ARCHITECTURE.md`, `docs/HOW_IT_WAS_MADE.md`, `docs/VOICES_AND_AUDIO.md`, jerarquía limpia (`docs/design/`, `docs/archive/`, `scripts/legacy/`), imágenes showcase ligeras en `docs/media/` y sanitización total de secretos/PII (voice IDs y URLs privadas migrados a `.env`).

---

## D-120 · 2026-12-29 · Portafolio IA en GitHub (`novena-navidad-didactica-ia`) con YouTube 100% familiar

**Decisión:** Renombrar el repositorio público a `KevinAndrey96/novena-navidad-didactica-ia` (manteniendo el backup privado en `KevinAndrey96/novena-navidad-assets`), actualizar `docs/media/social_preview.jpg` con branding bilingüe de portafolio IA y añadir los 5 topics SEO en español (20/20). **Regla estricta de separación de audiencias:** GitHub actúa como portafolio técnico IA y enlaza unidireccionalmente hacia YouTube; **YouTube (`@KevinAndrey96`, playlist `PLdapk0_TyBXw` y los 9 videos) se mantiene 100% familiar y tradicional, sin mencionar IA ni enlazar al repositorio.**

---

## D-121 · 2026-12-29 · Pista de audio alternativa «Sin voz / Lee la familia» (Multi-Language Audio → `Latín`)

**Decisión:** En lugar de subir 9 videos duplicados (riesgo YPP *Repetitious Content*), generar las 9 pistas estéreo `dia_1..9_sin_voz.m4a` (`48 kHz`, AAC `192k`, **`drift ±0.00 s`**, solo música + 12 gozos instrumentales vía `scripts/build_music_only_audio.py`) y subirlas sobre las **mismas 9 URLs** en `YouTube Studio → Languages → Audio` bajo el idioma **`Latín`** (ningún espectador en español/inglés lo tiene como predeterminado en Smart TV).

**Instrucción en pantalla / descripciones:** `⚙️ Configuración → Pista de audio → Latín` (sin mención a IA).

---

## D-122 · 2026-12-29 · 9 YouTube Shorts verticales (`9:16`) con embudo `Related video` hacia 4K

**Decisión:** Producir 9 Shorts verticales (`1080×1920`, `30 fps`, `23.7–30.0 s`, H.264 + AAC `48 kHz`) a partir de los assets canónicos ya aprobados (`$0` en créditos nuevos) usando `scripts/build_youtube_shorts.py`:
- **Acto 1:** Iglesia ancla animada del día + narración `S1-06.mp3`.
- **Acto 2:** Escena bíblica animada (`S4-01` / `D{N}-S4-01`) + tarjeta de reflexión familiar + narración `S4.07_2.mp3`.
- **Acto 3:** 9 escenas únicas de familia cantando (`S6-13..S6-13i`) + `gozos_estribillo.mp3` + CTA con flecha dorada vectorial.

**Publicación (`scripts/youtube_upload_shorts.py`):** 9/9 `Public` en `@KevinAndrey96`, `0` reclamos Content ID (`—`), excluidos de la playlist principal Smart TV `PLdapk0_TyBXw`, con **`Related video`** enlazando cada Short a su video completo 4K (`Día N Short → Día N 4K`) y separación estricta de audiencias (`D-120`: cero menciones a IA o GitHub en YouTube).

---

## D-123 · 2026-12-29 · Subtítulos en inglés (`dia_1..9_en.srt`) publicados en los 9 videos 4K

**Decisión:** Traducir las **450 frases únicas** de `assets/youtube/subtitles/dia_1..9.srt` en [`assets/youtube/subtitles/en_translations.json`](../assets/youtube/subtitles/en_translations.json) con redacción católica tradicional en inglés y compilar `dia_1..9_en.srt` (`scripts/build_english_subtitles.py`) conservando exactamente los índices y marcas de tiempo (`0` solapamientos, líneas balanceadas para Smart TV, `0` menciones a IA/GitHub/años).

**Publicación (`scripts/youtube_upload_english_subs.py`):** **9/9 `English – 1 published`** verificados tras recargar `/video/{vid}/translations` en YouTube Studio.

**Hallazgo colateral documentado:** la revisión de `/translations` mostró **`Latin Processing failed`** en los 9 videos (pista alternativa subida en `D-121`) y `Spanish – 1 draft` en D2/D4/D5/D6/D9; queda registrado en `STATUS.md` y `YOUTUBE_PUBLISHING.md` para diagnosticar/reprocesar.

---

## D-124 · 2026-12-29 · Lanzamiento `v1.1.0`: metadatos EN 9/9, drafts ES 5/5, PDF 92 págs., Post comunitario, auditoría y GitHub Pages

**Decisión:** Completar las mejoras de alto impacto sobre `v1.0.0` manteniendo la separación estricta de audiencias (`D-120`):
- **Inglés completo (`9/9`):** `scripts/build_english_metadata.py` + `scripts/youtube_upload_english_meta.py` publican títulos y descripciones en inglés con los 8 capítulos traducidos (**`9/9 English – 1 published Published –`**).
- **Borradores ES publicados (`5/5`):** D2, D4, D5, D6 y D9 pasaron de `Spanish – 1 draft` a `published`.
- **Libro Familiar Ilustrado PDF (`92` págs., `26.2 MB`):** compilado vía `scripts/build_storybook_pdf.py` (portada Monserrate, guía familiar, oraciones, 9 días completos, 12 gozos, coro sin obstrucciones y contraportada) y distribuido como asset en GitHub Release **`v1.1.0`**.
- **Post comunitario (`scripts/youtube_post_community.py`):** publicado en `@KevinAndrey96/posts` (100% familiar, sin mención a IA/GitHub ni años).
- **Auditoría pre-temporada (`scripts/preseason_check.py`):** chequeo reproducible previo al 16 de diciembre (`0 errors · 0 warnings`, 18 SRT verificados, cero fugas de términos prohibidos).
- **GitHub Pages (`docs/index.html`):** landing interactiva del portafolio IA desplegada en `https://kevinandrey96.github.io/novena-navidad-didactica-ia/`.
- **Diagnóstico `Latin` audio:** tanto `.m4a` como `.mp3` con duración exacta al milisegundo de YouTube (`48 kHz`, estéreo, `192k`) llegaron a `95%` y terminaron en `Processing failed`; se documenta honestamente como `processing_failed_youtube` sin prometerlo en el Post comunitario.

---

## D-125 · 2026-12-29 · Cierre de pista secundaria: Opción A falló en `.wav`, aplicada Opción B (limpieza total)

**Resultado Opción A (piloto Día 1 `4Szx5dj5brU`):** se generó `dia_1_sin_voz.wav` sin comprimir (`pcm_s16le`, `48 kHz`, estéreo, `217.8 MB`, duración exacta `1189.512 s`) y se subió bajo **`Spanish (Spain)`**. Tras ~55 min en `Processing…`, YouTube Studio devolvió igualmente **`Processing failed`** (mismo resultado que `.m4a` y `.mp3` bajo `Latin`).

**Decisión (Opción B):** retirar limpiamente todas las pistas de audio secundarias fallidas (`Latin` / `Spanish (Spain)`) de `/translations` en los 9 videos y eliminar la instrucción *"Pista de audio → Latín"* de la playlist `PLdapk0_TyBXw`, las 9 descripciones 4K, las 9 descripciones de Shorts, `scripts/build_youtube_shorts.py` y `assets/youtube/shorts_publish.json`, dejando `"music_only_audio_track": null` y `"music_only_audio_track_status": "removed_youtube_processing_failed"` en `uploaded_state.json`. Se conserva `scripts/build_music_only_audio.py` para uso futuro si YouTube relaja su validador.
