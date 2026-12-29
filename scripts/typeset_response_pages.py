#!/usr/bin/env python3
"""Typeset the call-and-response prayer pages (Avemaria and Gloria) onto Ghibli clean spreads.

Clean spreads (blank left page) live in assets/common/book_clean_hd/. The leader's text,
the family's response and the Amen are drawn with Pillow, so the wording is always exact
(the old pages had the text painted inside the illustration).

Usage: .venv/bin/python scripts/typeset_response_pages.py [--only s5/S5-04_avemaria.png ...]
"""
import argparse
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))

from book_pages_spec import AVE_SPLIT, GLORIA_SPLIT, PADRE_SPLIT  # noqa: E402
from typeset_day_book_pages import (  # noqa: E402
    FONT_BOLD, FONT_ITALIC, FONT_REG, INK_ACCENT, INK_DARK, QUAD_S4_02, SHEET_W,
    draw_ornamental_rule, fitted_sheet, warp_and_composite, wrap_lines,
)

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "assets" / "common" / "book_clean_hd"

GLORIA_PAGE = (
    GLORIA_SPLIT[0],
    "Como era en un principio, / ahora y siempre, / por los siglos de los siglos.",
    GLORIA_SPLIT[2],
)

# Horizontal nudge (sheet px) so the text sits centred between the vines of that page.
CENTER_DX = {"s5/S5-02_padrenuestro.png": 85}

PAGES = {
    "s3/S3-03_gloria.png": ("common/book_clean_hd/gloria_pesebre.png", GLORIA_PAGE),
    "s7/S3-05_gloria.png": ("common/book_clean_hd/gloria_angeles.png", GLORIA_PAGE),
    "s5/S5-02_gloria.png": ("common/book_clean_hd/gloria_jose.png", GLORIA_PAGE),
    "s5/S5-04_avemaria.png": ("common/book_clean_hd/avemaria_anunciacion.png", AVE_SPLIT),
    "s5/S5-02_padrenuestro.png": ("storyboard_hd/s5/S5-02_cielo.png", PADRE_SPLIT),
}


def leader_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines: list[str] = []
    for segment in text.split(" / "):
        lines.extend(wrap_lines(draw, segment, font, max_w))
    return lines


def draw_centered(draw: ImageDraw.ImageDraw, y: int, text: str, font: ImageFont.FreeTypeFont, fill, dx: int = 0) -> None:
    width = draw.textlength(text, font=font)
    draw.text(((SHEET_W - width) / 2 + dx, y), text, font=font, fill=fill)


def draw_leader_line(draw: ImageDraw.ImageDraw, y: int, text: str, size: int, first: bool, dx: int = 0) -> None:
    """Centered line; on the first line the initial is only a little larger and in accent color."""
    f_body = ImageFont.truetype(FONT_REG, size)
    if not first:
        draw_centered(draw, y, text, f_body, INK_DARK, dx)
        return
    f_init = ImageFont.truetype(FONT_BOLD, int(size * 1.22))
    initial, rest = text[0], text[1:]
    total = draw.textlength(initial, font=f_init) + draw.textlength(rest, font=f_body)
    x = (SHEET_W - total) / 2 + dx
    baseline = y + size
    draw.text((x, baseline), initial, font=f_init, fill=INK_ACCENT, anchor="ls")
    draw.text((x + draw.textlength(initial, font=f_init), baseline), rest, font=f_body, fill=INK_DARK, anchor="ls")


def render_sheet(split: tuple[str, str, str], sheet: Image.Image, dx: int = 0) -> Image.Image:
    leader, response, amen = split
    sheet_h = sheet.height
    dr = ImageDraw.Draw(sheet)
    max_w = SHEET_W - 2 * 100
    for size in range(88, 44, -2):
        f_lead = ImageFont.truetype(FONT_REG, size)
        f_resp = ImageFont.truetype(FONT_REG, size - 4)
        lead = leader_lines(dr, leader, f_lead, max_w)
        resp = leader_lines(dr, response, f_resp, max_w)
        lead_h, resp_h = int(size * 1.42), int((size - 4) * 1.42)
        total = len(lead) * lead_h + 70 + int(size * 1.1) + len(resp) * resp_h + 30 + int(size * 1.3)
        if total <= sheet_h - 170:
            break
    cy = (sheet_h - total) // 2
    for idx, line in enumerate(lead):
        draw_leader_line(dr, cy, line, size, first=idx == 0, dx=dx)
        cy += lead_h
    draw_ornamental_rule(dr, SHEET_W // 2, cy + 26, half_w=230)
    cy += 70
    f_label = ImageFont.truetype(FONT_ITALIC, size - 8)
    draw_centered(dr, cy, "Responde la familia:", f_label, INK_ACCENT, dx)
    cy += int(size * 1.1)
    for line in resp:
        draw_centered(dr, cy, line, f_resp, INK_DARK, dx)
        cy += resp_h
    cy += 30
    draw_centered(dr, cy, f"·  {amen}  ·", ImageFont.truetype(FONT_ITALIC, size), INK_DARK, dx)
    return sheet


def backup(path: Path) -> None:
    if not path.is_file():
        return
    n = 1
    while path.with_name(f"{path.stem}_v{n}_bak{path.suffix}").exists():
        n += 1
    shutil.copy2(path, path.with_name(f"{path.stem}_v{n}_bak{path.suffix}"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", default=[])
    args = parser.parse_args()
    for rel, (clean_name, split) in PAGES.items():
        if args.only and rel not in args.only:
            continue
        hd = ROOT / "assets" / "storyboard_text_hd" / rel
        raw = ROOT / "assets" / "storyboard_text" / rel
        backup(hd)
        backup(raw)
        base = ROOT / "assets" / clean_name
        warp_and_composite(base, hd, render_sheet(split, fitted_sheet(base), dx=CENTER_DX.get(rel, 0)))
        raw.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(hd, raw)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
