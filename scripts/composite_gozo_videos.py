#!/usr/bin/env python3
"""Put the typeset left page back on the animated Gozo clips.

Flow animates the clean spread (blank left page), so the clip has no text. For every gozo this script
joins, frame by frame, the static typeset page (left of the book gutter, crisp and exact) with the animated
right page, blending over a soft band around the gutter. The 4 s clip is extended with a loop so it never jumps
back to its first frame: ping-pong by default, or `--loop crossfade` / LOOP_MODE for gozos with one-way motion
(rain, falling petals, rising sparks, flowing water) that must never play backwards. The result replaces nothing:
raw clips stay in flow_raw/.

Input : assets/storyboard_video/s6/flow_raw/S6-NN.mp4  (Flow, clean spread)
        assets/storyboard_text_hd/s6/S6-NN.png         (typeset page, Pillow)
Output: assets/storyboard_video/s6/S6-NN.mp4           (picked up by render_full_day.py)

Usage: .venv/bin/python scripts/composite_gozo_videos.py [--only 1 2 3] [--feather 36] [--loop pingpong|crossfade] [--no-grade]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "assets" / "storyboard_video" / "s6" / "flow_raw"
OUT_DIR = ROOT / "assets" / "storyboard_video" / "s6"
TEXT_DIR = ROOT / "assets" / "storyboard_text_hd" / "s6"
BASE_DIR = ROOT / "assets" / "storyboard_hd" / "s6"
LOG_PATH = ROOT / "assets" / "generation_log.json"
W, H = 1920, 1080

# Colour standardisation. The 12 gozo illustrations were generated in different batches; Gozo 11 (regenerated last)
# has deeper blacks and more saturation than the rest, which looked washed out next to it. Each gozo's right page
# is graded toward that look from its own still: black point down to BLACK_TARGET, a mild gamma for bright scenes
# and a saturation gain toward TARGET_SAT. Gozo 11 resolves to the identity. The typeset left page is untouched.
ART_BOX = (150, 900, 1060, 1800)  # y0, y1, x0, x1 of the illustration, used only to measure the still
BLACK_TARGET = 0.10
BLACK_MAX_LIFT = 0.08
TARGET_SAT = 0.46
MAX_SAT_GAIN = 1.5
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)


def gutter_x(base: np.ndarray) -> int:
    """Column of the dark crease between the two pages."""
    lum = base.mean(-1)
    cols = ndi.uniform_filter1d(lum[200:900].mean(0)[850:1010], 9)
    return 850 + int(np.argmin(cols))


def _saturation(rgb: np.ndarray) -> float:
    mx, mn = rgb.max(-1), rgb.min(-1)
    return float(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0).mean())


def grade_params(base: np.ndarray, box: tuple[int, int, int, int] = ART_BOX) -> dict[str, float]:
    """Black point, gamma and saturation gain that bring this still toward the Gozo 11 look."""
    y0, y1, x0, x1 = box
    art = base[y0:y1, x0:x1] / 255.0
    luma = art @ LUMA
    black = float(np.clip(np.percentile(luma, 2) - BLACK_TARGET, 0, BLACK_MAX_LIFT))
    gamma = 1.0 + float(np.clip((luma.mean() - 0.42) / 0.12 * 0.12, 0, 0.12))
    leveled = np.clip((art - black) / (1 - black), 0, 1) ** gamma
    gain = float(np.clip(TARGET_SAT / max(_saturation(leveled), 1e-3), 1.0, MAX_SAT_GAIN))
    return {"black": round(black, 4), "gamma": round(gamma, 4), "sat_gain": round(gain, 4)}


def apply_grade(frame: np.ndarray, params: dict[str, float]) -> np.ndarray:
    """Grade one 0-255 float frame (H, W, 3); returns the same range."""
    x = np.clip((frame / 255.0 - params["black"]) / (1 - params["black"]), 0, 1) ** params["gamma"]
    luma = (x @ LUMA)[..., None]
    return np.clip(luma + (x - luma) * params["sat_gain"], 0, 1) * 255.0


def blend_mask(gutter: int, feather: int) -> np.ndarray:
    """1 on the animated right page, 0 on the static left page, soft ramp centred on the gutter."""
    x = np.arange(W, dtype=np.float32)
    ramp = np.clip((x - (gutter - feather / 2)) / feather, 0, 1)
    return np.tile(ramp[None, :, None], (H, 1, 1))


def read_frames(path: Path) -> tuple[list[np.ndarray], float]:
    fps_text = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "default=nw=1:nk=1", str(path)],
        text=True,
    ).strip()
    num, den = fps_text.split("/")
    fps = float(num) / float(den)
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        check=True, capture_output=True,
    )
    frames = np.frombuffer(proc.stdout, np.uint8).reshape(-1, H, W, 3)
    return [f for f in frames], fps


def write_frames(frames: list[np.ndarray], fps: float, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.mp4")
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{fps}", "-i", "-",
         "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp)],
        stdin=subprocess.PIPE,
    )
    for frame in frames:
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit(f"ffmpeg failed for {out}")
    tmp.replace(out)


LOOP_PINGPONG = "pingpong"
LOOP_CROSSFADE = "crossfade"
# Per-gozo loop override. Ping-pong (forward then backward) is fine for breathing, candles and twinkles, but it
# plays rain, falling petals/snow, rising sparks and flowing water backwards. Put those gozos here as "crossfade".
# Caveat: crossfade dissolves the end into the start, so a figure that moves a lot shows a brief double image.
# Chosen by the producer in the animation gallery (22-dec): the figure or straw played backwards with ping-pong.
LOOP_MODE: dict[int, str] = {4: "crossfade", 5: "crossfade", 6: "crossfade", 8: "crossfade", 9: "crossfade"}
CROSSFADE_S = 1.2


def make_loop(frames: list[np.ndarray], mode: str, fps: float, fade_s: float = CROSSFADE_S) -> list[np.ndarray]:
    """One seamless cycle of the clip. `pingpong` reverses the motion on the way back; `crossfade` never does.

    Crossfade: the last k frames dissolve into the first k frames, and the cycle starts at frame k, so the clip
    only ever plays forward (rain keeps falling down) and the loop point has no jump.
    """
    if mode == LOOP_PINGPONG:
        return frames + frames[-2:0:-1]
    if mode != LOOP_CROSSFADE:
        raise SystemExit(f"unknown loop mode {mode!r}")
    k = max(2, min(int(round(fade_s * fps)), len(frames) // 3))
    head = frames[k:len(frames) - k]
    blend = []
    for j in range(k):
        alpha = (j + 1) / k
        mixed = (1 - alpha) * frames[len(frames) - k + j].astype(np.float32) + alpha * frames[j].astype(np.float32)
        blend.append(np.clip(mixed, 0, 255).astype(np.uint8))
    return head + blend


def composite(number: int, feather: int, loop: str | None = None, grade: bool = True) -> Path:
    name = f"S6-{number:02d}"
    raw, text_page, base_page = RAW_DIR / f"{name}.mp4", TEXT_DIR / f"{name}.png", BASE_DIR / f"{name}.png"
    for path in (raw, text_page, base_page):
        if not path.is_file():
            raise SystemExit(f"missing {path}")
    base = np.asarray(Image.open(base_page).convert("RGB"), dtype=np.float32)
    static = np.asarray(Image.open(text_page).convert("RGB").resize((W, H)), dtype=np.float32)
    mask = blend_mask(gutter_x(base), feather)
    frames, fps = read_frames(raw)
    params = grade_params(base) if grade else {"black": 0.0, "gamma": 1.0, "sat_gain": 1.0}
    print(f"gozo {number}: grade {params}", flush=True)
    out_frames = [
        np.clip(mask * apply_grade(f.astype(np.float32), params) + (1 - mask) * static, 0, 255).astype(np.uint8) for f in frames
    ]
    mode = loop or LOOP_MODE.get(number, LOOP_PINGPONG)
    out_frames = make_loop(out_frames, mode, fps)
    print(f"gozo {number}: loop mode {mode}", flush=True)
    out = OUT_DIR / f"{name}.mp4"
    write_frames(out_frames, fps, out)
    log_entry(number, raw, text_page, out, len(out_frames) / fps)
    print(f"{out.relative_to(ROOT)}  {len(out_frames)} frames @ {fps:g} fps = {len(out_frames) / fps:.2f}s", flush=True)
    return out


def log_entry(number: int, raw: Path, text_page: Path, out: Path, duration: float) -> None:
    log = json.loads(LOG_PATH.read_text(encoding="utf-8"))
    signature = hashlib.sha256(raw.read_bytes() + text_page.read_bytes()).hexdigest()
    log["entries"][f"storyboard_video/s6/S6-{number:02d}"] = {
        "type": "video", "status": "done", "file": str(out.relative_to(ROOT)),
        "ref": str(text_page.relative_to(ROOT)), "source_clip": str(raw.relative_to(ROOT)),
        "prompt_sha256": signature, "duration_s": round(duration, 3),
        "tool": "composite_gozo_videos (flow clip + typeset page)",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    LOG_PATH.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-grade", action="store_true", help="skip the colour standardisation")
    parser.add_argument("--only", nargs="*", type=int, default=[])
    parser.add_argument("--feather", type=int, default=36)
    parser.add_argument("--loop", choices=[LOOP_PINGPONG, LOOP_CROSSFADE], default=None,
                        help="override the loop mode (default: LOOP_MODE per gozo, else pingpong)")
    args = parser.parse_args()
    for number in args.only or range(1, 13):
        if not (RAW_DIR / f"S6-{number:02d}.mp4").is_file():
            print(f"skip gozo {number}: no Flow clip yet", flush=True)
            continue
        composite(number, args.feather, args.loop, grade=not args.no_grade)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
