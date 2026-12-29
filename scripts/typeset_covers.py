#!/usr/bin/env python3
"""Typeset the 9 day covers ("Día N: title" book pages) with Pillow.

Each cover is the clean spread of its day plus a centred title and one-sentence summary. This script:
  * balances the title lines (no orphan words, breaks after a colon first),
  * sets "Día N:" in the accent colour used by the drop caps,
  * harmonises the paper tone of the blank left page across the 9 covers (the clean spreads drift
    from pale grey-cream to golden cream); the original clean spread is never modified.

Day 2 has no day folder: its cover is the common s1/S1-06 page.
Previous versions are kept as *_vN_bak.png.

Usage: .venv/bin/python scripts/typeset_covers.py [--days 1 2 ...] [--no-tone]
"""
from __future__ import annotations

import argparse
import colorsys
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))

from page_warp import warp_to_page  # noqa: E402
from typeset_day_book_pages import SHEET_H, SHEET_W, render_centered_spread  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
REFERENCE_DAY = 3  # its paper tone is the target (golden cream, same as days 1, 3, 4)


def clean_path(day: int) -> Path:
    if day == 2:
        return ASSETS / "storyboard_hd" / "s1" / "S1-06.png"
    return ASSETS / f"dia_{day}" / "book_clean_hd" / f"D{day}-S1-06.png"


def out_path(day: int) -> Path:
    if day == 2:
        return ASSETS / "storyboard_text_hd" / "s1" / "S1-06.png"
    return ASSETS / f"dia_{day}" / "book_pages_hd" / f"D{day}-S1-06.png"


def backup(path: Path) -> None:
    if not path.is_file():
        return
    n = 1
    while path.with_name(f"{path.stem}_v{n}_bak{path.suffix}").exists():
        n += 1
    shutil.copy2(path, path.with_name(f"{path.stem}_v{n}_bak{path.suffix}"))


def paper_median(arr: np.ndarray) -> np.ndarray:
    """Median colour of the blank paper on the left page (pale, low saturation pixels only)."""
    h, w, _ = arr.shape
    region = arr[int(0.10 * h):int(0.85 * h), int(0.10 * w):int(0.46 * w)].reshape(-1, 3) / 255.0
    hsv = np.array([colorsys.rgb_to_hsv(*px) for px in region[::37]])
    keep = region[::37][(hsv[:, 2] > 0.78) & (hsv[:, 1] < 0.32)]
    return np.median(keep, axis=0) * 255.0


def harmonise_paper(img: Image.Image, target: np.ndarray) -> Image.Image:
    """Shift paper-coloured pixels of the left page towards the target paper tone."""
    arr = np.asarray(img.convert("RGB")).astype(float)
    h, w, _ = arr.shape
    current = paper_median(arr)
    gain = np.clip(target / current, 0.85, 1.12)
    dist = np.linalg.norm(arr - current, axis=2)
    paper_weight = np.clip(1.0 - dist / 55.0, 0.0, 1.0)
    xs = np.arange(w) / w
    left_weight = np.clip((0.50 - xs) / 0.05, 0.0, 1.0)[None, :]  # fade out at the book gutter
    weight = (paper_weight * left_weight)[..., None]
    out = arr * (1.0 + weight * (gain[None, None, :] - 1.0))
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def cover_texts(day: int) -> tuple[str, str]:
    data = json.loads((ROOT / "days" / f"day_{day:02d}.json").read_text(encoding="utf-8"))
    return data["title"], data["resumen_una_frase"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", nargs="*", type=int, default=list(range(1, 10)))
    parser.add_argument("--no-tone", action="store_true")
    args = parser.parse_args()

    target = paper_median(np.asarray(Image.open(clean_path(REFERENCE_DAY)).convert("RGB")).astype(float))
    print("target paper", target.round(0).tolist())
    tone_dir = ROOT / "assets" / "covers_tone_hd"
    tone_dir.mkdir(parents=True, exist_ok=True)
    for day in args.days:
        title, summary = cover_texts(day)
        base = clean_path(day)
        if not args.no_tone:
            toned = harmonise_paper(Image.open(base), target)
            base = tone_dir / f"D{day}-S1-06.png"
            toned.save(base, optimize=True)
        sheet = Image.new("RGB", (SHEET_W, SHEET_H), (255, 255, 255))
        render_centered_spread(sheet, [f"Día {day}:", title], summary, fit=True, cover=True)
        dst = out_path(day)
        backup(dst)
        warp_to_page(base, dst, sheet)
        if day == 2:
            raw = ASSETS / "storyboard_text" / "s1" / "S1-06.png"
            backup(raw)
            shutil.copy2(dst, raw)
        print("cover", day, "->", dst.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
