# Audio pensado para sala y coro

La novena se reza **en grupo**: gente hablando en la sala, niños, eco de TV. El audio debe dejar **voz al frente** y **música atrás**, con **pausas** para que el coro/familia alcance a responder.

## Niveles (obligatorio)

| Capa | Target | Notas |
|------|--------|--------|
| Narración / oraciones / consideraciones | **≈ −14 LUFS** | Estándar práctico YouTube; voz inteligible en sala |
| True peak narración | **≤ −1.5 dBTP** | Evitar clipping en TV |
| Música / villancico de fondo (bajo voz) | **−20 dB a −25 dB** respecto a la voz | No competir con quienes hablan en la sala |
| Villancico protagonista (si hay tramo solo música) | Puede subir, pero sin tapar letra on-screen | |

### Ducking

Cuando hay narración o guía de respuesta:

1. Voz = capa principal (−14 LUFS).
2. Música de fondo atenuada **−20…−25 dB** (no solo “un poco bajita”).
3. Preferir **sidechain ducking** en ffmpeg para que la música baje automáticamente con la voz.

Referencia en `scripts/assemble_day.sh` (loudnorm de mezcla orientado a voz + atenuación fuerte de bed).

```bash
# Idea: narración loudnorm ~-14 LUFS; música volume ≈ 0.06–0.10 (−20…−24 dB)
ffmpeg -y -i narration.wav -i music.wav \
  -filter_complex "\
    [0:a]loudnorm=I=-14:TP=-1.5:LRA=11[narr];\
    [1:a]volume=-22dB[bg];\
    [narr]asplit=2[v][sc];\
    [bg][sc]sidechaincompress=threshold=0.02:ratio=8:attack=40:release=350[ducked];\
    [v][ducked]amix=inputs=2:duration=first:dropout_transition=2[aout]" \
  -map "[aout]" mixed.wav
```

Ajustar `volume=-22dB` dentro del rango **−20…−25 dB**.

## Pausas intencionales y guía visual (didáctica)

En momentos de **respuesta comunitaria**, el video debe comportarse como director de coro:

### Frases / bloques típicos a marcar

- Estribillos de gozos (p. ej. *“Ven a nuestras almas…”*, *“¡Oh mi Jesús!”*)
- **Padre Nuestro**
- **Ave María**
- **Gloria**
- Cualquier “todos juntos” / “respondemos”

### Reglas de ritmo

1. Dejar **1–2 segundos de respiro** entre frases para que el grupo repita sin atropellarse.
2. Mostrar un **indicador visual** (barra de progreso, pulso, o “turno familia”) **dentro del title safe ≥10%**.
3. No solapar narración encima del momento en que la sala debe hablar.
4. Tipografía de la frase a responder: misma regla TV (55–65px+, alto contraste).
5. **Regla de encaje entre narraciones (D-057):** cada clip MP3 de narración debe terminar al menos **0.3 s antes** del inicio de la **siguiente narración del mismo bloque** (o del fin del bloque si es la última). Puede extenderse sobre un plano contiguo sin narración (p. ej. `S1-06` continúa sobre `S1-07`, detalle de la misma doble página). Validado en `scripts/elevenlabs_generate.py`, `scripts/validate.py` y `scripts/render_full_day.py`.

### Cómo modelarlo en storyboard / día

En cada bloque de respuesta:

```json
"response_cues": [
  {
    "text": "Ven a nuestras almas...",
    "pause_after_s": 1.5,
    "visual": "progress_bar",
    "on_screen": true
  }
]
```

El ensamblaje/edición debe respetar `pause_after_s` (silencio o hold de frame + indicador).

## Villancicos propios (Suno online)

**Decisión:** no usar masters con copyright de villancicos comerciales.

