#!/usr/bin/env python3
"""Animate the 12 Gozo book spreads (S6-01..S6-12) in Google Flow, one clip at a time.

Each clip animates the clean spread (blank left page) from assets/storyboard_hd/s6/ and is saved as the raw
Flow clip under assets/storyboard_video/s6/flow_raw/. The page text is added back afterwards by
scripts/composite_gozo_videos.py, because the AI must never draw text.

Usage: .venv/bin/python scripts/animate_gozos_flow.py [--only 1 2 3] [--dry-run]
Stops at the first failure (credits, quota, UI change). Existing clips are skipped (flow_animate_run.py).
Never clicks Upgrade / Buy; each clip costs about 12 credits (Veo 3.1 Lite).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = "assets/storyboard_video/s6/flow_raw"

BASE_PROMPT = (
    "Animate this exact Studio Ghibli 2D hand-painted watercolor illustration without changing the composition, "
    "colors, or style. Keep the camera completely locked off, with no zoom and no pan. The open book, its blank cream "
    "left page and the floral border stay perfectly still. Only the illustration on the right page comes gently to "
    "life: {motion} Serene, reverent Christmas atmosphere. NO text, NO letters, NO added objects, NO new characters."
)

# Loop rule: composite_gozo_videos.py loops each 4 s clip with ping-pong (forward, then backward). So the motion
# prompt should be reversible: breathing, flames, twinkling stars, swaying grass/cloaks, gentle drifting light.
# Avoid one-way motion (rain, falling petals/snow/leaves, rising sparks, flowing water): reversed it looks like it
# rains upward. If a scene needs it, add the gozo to LOOP_MODE ("crossfade") in composite_gozo_videos.py.
MOTION = {
    1: "the candle flames flicker softly, the child in white breathes calmly and his halo glows gently, golden dust floats slowly, stars twinkle in the window.",
    2: "golden rays of light shift slowly through the clouds, the robe and white beard of the prophet sway in a light wind, clouds drift slowly over the mountain.",
    3: "the leaves of the great tree sway gently, the white lilies move slightly, soft sunbeams drift through the branches, tiny fireflies float up.",
    4: "the golden key glints and sparkles, warm light pours through the golden doors, the man in the red robe walks forward slowly, dust motes shimmer in the light.",
    5: "the newborn child breathes gently in the manger, the golden star twinkles, the sunset glow shifts slowly across the hills, straw and leaves stir softly.",
    6: "the water of the pond ripples gently with soft reflections, stars twinkle, the white lilies sway slightly, the child breathes calmly.",
    7: "the sheep breathe and move their ears slowly, the shepherd and the child breathe calmly, the cloak stirs in the breeze, stars twinkle in the night sky.",
    8: "the rays of light shimmer through the clouds, the white lily and the grass sway in a light breeze, stars twinkle, clouds drift slowly.",
    9: "the lantern light flickers warmly, Mary and Joseph breathe gently as they look at the child, the swaddled baby moves softly, dust motes float in the glow.",
    10: "the candle flame flickers, the embracing family breathes gently and the mother's veil stirs lightly, warm light dances across their faces.",
    11: "the kneeling shepherd boy breathes with his arms open toward the star, his cloak stirs in the breeze, the sleeping sheep breathe slowly, the big star twinkles and glows, fireflies drift, the leaves and grass sway gently.",
    12: "the star above twinkles, the lantern flickers, the joyful people gently clap and sway, the baby in the manger glows softly, the animals breathe calmly.",
}


def prompt_for(number: int) -> str:
    return BASE_PROMPT.format(motion=MOTION[number])


def ref_for(number: int) -> str:
    return f"assets/storyboard_hd/s6/S6-{number:02d}.png"


def out_for(number: int) -> str:
    return f"{RAW_DIR}/S6-{number:02d}.mp4"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", type=int, default=[])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    for number in args.only or sorted(MOTION):
        key = f"storyboard_video/s6/flow_raw/S6-{number:02d}"
        print(f"== gozo {number}: {out_for(number)}", flush=True)
        if args.dry_run:
            print(prompt_for(number))
            continue
        code = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "flow_animate_run.py"), ref_for(number), out_for(number), key, prompt_for(number)],
            cwd=ROOT,
        ).returncode
        if code != 0:
            print(f"STOP at gozo {number} (exit {code})", flush=True)
            return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
