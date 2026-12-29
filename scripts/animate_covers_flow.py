#!/usr/bin/env python3
"""Animate the 9 day covers (the "Día N" book pages) in Google Flow, one clip at a time.

Flow animates the clean spread (blank left page). The text is put back later by
scripts/composite_cover_videos.py, which also adds the book-opening at the start, because an
image-to-video clip begins on the already open book and must never redraw the lettering.

Usage: .venv/bin/python scripts/animate_covers_flow.py [--only 1 2] [--dry-run]
Stops at the first failure. Existing clips are skipped. Never clicks Upgrade / Buy.
Each clip costs about 12 credits (Veo 3.1 Lite).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = "assets/storyboard_video/covers/flow_raw"

BASE_PROMPT = (
    "Animate this exact Studio Ghibli 2D hand-painted watercolor illustration without changing the composition, "
    "colors, or style. Keep the camera completely locked off, with no zoom and no pan. The open book, its blank cream "
    "left page, the floral border and the wooden table stay perfectly still, as if the book was just laid open. "
    "The candle on the table, outside the book, flickers with a warm living flame and its glow breathes softly on the wood. "
    "Only the illustration on the right page comes gently to life: {motion} "
    "Serene, reverent Christmas atmosphere. NO text, NO letters, NO numbers, NO added objects, NO new characters."
)

MOTION = {
    1: "the great star pulses softly, the beams of light shimmer through the moving clouds, the little stable window glows, and the grass stirs in a quiet wind.",
    2: "the archangel's wings breathe slowly and his halo glows, Mary's veil stirs, both candle flames flicker, and the stars twinkle in the night window.",
    3: "the sleeping child breathes gently and his halo pulses, the star twinkles, the beams of light shift, and the straw moves softly.",
    4: "Mary breathes peacefully, her veil and cloak stir in a faint breeze, the oil lamp flame flickers, and the star in the window twinkles.",
    5: "Mary breathes calmly with both hands on her heart, the candle flame flickers, and the stars twinkle beyond the small window.",
    6: "the donkey flicks its ears and sways its tail, Joseph's cloak and Mary's veil stir, the olive leaves move, and the warm afternoon light shifts slowly.",
    7: "the donkey breathes and flicks its ears as if walking in place, the cloaks and veil billow softly, the leaves sway, and the first stars glimmer in the dusk sky.",
    8: "the lantern and the window glow flicker warmly, the cloaks stir, and the bright star above the roofs twinkles.",
    9: "the lantern flame flickers, the newborn breathes, the star pulses, the ox and the donkey breathe calmly, and the hay stirs in the glow.",
}


def prompt_for(day: int) -> str:
    return BASE_PROMPT.format(motion=MOTION[day])


def ref_for(day: int) -> str:
    if day == 2:
        return "assets/storyboard_hd/s1/S1-06.png"
    return f"assets/dia_{day}/book_clean_hd/D{day}-S1-06.png"


def out_for(day: int) -> str:
    return f"{RAW_DIR}/D{day}-S1-06.mp4"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", type=int, default=[])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    for day in args.only or sorted(MOTION):
        key = f"storyboard_video/covers/flow_raw/D{day}-S1-06"
        print(f"== cover {day}: {out_for(day)}", flush=True)
        if args.dry_run:
            print(prompt_for(day))
            continue
        code = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "flow_animate_run.py"), ref_for(day), out_for(day), key, prompt_for(day)],
            cwd=ROOT,
        ).returncode
        if code != 0:
            print(f"STOP at cover {day} (exit {code})", flush=True)
            return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
