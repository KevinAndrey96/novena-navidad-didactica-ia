#!/usr/bin/env python3
"""Animate book pages and scenes from assets/animation_manifest.json with Gemini "Create video" (0 Flow credits, 10 s).

Gemini allows 3 clips per day on the Plus plan, so this stops cleanly at the first limit (exit 2) and the next day
continues with the pages that are still pending. Raw clips go to assets/storyboard_video/pages/gemini_raw/<id>.mp4.
Then composite_page_clips.py puts the typeset text back and writes assets/storyboard_video/pages/<id>.mp4.

Usage: .venv/bin/python scripts/animate_pages_gemini.py [--ids S5-04_avemaria S3-00b_salve] [--max 3]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "assets" / "animation_manifest.json"
BU = os.path.expanduser("~/.local/bin/browser-use")
RAW = "assets/storyboard_video/pages/gemini_raw"

# Rules learned on gozos 4 and 9 and the rain test (D-100, D-107): every clip is looped (ping-pong by default), so
# figures must stay in place and nothing may move in one direction only.
STILL_FIGURES = (
    "Every person and animal keeps exactly the same pose and position: nobody walks, turns or makes big gestures; "
    "only calm breathing, soft blinking and tiny movements. Faces and characters stay identical. "
)
BOOK_PROMPT = (
    "Animate this exact Studio Ghibli 2D hand-painted watercolor illustration without changing the composition, "
    "colors, or style. Keep the camera completely locked off, with no zoom and no pan. The open book, its blank cream "
    "left page and the floral border stay perfectly still. Only the illustration on the right page comes gently to "
    "life: {motion} " + STILL_FIGURES + "Only gentle, reversible motion: no rain, no falling or rising particles, "
    "no flowing water, no drifting clouds, no rising steam. "
    "Serene, reverent Christmas atmosphere. NO text, NO letters, NO added objects, NO new characters."
)
SCENE_PROMPT = (
    "Animate this exact Studio Ghibli 2D hand-painted watercolor illustration without changing the composition, "
    "colors, or style. Keep the camera completely locked off, with no zoom and no pan. {motion} " + STILL_FIGURES +
    "Only gentle, reversible motion: no rain, no falling or rising particles, no flowing water, no drifting clouds, "
    "no rising steam. Serene, reverent Christmas atmosphere. NO text, NO letters, NO added objects, NO new characters."
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ids", nargs="*", default=[])
    parser.add_argument("--max", type=int, default=3)
    args = parser.parse_args()
    pages = json.loads(MANIFEST.read_text(encoding="utf-8"))["pages"]
    by_id = {p["id"]: p for p in pages}
    todo = args.ids or [p["id"] for p in pages if p["engine"] == "gemini" and p["prompt"] and not p["animated_before"]]
    done = 0
    for pid in todo:
        entry = by_id[pid]
        out = f"{RAW}/{pid}.mp4"
        if (ROOT / out).is_file() and (ROOT / out).stat().st_size > 10000:
            print("skip (raw exists):", pid, flush=True)
            continue
        if done >= args.max:
            break
        prompt = entry["prompt"]
        if not prompt.startswith("Animate"):
            prompt = (BOOK_PROMPT if entry["type"] == "libro" else SCENE_PROMPT).format(motion=prompt)
        env = {**os.environ, "BU_NAME": "geminivid", "REF": entry["base"], "OUT": out, "LOG_KEY": f"pages_gemini_raw/{pid}", "PROMPT": prompt}
        print(f"== {pid}: {entry['base']} -> {out}", flush=True)
        code = subprocess.run([BU], stdin=open(ROOT / "scripts" / "gemini_animate.py", encoding="utf-8"), env=env, cwd=ROOT).returncode
        if code != 0:
            print(f"STOP at {pid} (exit {code}; 2 = Gemini limit reached)", flush=True)
            return code
        done += 1
    print(f"generated {done} clip(s)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
