# Plan de pistas musicales (Suno)

Plan de piezas **originales e instrumentales** para la novena. Todo se genera en Suno (navegador) y se registra en `assets/generation_log.json` con prompt y hash. El plan gratis de Suno sirve solo para pruebas; antes de publicar o monetizar se regeneran las elegidas en plan Pro (ver [AUDIO.md](./AUDIO.md)).

Reglas comunes (ver [QUALITY_MANIFESTO.md](./QUALITY_MANIFESTO.md)):

- Sin voz ni coro (compiten con quien lee), sin melodías que imiten villancicos comerciales (Content ID).
- Mezcla **−20…−25 dB** bajo la voz, con ducking; baja casi a silencio cuando la familia responde a coro.
- Pista larga y **loopeable** (2–3 min, inicio y final en la misma tonalidad) para cubrir un bloque entero.

## Estado de las pistas

| # | Pista | Archivo | Dónde suena | Estado |
|---|-------|---------|-------------|--------|
| 1 | **Gozos alegre** | `assets/common/bed_gozos.mp3` | Lectura de cada gozo (bloque 6) | **Lista** (recortes del MKV 21-dic; estribillo sigue en `gozos_estribillo.mp3`) |
| 2 | Recogimiento A/B | `bed_recogimiento.mp3` / `bed_recogimiento_b.mp3` | Oraciones y consideración (alternan por día) | **Lista** |
| 3 | Hogar | `assets/common/bed_hogar.mp3` | Bienvenida, misión, compartir | Pendiente |
| 4 | Cierre diario | `assets/common/outro_cierre.mp3` | Bloque 9, días 1–8 | **Lista** |
| 4b | Cierre novena | `assets/common/outro_novena_finale.mp3` | Bloque 9, **solo Día 9** (finales A+B) | **Lista** |
| 5 | Villancico propio | `assets/common/villancico_finale.mp3` | Futuro: letra original | Opcional |

## 1. Gozos alegre (la próxima)

**Objetivo:** acompañar la lectura de cada gozo con algo más movido y alegre que el recogimiento, pero todavía suave y navideño, para que la voz se entienda.

- **Carácter:** navideño, luminoso y juguetón, sin perder calma; sensación de familia reunida.
- **Instrumento protagonista:** **xilófono / glockenspiel** con la melodía, apoyado en guitarra acústica con rasgueo suave, tiple, campanitas suaves y un contrabajo discreto.
- **Tempo:** 96–104 BPM, compás **3/4 o 6/8** (aire de aguinaldo), sin batería ni percusión fuerte (solo shaker muy bajo).
- **Sin voces. Duración:** 2:30–3:00, loopeable.

**Prompt de estilo (campo *Style*, ≤ 200 caracteres):**

```text
cheerful gentle Christmas instrumental, xylophone and glockenspiel lead, soft acoustic guitar, tiple, light sleigh bells, warm upright bass, 100 BPM, 6/8 aguinaldo feel, soft shaker, no vocals
```

**Prompt de letra (modo *Custom*, *Instrumental* activado):**

```text
[Instrumental]
[Intro: soft glockenspiel and acoustic guitar, 8 bars]
[Theme: xylophone plays a simple warm original melody, light sleigh bells]
[Variation: tiple answers the xylophone, gentle bass]
[Theme: xylophone again, slightly brighter]
[Outro: fades out softly]
```

**Aceptación:** se entiende cada palabra de la voz con la pista a −22 dB; sin melodía reconocible de un villancico conocido; empalma bien al repetirse; se siente más alegre que `bed_recogimiento`, sin cansar a los 12 gozos (≈ 7 min).

**Integración en el render:** con `bed_gozos.mp3` presente, `render_full_day.py` arma un *timeline bed*: recogimiento fuera del bloque 6 y esta pista dentro, con fundido cruzado de 1,5 s; el ducking es el mismo. El «Ven, ven, ven» cantado sigue en `gozos_estribillo.mp3` (overlay en cada estribillo).

### Resultado (22-dic)

Suno Pro seguía bloqueado (0 descargas). En su lugar se usó el MKV `Movies/2026-12-21 22-18-42.mkv` (~2:27): se eligieron tramos más instrumentales / estables (04–16, 52–76, 68–92, 96–114, 124–140 s), se empalmaron con *acrossfade* y se normalizó a ≈ −20 LUFS → `assets/common/bed_gozos.mp3` (~1:52, loopeable). Detalle de cortes: `assets/common/gozos_bed_work/CUTS.txt`. La versión Suno (IDs A/B del 21-dic) queda como alternativa si más adelante hay descarga Pro.

## 2. Recogimiento (A / B por día)

Misma familia sonora; dos versiones para que días consecutivos no suenen idénticos.

| Variante | Archivo | Días |
|----------|---------|------|
| **A** (original) | `assets/common/bed_recogimiento.mp3` | 1, 3, 5, 7, 9 |
| **B** (variación) | `assets/common/bed_recogimiento_b.mp3` | 2, 4, 6, 8 |

**B (22-dic):** desde `Movies/2026-12-22 00-10-18.mkv` (~2:53), normalizada a ≈ −18 LUFS → ~2:46 loopeable. `render_full_day.py` elige con `resolve_recogimiento_bed(day)`. Cortes: `assets/common/recogimiento_bed_work/CUTS.txt`.

## 3. Hogar (después)

Cálida y alegre, 70–76 BPM, guitarra acústica y tiple, sin percusión; cubre bienvenida, misión y compartir.

```text
warm cozy Christmas instrumental, fingerstyle acoustic guitar, tiple, soft marimba, gentle strings pad, 72 BPM, relaxed family gathering mood, no vocals, no drums
```

## 4. Cierre

Reemplaza al villancico que se quitó del final. Suena **una sola vez** al entrar al bloque 9 (cruzado 1,5 s desde el recogimiento).

### 4a · Diario (días 1–8)

`outro_cierre.mp3` (~39,6 s): desde `Movies/2026-12-21 22-12-42.mkv` (tramos 78–90, 100–114, 124–140). Cortes: `assets/common/outro_bed_work/CUTS.txt`.

### 4b · Final de la novena (solo Día 9)

`outro_novena_finale.mp3` (~39 s, ≈ −17 LUFS): une los **finales** del recogimiento A (144–168 s) y del B / MKV `00-10-18` (152–169 s), con *acrossfade* y fundido largo. Es el cierre especial de la novena completa (foto familiar / «¡Feliz Navidad!»). `resolve_cierre_bed(9)` lo elige automáticamente. Detalle: `assets/common/recogimiento_bed_work/CUTS.txt`.

Prompt Suno de respaldo (si se regenera en Pro):

```text
short heartfelt Christmas instrumental outro, glockenspiel and acoustic guitar, hopeful gentle ending with a soft final chord and ringing bells, 76 BPM, no vocals
```

## 5. Villancico propio (opcional, más adelante)

Letra **original** (no tradicional protegida) y melodía nueva; evita el filtro de copyright de Suno que bloqueó el «¡Ven, ven, ven!» (D-054).
