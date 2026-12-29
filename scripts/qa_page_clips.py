#!/usr/bin/env python3
"""Automatic checks on raw page clips before they are approved (docs/ANIMATION_PLAN.md, section 4).

For every id with a raw clip (flow_raw/ or gemini_raw/) it measures, against the clean base image:
  left_drift  mean change of the blank left page between first and last frame (book pages only; should be ~0)
  motion      mean frame-to-frame change on the illustration (too low = looks frozen)
  travel      mean change between the first and the middle frame on the illustration. A high value means
              something moved far (a figure walking or turning), which ping-pong plays backwards and crossfade
              ghosts: the lesson from gozos 4 and 9.
and writes a contact sheet (first, middle, last frame) per clip to output/qa_clips/<id>.jpg.

Usage: .venv/bin/python scripts/qa_page_clips.py [--ids ...]   (default: every raw clip in the manifest)
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "assets" / "animation_manifest.json"
PAGES = ROOT / "assets" / "storyboard_video" / "pages"
OUT = ROOT / "output" / "qa_clips"
W, H = 960, 540
# Calibrated on the gozo clips (22-dec): travel 13.8 (gozo 4) and 18.9 (gozo 9) ghost or reverse badly; 4-12 look fine.
LEFT_MAX, TRAVEL_MAX, MOTION_MIN = 3.0, 13.0, 0.6


def frames(path: Path) -> np.ndarray:
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        check=True, capture_output=True,
    )
    return np.frombuffer(proc.stdout, np.uint8).reshape(-1, H, W, 3).astype(np.float32)


def raw_clip(pid: str) -> Path | None:
    return next((p for p in (PAGES / "flow_raw" / f"{pid}.mp4", PAGES / "gemini_raw" / f"{pid}.mp4") if p.is_file()), None)


def check(entry: dict) -> dict | None:
    raw = raw_clip(entry["id"])
    if raw is None:
        return None
    clip = frames(raw)
    book = entry["type"] == "libro"
    art = (slice(60, 480), slice(520, 910)) if book else (slice(0, H), slice(0, W))
    left = (slice(70, 470), slice(60, 440))
    mid = len(clip) // 2
    res = {
        "id": entry["id"],
        "left_drift": round(float(np.abs(clip[-1][left] - clip[0][left]).mean()), 2) if book else 0.0,
        "motion": round(float(np.abs(np.diff(clip[:, art[0], art[1]], axis=0)).mean()), 2),
        "travel": round(float(np.abs(clip[mid][art] - clip[0][art]).mean()), 2),
    }
    flags = []
    if res["left_drift"] > LEFT_MAX:
        flags.append("página izquierda se mueve")
    if res["travel"] > TRAVEL_MAX:
        flags.append("algo se desplaza mucho (revisar bucle)")
    if res["motion"] < MOTION_MIN:
        flags.append("casi sin movimiento")
    res["flags"] = flags
    OUT.mkdir(parents=True, exist_ok=True)
    sheet = np.concatenate([clip[0], clip[mid], clip[-1]], 1).astype(np.uint8)
    Image.fromarray(sheet).resize((1440, 270)).save(OUT / f"{entry['id']}.jpg", quality=82)
    return res


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ids", nargs="*", default=[])
    args = parser.parse_args()
    pages = json.loads(MANIFEST.read_text(encoding="utf-8"))["pages"]
    rows = [e for e in pages if not args.ids or e["id"] in args.ids]
    for entry in rows:
        res = check(entry)
        if res:
            mark = "REVISAR: " + "; ".join(res["flags"]) if res["flags"] else "ok"
            print(f"{res['id']:16} left {res['left_drift']:5.2f}  motion {res['motion']:5.2f}  travel {res['travel']:5.2f}  {mark}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
