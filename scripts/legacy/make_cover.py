#!/usr/bin/env python3
"""Compose the YouTube cover of a novena day: AI illustration without text + Pillow typography.

Reads assets/covers/dia_N/cover_base_hd.png (1920x1080, no text) and days/day_NN.json, writes
assets/covers/dia_N/cover.png (1920x1080) and cover_1280.jpg (1280x720, YouTube upload size).
Evergreen: never prints a year. Big "DÍA N", high contrast, left text block inside the safe area.

    .venv/bin/python scripts/make_cover.py --day 1
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONT_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_ITALIC = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"
GOLD = (255, 214, 102)
WHITE = (255, 255, 255)
OUTLINE = (14, 24, 58)
SAFE_X = 110
TEXT_W = 640


def wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines: list[str] = []
    cur = ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def left_shade(size: tuple[int, int]) -> Image.Image:
    """Dark gradient on the left so the text keeps high contrast over any sky."""
    w, h = size
    mask = Image.new("L", (w, h), 0)
    px = mask.load()
    fade_end = int(w * 0.55)
    for x in range(fade_end):
        value = int(170 * (1 - x / fade_end) ** 1.4)
        for y in range(h):
            px[x, y] = value
    shade = Image.new("RGB", (w, h), (6, 12, 36))
    return Image.composite(shade, Image.new("RGB", (w, h), (0, 0, 0)), mask), mask


def draw_text(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, font: ImageFont.FreeTypeFont,
              fill: tuple[int, int, int], stroke: int) -> None:
    draw.text(xy, text, font=font, fill=fill, stroke_width=stroke, stroke_fill=OUTLINE)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=int, default=1)
    args = parser.parse_args()

    folder = ROOT / "assets" / "covers" / f"dia_{args.day}"
    day = json.loads((ROOT / "days" / f"day_{args.day:02d}.json").read_text(encoding="utf-8"))
    base = Image.open(folder / "cover_base_hd.png").convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS)

    shade, mask = left_shade(base.size)
    img = Image.composite(shade, base, mask)
    draw = ImageDraw.Draw(img)

    f_kicker = ImageFont.truetype(FONT_BOLD, 46)
    f_day = ImageFont.truetype(FONT_BOLD, 250)
    f_sub = ImageFont.truetype(FONT_BOLD, 66)

    y = 150
    kicker = "NOVENA DE AGUINALDOS"
    draw_text(draw, (SAFE_X, y), kicker, f_kicker, GOLD, 5)
    y += 90

    draw_text(draw, (SAFE_X - 6, y), f"DÍA {args.day}", f_day, WHITE, 12)
    y += 300

    draw.line((SAFE_X, y, SAFE_X + 330, y), fill=GOLD, width=8)
    y += 36
    for line in wrap(draw, day["title"], f_sub, TEXT_W):
        draw_text(draw, (SAFE_X, y), line, f_sub, WHITE, 6)
        y += 84

    img.save(folder / "cover.png", optimize=True)
    img.resize((1280, 720), Image.Resampling.LANCZOS).convert("RGB").save(folder / "cover_1280.jpg", quality=92, optimize=True)
    print("Cover:", folder / "cover.png", "text bottom y =", y)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
