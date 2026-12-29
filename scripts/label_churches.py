#!/usr/bin/env python3
"""Stamp a TV-title-safe storybook corner badge (Name + City, Country) on anchor church PNGs.

Usage: .venv/bin/python scripts/label_churches.py

Reads HD churches from assets/common/churches_hd/<id>.png (falling back to
assets/common/churches/<id>.png resized to 1920x1080) and writes labeled copies to
assets/common/churches_labeled/<id>.png. Clean keyframes in churches/ and churches_hd/
are never modified so they remain ready for video animation.
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CHURCHES_JSON = ROOT / "assets" / "common" / "churches.json"
HD_DIR = ROOT / "assets" / "common" / "churches_hd"
RAW_DIR = ROOT / "assets" / "common" / "churches"
OUT_DIR = ROOT / "assets" / "common" / "churches_labeled"

CANVAS = (1920, 1080)
SAFE_RIGHT = 1920 - 192   # 1728 (10% TV title-safe)
SAFE_BOTTOM = 1080 - 108  # 972  (10% TV title-safe)

COUNTRIES = {"CO": "Colombia", "EC": "Ecuador", "VE": "Venezuela"}

FONT_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Georgia.ttf"
FONT_FALLBACK = "/System/Library/Fonts/Supplemental/Arial.ttf"


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    p = Path(path)
    if not p.is_file():
        p = Path(FONT_FALLBACK)
    return ImageFont.truetype(str(p), size)


def stamp_badge(img: Image.Image, name: str, location: str, f_title: ImageFont.FreeTypeFont, f_sub: ImageFont.FreeTypeFont) -> Image.Image:
    base = img.convert("RGBA")
    if base.size != CANVAS:
        base = base.resize(CANVAS, Image.LANCZOS)

    overlay = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    pad_left = 32
    pad_right = 22
    pad_y = 16
    line_gap = 8

    b1 = draw.textbbox((0, 0), name, font=f_title)
    b2 = draw.textbbox((0, 0), location, font=f_sub)
    w1, h1 = b1[2] - b1[0], b1[3] - b1[1]
    w2, h2 = b2[2] - b2[0], b2[3] - b2[1]

    text_w = max(w1, w2)
    text_h = h1 + line_gap + h2

    card_w = pad_left + text_w + pad_right
    card_h = pad_y * 2 + text_h

    x2 = SAFE_RIGHT
    y2 = SAFE_BOTTOM
    x1 = x2 - card_w
    y1 = y2 - card_h

    draw.rounded_rectangle(
        (x1, y1, x2, y2),
        radius=16,
        fill=(24, 16, 12, 195),
        outline=(235, 200, 130, 210),
        width=2,
    )

    # 4px vertical warm-gold accent bar on the left inside the card
    bar_x = x1 + 14
    bar_y1 = y1 + pad_y - 2
    bar_y2 = y2 - pad_y + 2
    draw.rounded_rectangle(
        (bar_x, bar_y1, bar_x + 4, bar_y2),
        radius=2,
        fill=(235, 200, 130, 240),
    )

    tx = x1 + pad_left
    ty1 = y1 + pad_y - b1[1]
    ty2 = y1 + pad_y + h1 + line_gap - b2[1]

    draw.text((tx, ty1), name, font=f_title, fill=(255, 246, 229, 255))
    draw.text((tx, ty2), location, font=f_sub, fill=(242, 210, 139, 255))

    return Image.alpha_composite(base, overlay).convert("RGB")


def main() -> int:
    data = json.loads(CHURCHES_JSON.read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in data["churches"]}
    f_title = load_font(FONT_BOLD, 28)
    f_sub = load_font(FONT_REG, 22)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    labeled = 0
    for cid in data["novena_nine"]:
        src = HD_DIR / f"{cid}.png"
        if not src.is_file():
            src = RAW_DIR / f"{cid}.png"
        if not src.is_file():
            print("SKIP (missing)", cid)
            continue
        church = by_id[cid]
        country = COUNTRIES.get(church["country"], church["country"])
        location = f"{church['city']}, {country}"
        with Image.open(src) as im:
            out_im = stamp_badge(im, church["name"], location, f_title, f_sub)
            out_path = OUT_DIR / f"{cid}.png"
            out_im.save(out_path, optimize=True)
            labeled += 1
            print("LABELED", cid, "->", f"{church['name']} · {location}")
    print(f"Done: {labeled} church images labeled in {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
