# Storyboard

El storyboard vive en datos, no en este documento. Aquí solo está el método de trabajo y las decisiones de animación.

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Planos, tiempos, textos, subtítulos, qué hace la familia | `assets/storyboard/s1..s9/story.json` |
| Prompts de las imágenes | `assets/storyboard/s1..s9/prompts.json` |
| Ficha de la familia y prompts de personajes | `assets/storyboard/characters/` |
| Vista completa y reproducible (con pantalla completa) | `output/storyboard.html` |
| Duración total, capítulos y avisos | `scripts/validate.py` (ver [SOURCE_OF_TRUTH.md](./SOURCE_OF_TRUTH.md)) |
| Orden de los bloques (tabla con duraciones automáticas) | [STRUCTURE.md](./STRUCTURE.md) |

Ejemplo de trabajo: Día 2. Los textos del día salen de `days/day_NN.json` y `days/consideraciones_tradicionales.json`.

## Método

1. Se escribe o ajusta el `story.json` de la sección y se valida con `.venv/bin/python scripts/validate.py --sync`.
2. Se generan las imágenes base limpias en Gemini (`scripts/gemini_generate.py`, sin texto en página izquierda) y se aprueban.
3. Para las páginas del libro, se imprime el texto español nativo (`scripts/generate_book_pages_gemini.py` o `scripts/generate_book_pages_chatgpt.py`) siguiendo [BOOK_FORMAT.md](./BOOK_FORMAT.md) y verificando ortografía y perspectiva 3/4.
4. Se escalan a 1920×1080 con `.venv/bin/python scripts/upscale.py --target all`.
5. Se revisa todo en `output/storyboard.html` (`scripts/build_storyboard_view.py --day N`, con música, contador en vivo y pantalla completa).
6. Se anima (ver abajo), se ensambla con `scripts/assemble_day.sh` y se revisa.

## Cómo animar

> Plan vigente (22-dic): [ANIMATION_PLAN.md](./ANIMATION_PLAN.md). Las opciones de abajo son el análisis original; hoy se anima casi todo (opción A con Gemini gratis y Flow) y los gozos, portadas e iglesias ya están animados.

| Opción | Cómo | Costo | Calidad |
|--------|------|-------|---------|
| **A · Omni Flash en todo** | Un clip de 8 s por plano | Alto | La mejor |
| **B · Mixto (recomendado)** | Omni Flash en momentos clave (libro, cielo → casa, gozos destacados, villancico). El resto: imagen fija con movimiento de cámara y luz de velas con ffmpeg | Medio | Muy buena |
| **C · Imagen fija con ffmpeg** | Solo imágenes con zoom lento y parpadeo de luz | Bajo | Estática |

Recomendación: **B**. Antes de animar los ~80 planos conviene probar 2 o 3 (el libro, el pesebre, el perrito) para ver la calidad real.

## Reglas de las imágenes

- Estilo Ghibli pintado a mano siempre ([VISUAL_STYLE.md](./VISUAL_STYLE.md)).
- Libro con la página izquierda en blanco: el texto lo dibuja `scripts/render_overlays.py` ([BOOK_FORMAT.md](./BOOK_FORMAT.md)).
- Familia y perrito: [CHARACTERS.md](./CHARACTERS.md).
- Los alimentos del día y las iglesias solo aparecen suaves en el fondo.
- Páginas de máximo 55 palabras y letra de cuerpo de al menos 50 px equivalentes en TV. Las lecturas largas se agrupan en 1 a 3 páginas largas (`scripts/merge_reading_pages.py`).
- Cada plano tiene un ID (`S1-01`, `S2-02`…) para `assets/generation_log.json`.

## Gozos: temas visuales de los 12

Cada gozo tiene su propia ilustración en el libro (doble página, texto a la izquierda y dibujo a la derecha).

| # | Gozo | Tema visual |
|---|------|-------------|
| 1 | Sapiencia suma | Niño Jesús y los doctores, libros |
| 2 | Adonai potente | Moisés y las tablas de la ley |
| 3 | Raíz de Jesé | Árbol genealógico, flor de nardo |
| 4 | Llave de David | Puertas que se abren |
| 5 | Lumbre de Oriente | Estrella y amanecer |
| 6 | Espejo sin mancha | Espejo de agua, reflejo |
| 7 | Rey de las naciones | Pastor con cayado y ovejas |
| 8 | Ábranse los cielos | Lluvia de rocío, cielo abierto |
| 9 | María y José | Los brazos de María, José con sus manos |
| 10 | Auxilio del débil | Familia que consuela |
| 11 | Véante mis ojos | Pastorcito arrodillado en una colina de noche, con los brazos abiertos, mirando el establo lejano bajo una estrella (D-099; antes se parecía al Gozo 12) |
| 12 | Salvador nuestro | Todos juntos, la estrella sobre el pesebre |

## Documentos relacionados

- [BOOK_FORMAT.md](./BOOK_FORMAT.md), [VISUAL_STYLE.md](./VISUAL_STYLE.md), [LIBRETO.md](./LIBRETO.md), [STATUS.md](./STATUS.md)
