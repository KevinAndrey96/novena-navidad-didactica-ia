# Personajes: la familia de la novena

Ficha oficial: `assets/storyboard/characters/FAMILIA.png` (aprobada, D-045). Versiones anteriores: `FAMILIA_v1_clasica.png`, `FAMILIA_v2_abuela_canosa.png`.

## Familia

| Personaje | Rasgos fijos |
|---|---|
| Abuela | Casi 70 años, pelo corto castaño con pocas canas en las sienes, gafas redondas, cárdigan lila |
| Mamá | Unos 35 años, cola de caballo alta castaño claro, **ojos verdes**, suéter mostaza |
| Papá | Unos 38 años, pelo corto oscuro, **sin barba ni sombra**, camisa de franela verde a cuadros |
| Niño | Unos 10 años (el mayor), pelo corto oscuro, **ojos verdes**, buzo vino |
| Niña | Unos 5 años (la menor), dos coletas, buzo rosado con arcoíris |
| Perrito | Caniche francés (french poodle) blanco, pequeño, pelo rizado y esponjoso, ojos oscuros |

Los ojos verdes solo se aprecian en planos cercanos. En planos generales no hace falta forzarlos.

## Reglas del perrito

- Es el único animal de la familia (nunca un gato ni otra mascota).
- **Cola corta en bolita** (pompón pequeño), como el caniche colombiano. Nunca cola larga.
- **Si todos tienen los ojos cerrados** (oración, Padre Nuestro, gozos), el perrito también los tiene cerrados.
- **Cuando todos leen**, el perrito usa gafas redondas pequeñas (como las de la abuela) y «lee» un librito entre las patas.
- Aparece en varias escenas, en actitud tranquila: a los pies de alguien, en un cojín, junto al pesebre.
- `scripts/gemini_generate.py` añade la regla de la cola y de los ojos (`DOG_RULE`) a cualquier prompt que mencione al poodle. Lo de las gafas y la lectura se escribe en la frase del perrito de cada escena (por ejemplo S6-00).

## Otras reglas

- Quien interactúa con el pesebre es una persona voluntaria, de cualquier edad (no siempre el hermano mayor).
- Estilo Ghibli pintado a mano siempre (ver [VISUAL_STYLE.md](./VISUAL_STYLE.md)).
- Imágenes ya generadas que no cumplen las reglas nuevas del perrito: ver [PENDING_VISUAL_FIXES.md](./PENDING_VISUAL_FIXES.md).
