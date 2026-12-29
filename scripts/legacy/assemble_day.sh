#!/usr/bin/env bash
# Assemble one novena day: 9 blocks, HUD, book page text, TV karaoke, sala ducking.
# Text is rendered to PNG by scripts/render_overlays.py (this ffmpeg has no drawtext/subtitles).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DAY="${1:-1}"
COMMON="$ROOT/assets/common"
DAY_DIR="$ROOT/assets/dia_${DAY}"
OUT_DIR="$ROOT/output"
WORK="$OUT_DIR/.work_dia_${DAY}"
FINAL="$OUT_DIR/dia_${DAY}_final.mp4"
PY="$ROOT/.venv/bin/python"

mkdir -p "$OUT_DIR" "$WORK"

need() {
  if [[ ! -f "$1" ]]; then
    echo "missing asset: $1" >&2
    exit 1
  fi
}

if [[ ! -x "$PY" ]]; then
  echo "missing venv: python3 -m venv .venv && .venv/bin/pip install pillow" >&2
  exit 1
fi

# Normalized video: 1080p30 yuv420p
NORM="scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p"

# Block 1 = 01a intro montage + 01b sky-to-house-to-book + 01c book day spread (per day) + 01d intention spread
WELCOME_PARTS=(
  "$COMMON/escena_01a_intro_montage.mp4"
  "$COMMON/escena_01b_casa_libro.mp4"
  "$DAY_DIR/escena_01c_libro_dia.mp4"
  "$COMMON/escena_01d_libro_intencion.mp4"
)
for src in "${WELCOME_PARTS[@]}"; do
  need "$src"
done
WELCOME="$WORK/escena_01_bienvenida.mp4"
ffmpeg -y -i "${WELCOME_PARTS[0]}" -i "${WELCOME_PARTS[1]}" -i "${WELCOME_PARTS[2]}" -i "${WELCOME_PARTS[3]}" -an \
  -filter_complex "[0:v]${NORM}[a];[1:v]${NORM}[b];[2:v]${NORM}[c];[3:v]${NORM}[d];[a][b][c][d]concat=n=4:v=1:a=0[v]" \
  -map "[v]" -c:v libx264 -preset medium -crf 18 "$WELCOME" </dev/null

# Run of show (docs/STRUCTURE.md)
CLIPS=(
  "$WELCOME"
  "$COMMON/escena_02_lector_azar.mp4"
  "$COMMON/escena_03_oracion.mp4"
  "$DAY_DIR/escena_04_consideracion.mp4"
  "$COMMON/escena_05_virgen_jose.mp4"
  "$COMMON/escena_06_gozos.mp4"
  "$COMMON/escena_07_nino.mp4"
  "$COMMON/escena_08_mision.mp4"
  "$COMMON/escena_09_villancico.mp4"
)
for src in "${CLIPS[@]:1}"; do
  need "$src"
done

MUSIC_BED="$COMMON/music_bed.mp3"
VILLANCICO="$COMMON/villancico_finale.mp3"

# Sequential voice track. The sung gozos refrain (Suno) rides on the voice track at voice level.
NARR_FILES=(
  "$COMMON/narration_01_bienvenida.mp3"
  "$DAY_DIR/narration_01_enunciado.mp3"
  "$COMMON/narration_01_intencion.mp3"
  "$COMMON/narration_02_lector_azar.mp3"
  "$COMMON/narration_03_oracion.mp3"
  "$DAY_DIR/narration_04_consideracion.mp3"
  "$COMMON/narration_05_virgen_jose.mp3"
  "$COMMON/narration_06_gozos.mp3"
  "$COMMON/gozos_estribillo.mp3"
  "$COMMON/narration_07_nino.mp3"
  "$COMMON/narration_08_mision.mp3"
  "$COMMON/narration_09_compartir.mp3"
  "$DAY_DIR/narration_09_cierre.mp3"
)

