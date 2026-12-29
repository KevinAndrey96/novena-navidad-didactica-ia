# Imágenes y páginas por regenerar o pulir

## Estado actual (2026-12-18)

### Cola de escenas base (17–18 dic): cerrada
- **Cola visual familiar (17-dic):** completada y escalada a `1920×1080` (`FAMILIA_C`, `S1-05`, `S1-06`, `S1-07`, `S1-12`, `S2-02`, `S3-01`, `S4-01`, `S4-02`, `S4-04`, `S4-05`, `S5-03`, `S6-00`..`S6-12`, `S7-03`, `S9-01`, `S9-02`, `S9-03`, `S9-09`).
- **Ajustes y escenas nuevas (18-dic):** generadas en Gemini estilo Ghibli 2D y escaladas a `1920×1080`:
  - `S1-14`: vela en primer plano para *Intención del día*.
  - `S2-03`: medallón nocturno sin libro para *Lector al azar* (base de los 50 fotogramas y de `assets/common/lector_azar_counter.mp4`).
  - `S3-02`: manos adultas e infantiles junto a la vela (anatomía corregida; respaldo anterior en `S3-02_v1_manos_bebe.png`).
  - `S4-03`: página 3 de la Consideración del Día 2 (María en silencio + coro angélico).
  - `S6-13`: familia cantando y tocando el estribillo *¡Ven, ven, ven!*.
  - **9/9 iglesias ancla** (`assets/common/churches/`, `churches_hd/` y `churches_labeled/`).
- **Texto nativo del libro regenerado (18-dic):** `S4-02_p1`, `S4-04_p1`, `S4-03_p1`, `S5-02_sanjose` (con título, `¡O` capitular y `· Amén. ·` centrado), `S5-04_avemaria`, `S5-02_padrenuestro` (completo con las dos mitades), `S3-03_gloria`, `S5-02_gloria`, `S7/S3-05_gloria` (reemplazada por la copia más clara `S3-03_gloria.png`), **Gozos `S6-01`..`S6-12`** (incluido **`S6-10.png` regenerado en ChatGPT con letra grande, capitular `¡D` y perspectiva adaptada**), **`s3/S3-04.png`**, **`s7/S7-02_p1.png`** (con título *Oración al Niño Jesús*) y **`s7/S7-02_p2.png`** (regenerada con 3 referencias: `S7-02.png` + `characters/FAMILIA.png` + `s7/S7-03.png`, familia canónica exacta y sin tinte amarillo).

---

## Cola pendiente: cerrada (D-074, 2026-12-21)

Ya no queda ninguna página por regenerar. Todo el texto del libro lo dibuja Pillow sobre las ilustraciones limpias, así que las 4 páginas que estaban en cola (`S4-04_p1`, `S4-02_p1`, `S1-06`, `S4-06`) se corrigen volviendo a correr los scripts de tipografía, no con Gemini ni ChatGPT:

```bash
.venv/bin/python scripts/typeset_day_book_pages.py --day N        # días 1 y 3–9 (y --day2-common, --gozos)
.venv/bin/python scripts/typeset_common_pages.py                   # páginas comunes y consideración del Día 2
.venv/bin/python scripts/typeset_response_pages.py                 # Gloria, Avemaría, Padre Nuestro
.venv/bin/python scripts/typeset_prayer_pages.py                   # Oración al Niño Jesús (S7.02)
.venv/bin/python scripts/build_storyboard_view.py --day 2
```

## Cola de animación gratis en Gemini Plus (actualizada 2026-12-22, `3/día`, `$0`)

Imágenes base ya corregidas, escaladas a `1920×1080` y tipografiadas; falta animarlas en Gemini Plus al reiniciarse la cuota diaria:

| Prioridad | ID | Nota obligatoria de prompt |
|---|---|---|
| 1 | `D7-S9-comidas` | Mesa con platos, vela y vapor (sin personas). |
| 2 | `S6-06` (*Gozo 6*) | **OJOS SIEMPRE ABIERTOS**: prohibido parpadear o cerrar los ojos, para evitar el reflejo *creepy* con el agua. |
| 3 | `S6-00` | Mantener la **cola corta en bolita** del perrito caniche. |
| 4 | `S7-02_p2` | Mantener los ojitos del Niño Jesús **cerrados y simétricos**. |
| 5 | `S3-05_gloria` | Nueva ilustración de **coro de angelitos** sobre Belén (única para `S7.06`). |
| 6 | `D7-S8-02` | Viñeta inferior derecha corregida con la **niña pequeña de ~4 años**. |
| 7 | `S6-13b` y `S6-13c` | Variaciones de la familia tocando instrumentos; una vez animadas, rotarlas en `s6/story.json` junto a `S6-13`. |

## Cola de voces pendientes (ElevenLabs o voz real en casa)

- **Reflexiones del día (`S4.07_2`):** 9 días, `~810` chars (ya cableado en `s4/story.json` a `at=4.6 s`).
- **Restaurar «O» natural** (escribir `O` sin `H` para evitar tono exagerado): `S3.00b_2`, `S5.03_2`, `S5.10_1`, `S7.02_*` (`~1,200` chars).
- **Consideraciones pendientes:** Días 1, 2, 3, 5 y 7 clips de Día 9 (`9,335` chars). Saldo actual: `72` créditos.

---

## Reglas visuales de control ([CHARACTERS.md](./CHARACTERS.md))

- **Referencias obligatorias en ChatGPT (`extra_refs`):** cuando una escena o página de libro muestre a la familia, **siempre** adjuntar `assets/storyboard/characters/FAMILIA.png` y una escena canónica (p. ej. `assets/storyboard/s7/S7-03.png`) junto a la imagen base. Prohibidos ruanas, sombreros o familiares inventados.
- **Color y temperatura:** exigir explícitamente mantener la paleta neutra del libro original (pergamino crema limpio, cielo azul índigo profundo, madera natural) y **NO** añadir tinte amarillo, sepia o ámbar típico de ChatGPT.
- Perrito caniche blanco con **cola corta en bolita**; ojos cerrados en oración y gafas redondas en `S6-00`.
- Mamá y niño con **ojos verdes**; papá **sin barba**.
- Anatomía normal en primeros planos de manos (`S3-02` corregido).
- En páginas inclinadas (perspectiva 3/4), el texto sigue la curvatura de la página izquierda (`page_warp.py`, `regular=True` en prosa) y la hoja toma la forma de la ventana de la página (`fitted_sheet`) para no comprimir las letras.

---

## Actualización 22-dic-2026 (D-097 … D-099)

Hechas: La Salve (ilustración propia, texto centrado), Gloria de San José (capilla), Gozo 11 (pastorcito). Todas con respaldo `*_bak.png` y reconstruidas en `output/galeria_paginas.html`.

Pendientes visuales:
- **`D9-S4-04`:** resuelto el 22-dic (D-112): gruta con pesebre de paja vacío y linterna roja, sin personas. Animada (D-112).
- **Base limpia de 6 páginas:** resuelto el 22-dic (D-112). Las bases existían en `storyboard_hd/`; solo faltaba registrarlas (`BASE_OVERRIDES` en `animation_manifest.py`). Falta animarlas.
- **Perrito y ojos cerrados** en las animaciones nuevas: revisar fotograma a fotograma al aprobar cada clip (criterio 4 de `ANIMATION_PLAN.md`).
