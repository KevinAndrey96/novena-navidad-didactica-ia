#!/usr/bin/env python3
"""Finish animated pages from assets/animation_manifest.json: crisp typeset text over the living illustration.

For a `libro` page the AI animates the clean spread (blank left page); this script keeps the typeset left page (from the
manifest `image`) static, blends it with the animated right page around the gutter, and loops the clip (ping-pong or
crossfade, per clip). For an `escena` page the raw clip is scaled and looped. Both get the colour standardisation of
composite_gozo_videos (D-107): book pages on the right page only, scenes on the whole frame; `--no-grade` skips it.

Input : assets/storyboard_video/pages/gemini_raw/<id>.mp4  (or flow_raw/<id>.mp4)
Output: assets/storyboard_video/pages/<id>.mp4             (found by render_full_day.resolve_page_video)

Usage: .venv/bin/python scripts/composite_page_clips.py --ids S5-04_avemaria S3-00b_salve [--loop crossfade] [--feather 36] [--no-grade]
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

from composite_gozo_videos import (  # noqa: E402
    ART_BOX, H, LOOP_CROSSFADE, LOOP_PINGPONG, W, apply_grade, blend_mask, grade_params, gutter_x, make_loop, read_frames,
    write_frames,
)

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "assets" / "animation_manifest.json"
PAGES = ROOT / "assets" / "storyboard_video" / "pages"
LOG_PATH = ROOT / "assets" / "generation_log.json"


def raw_clip(page_id: str) -> Path | None:
    for folder in ("gemini_raw", "flow_raw"):
        cand = PAGES / folder / f"{page_id}.mp4"
        if cand.is_file() and cand.stat().st_size > 10000:
            return cand
    return None


def log_entry(entry: dict, raw: Path, out: Path, duration: float, mode: str) -> None:
    log = json.loads(LOG_PATH.read_text(encoding="utf-8"))
    page = ROOT / entry["image"]
    signature = hashlib.sha256(raw.read_bytes() + page.read_bytes()).hexdigest()
    log["entries"][f"storyboard_video/pages/{entry['id']}"] = {
        "type": "video", "status": "done", "file": str(out.relative_to(ROOT)),
        "ref": entry["image"], "source_clip": str(raw.relative_to(ROOT)), "prompt_sha256": signature,
        "duration_s": round(duration, 3), "loop": mode,
        "tool": f"composite_page_clips ({raw.parent.name} + typeset page)",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    LOG_PATH.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def composite(entry: dict, feather: int, loop: str | None, grade: bool = True) -> Path:
    raw = raw_clip(entry["id"])
    if raw is None:
        raise SystemExit(f"no raw clip for {entry['id']}")
    frames, fps = read_frames(raw)
    base = np.asarray(Image.open(ROOT / entry["base"]).convert("RGB").resize((W, H)), dtype=np.float32)
    book = entry["type"] == "libro"
    params = grade_params(base, ART_BOX if book else (0, H, 0, W)) if grade else None
    print(f"{entry['id']}: grade {params}", flush=True)
    if book:
        static = np.asarray(Image.open(ROOT / entry["image"]).convert("RGB").resize((W, H)), dtype=np.float32)
        mask = blend_mask(gutter_x(base), feather)
        for i, f in enumerate(frames):  # in place: a 10 s clip is ~1.5 GB as raw frames
            live = apply_grade(f.astype(np.float32), params) if params else f.astype(np.float32)
            frames[i] = np.clip(mask * live + (1 - mask) * static, 0, 255).astype(np.uint8)
    elif params:
        for i, f in enumerate(frames):
            frames[i] = np.clip(apply_grade(f.astype(np.float32), params), 0, 255).astype(np.uint8)
    mode = loop or entry.get("loop", LOOP_PINGPONG)
    cycle = make_loop(frames, mode, fps)
    out = PAGES / f"{entry['id']}.mp4"
    write_frames(cycle, fps, out)
    log_entry(entry, raw, out, len(cycle) / fps, mode)
    print(f"{out.relative_to(ROOT)}  {entry['type']}  loop {mode}  {len(cycle)} frames @ {fps:g} fps = {len(cycle) / fps:.2f}s", flush=True)
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ids", nargs="+", required=True)
    parser.add_argument("--feather", type=int, default=36)
    parser.add_argument("--loop", choices=[LOOP_PINGPONG, LOOP_CROSSFADE], default=None)
    parser.add_argument("--no-grade", action="store_true", help="skip the colour standardisation")
    args = parser.parse_args()
    by_id = {p["id"]: p for p in json.loads(MANIFEST.read_text(encoding="utf-8"))["pages"]}
    for pid in args.ids:
        composite(by_id[pid], args.feather, args.loop, grade=not args.no_grade)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
