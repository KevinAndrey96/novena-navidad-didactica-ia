# Sesiones fijas de generación (obligatorio)

**Regla de oro:** una sola conversación por proveedor.  
Si abres un chat nuevo en cada prompt, **se pierde el estilo, los personajes, las iglesias y el tono**.

## Gemini (única)

- URL fija del proyecto:  
  `https://gemini.google.com/app/<SET_IN_ENV>`
- Usos: Nano Banana (`scripts/gemini_generate.py`, `scripts/generate_churches_gemini.py`, `scripts/generate_book_pages_gemini.py`) → Omni Flash (cortos con referencia).
- Cursor / operador: **siempre** reutilizar ese hilo; pegar prompts ahí; descargar; loguear en `generation_log.json`.
- No crear chats Gemini paralelos para esta novena salvo fallo grave de la sesión.

## ChatGPT (única) · solo texto, prompts e imágenes

> **Actualización (D-037):** ChatGPT **no genera video** (Sora se cerró en abril de 2026). Su rol es redactar textos, prompts y copys, y generar imágenes si hace falta. Los clips animados salen solo de Gemini Omni Flash.


- **Hilo activo** (creado el 17-dic-2026, "Create Novena Images"): URL en `.env` como `CHATGPT_URL`. Imágenes: `SECTION=s6 SHOT=S6-01 browser-use < scripts/chatgpt_generate.py` → `assets/storyboard_chatgpt/<sección>/<ID>.png` (1672×941, 16:9). `GRAB_ONLY=1` recupera la última imagen del hilo. `REF=ruta1,ruta2` adjunta imágenes de Gemini como referencia (obligatorio para igualar paleta y personajes: sin referencia ChatGPT sale muy amarillo/ámbar; con `S1-08`/`S2-02`/`FAMILIA.png` sale fiel). `OUT_NAME=S6-01_v2` guarda sin pisar la versión anterior. El script solo toca la pestaña de ChatGPT y aborta si la URL no es chatgpt.com.
- Crear **una** conversación nueva al inicio del proyecto con el **system/context pack** de abajo (ya hecho; el pack vive en `scripts/chatgpt_generate.py`).
- Guardar la URL resultante en `.env` como `CHATGPT_URL=...` (y opcionalmente aquí cuando exista).
- Usos: copy didáctico, beats, prompts alternos, guion familiar, refinamiento de textos; apoyo visual si el plan Go lo permite.
- Misma regla: no abrir un chat nuevo por cada solicitud.

### Context pack inicial (pegar al crear el chat de ChatGPT)

```text
Eres co-productor de la "Novena de Aguinaldos" (YouTube / Smart TV, evergreen).

Producto:
- 9 videos (Día 1–9), duración libre (hoy ≈ 24 minutos), 16:9 1080p, público, No Made for Kids.
- Foco Colombia first; origen Quito; útil también Ecuador, Venezuela y diáspora.
- Estilo visual: ilustración storybook educativa (no hiperrealista), iglesias ancla (Monserrate, Villa de Leyva, Las Lajas, etc. + Basílica Quito + Catedral Caracas).
- Flujo visual: keyframe → aprobar → animar corto 4–8s → unir con ffmpeg.
- Audio: voz ~-14 LUFS, música -20…-25 dB, ducking; villancicos originales (Suno).
- Gozos hardsub karaoke; HUD "DÍA N • BLOQUE"; title safe 10%; tipografía grande TV.

Didáctica familiar (obligatorio):
- Motivar a rezar/compartir EN FAMILIA, no solo escuchar pasivo.
- Mecánicas: elegir persona al azar para leer, turnos de respuesta, misiones del día, quien enciende la vela / pone la figura del pesebre.
- Pausas 1–2s para que la sala alcance a responder.

Repo / fuentes de verdad:
- storyboard.json, days/day_NN.json, docs/* (INDEX, QUALITY_MANIFESTO, CHURCHES, AUDIO, TV_FORMAT).

Responde siempre en español, concreto, listo para pegar en Gemini o en el storyboard.
Mantén continuidad de estilo con lo ya acordado en este hilo.
```

## Duración por video

- Duración: **libre**, sin mínimo ni máximo (calidad > apresurar).
- Ajustar timestamps de capítulos YouTube a la duración real al exportar.

## Checklist operador

- [ ] Gemini = solo el link fijo de arriba  
- [ ] ChatGPT = un solo hilo con context pack  
- [ ] URL de ChatGPT guardada en `.env`  
- [ ] Cada asset bajado al path canónico + `generation_log.json`

## Registro rápido · Día 1 completo (2026-12-18)

- Día 1 («El Verbo eterno decide hacerse hombre») armado y renderizado de principio a fin (`25:32`, `output/dia_1_final.mp4`, `output/storyboard_dia1.html`), versión «Lee la familia» (ElevenLabs en pausa), aplicando todas las correcciones del piloto Día 2: sin árbol en `S1-01`, buñuelos solo al final en `S9.02`, Lector al azar MP4 desde `t=0`, Gozos `-10%`, Virgen y San José separados, iglesia ancla `Catedral de Sal` (`co_zipaquira`), páginas con perspectiva 3/4 y cero solapamientos.


## Animación: Flow y Gemini (D-103, D-104)

- **Flow** (`flow.google.com`, interfaz en español): `scripts/animate_pages_flow.py` abre la pestaña, anima y descarga. No pulsa Upgrade ni Buy. Se anota el saldo antes de cada tanda y se respeta el tope de créditos (12 por clip).
- **Gemini «Create video»:** el mismo hilo fijo de arriba. 3 clips por día (código de salida 2 al llegar al límite). `scripts/gemini_animate.py` / `animate_pages_gemini.py`.
- Los scripts reutilizan la pestaña ya abierta; si un poller queda colgado, se cierra el proceso de `browser-use` y se vuelve a lanzar.
