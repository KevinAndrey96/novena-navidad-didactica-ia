#!/usr/bin/env python3
"""Finish the 9 animated covers: crisp text over the living illustration.

Flow starts from the already open spread and never draws text, so this script:
  1. paints the typeset left page over every frame (soft blend at the gutter),
  2. lets the right-page illustration and the table candle play, extended with a ping-pong loop.

No code-made animation is added (the synthetic book opening was removed, D-079).

Raw Flow clips stay in assets/storyboard_video/covers/flow_raw/. The viewer and the render read
assets/storyboard_video/covers/D{N}-S1-06.mp4.

Usage: .venv/bin/python scripts/composite_cover_videos.py [--only 1 2]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))

from composite_gozo_videos import LOOP_CROSSFADE, LOOP_PINGPONG, blend_mask, gutter_x, make_loop, read_frames, write_frames  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "assets" / "storyboard_video" / "covers" / "flow_raw"
OUT_DIR = ROOT / "assets" / "storyboard_video" / "covers"
LOG_PATH = ROOT / "assets" / "generation_log.json"
W, H = 1920, 1080
PING_PONG_CYCLES = 2  # extends the 11 s Flow shot so the cover can stay on screen while it is read


def text_page(day: int) -> Path:
    if day == 2:
        return ROOT / "assets" / "storyboard_text_hd" / "s1" / "S1-06.png"
    return ROOT / "assets" / f"dia_{day}" / "book_pages_hd" / f"D{day}-S1-06.png"


def clean_page(day: int) -> Path:
    if day == 2:
        return ROOT / "assets" / "storyboard_hd" / "s1" / "S1-06.png"
    return ROOT / "assets" / f"dia_{day}" / "book_clean_hd" / f"D{day}-S1-06.png"


def with_text(frames: list[np.ndarray], static: np.ndarray, mask: np.ndarray) -> list[np.ndarray]:
    return [np.clip(mask * f.astype(np.float32) + (1 - mask) * static, 0, 255).astype(np.uint8) for f in frames]


def log_entry(day: int, raw: Path, page: Path, out: Path, duration: float) -> None:
    log = json.loads(LOG_PATH.read_text(encoding="utf-8"))
    signature = hashlib.sha256(raw.read_bytes() + page.read_bytes()).hexdigest()
    log["entries"][f"storyboard_video/covers/D{day}-S1-06"] = {
        "type": "video", "status": "done", "file": str(out.relative_to(ROOT)),
        "ref": str(page.relative_to(ROOT)), "source_clip": str(raw.relative_to(ROOT)),
        "prompt_sha256": signature, "duration_s": round(duration, 3),
        "tool": "composite_cover_videos (flow clip + typeset page)",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    LOG_PATH.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def composite(day: int, feather: int, loop: str = LOOP_PINGPONG) -> Path:
    raw = RAW_DIR / f"D{day}-S1-06.mp4"
    page, base = text_page(day), clean_page(day)
    for path in (raw, page, base):
        if not path.is_file():
            raise SystemExit(f"missing {path}")
    base_img = np.asarray(Image.open(base).convert("RGB").resize((W, H)), dtype=np.float32)
    static = np.asarray(Image.open(page).convert("RGB").resize((W, H)), dtype=np.float32)
    gutter = gutter_x(base_img)
    frames, fps = read_frames(raw)
    living = with_text(frames, static, blend_mask(gutter, feather))
    cycle = make_loop(living, loop, fps)
    out_frames = cycle * PING_PONG_CYCLES
    out = OUT_DIR / f"D{day}-S1-06.mp4"
    write_frames(out_frames, fps, out)
    log_entry(day, raw, page, out, len(out_frames) / fps)
    print(f"{out.relative_to(ROOT)}  gutter {gutter}  {len(out_frames)} frames @ {fps:g} fps = {len(out_frames) / fps:.2f}s", flush=True)
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", type=int, default=[])
    parser.add_argument("--feather", type=int, default=36)
    parser.add_argument("--loop", choices=[LOOP_PINGPONG, LOOP_CROSSFADE], default=LOOP_PINGPONG,
                        help="crossfade = never play the motion backwards (rain, falling petals, rising sparks)")
    args = parser.parse_args()
    for day in args.only or range(1, 10):
        if not (RAW_DIR / f"D{day}-S1-06.mp4").is_file():
            print(f"skip cover {day}: no Flow clip yet", flush=True)
            continue
        composite(day, args.feather, args.loop)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
