#!/usr/bin/env python3
"""Typeset the common (all days) book pages with Pillow on the clean spreads.

The text of each page comes from the libro captions (scripts/book_pages_spec.py), so the page
always matches the narration. Text is placed with scripts/page_warp.py, which follows the real
curvature of every page. Previous versions are kept as *_vN_bak.png.

Usage: .venv/bin/python scripts/typeset_common_pages.py [--only s3/S3-03.png ...]
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))

from book_pages_spec import build_items  # noqa: E402
from page_warp import detect_patch, has_border_flowers, regular_patch, warp_to_page  # noqa: E402
from typeset_day_book_pages import (  # noqa: E402
    READING_LEADING, READING_MARGINS, SHEET_H, SHEET_W, render_centered_spread, render_dropcap_prose,
    fitted_sheet, render_reading_page, split_paragraphs,
)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# Pages typeset here: the AI-painted ones that are still in use. Centered = short title + body.
CENTERED = {"s1/S1-06.png", "s3/S3-04.png"}
PROSE = {"s3/S3-00b_salve.png", "s3/S3-03.png", "s3/S3-05.png", "s5/S5-01.png", "s5/S5-02_sanjose.png"}
READINGS = {"s4/S4-02_p1.png", "s4/S4-04_p1.png", "s4/S4-03_p1.png"}  # Day 2 consideration
# Pages whose text follows the exact painted vines (Coons patch, no single-slope regularisation),
# with tighter margins so the letters are bigger and no blank band is left above or below.
# Pages whose lines are centred (initial letter inline, like the Padre Nuestro); center_dx nudges the block
# so it sits between the vines of that spread.
CENTERED_LINES = {
    "s3/S3-03.png", "s3/S3-05.png", "s5/S5-01.png", "s5/S5-02_sanjose.png",
    "s4/S4-02_p1.png", "s4/S4-04_p1.png", "s4/S4-03_p1.png",
    "s3/S3-00b_salve.png",
}
CENTER_DX = {
    "s3/S3-03.png": 60, "s3/S3-05.png": 82, "s5/S5-01.png": 85, "s5/S5-02_sanjose.png": 60,
    "s4/S4-02_p1.png": 30, "s4/S4-04_p1.png": 30, "s4/S4-03_p1.png": 50,
    "s3/S3-00b_salve.png": 30,
}
# Narrower line width for centred pages whose text would otherwise run into the page edge.
CENTER_MARGIN = {
    "s5/S5-01.png": 100, "s3/S3-03.png": 90, "s3/S3-05.png": 64,
    "s4/S4-02_p1.png": 72, "s4/S4-04_p1.png": 72, "s4/S4-03_p1.png": 20,
    "s3/S3-00b_salve.png": 90,
}
# Negative = raise the text block (sheet pixels).
CENTER_DY = {"s4/S4-02_p1.png": -50, "s3/S3-00b_salve.png": -165}
# Highest the text block may start on the sheet (default 40 px); lower = the block can sit higher.
TOP_MIN = {"s3/S3-00b_salve.png": 5}
# Largest body size per page (sets the reading size; the page is still fitted to its height).
MAX_SIZE = {"s3/S3-05.png": 92, "s4/S4-03_p1.png": 71, "s3/S3-00b_salve.png": 52}
# Vertical slack when sizing prose: lower = grow the body until it fills more of the sheet.
FILL_PAD = {"s3/S3-05.png": 8, "s4/S4-03_p1.png": 4, "s3/S3-00b_salve.png": 40}
LEADING = {"s3/S3-05.png": 1.14, "s4/S4-03_p1.png": 1.10}
# Small rotation of the text sheet (degrees, counter-clockwise) before warp.
TILT_DEG = {
    "s5/S5-01.png": 1.0, "s3/S3-05.png": 1.35, "s3/S3-00b_salve.png": 1.0,
    "s4/S4-02_p1.png": 0.8, "s4/S4-04_p1.png": 0.8, "s4/S4-03_p1.png": 0.8,
}
# Pages whose paper window is sheared (horizontal edges AND vertical edges lean): the sheet is pre-distorted with the
# inverse of the window's linear part so lines come out level and the block stands upright.
LEVEL_WINDOW = {"s3/S3-03.png", "s3/S3-05.png"}
EXACT_FIT = {"s4/S4-04_p1.png": {"margins": (0.035, 0.035, 0.07), "max_size": 84, "fill_pad": 70, "leading": 1.28}}


def level_sheet(sheet: Image.Image, base: Path) -> Image.Image:
    """Pre-distort the text sheet so that, once warped onto the page, lines are level and columns are vertical."""
    patch, _ = detect_patch(base)
    tl, tr, br, bl = [np.array(c, float) for c in regular_patch(patch).corners]
    u = ((tr - tl) + (br - bl)) / 2
    v = ((bl - tl) + (br - tr)) / 2
    nu, nv = np.hypot(*u), np.hypot(*v)
    m = np.array([[u[0] / nu, v[0] / nu], [u[1] / nv, v[1] / nv]])  # content = m @ sheet (unit coordinates)
    w, h = sheet.size
    cx, cy = w / 2, h / 2
    a, b = m[0, 0], m[0, 1] * w / h
    d, e = m[1, 0] * h / w, m[1, 1]
    data = (a, b, cx - a * cx - b * cy, d, e, cy - d * cx - e * cy)
    return sheet.transform(sheet.size, Image.AFFINE, data, resample=Image.BICUBIC, fillcolor=(255, 255, 255))


def backup(path: Path) -> None:
    if not path.is_file():
        return
    n = 1
    while path.with_name(f"{path.stem}_v{n}_bak{path.suffix}").exists():
        n += 1
    shutil.copy2(path, path.with_name(f"{path.stem}_v{n}_bak{path.suffix}"))


def strip_amen(text: str) -> tuple[str, bool]:
    t = text.rstrip()
    if t.endswith("Amén."):
        return t[:-5].rstrip(), True
    return t, False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", default=[])
    args = parser.parse_args()
    day2_paragraphs = json.loads((ROOT / "days" / "consideraciones_tradicionales.json").read_text(encoding="utf-8"))["dias"]["2"]["parrafos"]
    for item in build_items():
        out = item["out"]
        if out not in CENTERED | PROSE | READINGS or (args.only and out not in args.only):
            continue
        base = ASSETS / "storyboard_hd" / item["ref"]
        long_text = out not in CENTERED
        margins = READING_MARGINS if has_border_flowers(base) else None  # other pages keep their tuned margins
        exact = EXACT_FIT.get(out)
        regular = exact is None
        if exact:
            margins = exact["margins"]
        sheet = fitted_sheet(base, margins, regular=regular) if long_text else Image.new("RGB", (SHEET_W, SHEET_H), (255, 255, 255))
        if out in CENTERED:
            title = [t for t in item["title"].split(": ", 1)]
            title = [title[0] + ":", title[1]] if len(title) == 2 else title
            render_centered_spread(sheet, title, item["body"], fit=True)
        elif out in READINGS:
            extra = {k: v for k, v in (exact or {}).items() if k in ("max_size", "fill_pad", "leading")}
            if out in MAX_SIZE:
                extra["max_size"] = MAX_SIZE[out]
            if out in FILL_PAD:
                extra["fill_pad"] = FILL_PAD[out]
            if out in LEADING:
                extra["leading"] = LEADING[out]
            render_reading_page(
                sheet, item["title"], split_paragraphs(item["body"], day2_paragraphs),
                center_lines=out in CENTERED_LINES, center_dx=CENTER_DX.get(out, 0),
                center_dy=CENTER_DY.get(out, 0), margin_x=CENTER_MARGIN.get(out, 56),
                **extra,
            )
        else:
            body, has_amen = strip_amen(item["body"])
            paragraphs = [p.strip() for p in body.split("\n") if p.strip()]
            title_lines = [item["title"]] if item["title"] else None
            render_dropcap_prose(
                sheet, paragraphs, title_lines=title_lines, dropcap=item["drop_cap"],
                max_size=MAX_SIZE.get(out, 84), amen=has_amen, ragged=True,
                leading=LEADING.get(out, READING_LEADING),
                center_lines=out in CENTERED_LINES, center_dx=CENTER_DX.get(out, 0),
                center_dy=CENTER_DY.get(out, 0), top_min=TOP_MIN.get(out, 40),
                margin_x=CENTER_MARGIN.get(out, 56), fill_pad=FILL_PAD.get(out, 120),
            )
        hd = ASSETS / "storyboard_text_hd" / out
        raw = ASSETS / "storyboard_text" / out
        backup(hd)
        backup(raw)
        if out in LEVEL_WINDOW:
            sheet = level_sheet(sheet, base)
        if out in TILT_DEG:
            sheet = sheet.rotate(TILT_DEG[out], resample=Image.BICUBIC, fillcolor=(255, 255, 255))
        if long_text:
            warp_to_page(base, hd, sheet, margins=margins, regular=regular)
        else:
            warp_to_page(base, hd, sheet)
        raw.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(hd, raw)
        print("page", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
