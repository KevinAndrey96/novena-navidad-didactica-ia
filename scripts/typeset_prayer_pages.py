#!/usr/bin/env python3
"""Typeset the two pages of the Oración al Niño Jesús (S7.02).

Each page has its own clean AI spread (left page blank) with a different illustration:
page 1 shows the Baby Jesus in the manger, page 2 shows the family praying before the nativity.
Each page text is read from the libro captions of assets/storyboard/s7/story.json.

    .venv/bin/python scripts/typeset_prayer_pages.py
"""
import json
import shutil
from pathlib import Path

from PIL import Image

from page_warp import warp_to_page
from typeset_day_book_pages import fitted_sheet, render_dropcap_prose

ROOT = Path(__file__).resolve().parent.parent
HD = ROOT / "assets" / "storyboard_hd" / "s7"
BASES = (HD / "S7-02a.png", HD / "S7-02b.png")
OUT_DIRS = (ROOT / "assets" / "storyboard_text_hd" / "s7", ROOT / "assets" / "storyboard_text" / "s7")
TITLE = ["Oración al Niño Jesús"]
FILL_PAD = 10  # small slack so the text fills the page up to the vines
SIDE_MARGIN = 42
LEADING = 1.26
MAX_SIZE = 72
MARGINS = (0.0, 0.0, 0.0)  # side, top, bottom: use the whole paper window up to the vines


def backup(path: Path) -> None:
    if not path.is_file():
        return
    n = 1
    while path.with_name(f"{path.stem}_v{n}_bak.png").exists():
        n += 1
    shutil.copy2(path, path.with_name(f"{path.stem}_v{n}_bak.png"))


def retire_third_page() -> None:
    """The prayer used to have three pages; keep the old third one as a backup instead of deleting it."""
    for folder in OUT_DIRS:
        old = folder / "S7-02_p3.png"
        if old.is_file():
            old.rename(folder / "S7-02_p3_retirada_3pag_bak.png")


def main() -> int:
    story = json.loads((ROOT / "assets" / "storyboard" / "s7" / "story.json").read_text(encoding="utf-8"))
    shot = next(s for s in story["shots"] if s["id"] == "S7.02")
    pages = [c["text"] for c in shot["captions"] if c["kind"] == "libro"]
    if len(pages) != len(BASES):
        raise SystemExit(f"S7.02 has {len(pages)} libro pages, expected {len(BASES)}")
    for number, (text, base) in enumerate(zip(pages, BASES), start=1):
        sheet = fitted_sheet(base, MARGINS, regular=True)
        render_dropcap_prose(sheet, [text], title_lines=TITLE if number == 1 else None, dropcap=False, max_size=MAX_SIZE,
                             ragged=True, leading=LEADING, fill_pad=FILL_PAD,
                             margin_x=SIDE_MARGIN, center_lines=True)
        out_hd = OUT_DIRS[0] / f"S7-02_p{number}.png"
        out_raw = OUT_DIRS[1] / f"S7-02_p{number}.png"
        backup(out_hd)
        backup(out_raw)
        warp_to_page(base, out_hd, sheet, margins=MARGINS, regular=True)
        out_raw.parent.mkdir(parents=True, exist_ok=True)
        Image.open(out_hd).save(out_raw, optimize=True)
    retire_third_page()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