- Generar en **Suno (navegador)** piezas **originales** que *evoquen* el espíritu de villancicos colombianos (alegres, familiares, acústicos).
- Pueden “parecerse” en mood/ritmo a clásicos conocidos, pero deben ser **obra propia** para reducir Content ID.
- **Remakes de villancicos tradicionales:** se pueden rehacer con Suno usando letras de **dominio público** (por ejemplo, los villancicos antiguos que cantan las familias). Verificar que la letra sea realmente tradicional/anónima y que la música sea nueva. Guardar el prompt usado.
- **Villancico corto (bloque 4):** eliminado en D-053 para mantener fluido el paso a la oración; solo permanece el bloque musical de cierre (Bloque 9).
- **Música de fondo (beds instrumentales, D-050 / D-090):** `bed_recogimiento.mp3` (A, días impares) y `bed_recogimiento_b.mp3` (B, días pares) para oraciones/consideración; `bed_gozos.mp3` en la lectura de gozos; `bed_hogar.mp3` pendiente (bienvenida, misión, compartir). Cierre diario: `outro_cierre.mp3` (días 1–8); cierre de la novena: `outro_novena_finale.mp3` (solo Día 9, finales A+B). Solo instrumental, carácter andino navideño suave. En respuestas a coro baja casi a silencio y vuelve después. Detalle: [MUSIC_PLAN.md](./MUSIC_PLAN.md).
- Guardar villancicos en `assets/common/villancico_finale.mp3` y `assets/common/gozos_estribillo.mp3`. El plan gratis de Suno solo se usa para pruebas; antes de publicar/monetizar se regeneran en plan Pro.
- Registrar prompt + hash en `generation_log.json`.

### Estribillo de Gozos: «¡Ven, ven, ven!» (Referencia tradicional y prompts Suno)

- **Carácter:** novena de barrio colombiana, alegre, cálida y participativa; coro de **niños y jóvenes al unísono**, sin arreglos modernos ni pop.
- **Ritmo y tempo:** compás alegre de **3/4 o 6/8** (aguinaldo / villancico andino tradicional), **115–122 BPM**; duración objetivo **≤ 20 s** (intro corta de ~2 s + estribillo completo una sola vez + acorde/golpe final marcado).
- **Armonía tradicional:** Do mayor (`C – G7 – F – G7 – C`) y variante tradicional andina (`Am – E7 – A7 – Dm – Am – E7 – Am`), con rasgueo ágil de aguinaldo (*abajo, abajo-arriba*) y remate seco por sílaba/acorde en *«No tardes tanto… ¡ven, ven, ven, ven!»*.
- **Instrumentos de barrio:** guitarra acústica, tiple colombiano, pandereta (y chapas/tapas metálicas), maracas o chucho, guacharaca o charrasca, palmas, cascabeles suaves y flauta dulce escolar opcional.

**Letra compacta usada en Suno (Modo Custom, 1 pasada):**

```text
[Short Intro: 2 seconds acoustic guitar, tambourine and maracas]

[Chorus: joyful children and youth choir singing together]
¡Ven, ven, ven!
Ven a nuestras almas, Jesús, ¡ven, ven, ven, ven!
Ven a nuestras almas, Jesús, ¡ven, ven a nuestras almas!
No tardes tanto, no tardes tanto, Jesús, ¡ven, ven, ven, ven!

[Short Ending: crisp final chord and tambourine hit]
[End]
```

**Estado en Suno (18-dic):** Suno bloqueó la letra tradicional textual por filtro de copyright (*«Your lyrics contain copyrighted material»*). Queda pendiente elegir entre pista instrumental de 20 s para cantar encima, letra propia original o coro grabado en familia.

**Las 3 propuestas de estilo documentadas:**

1. **`Ven Ven Ven · V1 Novena de Barrio`** (`118 BPM`, compás 3/4):
   `Colombian Christmas villancico, traditional novena de aguinaldos, joyful children and youth choir singing in unison, acoustic guitar, Colombian tiple, tambourine, maracas, handclaps, sleigh bells, cheerful 3/4 waltz rhythm, 118 BPM, warm authentic neighborhood feel, short 18 second jingle, brief 2 second intro, crisp marked final chord, single chorus, no repeat`
