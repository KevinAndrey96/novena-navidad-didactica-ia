#!/usr/bin/env python3
"""Prepare a Gemini cover illustration as the 1920x1080 base for make_cover.py.

Reads assets/covers/dia_N/cover_base_gemini.png (raw Gemini output, may have a paper border),
trims the border, scales to 16:9 and upscales with Real-ESRGAN into cover_base_hd.png.

    .venv/bin/python scripts/prepare_cover_base.py --day 1
"""
import argparse
from pathlib import Path

from PIL import Image

from upscale import upscale

ROOT = Path(__file__).resolve().parents[2]
BORDER_PX = 22  # paper border added by Gemini around the illustration


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=int, required=True)
    args = parser.parse_args()

    folder = ROOT / "assets" / "covers" / f"dia_{args.day}"
    raw = folder / "cover_base_gemini.png"
    trimmed = folder / "cover_base.png"
    with Image.open(raw) as src:
        w, h = src.size
        m = BORDER_PX
        crop = src.convert("RGB").crop((m, m, w - m, h - m)).resize((1376, 774), Image.Resampling.LANCZOS)
        crop.save(trimmed)
    print("base:", trimmed, upscale(trimmed, folder / "cover_base_hd.png", True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