# HUD, book pages, missions and karaoke as transparent PNGs + overlays_NN.txt manifests
"$PY" "$ROOT/scripts/render_overlays.py" "$ROOT" "$DAY" "$WORK"

process_clip() {
  local src="$1"
  local dst="$2"
  local manifest="$3"
  local inputs=(-i "$src")
  local graph="[0:v]${NORM}[v0]"
  local n=0
  local png start end
  while read -r png start end; do
    [[ -z "$png" ]] && continue
    n=$((n + 1))
    inputs+=(-i "$png")
    graph+=";[v$((n - 1))][${n}:v]overlay=0:0:eof_action=repeat:enable='between(t,${start},${end})'[v${n}]"
  done <"$manifest"
  ffmpeg -y "${inputs[@]}" -an -filter_complex "$graph" -map "[v${n}]" \
    -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p "$dst" </dev/null
}

i=0
NORMED=()
for src in "${CLIPS[@]}"; do
  nn="$(printf '%02d' $((i + 1)))"
  dst="$WORK/clip_${nn}.mp4"
  process_clip "$src" "$dst" "$WORK/overlays_${nn}.txt"
  NORMED+=("$dst")
  i=$((i + 1))
done

LIST="$WORK/concat.txt"
: >"$LIST"
for f in "${NORMED[@]}"; do
  printf "file '%s'\n" "$f" >>"$LIST"
done

VIDEO_ONLY="$WORK/video_concat.mp4"
ffmpeg -y -f concat -safe 0 -i "$LIST" -c copy "$VIDEO_ONLY" </dev/null
DUR="$(ffprobe -v error -show_entries format=duration -of default=nk=1:nw=1 "$VIDEO_ONLY")"

NARR="$WORK/narration.wav"
NLIST="$WORK/narr.txt"
: >"$NLIST"
for f in "${NARR_FILES[@]}"; do
  if [[ -f "$f" ]]; then
    printf "file '%s'\n" "$f" >>"$NLIST"
  fi
done
if [[ -s "$NLIST" ]]; then
  ffmpeg -y -f concat -safe 0 -i "$NLIST" -ar 48000 -ac 2 "$NARR" </dev/null
else
  ffmpeg -y -f lavfi -i "anullsrc=r=48000:cl=stereo" -t "$DUR" "$NARR" </dev/null
fi

MUSIC="$WORK/music.wav"
if [[ -f "$VILLANCICO" ]]; then
  ffmpeg -y -stream_loop -1 -i "$VILLANCICO" -t "$DUR" -ar 48000 -ac 2 "$MUSIC" </dev/null
elif [[ -f "$MUSIC_BED" ]]; then
  ffmpeg -y -stream_loop -1 -i "$MUSIC_BED" -t "$DUR" -ar 48000 -ac 2 "$MUSIC" </dev/null
else
  ffmpeg -y -f lavfi -i "anullsrc=r=48000:cl=stereo" -t "$DUR" "$MUSIC" </dev/null
fi

# Voice ~-14 LUFS; bed -22 dB; sidechain ducking for living-room / choir
MIXED="$WORK/mixed.wav"
ffmpeg -y -i "$NARR" -i "$MUSIC" \
  -filter_complex "\
    [0:a]loudnorm=I=-14:TP=-1.5:LRA=11[narr];\
    [1:a]volume=-22dB[bg];\
    [narr]asplit=2[v][sc];\
    [bg][sc]sidechaincompress=threshold=0.02:ratio=8:attack=40:release=350:makeup=1[ducked];\
    [v][ducked]amix=inputs=2:duration=first:dropout_transition=2[aout]" \
  -map "[aout]" "$MIXED" </dev/null

ffmpeg -y -i "$VIDEO_ONLY" -i "$MIXED" \
  -c:v copy -c:a aac -b:a 192k -shortest \
  "$FINAL" </dev/null

echo "assembled: $FINAL"
