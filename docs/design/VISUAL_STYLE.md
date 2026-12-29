# Estilo visual de la novena

Referencia estética: animación ilustrada tipo **Studio Ghibli** (fondos pintados a mano, línea suave, luz cálida). Es una guía de **rasgos**, no una copia de un estudio ni de sus películas.

## 1. Estética (imágenes y fondos)

- **Fondos pintados a mano:** gouache y acuarela con textura de papel visible. Pinceladas suaves en el cielo y mucho detalle orgánico en madera, piedra, musgo y vegetación. Es el sello del proyecto.
- **Línea limpia pero cálida:** contornos en marrón oscuro o gris carbón, trazo fino tipo lápiz o tinta suave. **Nunca negro puro.** Así los personajes se integran al fondo.
- **Paleta nostálgica y natural:** tierra, ocres, maderas cálidas y azul profundo en la noche. Contraste con luces doradas (faroles, velas, estrellas, fogatas). **Nada de neón ni saturación artificial.**
- **Personajes expresivos y sencillos:** rostros redondeados, proporciones amables, gestos legibles sin caricatura. Ropa con pliegues naturales y texturas simples.
- **Objetos cotidianos con vida:** comida humeante (chocolate caliente, buñuelos, natilla), tazas de cerámica, libros de oración gastados, luces enrolladas en el pesebre.

## 2. Lenguaje de animación (video)

- **Principio de Ma (calma):** no hay cortes cada segundo. Planos contemplativos de **4 a 8 s** con cámara lenta (slow pan o gentle zoom in) para que se aprecie el paisaje y se alcance a **leer los textos del libro**.
- **Ambiente que respira:** aunque los personajes estén quietos escuchando la oración, el entorno se mueve: vapor de la taza, llama de vela titilando, estrellas que parpadean, cortina o cabello con la brisa.
- **Movimientos orgánicos:** parpadear, sonreír, mecer una maraca, tocar las cuerdas de una guitarra, mirar hacia la estrella de Belén.

## 3. Prompts constantes

Están en `storyboard.json` → `project.visual_style` (y se reutilizan en `style_suffix_image` / `style_suffix_video`).

**Keyframes (Nano Banana):**

```text
Studio Ghibli inspired 2D hand-painted anime film still, lush gouache and watercolor background with subtle paper texture, soft dark-brown pencil line art, warm nostalgic golden candlelight contrasting with deep indigo starry night skies, rich organic details, cozy and serene atmosphere, 16:9 widescreen composition
```

**Animación (Gemini Omni Flash):**

```text
Gentle traditional 2D hand-drawn animation in a calm Studio Ghibli style, slow and steady camera movement, subtle ambient motion (flickering candle flames, rising steam, twinkling stars, soft breathing and blinking), peaceful contemplative pacing, no abrupt cuts
```

### Versión sin el nombre del estudio (de respaldo)

Si Gemini rechaza el prompt por mencionar el estudio, se usa la versión que describe el estilo por rasgos (guardada como `prompt_imagen_sin_marca` y `prompt_video_sin_marca`):

- Imagen: `2D hand-painted animated film still in the style of a Japanese hand-drawn animated film, ...`
- Video: `Gentle traditional 2D hand-drawn animation, calm slow camera movement, ...`

**Por qué:** el nombre de un estudio puede ser bloqueado por los filtros de los generadores y no le conviene a un canal que quiere monetizar. Los rasgos dan el mismo resultado.

## 4. Reglas de la novena

- Familia y perrito: ver [CHARACTERS.md](./CHARACTERS.md) (mamá y niño de ojos verdes; caniche blanco de cola en bolita, con ojos cerrados cuando todos rezan).
- Sin horror, sangre ni gore. Familia-friendly.
- Sin texto ilegible en la imagen: todo el texto lo pone ffmpeg en el libro (ver [BOOK_FORMAT.md](./BOOK_FORMAT.md)).
- Sin marcas comerciales ni año calendario en pantalla (evergreen).
- Coherencia: el mismo estilo en las 9 escenas comunes y en las 9 de cada día.
- Antes de generar: el keyframe se aprueba y después se anima.

## 5. Estado

Todas las escenas base comunes (`assets/storyboard_hd/`), las **9 iglesias ancla** (`assets/common/churches_labeled/`) y los activos propios del **Día 1** (`assets/dia_1/`) están generados y escalados a `1920×1080` con Real-ESRGAN. La animación orgánica en Veo / Google Flow sigue pendiente; actualmente los videos se ensamblan con movimiento suave `zoompan`, parpadeo cálido de velas y transiciones `xfade`.