2. **`Ven Ven Ven · V2 Parranda Infantil`** (`122 BPM`, pandereta de chapas y guacharaca):
   `Traditional Colombian aguinaldo villancico, lively neighborhood novena, enthusiastic children and teens choir, strummed acoustic guitar, bright tiple, metallic bottle-cap tambourine, maracas, guacharaca scraper, joyful handclaps, upbeat 122 BPM, authentic Latin folk Christmas, short 18 second chorus, quick percussion intro, tight marked final hit, no repeat`
3. **`Ven Ven Ven · V3 Coro Familiar`** (`115 BPM`, Do mayor con flauta dulce escolar):
   `Traditional Latin American Christmas villancico, Colombian novena gozos, warm children and youth choir in C major, acoustic guitar, soft school recorder flute doubling melody, tambourine, maracas, gentle Christmas bells, joyful 3/4 rhythm, 115 BPM, classic traditional sound, short 18 second track, brief intro, clean final cadence, no repeat`

### No hacer

- Subir audio rippeado de YouTube/Spotify “porque suena igual”.
- Dejar música a volumen de karaoke por encima de la oración.
- Eliminar pausas para “acortar el video” en bloques de respuesta.

## Reparto de voces familiares (ElevenLabs, D-052)

Se usan **4 voces clonadas de la familia** con el modelo **Eleven v4** (con etiquetas sobrias como `[suavemente]`, `[despacio]`, `[pausa]`):

| Clave (`speaker`) | Familiar | Estado |
|---|---|---|
| `alexander` | Alexander (Padre) | Clonada (`voice_id: <ELEVENLABS_VOICE_ALEXANDER en .env>`) |
| `luz_mery` | Luz Mery (Madre) | Clonada (`voice_id: <ELEVENLABS_VOICE_LUZ_MERY en .env>`) |
| `kevin_andrey` | Kevin Andrey (Hijo) | Clonada (`voice_id: <ELEVENLABS_VOICE_KEVIN_ANDREY en .env>`) |
| `paula_vanessa` | Paula Vanessa (Hija) | Clonada (`voice_id: <ELEVENLABS_VOICE_PAULA_VANESSA en .env>`) |

**Reparto (D-069):** ya no hay una voz fija por bloque. Cada día (capítulo) reparte la narración casi por igual entre las 4 voces (≈25 % cada una) y cambia quién lee qué de un día a otro. La matriz completa está en [READING_PLAN.md](./READING_PLAN.md) (fuente: `days/reading_plan.json`, generada con `scripts/reading_plan.py`). Cada oración o escena conserva una sola voz; `scripts/reading_plan.py --verify` comprueba que cada clip exista, coincida con la voz y el texto planeados y quepa en su ventana.

- Audio por día: `assets/dia_N/narration/{stem}.mp3` (52 clips × 9 días). Un par (voz, texto) idéntico (p. ej. Gloria, Avemaría) se reutiliza sin gastar créditos.
- Texto de audio sobrio: `tts_text()` quita las interjecciones («Oh», «¡Oh!») solo del texto que se envía a ElevenLabs; el libro y los gozos siguen con el texto original.
- Ajuste de tiempos: `scripts/fit_narration.py` aplica tempo fijo (Bloque 8 ×1.15, `S9.01–03` ×1.10) y un ajuste suave (≤1.12) para dejar ≥0.3 s antes del siguiente clip.

## Checklist de sala

- [ ] Voz ~−14 LUFS
- [ ] Música de fondo −20…−25 dB bajo voz en oraciones/consideraciones
- [ ] Pausas 1–2 s en respuestas
- [ ] Indicador visual de “ahora responde la familia”
- [ ] Villancico Suno original (no track con reclamo obvio)
