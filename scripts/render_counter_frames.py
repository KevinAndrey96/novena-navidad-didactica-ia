#!/usr/bin/env python3
"""Render 50 shuffled counter frames (1..50) on S2-03 + YouTube-ready 16s MP4 clip.

Usage: .venv/bin/python scripts/render_counter_frames.py

Creates:
  assets/common/counter_frames/frame_01..50.png  (1920x1080)
  assets/common/counter_frames/order.json          (exact shuffled sequence)
  assets/common/lector_azar_counter.mp4            (1920x1080, 16.0 s, 30 fps, ~9 numbers/s)
"""
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BG_PATH = ROOT / "assets" / "storyboard_hd" / "s2" / "S2-03.png"
FRAMES_DIR = ROOT / "assets" / "common" / "counter_frames"
OUT_MP4 = ROOT / "assets" / "common" / "lector_azar_counter.mp4"

FONT_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Georgia.ttf"

CANVAS = (1920, 1080)
MEDALLION_CENTER = (1400, 541)  # calibrated from S2-03.png (0.729 * 1920, 0.501 * 1080)
NUMBERS_PER_SEC = 9.0
DURATION_S = 16.0


def shuffled_50() -> list[int]:
    arr = list(range(1, 51))
    seed = 20261218
    for i in range(len(arr) - 1, 0, -1):
        seed = (seed * 1664525 + 1013904223) & 0xFFFFFFFF
        j = seed % (i + 1)
        arr[i], arr[j] = arr[j], arr[i]
    return arr


def draw_left_card(base_rgba: Image.Image, f_title: ImageFont.FreeTypeFont, f_body: ImageFont.FreeTypeFont) -> Image.Image:
    overlay = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    x1, y1, x2, y2 = 134, 326, 902, 754
    d.rounded_rectangle(
        (x1, y1, x2, y2),
        radius=26,
        fill=(24, 16, 12, 214),
        outline=(235, 200, 130, 218),
        width=3,
    )
    tx = x1 + 56
    ty = y1 + 48
    d.text((tx, ty), "¿Quién lee hoy?", font=f_title, fill=(255, 246, 229, 255))
    rule_y = ty + 86
    d.line((tx, rule_y, tx + 550, rule_y), fill=(235, 200, 130, 155), width=3)

    lines = [
        "Cada persona elige un número del 1 al 50.",
        "Pausen el video: lee quien eligió",
        "el número más cercano.",
    ]
    cy = rule_y + 28
    for line in lines:
        d.text((tx, cy), line, font=f_body, fill=(247, 232, 204, 255))
        cy += 52
    return Image.alpha_composite(base_rgba, overlay)


def main() -> int:
    if not BG_PATH.is_file():
        raise SystemExit(f"Missing background image: {BG_PATH}")
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    f_title = ImageFont.truetype(FONT_BOLD, 60)
    f_body = ImageFont.truetype(FONT_REG, 36)
    f_num = ImageFont.truetype(FONT_BOLD, 172)

    with Image.open(BG_PATH) as bg:
        base = bg.convert("RGBA").resize(CANVAS, Image.LANCZOS)
    card_bg = draw_left_card(base, f_title, f_body)

    order = shuffled_50()
    (FRAMES_DIR / "order.json").write_text(
        json.dumps({"seed": 20261218, "rate_hz": NUMBERS_PER_SEC, "order": order}, indent=2) + "\n",
        encoding="utf-8",
    )

    frame_paths = []
    for idx, num in enumerate(order, start=1):
        frame = card_bg.copy()
        d = ImageDraw.Draw(frame)
        s = str(num)
        bbox = d.textbbox((0, 0), s, font=f_num)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        nx = MEDALLION_CENTER[0] - w / 2 - bbox[0]
        ny = MEDALLION_CENTER[1] - h / 2 - bbox[1]
        # Soft warm shadow + crisp gold number
        d.text((nx, ny + 6), s, font=f_num, fill=(10, 8, 6, 220))
        d.text((nx, ny), s, font=f_num, fill=(246, 215, 138, 255))
        out_p = FRAMES_DIR / f"frame_{idx:02d}.png"
        frame.convert("RGB").save(out_p, optimize=True)
        frame_paths.append(out_p)

    # Assemble 16.0 s YouTube-ready 1080p MP4 at 30 fps (~9 numbers/s)
    step_s = 1.0 / NUMBERS_PER_SEC
    total_steps = int(round(DURATION_S * NUMBERS_PER_SEC))
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as tf:
        for i in range(total_steps):
            fp = frame_paths[i % len(frame_paths)]
            tf.write(f"file '{fp}'\n")
            tf.write(f"duration {step_s:.6f}\n")
        tf.write(f"file '{frame_paths[total_steps % len(frame_paths)]}'\n")
        concat_file = Path(tf.name)

    try:
        subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
            "-t", str(DURATION_S), "-r", "30",
            "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            str(OUT_MP4),
        ], check=True, capture_output=True)
    finally:
        concat_file.unlink(missing_ok=True)

    print(f"Rendered {len(frame_paths)} counter frames -> {FRAMES_DIR}")
    print(f"Rendered YouTube counter clip -> {OUT_MP4} ({DURATION_S} s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
