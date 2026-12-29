#!/usr/bin/env python3
"""Render a complete 9-block 1080p @ 30fps Novena day video with transitions, overlays, audio, and chapters.

Produces the «Lee la familia» master video directly from assets/storyboard/s1..s9/story.json,
days/day_NN.json, days/consideraciones_tradicionales.json, and assets/common/lector_azar_counter.mp4,
matching build_storyboard_view.py 1-to-1.

Usage:
  .venv/bin/python scripts/render_full_day.py --day 1
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_storyboard_view import BLOCK_NAMES, load_blocks  # noqa: E402

FONT_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Georgia.ttf"
FONT_ITALIC = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"

FPS = 30
TRANSITION_S = 0.8
BLOCK_FADE_S = 0.5
CARD_BG = (16, 11, 8, 236)
GOLD_BORDER = (234, 198, 126, 240)
CREAM = (255, 250, 242, 255)
GOLD_TXT = (252, 224, 156, 255)

CANDLE_IMAGES = {
    "S1-02.png", "S1-05.png", "S1-06.png", "S1-10.png", "S1-11.png", "S1-14.png",
    "D1-S1-06.png", "D1-S1-07.png", "D1-S4-02.png", "D1-S4-04.png", "D1-S4-05.png",
    "D1-S4-07.png", "D1-S8-02.png",
    "D3-S1-06.png", "D3-S4-02.png", "D3-S4-04.png", "D3-S4-05.png",
    "D3-S4-07.png", "D3-S8-02.png", "D3-S9-02.png", "D3-S9-03.png",
    *{f"D{d}-{img}.png" for d in range(4, 10)
      for img in ("S1-06", "S4-02", "S4-04", "S4-05", "S4-07", "S8-02", "S9-02", "S9-03")},
    "S3-00b_salve.png", "S3-01.png", "S3-02.png", "S3-03.png", "S3-03_gloria.png",
    "S3-04.png", "S3-05.png", "S3-05_gloria.png",
    "S4-02_p1.png", "S4-03_p1.png", "S4-04_p1.png", "S4-06.png",
    "S5-01.png", "S5-02_gloria.png", "S5-02_padrenuestro.png", "S5-02_sanjose.png",
    "S5-03.png", "S5-04_avemaria.png",
    "S7-01.png", "S7-02_p1.png", "S7-02_p2.png", "S8-01.png", "S8-02.png",
    "S9-01.png", "S9-02.png", "S9-03.png", "S1-03.png",
    *{f"S6-{i:02d}.png" for i in range(1, 13)},
}


def resolve_local_path(rel_url: str) -> Path:
    clean = rel_url.replace("../", "", 1) if rel_url.startswith("../") else rel_url
    return (ROOT / clean).resolve()


def zoompan_filter(motion: str, frames: int) -> str:
    n = max(frames - 1, 1)
    if motion == "pan_right":
        z, x, y = "1.07", f"(iw-iw/zoom)*on/{n}", "(ih-ih/zoom)/2"
    elif motion == "zoom_in_down":
        z, x, y = "1.07", "(iw-iw/zoom)/2", f"(ih-ih/zoom)*on/{n}"
    elif motion == "zoom_in_up":
        z, x, y = "1.07", "(iw-iw/zoom)/2", f"(ih-ih/zoom)*(1-on/{n})"
    elif motion == "slow_drift":
        z, x, y = f"1.0+0.035*on/{n}", f"(iw-iw/zoom)*(0.46+0.08*on/{n})", "(ih-ih/zoom)/2"
    elif motion == "static":
        z, x, y = "1.0", "0", "0"
    else:  # zoom_in
        z, x, y = f"1.0+0.07*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"

    if motion == "static":
        return f"scale=1920:1080:flags=lanczos,fps={FPS},setsar=1"
    return (
        f"scale=2880:1620:flags=lanczos,"
        f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s=1920x1080:fps={FPS},"
        f"setsar=1"
    )


def build_cached_clip(src_img: Path, dst_mp4: Path, motion: str, dur: float, candle: bool) -> Path:
    if dst_mp4.is_file() and dst_mp4.stat().st_size > 1024:
        return dst_mp4
    dst_mp4.parent.mkdir(parents=True, exist_ok=True)
    frames = max(int(round(dur * FPS)), 1)
    vf = zoompan_filter(motion, frames)
    if candle:
        vf += ",eq=brightness='0.011*sin(2*PI*t/3.4)+0.005*sin(2*PI*t/1.8)':eval=frame"
    vf += ",format=yuv420p"
    cmd = [
        "ffmpeg", "-y", "-i", str(src_img), "-an", "-vf", vf,
        "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "16",
        "-video_track_timescale", "30000", str(dst_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return dst_mp4


def build_video_clip(src_mp4: Path, dst_mp4: Path, dur: float) -> Path:
    """Normalize an AI-animated MP4 to 1920x1080 @ 30fps, silently looping if shorter than dur."""
    if dst_mp4.is_file() and dst_mp4.stat().st_size > 1024:
        return dst_mp4
    dst_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-stream_loop", "-1", "-i", str(src_mp4), "-an",
        "-vf", f"scale=1920:1080:flags=lanczos:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps={FPS},setsar=1,format=yuv420p",
        "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "16",
        "-video_track_timescale", "30000", str(dst_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return dst_mp4


def resolve_cover_video(day: int, shot_id: str) -> Path | None:
    """Animated day cover (the book opens, then the right page lives). One clip per day."""
    if shot_id != "S1-06":
        return None
    cand = ROOT / "assets" / "storyboard_video" / "covers" / f"D{day}-S1-06.mp4"
    return cand if cand.is_file() and cand.stat().st_size > 10000 else None


def resolve_page_video(img: str) -> Path | None:
    """Animated clip of one exact page, found by the image file name (D-103).

    `img_id` is not unique (the Salve and the prayer to the Virgin are both `S5-01`; `S4-02` repeats on all 9 days),
    so page clips live in assets/storyboard_video/pages/<image stem>.mp4, e.g. S5-04_avemaria.mp4 or D3-S4-02.mp4.
    """
    if not img:
        return None
    cand = ROOT / "assets" / "storyboard_video" / "pages" / f"{Path(img).stem}.mp4"
    return cand if cand.is_file() and cand.stat().st_size > 10000 else None


def resolve_video_override(img_id: str, img: str = "") -> Path | None:
    """Return an animated MP4 for a page (by image file name), an anchor church or a storyboard shot, if on disk."""
    if (page_clip := resolve_page_video(img)) is not None:
        return page_clip
    if not img_id:
        return None
    if img_id.startswith(("co_", "ec_", "ve_")):
        cand = ROOT / "assets" / "common" / "churches" / f"{img_id}.mp4"
        return cand if cand.is_file() and cand.stat().st_size > 10000 else None
    folder = img_id.split("-")[0].lower()
    cand = ROOT / "assets" / "storyboard_video" / folder / f"{img_id}.mp4"
    return cand if cand.is_file() and cand.stat().st_size > 10000 else None


def draw_church_badge_png(path: Path, cid: str) -> Path | None:
    """Render a transparent 1920x1080 RGBA overlay with the church's TV-safe corner badge."""
    churches_path = ROOT / "assets" / "common" / "churches.json"
    data = json.loads(churches_path.read_text(encoding="utf-8"))
    church = next((c for c in data["churches"] if c["id"] == cid), None)
    if not church:
        return None
    countries = {"CO": "Colombia", "EC": "Ecuador", "VE": "Venezuela"}
    name = church["name"]
    location = f"{church['city']}, {countries.get(church['country'], church['country'])}"
    f_title = ImageFont.truetype(FONT_BOLD, 28)
    f_sub = ImageFont.truetype(FONT_REG, 22)
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    pad_left, pad_right, pad_y, line_gap = 32, 22, 16, 8
    b1 = dr.textbbox((0, 0), name, font=f_title)
    b2 = dr.textbbox((0, 0), location, font=f_sub)
    w1, h1 = b1[2] - b1[0], b1[3] - b1[1]
    w2, h2 = b2[2] - b2[0], b2[3] - b2[1]
    card_w = pad_left + max(w1, w2) + pad_right
    card_h = pad_y * 2 + h1 + line_gap + h2
    x2, y2 = 1728, 972  # 10% TV title-safe
    x1, y1 = x2 - card_w, y2 - card_h
    dr.rounded_rectangle((x1, y1, x2, y2), radius=16, fill=CARD_BG, outline=GOLD_BORDER, width=2)
    dr.rounded_rectangle((x1 + 14, y1 + pad_y - 2, x1 + 18, y2 - pad_y + 2), radius=2, fill=GOLD_BORDER)
    draw_shadow_text(dr, (x1 + pad_left, y1 + pad_y - b1[1]), name, f_title, CREAM)
    draw_shadow_text(dr, (x1 + pad_left, y1 + pad_y + h1 + line_gap - b2[1]), location, f_sub, GOLD_TXT)
    im.save(path)
    return path


