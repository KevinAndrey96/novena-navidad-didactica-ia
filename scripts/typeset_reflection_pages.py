#!/usr/bin/env python3
"""Typeset the "Para reflexionar" page (S4.07) of each day on its own clean illustration.

Every day has a different illustration: assets/dia_N/book_clean_hd/DN-S4-07.png (left page blank).
The question comes from days/day_NN.json (family_question).

    .venv/bin/python scripts/typeset_reflection_pages.py            # all 9 days
    .venv/bin/python scripts/typeset_reflection_pages.py --day 4
"""
import argparse
import json
import shutil
from pathlib import Path

from PIL import Image

from typeset_day_book_pages import QUAD_S4_06, SHEET_H, SHEET_W, render_centered_spread, warp_curved

ROOT = Path(__file__).resolve().parent.parent


def backup(path: Path) -> None:
    if not path.is_file():
        return
    n = 1
    while path.with_name(f"{path.stem}_v{n}_bak.png").exists():
        n += 1
    shutil.copy2(path, path.with_name(f"{path.stem}_v{n}_bak.png"))


def typeset_day(day: int) -> Path:
    data = json.loads((ROOT / "days" / f"day_{day:02d}.json").read_text(encoding="utf-8"))
    clean = ROOT / "assets" / f"dia_{day}" / "book_clean_hd" / f"D{day}-S4-07.png"
    out = ROOT / "assets" / f"dia_{day}" / "book_pages_hd" / f"D{day}-S4-07.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (SHEET_W, SHEET_H), (255, 255, 255))
    render_centered_spread(sheet, ["Para reflexionar"], data["family_question"], fit=True)
    backup(out)
    warp_curved(clean, out, sheet, QUAD_S4_06, bow_y=10)
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=int, nargs="*", default=list(range(1, 10)))
    for day in parser.parse_args().day:
        print("Typeset reflection:", typeset_day(day))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
