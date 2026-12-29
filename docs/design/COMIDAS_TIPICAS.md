# Comidas típicas para el bloque de compartir

Catálogo para animar después y mostrar en el bloque 9 (**Villancico y compartir**), cuando la familia comparte algo de comer o de tomar. Fuente de datos: `assets/common/comidas_tipicas.json`.

Regiones aproximadas. Antes de publicar, validar con una fuente cultural.

## Colombia

| Región | Plato | Navidad | Nota |
|--------|-------|:-------:|------|
| Nacional (Bogotá y Andes) | **Natilla** | ✅ | Postre de leche, panela y maíz; acompaña buñuelos |
| Nacional | **Buñuelos** | ✅ | Masa de queso y harina, frita; con natilla o miel |
| Nacional | **Ponche navideño** (sin alcohol) | ✅ | Frutas, panela y canela en caliente |
| Andina (Bogotá y Cundinamarca) | **Ajiaco santafereño** | | Pollo, tres papas, guascas, crema y alcaparras |
| Andina (Boyacá, Bogotá, Tolima) | **Tamal** | ✅ | Masa de maíz con cerdo, pollo y arveja, en hoja de plátano |
| Tolima y Huila | **Lechona tolimense** | ✅ | Cerdo relleno de arroz y arveja |
| Antioquia (paisa) | **Bandeja paisa** | | Fríjoles, carne, chicharrón, chorizo, huevo y arepa |
| Santanderes | **Mute santandereano** | | Sopa de maíz pelado, fríjol y cerdo |
| Caribe (Costa Atlántica) | **Arroz con coco** | | Arroz en leche de coco con pescado frito |
| Valle del Cauca (Cali) | **Sancocho de gallina** | | Gallina criolla con plátano, yuca y mazorca |
| Pacífico | **Encocado de pescado** | | Pescado en leche de coco con plátano |
| Nariño (Pasto e Ipiales) | **Cuy asado** | | Cuy con papas y ají |
| Llanos orientales | **Carne a la llanera** | | Res a las brasas, yuca y arepa |
| Amazonía | **Mañoco** | | Harina de yuca tostada con pescado |

## Ecuador (principal)

| Región | Plato | Navidad | Nota |
|--------|-------|:-------:|------|
| Sierra (Quito) | **Hornado** | ✅ | Cerdo horneado con cuero crujiente, mote y llapingachos |

## Venezuela (principal)

| Región | Plato | Navidad | Nota |
|--------|-------|:-------:|------|
| Nacional | **Hallaca** | ✅ | Masa de maíz con guiso, envuelta en hoja de plátano; plato principal de la Navidad |

## Cómo se elige (3 por día)

Regla: **primero uno conocido, luego menos conocidos**, con azar controlado.

| Slot | Tipo | Ejemplos |
|------|------|----------|
| 1 | **Conocido** (casi todo el público lo reconoce) | natilla, buñuelos, tamal, ajiaco, bandeja paisa, lechona, sancocho de gallina, ponche navideño |
| 2 | **Regional** (menos conocido) | mute, arroz con coco, encocado, cuy, carne a la llanera, mañoco |
| 3 | **Regional o vecino** | hornado (Día 7, Quito) o hallaca (Día 8, Caracas) cuando toca, si no otro regional |

La tabla se elige **una sola vez** y queda en `comidas_tipicas.json` → `seleccion.por_dia`. El video no cambia al re-renderizar, pero el orden se ve al azar. Los 16 platos aparecen al menos una vez en los 9 días.

| Día | Platos en el compartir |
|-----|------------------------|
| 1 | Natilla · Mute santandereano · Arroz con coco |
| 2 | Buñuelos · Encocado de pescado · Carne a la llanera |
| 3 | Tamal · Cuy asado · Mañoco |
| 4 | Ajiaco santafereño · Arroz con coco · Mute santandereano |
| 5 | Bandeja paisa · Carne a la llanera · Encocado de pescado |
| 6 | Lechona tolimense · Mañoco · Cuy asado |
| 7 | Sancocho de gallina · Mute santandereano · **Hornado** (Quito) |
| 8 | Ponche navideño · Arroz con coco · **Hallaca** (Caracas) |
| 9 | Natilla · Mañoco · Cuy asado |

El Día 9 cierra con natilla, el plato más navideño de Colombia.
