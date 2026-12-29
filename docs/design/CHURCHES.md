# Iglesias y santuarios en animación

## Objetivo

La iglesia del día aparece **de forma sutil, como fondo animado** de la consideración (nubes, luz, velas). **Nunca es la protagonista.** Son **9 iglesias**, una por día, de **Colombia**, más la **principal de Ecuador** y la **principal de Venezuela**. La más importante para el producto es **Monserrate** (Día 9).

Sirve para:

1. Anclar la novena al territorio y a la fe vivida en templo/plaza.
2. Recordar el lazo andino CO–EC–VE sin diluir el foco colombiano.
3. Evitar monotonia visual del mismo pesebre 12 minutos.

## Reglas creativas

- Estilo: ilustración / storybook cinematográfico (mismo look del proyecto), **no** documental turbio.
- 16:9, sin texto quemado en el keyframe (el HUD de estado lo pone el assemble).
- Familia-friendly; sin drones agresivos ni tonos sombríos.
- Flujo: **Nano Banana keyframe → aprobar → Omni Flash** con esa referencia.
- Reutilizar clips common entre días cuando el templo no dependa del día.
- Catalogar paths y prompts en `assets/common/churches.json` + `generation_log.json`.

## Estado y flujo aplicado (2026-12-18)

Las **9 iglesias activas** de `novena_nine` ya fueron generadas en **Gemini** en estilo Studio Ghibli 2D, escaladas a `1920×1080` con Real-ESRGAN y etiquetadas para TV:

1. **Keyframe limpio (sin texto):** `assets/common/churches/<id>.png` → generación via `scripts/generate_churches_gemini.py` (hilo fijo).
2. **Escalado 1080p:** `assets/common/churches_hd/<id>.png` via `.venv/bin/python scripts/upscale.py --target churches` (se conservan limpias para animar en Omni Flash / `zoompan`).
3. **Distintivo de esquina en zona segura TV (≥ 10 %):** `assets/common/churches_labeled/<id>.png` via `.venv/bin/python scripts/label_churches.py` (tarjeta sepia translúcida con borde y acento dorado en esquina inferior derecha: `Nombre de la iglesia` + `Ciudad, País`), visible también en la galería final de `output/storyboard.html`.

## Las 9 iglesias de la novena (rotación fija)

| Día | ID | Iglesia | Nota |
|-----|----|---------|------|
| 1 | `co_zipaquira` | Catedral de Sal, Zipaquirá | Enganche visual del primer día |
| 2 | `co_villa_leyva` | Nuestra Señora del Rosario, Villa de Leyva | Pueblo colonial |
| 3 | `co_medellin` | Catedral Metropolitana, Medellín | |
| 4 | `co_santa_marta` | Catedral Basílica, Santa Marta | Caribe |
| 5 | `co_cali_ermita` | La Ermita, Cali | |
| 6 | `co_las_lajas` | Santuario de Las Lajas, Ipiales | |
| 7 | `ec_quito_basilica` | Basílica del Voto Nacional, Quito | Eco del origen quiteño |
| 8 | `ve_caracas_catedral` | Catedral Metropolitana, Caracas | |
| 9 | `co_monserrate` | Santuario del Señor de Monserrate, Bogotá | **La más importante**; noche de Navidad |

`co_bucaramanga` salió de las 9 (la menos representativa) y queda como reserva. Fuente: `assets/common/churches.json` → `day_rotation_consideracion`.

La **bienvenida (`S1-01`, `0:00`)** ahora abre directamente con la **iglesia ancla del día** según `day_rotation_consideracion` en `assets/common/churches.json` (Día 1: **Catedral de Sal**, Día 2: **Nuestra Señora del Rosario, Villa de Leyva**, …, Día 9: **Monserrate**), para que cada video se distinga visualmente desde el primer segundo (D-056). El Bloque 4 usa una escena propia del día (`D1-S4-01` para Día 1, `S4-01` para Día 2).

## Dónde usarlas en otros bloques (apoyo, sin saturar)

| Bloque | Uso visual |
|--------|------------|
| Bienvenida | Ninguna: animación de introducción neutra |
| Oración para todos los días | Interior cálido genérico o Catedral / templo con gente en rezo (sin caras hiperrealistas forzadas) |
| Consideración | Templo del día como **fondo sutil** (tabla de arriba) |
| Virgen / San José | Las Lajas o Basílica ecuatoriana (Mariana / familia) |
| Gozos | Plaza viva (Villa de Leyva / Cali Ermita) con gente alegre a lo lejos |
| Niño Jesús | Pesebre + detalle arquitectónico suave |
| Villancico y compartir | Monserrate de fondo muy suave, mesa compartida en primer plano |

No saturar: **1 ancla fuerte por bloque**, no tour turístico.

## Catálogo prioritario

### Colombia

| ID | Lugar | Templo / ancla | Por qué |
|----|-------|----------------|---------|
| `co_monserrate` | Bogotá | Santuario del Señor de Monserrate | Ícono nacional, skyline + fe |
| `co_villa_leyva` | Villa de Leyva | Iglesia Nuestra Señora del Rosario (plaza) | Belleza colonial, novena de pueblo |
| `co_santa_marta` | Santa Marta | Catedral Basílica de Santa Marta | Caribe + historia |
| `co_medellin` | Medellín | Catedral Metropolitana de Medellín | Andina moderna/clásica reconocible |
| `co_bucaramanga` | Bucaramanga | Catedral de la Sagrada Familia | Reserva (fuera de las 9) |
| `co_cali` | Cali | La Ermita (y/o Catedral de San Pedro) | Pacífico / Valle, fachada icónica |
| `co_las_lajas` | Ipiales | Santuario de Las Lajas | Una de las más hermosas del mundo |
| `co_zipaquira` | Zipaquirá | Catedral de Sal | Incluida en las 9 (Día 1) |
| `co_cartagena` | Cartagena | Catedral de Santa Catalina (opcional) | Caribe colonial |

### Ecuador (principal)

| ID | Lugar | Templo / ancla | Por qué |
|----|-------|----------------|---------|
| `ec_quito_basilica` | Quito | Basílica del Voto Nacional | Principal/icónica; eco del origen quiteño |
| `ec_quito_catedral` | Quito | Catedral Metropolitana (plaza Grande) | Alternativa histórica del centro |

Usar **Basílica del Voto Nacional** como ancla “principal” por defecto.

### Venezuela (principal)

| ID | Lugar | Templo / ancla | Por qué |
|----|-------|----------------|---------|
| `ve_caracas_catedral` | Caracas | Catedral Metropolitana de Caracas | Principal eclesial capital |
| `ve_coromoto` | Guanare | Basílica de Nuestra Señora de Coromoto (opcional) | Santuario mariano nacional |

Usar **Catedral Metropolitana de Caracas** como ancla “principal” por defecto.

## Prompts (patrón)

```text
Educational storybook cinematic illustration, 16:9, dusk warm light,
[NAME OF CHURCH], [CITY], [COUNTRY], recognizable architecture,
peaceful Christmas novena mood, family-friendly, no text, no watermarks, no year
```

Video:

```text
Gentle slow push-in / orbit on [CHURCH], soft candle-gold dusk light,
subtle cloud drift, reverent festive atmosphere, storybook motion, no text
```

## QA

- [ ] Se reconoce el lugar sin subtítulo (o con HUD de bloque, no de turismo)
- [ ] No parece stock genérico “gothic church Europe”
- [ ] Mismo grade de color que el resto de la novena
- [ ] Evergreen (sin fecha/año)
