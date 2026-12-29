# Formato técnico y legibilidad para TV

## Relación de aspecto y resolución

| Parámetro | Valor obligatorio |
|-----------|-------------------|
| Aspecto | **16:9** estricto |
| Target principal | **1920×1080 (1080p)** |
| Master opcional | **3840×2160 (4K)** |
| FPS | **24 o 30** (default proyecto: **30**) |
| Codec video | H.264, `yuv420p` |
| Codec audio | AAC stereo, 192 kbps, 48 kHz |

### Normalización ffmpeg (1080p)

```bash
ffmpeg -y -i input.mp4 -an \
  -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p" \
  -c:v libx264 -preset medium -crf 18 \
  out_1080p.mp4
```

### Normalización 4K (si el master lo pide)

```bash
ffmpeg -y -i input.mp4 -an \
  -vf "scale=3840:2160:force_original_aspect_ratio=decrease,pad=3840:2160:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p" \
  -c:v libx264 -preset medium -crf 18 \
  out_4k.mp4
```

## Title Safe Area (márgenes ≥ 10%)

Muchos Smart TV recortan bordes (overscan). YouTube al pausar tapa la zona inferior.

**Regla:** ningún texto crítico a menos del **10%** de cada borde.

En **1080p**:

| Borde | Margen mínimo |
|-------|----------------|
| Izquierda / derecha | **192 px** |
| Arriba / abajo | **108 px** |

Rectángulo seguro aproximado: `x=192…1728`, `y=108…972`.

En estilos ASS/ffmpeg:

- `MarginL=192`, `MarginR=192`, `MarginV=120` (o mayor)
- Alineación inferior centrada (`Alignment=2`) para gozos, pero **dentro** del safe area

## Tipografía gigante y alto contraste

Objetivo: legible desde el sofá.

| Regla | Valor |
|-------|--------|
| Tamaño mínimo | **55–65 px** en 1080p (gozos pueden ir a **70–80 px**) |
| Familia | Sans-serif **gruesa** (Arial Black / Montserrat Bold / Impact-like; evitar finas) |
| Color | Blanco o crema |
| Contraste | Contorno oscuro **o** caja semitransparente detrás |
| Antialias | Sí; evitar glow púrpura / efectos de moda |

### Estilo ffmpeg `force_style` (base)

```text
FontName=Arial Black,FontSize=64,PrimaryColour=&H00FFFFFF&,OutlineColour=&H00000000&,BackColour=&H80000000&,BorderStyle=3,Outline=3,Shadow=0,Alignment=2,MarginL=192,MarginR=192,MarginV=120
```

- `BorderStyle=3` = caja opaca/semitransparente detrás del texto
- `FontSize=64` ≈ rango 55–65+ en 1080p

## Gozos: hardsub karaoke (no CC de YouTube)

**Sí:** quemar la letra en el master (`hardcoded` / hardsub), resaltando la estrofa activa (karaoke).  
**No:** depender del sistema CC de YouTube para que la familia vea los gozos.

### Por qué

1. En TV el CC suele estar apagado.
2. Activarlo con el control remoto es fricción.
3. Karaoke pedagógico = participación (niños siguen la letra).

### Implementación

1. Mantener `assets/common/gozos.srt` o preferible `assets/common/gozos.ass` con karaoke (`\k` timings) cuando esté listo.
2. Quemar solo en el bloque de gozos durante `assemble_day.sh`.
3. Tracks CC blandos de YouTube pueden existir para accesibilidad de narración, pero **no sustituyen** los gozos quemados.

### Quemado

Este `ffmpeg` no tiene `subtitles` ni `drawtext` (sin libass/freetype). Los gozos se queman como PNG transparentes (una imagen por línea, 72 px, caja oscura, abajo) generados con `scripts/render_overlays.py` desde `gozos.srt` y superpuestos con el filtro `overlay` y `enable='between(t,a,b)'`. Resultado equivalente a un hardsub.

## HUD de estado (arriba-izquierda)

Capa fija quemada en ensamblaje (`scripts/assemble_day.sh`):

- Posición: **arriba-izquierda**, dentro del safe (≥10% → ≈ `x=192`, `y=108` en 1080p)
- Tamaño: **pequeño** (~28 px), caja semitransparente
- Formato: `DÍA {N} • {BLOQUE}`  
  Ejemplos: `DÍA 1 • CONSIDERACIÓN`, `DÍA 1 • GOZOS`, `DÍA 3 • ORACIÓN`
- Propósito: orientación instantánea si alguien se distrajo o llegó tarde
- No competir con karaoke de gozos (HUD arriba / letra abajo)

## Checklist visual pre-export

- [ ] Frame 16:9 sin stretch raro
- [ ] Textos dentro del 10% safe
- [ ] HUD de estado visible y legible (arriba-izquierda)
- [ ] Gozos legibles en fondo claro y oscuro
- [ ] Ningún watermark de generador
- [ ] Sin año en pantalla (evergreen)
