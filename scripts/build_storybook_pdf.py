#!/usr/bin/env python3
"""Compile the Printable Illustrated Family Storybook PDF (Novena de Aguinaldos).

Assembles canonical 1920x1080 illustrated storybook spreads, anchor churches,
all 12 Gozos, prayers, reflections, and daily missions into a crisp landscape PDF.
Zero AI/GitHub/year mentions — 100% traditional family keepsake.

Usage:
  .venv/bin/python scripts/build_storybook_pdf.py
"""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DAYS_DIR = ROOT / "days"
OUT_PDF = ROOT / "output" / "Novena_de_Aguinaldos_Libro_Ilustrado.pdf"

FONT_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Georgia.ttf"
FONT_ITALIC = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"

PW, PH = 1600, 900  # Clean 16:9 landscape printable resolution
GOLD = (232, 198, 120)
CREAM = (255, 247, 230)
CREAM_DIM = (238, 224, 198)
DARK_BG = (22, 14, 16)
PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLdapk0_TyBXw"


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def load_fit(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGB")
    if im.size != (PW, PH):
        im = im.resize((PW, PH), Image.Resampling.LANCZOS)
    return im


def draw_centered(d: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, y: int, fill=CREAM, shadow: bool = True) -> int:
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (PW - tw) // 2 - bb[0]
    if shadow:
        d.text((x + 2, y - bb[1] + 3), text, font=font, fill=(0, 0, 0))
    d.text((x, y - bb[1]), text, font=font, fill=fill)
    return y + th


def make_cover() -> Image.Image:
    base = load_fit(ASSETS / "common" / "churches_hd" / "co_monserrate.png").convert("RGBA")
    scrim = Image.new("RGBA", (PW, PH), (18, 11, 14, 145))
    im = Image.alpha_composite(base, scrim)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([54, 48, PW - 54, PH - 48], radius=24, outline=GOLD + (235,), width=4)
    d.rounded_rectangle([68, 62, PW - 68, PH - 62], radius=18, outline=GOLD + (130,), width=2)

    draw_centered(d, "TRADICIÓN ANDINA  •  EDICIÓN FAMILIAR", fnt(FONT_BOLD, 24), 195, fill=GOLD)
    draw_centered(d, "Novena de Aguinaldos", fnt(FONT_BOLD, 92), 275, fill=CREAM)
    draw_centered(d, "Libro Familiar Ilustrado  •  Días 1 al 9", fnt(FONT_ITALIC, 40), 400, fill=GOLD)
    d.rounded_rectangle([PW // 2 - 120, 482, PW // 2 + 120, 487], radius=3, fill=GOLD)
    draw_centered(d, "Oraciones  •  Consideraciones  •  Gozos  •  Misiones del Día", fnt(FONT_REG, 28), 528, fill=CREAM_DIM)
    draw_centered(d, "«Ven, ven, ven, ven a nuestras almas, Jesús»", fnt(FONT_ITALIC, 30), 650, fill=GOLD)
    return im.convert("RGB")


def make_welcome_page() -> Image.Image:
    im = Image.new("RGB", (PW, PH), DARK_BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([54, 48, PW - 54, PH - 48], radius=24, outline=GOLD, width=3)
    draw_centered(d, "Cómo rezar esta Novena en familia", fnt(FONT_BOLD, 48), 110, fill=GOLD, shadow=False)
    d.rounded_rectangle([PW // 2 - 100, 185, PW // 2 + 100, 189], radius=2, fill=GOLD)

    tips = [
        ("1. Enciendan una vela e intención", "Antes de empezar, piensen en una persona, necesidad o agradecimiento para dedicar la oración de hoy."),
        ("2. Lector al azar (1 al 50)", "Cada día una persona distinta abre la lectura; en los Gozos, pasen el libro al azar después de cada estrofa."),
        ("3. Respondan juntos", "En el Gloria, Padre Nuestro, Avemaría y el estribillo «¡Ven, ven, ven!», participen todos a una sola voz."),
        ("4. Escojan una misión", "Al final de cada día elijan un número del 1 al 4 y cumplan ese pequeño gesto de amor antes de mañana."),
        ("5. Compartan en la mesa", "Cierren cantando y compartiendo un alimento o un abrazo en familia."),
    ]
    y = 235
    for head, body in tips:
        d.text((140, y), head, font=fnt(FONT_BOLD, 28), fill=GOLD)
        y += 40
        for ln in textwrap.wrap(body, width=82):
            d.text((140, y), ln, font=fnt(FONT_REG, 23), fill=CREAM_DIM)
            y += 32
        y += 22

    draw_centered(d, f"Escúchala y mírala en 4K: {PLAYLIST_URL}", fnt(FONT_ITALIC, 22), 775, fill=GOLD, shadow=False)
    return im


def make_day_divider(day: int, data: dict) -> Image.Image:
    ca = data["church_anchor"]
    ch_path = ASSETS / "common" / "churches_labeled" / f"{ca['id']}.png"
    if not ch_path.is_file():
        ch_path = ASSETS / "common" / "churches_hd" / f"{ca['id']}.png"
    base = load_fit(ch_path).convert("RGBA")
    grad = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(0, 320):
        a = int(190 * (1 - y / 320))
        gd.line([(0, y), (PW, y)], fill=(16, 10, 12, a))
    im = Image.alpha_composite(base, grad)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([42, 36, PW - 42, PH - 36], radius=20, outline=GOLD + (210,), width=3)
    draw_centered(d, f"DÍA {day} DE LA NOVENA", fnt(FONT_BOLD, 26), 72, fill=GOLD)
    draw_centered(d, data["title"], fnt(FONT_BOLD, 54), 118, fill=CREAM)
    draw_centered(d, f"{ca['name']}  •  {ca['city']}", fnt(FONT_ITALIC, 28), 192, fill=GOLD)
    return im.convert("RGB")


def make_gozos_chorus_page() -> Image.Image:
    base = load_fit(ASSETS / "storyboard_hd" / "s6" / "S6-13.png").convert("RGBA")
    # Compact top-right-to-bottom-clean gold bar above the family ceiling beams so nobody (including the poodle!) is covered
    band = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rounded_rectangle([240, 22, PW - 240, 178], radius=22, fill=(22, 14, 16, 218), outline=GOLD + (235,), width=3)
    im = Image.alpha_composite(base, band)
    d = ImageDraw.Draw(im)
    draw_centered(d, "ESTRIBILLO DE LOS GOZOS", fnt(FONT_BOLD, 19), 38, fill=GOLD, shadow=False)
    draw_centered(d, "¡Ven, ven, ven!  Ven a nuestras almas, Jesús", fnt(FONT_BOLD, 34), 72, fill=CREAM, shadow=False)
    draw_centered(d, "¡Ven, ven, ven, ven!  No tardes tanto, no tardes tanto  •  Jesús, ven, ven, ven, ven", fnt(FONT_ITALIC, 22), 126, fill=CREAM_DIM, shadow=False)
    return im.convert("RGB")


def make_back_cover() -> Image.Image:
    im = Image.new("RGB", (PW, PH), DARK_BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([54, 48, PW - 54, PH - 48], radius=24, outline=GOLD, width=4)
    d.rounded_rectangle([68, 62, PW - 68, PH - 62], radius=18, outline=(180, 148, 86), width=2)
    draw_centered(d, "¡Feliz Navidad!", fnt(FONT_BOLD, 78), 260, fill=GOLD, shadow=False)
    draw_centered(d, "Que la paz, la alegría y el amor del Niño Jesús", fnt(FONT_ITALIC, 34), 390, fill=CREAM, shadow=False)
    draw_centered(d, "acompañen siempre a tu familia y a tu hogar.", fnt(FONT_ITALIC, 34), 442, fill=CREAM, shadow=False)
    d.rounded_rectangle([PW // 2 - 110, 520, PW // 2 + 110, 524], radius=2, fill=GOLD)
    draw_centered(d, "Reza la serie completa en 4K (con voces familiares, gozos y subtítulos ES / EN):", fnt(FONT_REG, 24), 565, fill=CREAM_DIM, shadow=False)
    draw_centered(d, PLAYLIST_URL, fnt(FONT_BOLD, 26), 612, fill=GOLD, shadow=False)
    return im


def main() -> None:
    pages: list[Image.Image] = []
    pages.append(make_cover())
    pages.append(make_welcome_page())

    # Opening common prayers
    for rel in [
        "storyboard_text_hd/s3/S3-00b_salve.png",
        "storyboard_text_hd/s3/S3-03.png",
        "storyboard_text_hd/s3/S3-03_gloria.png",
        "storyboard_text_hd/s3/S3-04.png",
        "storyboard_text_hd/s3/S3-05.png",
    ]:
        p = ASSETS / rel
        if p.is_file():
            pages.append(load_fit(p))

    # Days 1-9
    for d in range(1, 10):
        data = json.loads((DAYS_DIR / f"day_{d:02d}.json").read_text(encoding="utf-8"))
        pages.append(make_day_divider(d, data))
        if d == 2:
            day_rels = [
                "storyboard_text_hd/s1/S1-06.png",
                "storyboard_text_hd/s4/S4-02_p1.png",
                "storyboard_text_hd/s4/S4-03_p1.png",
                "storyboard_text_hd/s4/S4-04_p1.png",
                "dia_2/book_pages_hd/D2-S4-07.png",
                "storyboard_text_hd/s8/S8-02.png",
            ]
        else:
            day_rels = [
                f"dia_{d}/book_pages_hd/D{d}-S1-06.png",
                f"dia_{d}/book_pages_hd/D{d}-S4-02.png",
                f"dia_{d}/book_pages_hd/D{d}-S4-04.png",
                f"dia_{d}/book_pages_hd/D{d}-S4-05.png",
                f"dia_{d}/book_pages_hd/D{d}-S4-07.png",
                f"dia_{d}/book_pages_hd/D{d}-S8-02.png",
            ]
        for rel in day_rels:
            p = ASSETS / rel
            if p.is_file():
                pages.append(load_fit(p))

    # Virgin Mary & Saint Joseph
    for rel in [
        "storyboard_text_hd/s5/S5-01.png",
        "storyboard_text_hd/s5/S5-04_avemaria.png",
        "storyboard_text_hd/s5/S5-02_sanjose.png",
        "storyboard_text_hd/s5/S5-02_padrenuestro.png",
        "storyboard_text_hd/s5/S5-02_gloria.png",
    ]:
        p = ASSETS / rel
        if p.is_file():
            pages.append(load_fit(p))

    # 12 Gozos + chorus
    for g in range(1, 13):
        p = ASSETS / f"storyboard_text_hd/s6/S6-{g:02d}.png"
        if p.is_file():
            pages.append(load_fit(p))
    pages.append(make_gozos_chorus_page())

    # Prayer to the Infant Jesus
    for rel in [
        "storyboard_text_hd/s7/S7-02_p1.png",
        "storyboard_text_hd/s7/S7-02_p2.png",
        "storyboard_text_hd/s7/S3-05_gloria.png",
    ]:
        p = ASSETS / rel
        if p.is_file():
            pages.append(load_fit(p))

    pages.append(make_back_cover())

    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    pages[0].save(
        OUT_PDF,
        "PDF",
        resolution=150.0,
        save_all=True,
        append_images=pages[1:],
        quality=84,
        optimize=True,
    )
    mb = OUT_PDF.stat().st_size / (1024 * 1024)
    print(f"OK -> {OUT_PDF.relative_to(ROOT)} ({len(pages)} pages, {mb:.1f} MB)")


if __name__ == "__main__":
    main()