def build_counter_clip(dst_mp4: Path, dur: float) -> Path:
    if dst_mp4.is_file() and dst_mp4.stat().st_size > 1024:
        return dst_mp4
    src_mp4 = ROOT / "assets" / "common" / "lector_azar_counter.mp4"
    dst_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-stream_loop", "-1", "-i", str(src_mp4), "-an",
        "-vf", f"fps={FPS},scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p",
        "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "16",
        "-video_track_timescale", "30000", str(dst_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return dst_mp4


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines: list[str] = []
    for para in text.split("\n"):
        if not para.strip():
            lines.append("")
            continue
        cur = ""
        for w in para.split():
            trial = f"{cur} {w}".strip()
            if draw.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_shadow_text(
    dr: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
) -> None:
    x, y = xy
    dr.text((x + 2, y + 3), text, font=font, fill=(0, 0, 0, 220))
    dr.text((x, y), text, font=font, fill=fill)


def draw_hud_png(path: Path, day: int, label: str) -> Path:
    f_hud = ImageFont.truetype(FONT_BOLD, 28)
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    txt = f"DÍA {day} • {label}"
    tw = dr.textlength(txt, font=f_hud)
    px, py = 24, 14
    x0, y0 = 192, 108
    dr.rounded_rectangle(
        (x0, y0, x0 + tw + 2 * px, y0 + 29 + 2 * py),
        radius=16, fill=CARD_BG, outline=GOLD_BORDER, width=2,
    )
    draw_shadow_text(dr, (x0 + px, y0 + py - 2), txt, font=f_hud, fill=CREAM)
    im.save(path)
    return path


def draw_top_right_pill(path: Path, text: str) -> Path:
    f_tr = ImageFont.truetype(FONT_BOLD, 28)
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    tw = dr.textlength(text, font=f_tr)
    px, py = 24, 14
    x1, y0 = 1728, 108
    x0 = x1 - tw - 2 * px
    dr.rounded_rectangle(
        (x0, y0, x1, y0 + 29 + 2 * py),
        radius=16, fill=CARD_BG, outline=GOLD_BORDER, width=2,
    )
    draw_shadow_text(dr, (x0 + px, y0 + py - 2), text, font=f_tr, fill=GOLD_TXT)
    im.save(path)
    return path


def draw_bottom_right_badge(path: Path, text: str) -> Path:
    f_br = ImageFont.truetype(FONT_BOLD, 38)
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    tw = dr.textlength(text, font=f_br)
    px, py = 30, 16
    x1, y1 = 1728, 972
    x0, y0 = x1 - tw - 2 * px, y1 - 38 - 2 * py
    dr.rounded_rectangle((x0, y0, x1, y1), radius=20, fill=CARD_BG, outline=GOLD_BORDER, width=2)
    draw_shadow_text(dr, (x0 + px, y0 + py - 2), text, font=f_br, fill=GOLD_TXT)
    im.save(path)
    return path


def draw_bottom_left_cue(path: Path, text: str) -> Path:
    f_bl = ImageFont.truetype(FONT_BOLD, 38)
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    tw = dr.textlength(text, font=f_bl)
    px, py = 30, 16
    x0, y1 = 192, 972
    y0 = y1 - 38 - 2 * py
    dr.rounded_rectangle((x0, y0, x0 + tw + 2 * px, y1), radius=20, fill=(20, 48, 36, 238), outline=(152, 220, 182, 225), width=3)
    draw_shadow_text(dr, (x0 + px, y0 + py - 2), text, font=f_bl, fill=(238, 255, 244, 255))
    im.save(path)
    return path


def draw_bottom_center_pill(path: Path, text: str, karaoke: bool = False, title_mode: bool = False) -> Path:
    lines_raw = text.split("\n")
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    max_pill_w = 1536  # fits strictly inside x=192..1728
    if len(lines_raw) == 2 and lines_raw[0].startswith("("):
        f_eye = ImageFont.truetype(FONT_BOLD, 28)
        f_cap = ImageFont.truetype(FONT_BOLD, 44)
        w1 = dr.textlength(lines_raw[0], font=f_eye)
        w2 = dr.textlength(lines_raw[1], font=f_cap)
        bw = min(max_pill_w, max(w1, w2) + 92)
        bh = 128
        bx0, by0 = (1920 - bw) / 2, 966 - bh
        dr.rounded_rectangle((bx0, by0, bx0 + bw, by0 + bh), radius=24, fill=CARD_BG, outline=GOLD_BORDER, width=3)
        draw_shadow_text(dr, ((1920 - w1) / 2, by0 + 18), lines_raw[0], font=f_eye, fill=GOLD_TXT)
        draw_shadow_text(dr, ((1920 - w2) / 2, by0 + 54), lines_raw[1], font=f_cap, fill=CREAM)
    else:
        if karaoke:
            f_size, line_h, pad_x, pad_y = 58, 70, 84, 36
        elif title_mode:
            f_size, line_h, pad_x, pad_y = 54, 66, 96, 42
        else:
            f_size, line_h, pad_x, pad_y = 44, 54, 84, 36
        f_cap = ImageFont.truetype(FONT_BOLD, f_size)
        wrapped = wrap_lines(dr, text, f_cap, max_pill_w - pad_x)
        bw = min(max_pill_w, max(dr.textlength(ln, font=f_cap) for ln in wrapped if ln) + pad_x)
        bh = len(wrapped) * line_h + pad_y
        bx0 = (1920 - bw) / 2
        by0 = 966 - bh
        dr.rounded_rectangle((bx0, by0, bx0 + bw, by0 + bh), radius=24, fill=CARD_BG, outline=GOLD_BORDER, width=3)
        yy = by0 + (pad_y // 2) - 2
        for ln in wrapped:
            if ln:
                lw = dr.textlength(ln, font=f_cap)
                draw_shadow_text(dr, ((1920 - lw) / 2, yy), ln, font=f_cap, fill=CREAM)
            yy += line_h
    im.save(path)
    return path


def draw_upper_banner(path: Path, text: str, y_top: int = 196) -> Path:
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    f_size = 62 if len(text) <= 28 else 48
    f_big = ImageFont.truetype(FONT_BOLD, f_size)
    wrapped = wrap_lines(dr, text, f_big, 1400)
    line_h = 74 if len(text) <= 28 else 58
    bw = min(1536, max(dr.textlength(ln, font=f_big) for ln in wrapped if ln) + 96)
    bh = len(wrapped) * line_h + 38
    bx0 = (1920 - bw) / 2
    by0 = y_top
    dr.rounded_rectangle((bx0, by0, bx0 + bw, by0 + bh), radius=24, fill=CARD_BG, outline=GOLD_BORDER, width=3)
    yy = by0 + 18
    for ln in wrapped:
        if ln:
            lw = dr.textlength(ln, font=f_big)
            draw_shadow_text(dr, ((1920 - lw) / 2, yy), ln, font=f_big, fill=CREAM)
        yy += line_h
    im.save(path)
    return path


def draw_centered_card(path: Path, title: str, body: str, day_badge: str | None = None) -> Path:
    """Centered translucent warm-dark card matching user's approved Intención del día look (TV safe 10%)."""
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cw = 1360
    cx0 = (1920 - cw) // 2  # x=280..1640, well inside [192, 1728]
    pad_x = 80
    inner_w = cw - 2 * pad_x

    f_eyebrow = ImageFont.truetype(FONT_BOLD, 40)
    f_h = ImageFont.truetype(FONT_BOLD, 56 if day_badge else 62)
    f_b = ImageFont.truetype(FONT_BOLD, 38 if day_badge else 42)
    eb_h = 54 if day_badge else 0
    h_lh = 68 if day_badge else 76
    b_lh = 52 if day_badge else 58

    h_lines = wrap_lines(dr, title, f_h, inner_w)
    b_lines = wrap_lines(dr, body, f_b, inner_w) if body else []
    b_h = sum(b_lh if ln else 22 for ln in b_lines)
    card_h = 54 + eb_h + len(h_lines) * h_lh + (42 + b_h if b_lines else 0) + 54
    cy0 = (1080 - card_h) // 2

    dr.rounded_rectangle(
        (cx0, cy0, cx0 + cw, cy0 + card_h),
        radius=28, fill=(16, 11, 8, 232), outline=GOLD_BORDER, width=3,
    )
    yy = cy0 + 50
    if day_badge:
        ew = dr.textlength(day_badge, font=f_eyebrow)
        draw_shadow_text(dr, ((1920 - ew) / 2, yy), day_badge, font=f_eyebrow, fill=GOLD_TXT)
        yy += eb_h
    for ln in h_lines:
        hw = dr.textlength(ln, font=f_h)
        draw_shadow_text(dr, ((1920 - hw) / 2, yy), ln, font=f_h, fill=CREAM)
        yy += h_lh
    if b_lines:
        rule_half = 260
        dr.line((960 - rule_half, yy + 14, 960 + rule_half, yy + 14), fill=(234, 198, 126, 200), width=2)
        yy += 42
        for ln in b_lines:
            if ln:
                bw = dr.textlength(ln, font=f_b)
                draw_shadow_text(dr, ((1920 - bw) / 2, yy), ln, font=f_b, fill=CREAM)
                yy += b_lh
            else:
                yy += 22
    im.save(path)
    return path


def collect_block_overlays(block: dict, day: int, ov_dir: Path) -> list[tuple[Path, float, float]]:
    """Build deterministic, non-overlapping overlay PNG specs (path, start_s, end_s) local to block."""
    ov_dir.mkdir(parents=True, exist_ok=True)
    b0 = block["start_s"]
    b_dur = block["end_s"] - block["start_s"]
    bn = block["n"]
    res: list[tuple[Path, float, float]] = []

    # 1. Top-left HUD
    if bn == 5:
        split_local = 114.0
        p1 = draw_hud_png(ov_dir / f"b{bn}_hud1.png", day, "ORACIÓN A LA VIRGEN MARÍA")
        p2 = draw_hud_png(ov_dir / f"b{bn}_hud2.png", day, "ORACIÓN A SAN JOSÉ")
        res.append((p1, 0.0, split_local))
        res.append((p2, split_local, b_dur))
    else:
        hud_st = float(block.get("hud_from", 0.0))
        p_hud = draw_hud_png(ov_dir / f"b{bn}_hud.png", day, block["hud"])
        res.append((p_hud, hud_st, b_dur))

    # 2. Shot captions
    seq = 0
    for s in block["shots"]:
        sid = s["id"]
        s0 = s["start_s"] - b0
        s1 = s["end_s"] - b0
        s_dur = s1 - s0

        # Skip redundant counter card on Block 2 (baked in lector_azar_counter.mp4)
        if sid == "S2.01":
            continue

        # Overlay crisp church badge when an animated church MP4 replaces the labeled PNG
        img_id = s.get("img_id", "")
        if img_id.startswith(("co_", "ec_", "ve_")) and resolve_video_override(img_id):
            badge_path = ov_dir / f"b{bn}_{sid}_church_badge.png"
            if draw_church_badge_png(badge_path, img_id):
                res.append((badge_path, s0, s1))

        # Sort screen/reflexion captions and compute non-overlapping lifetimes per slot
        raw_caps = [c for c in s.get("captions", []) if c["kind"] in ("pantalla", "reflexion")]
        # Group by placement slot
        for idx_c, c in enumerate(raw_caps):
            kind = c["kind"]
            at = float(c["at"])
            txt = c["text"].strip()
            title = c.get("title", "").strip()
            seq += 1
            ov_path = ov_dir / f"b{bn}_{sid}_{seq}.png"

            if kind == "reflexion":
                draw_centered_card(ov_path, title, txt)
                res.append((ov_path, s0 + at, s1 - 0.15))
                continue

            # Three-tier centered Day card on S4.01
            if sid == "S4.01" and "\n" in txt:
                parts_txt = [p.strip() for p in txt.split("\n") if p.strip()]
                draw_centered_card(ov_path, parts_txt[1] if len(parts_txt) > 1 else txt, parts_txt[2] if len(parts_txt) > 2 else "", day_badge=parts_txt[0])
                res.append((ov_path, s0 + at, s1 - 0.15))
                continue

            # Repetition / duration counters -> bottom-right
            if re.search(r"1/3|2/3|3/3|^Padre Nuestro$|^Avemaría$|^Gloria$|^\d+ s$", txt):
                # active until next bottom-right cue in same shot or end of shot
                nxt = next(
                    (float(x["at"]) for x in raw_caps[idx_c + 1:]
                     if re.search(r"1/3|2/3|3/3|^Padre Nuestro$|^Avemaría$|^Gloria$|^\d+ s$", x["text"].strip())),
                    s_dur - 0.15,
                )
                draw_bottom_right_badge(ov_path, txt)
                res.append((ov_path, s0 + at, s0 + nxt))
                continue

            # Family turn cue -> bottom-left
            if txt == "Ahora responde la familia":
                nxt = next(
                    (float(x["at"]) for x in raw_caps[idx_c + 1:] if x["text"].strip() == "Ahora responde la familia" or re.search(r"1/3|2/3|3/3", x["text"])),
                    s_dur - 0.15,
                )
                draw_bottom_left_cue(ov_path, txt)
                res.append((ov_path, s0 + at, s0 + nxt))
                continue

            # Gozo title tag on reading pages -> top-right pill (keeps book 100% clear)
            if txt.startswith("Gozo "):
                draw_top_right_pill(ov_path, txt)
                res.append((ov_path, s0 + at, s1 - 0.15))
                continue

            # Timed sequence captions on same shot -> bottom-center or upper-center pill
            nxt_same = next(
                (float(x["at"]) for x in raw_caps[idx_c + 1:]
                 if not re.search(r"1/3|2/3|3/3|Ahora responde|Gozo ", x["text"])),
                s_dur - 0.15,
            )
            is_gozo_karaoke = bn == 6 and sid != "S6.01" and not txt.startswith("Gozo ")
            is_short_title = idx_c == 0 and "\n" not in txt and len(txt) <= 34
            if sid == "S1-01" and is_short_title:
                draw_upper_banner(ov_path, txt, y_top=148)
            elif sid == "S6.01" and is_short_title:
                draw_upper_banner(ov_path, txt, y_top=108)
            elif sid == "S8.01" and is_short_title:
                draw_upper_banner(ov_path, txt, y_top=196)
            elif sid in ("S3.00a", "S3.01", "S5.01", "S5.09", "S7.01", "S9.01", "S9.03", "S9.05", "S9.06") and is_short_title:
                draw_bottom_center_pill(ov_path, txt, title_mode=True)
            else:
                draw_bottom_center_pill(ov_path, txt, karaoke=is_gozo_karaoke)
            res.append((ov_path, s0 + at, min(s0 + nxt_same, s1 - 0.1)))

    return res


def expand_shot_segments(block: dict) -> list[dict]:
    """Expand multi-page shots (e.g. S7.02) into contiguous segments with exact start/end times."""
    segs: list[dict] = []
    for s in block["shots"]:
        mp = s.get("native_pages")
        if mp and len(mp) > 1:
            for j, page in enumerate(mp):
                st = s["start_s"] + float(page["at"])
                en = (s["start_s"] + float(mp[j + 1]["at"])) if j + 1 < len(mp) else s["end_s"]
                segs.append({
                    "id": f"{s['id']}_p{j+1}",
                    "start_s": st,
                    "end_s": en,
                    "motion": s.get("motion", "slow_drift"),
                    "img": page["img"],
                    "img_id": "",
                    "candle": True,
                })
        else:
            src = resolve_local_path(s["img"])
            segs.append({
                "id": s["id"],
                "start_s": float(s["start_s"]),
                "end_s": float(s["end_s"]),
                "motion": s.get("motion", "zoom_in"),
                "img": s["img"],
                "img_id": s.get("img_id", ""),
                "candle": src.name in CANDLE_IMAGES,
            })
    return segs


def render_block(block: dict, day: int, work_dir: Path, cache_dir: Path) -> Path:
    bn = block["n"]
    b_dur = float(block["end_s"]) - float(block["start_s"])
    out_block = work_dir / f"block_{bn:02d}.mp4"
    segs = expand_shot_segments(block)
    n = len(segs)

    # Render or reuse segment clips concurrently (max 4 workers)
    seg_clips: list[Path | None] = [None] * n
    jobs = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i, seg in enumerate(segs):
            seg_dur = seg["end_s"] - seg["start_s"]
            clip_dur = seg_dur + (TRANSITION_S if i < n - 1 else 0.0)
            if seg["id"] == "S2.01":
                key = hashlib.md5(f"counter:{clip_dur:.3f}".encode()).hexdigest()[:12]
                dst = cache_dir / f"counter_{key}.mp4"
                jobs.append((i, pool.submit(build_counter_clip, dst, clip_dur)))
            elif (vid_ov := resolve_cover_video(day, seg["id"]) or resolve_video_override(seg.get("img_id", ""), seg.get("img", ""))) is not None:
                mtime = int(vid_ov.stat().st_mtime)
                sig = f"vid|{vid_ov}|{mtime}|{clip_dur:.3f}"
                key = hashlib.md5(sig.encode()).hexdigest()[:12]
                dst = cache_dir / f"{vid_ov.stem}_vid_{key}.mp4"
                jobs.append((i, pool.submit(build_video_clip, vid_ov, dst, clip_dur)))
            else:
                src_img = resolve_local_path(seg["img"])
                mtime = int(src_img.stat().st_mtime)
                sig = f"{src_img}|{mtime}|{seg['motion']}|{clip_dur:.3f}|{seg['candle']}"
                key = hashlib.md5(sig.encode()).hexdigest()[:12]
                dst = cache_dir / f"{src_img.stem}_{seg['motion']}_{key}.mp4"
                jobs.append((i, pool.submit(build_cached_clip, src_img, dst, seg["motion"], clip_dur, seg["candle"])))
        for i, fut in jobs:
            seg_clips[i] = fut.result()

    clip_paths = [p for p in seg_clips if p is not None]
    overlays = collect_block_overlays(block, day, work_dir / "overlays")

    # Group overlays that use identical visual slot+text? Actually group by exact png filename hash or reuse identical PNGs
    # Even simpler: deduplicate identical overlay images by content hash and merge their enable expressions!
    unique_ovs: list[tuple[Path, list[tuple[float, float]]]] = []
    by_hash: dict[str, int] = {}
    for ov_path, st, en in overlays:
        h = hashlib.md5(ov_path.read_bytes()).hexdigest()
        if h in by_hash:
            unique_ovs[by_hash[h]][1].append((st, en))
        else:
            by_hash[h] = len(unique_ovs)
            unique_ovs.append((ov_path, [(st, en)]))

    # Assemble block video with xfade transitions + boundary fades + overlays
    inputs: list[str] = []
    for cp in clip_paths:
        inputs += ["-i", str(cp)]
    for ov_path, _ in unique_ovs:
        inputs += ["-i", str(ov_path)]

    fg: list[str] = []
    for i in range(n):
        fg.append(f"[{i}:v]settb=AVTB,fps={FPS},format=yuv420p[s{i}]")

    cur = "s0"
    offset = 0.0
    for i in range(n - 1):
        offset += segs[i]["end_s"] - segs[i]["start_s"]
        nxt_id = segs[i + 1]["id"]
        trans = "fade" if nxt_id in {"S1-06", "S1-10", "S4.02", "S5.09", "S8.03"} else "dissolve"
        nxt_lbl = f"xf{i}"
        fg.append(f"[{cur}][s{i+1}]xfade=transition={trans}:duration={TRANSITION_S:.2f}:offset={offset:.3f}[{nxt_lbl}]")
        cur = nxt_lbl

    fade_out_st = max(b_dur - BLOCK_FADE_S, 0.0)
    fg.append(f"[{cur}]fade=t=in:st=0:d={BLOCK_FADE_S:.2f},fade=t=out:st={fade_out_st:.2f}:d={BLOCK_FADE_S:.2f}[vf0]")
    v_lbl = "vf0"
    for j, (_, spans) in enumerate(unique_ovs):
        next_v = f"vf{j+1}"
        expr = "+".join(f"between(t,{st:.2f},{en:.2f})" for st, en in spans)
        fg.append(f"[{v_lbl}][{n+j}:v]overlay=0:0:enable='{expr}'[{next_v}]")
        v_lbl = next_v

    fc_file = work_dir / f"filter_b{bn:02d}.txt"
    fc_file.write_text(";".join(fg), encoding="utf-8")

    cmd = [
        "ffmpeg", "-y", *inputs, "-an",
        "-filter_complex_script", str(fc_file),
        "-map", f"[{v_lbl}]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-video_track_timescale", "30000",
        "-t", f"{b_dur:.3f}", str(out_block),
    ]
    print(f"Compositing Block {bn} ({block['name']}, {b_dur:.1f}s, {n} segments, {len(overlays)} overlays)...", flush=True)
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return out_block


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


DAY_SPECIFIC_NARRATION_IDS = {"S1-06", "S3.00c", "S4.01", "S9.05"}


GOZO_IDS = {f"S6.{n:02d}" for n in range(3, 26, 2)}
ESTRIBILLO_IDS = {f"S6.{n:02d}" for n in range(4, 27, 2)}
CONSIDERACION_IDS = {"S4.02", "S4.04", "S4.05"}


def collect_narration_clips(blocks: list[dict], day: int) -> list[dict]:
    """Find available narration MP3s (dia_N first, then common) and check the fit rule.

    For day-specific spoken cues (S1-06, S4.01, S9.05), common/ holds Day 2's
    audio so other days must NOT fall back to common/ and speak the wrong day.
    """
    clips: list[dict] = []
    missing = 0
    for b in blocks:
        b_end = float(b["end_s"])
        block_narrs: list[dict] = []
        for s in b["shots"]:
            if not s.get("speaker"):
                continue
            sid = s["id"]
            # Gozo readings are the "lector" line of each Gozo shot (recorded for all 9 days, see reading_plan.json "gozos").
            kind = "lector" if (sid in GOZO_IDS or sid in CONSIDERACION_IDS) else "narracion"
            narr_caps = [
                cap for cap in s.get("captions", [])
                if cap.get("kind") == kind and cap.get("text", "").strip()
            ][: 1 if sid in GOZO_IDS else None]
            multi = len(narr_caps) > 1
            for idx, cap in enumerate(narr_caps, start=1):
                stem = f"{sid}_{idx}" if multi else sid
                t_abs = float(s["start_s"]) + float(cap.get("at", 0.0))
                day_p = ROOT / "assets" / f"dia_{day}" / "narration" / f"{stem}.mp3"
                com_p = ROOT / "assets" / "common" / "narration" / f"{stem}.mp3"
                allow_common = (day == 2) or (stem not in DAY_SPECIFIC_NARRATION_IDS and sid not in CONSIDERACION_IDS)
                src = day_p if day_p.is_file() else (com_p if (allow_common and com_p.is_file()) else None)
                if src is None:
                    missing += 1
                    continue
                block_narrs.append({
                    "id": stem,
                    "path": src,
                    "t_abs": t_abs,
                    "dur": ffprobe_duration(src),
                    "block_end_s": b_end,
                })
        block_narrs.sort(key=lambda c: c["t_abs"])
        for i, c in enumerate(block_narrs):
            limit = block_narrs[i + 1]["t_abs"] if i + 1 < len(block_narrs) else c["block_end_s"]
            max_end = limit - 0.3
            end_s = c["t_abs"] + c["dur"]
            if end_s > max_end:
                print(
                    f"WARN narration overflow: {c['id']} ({c['path'].relative_to(ROOT)}) "
                    f"ends at {end_s:.2f}s > limit {max_end:.2f}s (margin {max_end - end_s:+.2f}s)",
                    flush=True,
                )
            clips.append(c)
    if missing:
        print(f"INFO narration: {len(clips)} clip(s) found, {missing} shot(s) without MP3 yet (skipped).", flush=True)
    elif clips:
        print(f"INFO narration: {len(clips)} clip(s) found.", flush=True)
    return clips


def build_narration_stem(clips: list[dict], total_s: float, narr_dir: Path) -> Path:
    """Pre-normalize each narration clip to -14 LUFS and assemble the full-length voice stem."""
    narr_dir.mkdir(parents=True, exist_ok=True)
    norm_paths: list[Path] = []
    for c in clips:
        src = c["path"]
        sig = f"{src}|{int(src.stat().st_mtime)}|{src.stat().st_size}|ln14s"
        key = hashlib.md5(sig.encode()).hexdigest()[:12]
        dst = narr_dir / f"{c['id']}_{key}.wav"
        if not dst.is_file():
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", str(src),
                    "-af", "aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
                    str(dst),
                ],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            )
        norm_paths.append(dst)

    inputs: list[str] = []
    fg: list[str] = []
    labels: list[str] = []
    for i, (c, p) in enumerate(zip(clips, norm_paths)):
        inputs += ["-i", str(p)]
        ms = int(round(c["t_abs"] * 1000))
        lbl = f"n{i}"
        fg.append(f"[{i}:a]adelay={ms}|{ms}[{lbl}]")
        labels.append(f"[{lbl}]")

    if len(labels) == 1:
        fg.append(f"{labels[0]}apad=whole_dur={total_s:.3f},atrim=0:{total_s:.3f},asetpts=PTS-STARTPTS[vout]")
    else:
        joined = "".join(labels)
        fg.append(
            f"{joined}amix=inputs={len(labels)}:normalize=0:duration=longest:dropout_transition=0,"
            f"apad=whole_dur={total_s:.3f},atrim=0:{total_s:.3f},asetpts=PTS-STARTPTS[vout]"
        )

    fc_file = narr_dir / "voice_stem.filter.txt"
    fc_file.write_text(";".join(fg), encoding="utf-8")
    voice_stem = narr_dir / "voice_stem.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", *inputs,
            "-filter_complex_script", str(fc_file),
            "-map", "[vout]",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
            str(voice_stem),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    return voice_stem


def estribillo_starts(blocks: list[dict], clips: list[dict]) -> list[float]:
    """Start each refrain 0.6s after that gozo's reading ends, not at the shot boundary.

    The estribillo shot begins while the verse is still being read (up to a few seconds).
    Starting on the shot makes the song talk over the reader.
    """
    narr_end = {
        c["id"]: c["t_abs"] + c["dur"]
        for c in clips
        if c["id"] in GOZO_IDS
    }
    starts: list[float] = []
    for block in blocks:
        shots = block["shots"]
        for i, shot in enumerate(shots):
            if shot["id"] not in ESTRIBILLO_IDS:
                continue
            prev_id = shots[i - 1]["id"] if i else ""
            if prev_id in narr_end:
                starts.append(narr_end[prev_id] + 0.6)
            else:
                starts.append(float(shot["start_s"]))
    return starts


def overlay_estribillo(
    voice_stem: Path,
    song: Path,
    starts: list[float],
    total_s: float,
    narr_dir: Path,
) -> Path:
    """Play the full refrain song at each start, and lower it while someone is reading.

    The file is not trimmed: it runs to its own ending. A light sidechain keeps the
    next gozo intelligible when the 23s song spills past the gap between readings.
    """
    clip = narr_dir / "estribillo_clip.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(song),
            "-af", "aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=7,afade=t=in:st=0:d=0.2",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
            str(clip),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    song_dur = ffprobe_duration(clip)

    inputs = ["-i", str(voice_stem), "-i", str(clip)]
    fg = ["[0:a]asplit=2[voice][sc]"]
    labels = []
    for i, start in enumerate(starts):
        ms = int(round(start * 1000))
        lbl = f"e{i}"
        fg.append(f"[1:a]adelay={ms}|{ms}[{lbl}]")
        labels.append(f"[{lbl}]")
    joined = "".join(labels)
    fg.append(
        f"{joined}amix=inputs={len(labels)}:normalize=0:duration=longest:dropout_transition=0[songs]"
    )
    fg.append(
        "[songs][sc]sidechaincompress=threshold=0.03:ratio=2.5:attack=30:release=500[songduck]"
    )
    fg.append(
        f"[voice][songduck]amix=inputs=2:normalize=0:duration=first:dropout_transition=0,"
        f"apad=whole_dur={total_s:.3f},atrim=0:{total_s:.3f},asetpts=PTS-STARTPTS[vout]"
    )
    fc_file = narr_dir / "estribillo.filter.txt"
    fc_file.write_text(";".join(fg), encoding="utf-8")
    mixed = narr_dir / "voice_with_estribillo.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", *inputs,
            "-filter_complex_script", str(fc_file),
            "-map", "[vout]",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
            str(mixed),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    print(
        f"INFO estribillo: {len(starts)} full play(s) of {song.name} ({song_dur:.1f}s), "
        f"first start {starts[0]:.1f}s.",
        flush=True,
    )
    return mixed


def _bed_window_gain(t0: float, t1: float, xf: float, active: bool) -> str:
    """ffmpeg volume expr: 1 inside [t0,t1] with xf ramps, else 0 (or inverse if not active)."""
    if t1 <= t0:
        return "1" if not active else "0"
    xf = min(xf, max((t1 - t0) / 4.0, 0.3))
    mid0, mid1 = t0 + xf, t1 - xf
    if active:
        return (
            f"if(between(t,{t0:.3f},{t1:.3f}),"
            f"if(between(t,{t0:.3f},{mid0:.3f}),(t-{t0:.3f})/{xf:.3f},"
            f"if(between(t,{mid1:.3f},{t1:.3f}),({t1:.3f}-t)/{xf:.3f},1)),0)"
        )
    # Default bed: full outside windows, ramps down inside
    return (
        f"if(between(t,{mid0:.3f},{mid1:.3f}),0,"
        f"if(between(t,{t0:.3f},{mid0:.3f}),({mid0:.3f}-t)/{xf:.3f},"
        f"if(between(t,{mid1:.3f},{t1:.3f}),(t-{mid1:.3f})/{xf:.3f},1)))"
    )


def build_timeline_bed(
    bed_default: Path,
    bed_gozos: Path | None,
    gozo_start: float,
    gozo_end: float,
    total_s: float,
    narr_dir: Path,
    crossfade_s: float = 1.5,
    bed_cierre: Path | None = None,
    cierre_start: float = 0.0,
    cierre_end: float = 0.0,
    bed_alt: Path | None = None,
) -> Path:
    """Full-length bed: alternating recogimiento tracks (default + alt), optional gozos (looped) and cierre (once)."""
    narr_dir.mkdir(parents=True, exist_ok=True)
    if bed_alt and bed_alt.is_file() and bed_alt.resolve() != bed_default.resolve():
        alt_wav = narr_dir / "recogimiento_alt.wav"
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(bed_default),
                "-i", str(bed_alt),
                "-filter_complex",
                "[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[a0];"
                "[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[a1];"
                "[a0][a1]acrossfade=d=2.0:c1=tri:c2=tri[out]",
                "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(alt_wav),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        bed_default = alt_wav
    out = narr_dir / "timeline_bed.wav"
    use_gozos = bool(bed_gozos and bed_gozos.is_file() and gozo_end > gozo_start)
    use_cierre = bool(bed_cierre and bed_cierre.is_file() and cierre_end > cierre_start)

    if not use_gozos and not use_cierre:
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-stream_loop", "-1", "-i", str(bed_default),
                "-t", f"{total_s:.3f}",
                "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        return out

    g0 = max(gozo_start, 0.0) if use_gozos else 0.0
    g1 = min(gozo_end, total_s) if use_gozos else 0.0
    c0 = max(cierre_start, 0.0) if use_cierre else 0.0
    c1 = min(cierre_end, total_s) if use_cierre else 0.0
    xf = crossfade_s

    # Default dips under any active specialty window.
    if use_gozos and use_cierre:
        def_expr = (
            f"min({_bed_window_gain(g0, g1, xf, active=False)},"
            f"{_bed_window_gain(c0, c1, xf, active=False)})"
        )
    elif use_gozos:
        def_expr = _bed_window_gain(g0, g1, xf, active=False)
    else:
        def_expr = _bed_window_gain(c0, c1, xf, active=False)

    inputs: list[str] = ["-stream_loop", "-1", "-i", str(bed_default)]
    labels = ["[def]"]
    fc_parts = [
        f"[0:a]atrim=0:{total_s:.3f},asetpts=PTS-STARTPTS,"
        f"volume='{def_expr}':eval=frame[def]"
    ]
    idx = 1
    notes: list[str] = []

    if use_gozos:
        assert bed_gozos is not None
        inputs += ["-stream_loop", "-1", "-i", str(bed_gozos)]
        goz_expr = _bed_window_gain(g0, g1, xf, active=True)
        fc_parts.append(
            f"[{idx}:a]atrim=0:{total_s:.3f},asetpts=PTS-STARTPTS,"
            f"volume='{goz_expr}':eval=frame[goz]"
        )
        labels.append("[goz]")
        notes.append(f"gozos {bed_gozos.name} {g0:.1f}-{g1:.1f}s")
        idx += 1

    if use_cierre:
        assert bed_cierre is not None
        # Play once from block start (no loop): delay then pad/trim to full length.
        delay_ms = int(round(c0 * 1000))
        fade_out_st = max(c1 - c0 - 3.0, 1.0)
        inputs += ["-i", str(bed_cierre)]
        cie_gate = _bed_window_gain(c0, c1, xf, active=True)
        fc_parts.append(
            f"[{idx}:a]aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"adelay={delay_ms}|{delay_ms},"
            f"apad,atrim=0:{total_s:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st={c0:.3f}:d={min(xf, 1.5):.3f},"
            f"afade=t=out:st={c0 + fade_out_st:.3f}:d=3.0,"
            f"volume='{cie_gate}':eval=frame[cie]"
        )
        labels.append("[cie]")
        notes.append(f"cierre {bed_cierre.name} once @ {c0:.1f}-{c1:.1f}s")
        idx += 1

    n = len(labels)
    mix_in = "".join(labels)
    fc_parts.append(
        f"{mix_in}amix=inputs={n}:duration=first:normalize=0:dropout_transition=0[out]"
    )
    fc = ";".join(fc_parts)
    fc_file = narr_dir / "timeline_bed.filter.txt"
    fc_file.write_text(fc, encoding="utf-8")
    subprocess.run(
        [
            "ffmpeg", "-y",
            *inputs,
            "-filter_complex_script", str(fc_file),
            "-map", "[out]", "-t", f"{total_s:.3f}",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    print(
        f"INFO timeline bed: {'; '.join(notes)}; else {bed_default.name} "
        f"(crossfade {xf:.1f}s).",
        flush=True,
    )
    return out


def build_ducked_mix(
    voice_stem: Path,
    bed_path: Path,
    total_s: float,
    narr_dir: Path,
    bed_vol_db: float = -12.0,
    sc_threshold: float = 0.02,
    sc_ratio: float = 8.0,
    loop_bed: bool = True,
) -> tuple[Path, Path]:
    """Build ducked bed WAV (for QA) and final voice+bed mixed WAV."""
    fade_out_a = max(total_s - 3.0, 0.0)
    ducked_wav = narr_dir / "bed_ducked.wav"
    mixed_wav = narr_dir / "mixed_audio.wav"
    fc = (
        f"[0:a]atrim=0:{total_s:.3f},asetpts=PTS-STARTPTS,asplit=2[v][sc];"
        f"[1:a]atrim=0:{total_s:.3f},asetpts=PTS-STARTPTS,"
        f"volume={bed_vol_db:.1f}dB,afade=t=in:st=0:d=2.0,afade=t=out:st={fade_out_a:.2f}:d=3.0[bg];"
        f"[bg][sc]sidechaincompress=threshold={sc_threshold}:ratio={sc_ratio}:attack=40:release=350[ducked_raw];"
        f"[ducked_raw]asplit=2[ducked_out][ducked_mix];"
        f"[v][ducked_mix]amix=inputs=2:duration=first:normalize=0:dropout_transition=2,"
        f"alimiter=limit=0.841:level=disabled[mixout]"
    )
    fc_file = narr_dir / "mix.filter.txt"
    fc_file.write_text(fc, encoding="utf-8")
    bed_input: list[str] = ["-stream_loop", "-1", "-i", str(bed_path)] if loop_bed else ["-i", str(bed_path)]
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(voice_stem),
            *bed_input,
            "-filter_complex_script", str(fc_file),
            "-map", "[ducked_out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(ducked_wav),
            "-map", "[mixout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(mixed_wav),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    return ducked_wav, mixed_wav


def resolve_recogimiento_bed(day: int) -> Path:
    """Alternate recogimiento A/B by day so consecutive days are not identical.

    Odd days → bed_recogimiento.mp3 (A). Even days → bed_recogimiento_b.mp3 when present.
    """
    primary = ROOT / "assets" / "common" / "bed_recogimiento.mp3"
    if day % 2 == 0:
        alt = ROOT / "assets" / "common" / "bed_recogimiento_b.mp3"
        if alt.is_file():
            return alt
    return primary


def resolve_cierre_bed(day: int) -> Path:
    """Daily outro_cierre; Día 9 uses the combined novena finale when present."""
    if day == 9:
        finale = ROOT / "assets" / "common" / "outro_novena_finale.mp3"
        if finale.is_file():
            return finale
    daily = ROOT / "assets" / "common" / "outro_cierre.mp3"
    return daily


def write_ffmetadata(blocks: list[dict], day: int, path: Path) -> Path:
    lines = [";FFMETADATA1", f"title=Novena de Aguinaldos - Día {day}"]
    for b in blocks:
        st_ms = int(round(b["start_s"] * 1000))
        en_ms = int(round(b["end_s"] * 1000))
        lines += [
            "[CHAPTER]",
            "TIMEBASE=1/1000",
            f"START={st_ms}",
            f"END={en_ms}",
            f"title=Bloque {b['n']}: {b['name']}",
        ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=int, default=1)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--only-blocks", nargs="*", type=int, default=[])
    args = parser.parse_args()

    day_data = json.loads((ROOT / "days" / f"day_{args.day:02d}.json").read_text(encoding="utf-8"))
    values = {
        "day": str(args.day),
        "day_title": day_data["title"],
        "enunciado": day_data["enunciado"],
        "resumen": day_data["resumen_una_frase"],
        "enunciado_narracion": day_data["enunciado_narration_es"],
    }
    blocks = load_blocks(values, args.day)
    total_s = float(blocks[-1]["end_s"])

    work_dir = ROOT / "output" / f".work_dia_{args.day}"
    cache_dir = work_dir / "cache"
    work_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    only_blocks = set(args.only_blocks)
    block_files: list[Path] = []
    for b in blocks:
        cached_block = work_dir / f"block_{b['n']:02d}.mp4"
        if only_blocks and b["n"] not in only_blocks and cached_block.is_file():
            print(f"Reusing Block {b['n']} ({b['name']}) -> {cached_block.name}", flush=True)
            block_files.append(cached_block)
        else:
            block_files.append(render_block(b, args.day, work_dir, cache_dir))

    concat_list = work_dir / "blocks_concat.txt"
    concat_list.write_text("".join(f"file '{p}'\n" for p in block_files), encoding="utf-8")

    meta_file = write_ffmetadata(blocks, args.day, work_dir / "chapters.txt")
    bed_path = resolve_recogimiento_bed(args.day)
    if not bed_path.is_file():
        print(f"Missing ambient music bed: {bed_path}", file=sys.stderr)
        return 1
    print(f"INFO recogimiento bed: {bed_path.name} (day {args.day})", flush=True)
    bed_gozos_path = ROOT / "assets" / "common" / "bed_gozos.mp3"
    bed_cierre_path = resolve_cierre_bed(args.day)
    gozo_block = next((b for b in blocks if int(b["n"]) == 6), None)
    cierre_block = next((b for b in blocks if int(b["n"]) == 9), None)

    out_path = args.out or (ROOT / "output" / f"dia_{args.day}_final.mp4")
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fade_out_a = max(total_s - 3.0, 0.0)
    clips = collect_narration_clips(blocks, args.day)
    if clips:
        narr_dir = work_dir / "narr"
        print(f"Building narration stem ({len(clips)} clips) and ducked mix...", flush=True)
        voice_stem = build_narration_stem(clips, total_s, narr_dir)
        estribillo = ROOT / "assets" / "common" / "gozos_estribillo.mp3"
        starts = estribillo_starts(blocks, clips)
        if estribillo.is_file() and starts:
            voice_stem = overlay_estribillo(voice_stem, estribillo, starts, total_s, narr_dir)
        bed_alt_name = "bed_recogimiento_b.mp3" if bed_path.name == "bed_recogimiento.mp3" else "bed_recogimiento.mp3"
        bed_alt_path = ROOT / "assets" / "common" / bed_alt_name
        timeline_bed = build_timeline_bed(
            bed_path,
            bed_gozos_path if bed_gozos_path.is_file() else None,
            float(gozo_block["start_s"]) if gozo_block else 0.0,
            float(gozo_block["end_s"]) if gozo_block else 0.0,
            total_s,
            narr_dir,
            bed_cierre=bed_cierre_path if bed_cierre_path.is_file() else None,
            cierre_start=float(cierre_block["start_s"]) if cierre_block else 0.0,
            cierre_end=float(cierre_block["end_s"]) if cierre_block else 0.0,
            bed_alt=bed_alt_path if bed_alt_path.is_file() else None,
        )
        _, mixed_wav = build_ducked_mix(
            voice_stem, timeline_bed, total_s, narr_dir, loop_bed=False,
        )
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", str(concat_list),
            "-i", str(mixed_wav),
            "-i", str(meta_file),
            "-map", "0:v", "-map", "1:a", "-map_metadata", "2",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", "-t", f"{total_s:.3f}", str(out_path),
        ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", str(concat_list),
            "-stream_loop", "-1", "-i", str(bed_path),
            "-i", str(meta_file),
            "-map", "0:v", "-map", "1:a", "-map_metadata", "2",
            "-c:v", "copy",
            "-af", f"atrim=0:{total_s:.3f},asetpts=PTS-STARTPTS,volume=-15dB,afade=t=in:st=0:d=2.0,afade=t=out:st={fade_out_a:.2f}:d=3.0",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", "-t", f"{total_s:.3f}", str(out_path),
        ]
    print(f"Muxing full Day {args.day} master ({total_s:.1f}s) -> {out_path}...", flush=True)
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    print(f"DONE: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
