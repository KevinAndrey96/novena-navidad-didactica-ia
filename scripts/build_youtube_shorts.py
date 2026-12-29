#!/usr/bin/env python3
"""Build vertical 9:16 (1080x1920, 30 fps) YouTube Shorts for Days 1-9.

Uses existing canonical animated clips, family narration, and 0-claim music
(zero credits, 100% visual consistency with the 4K Novena series).

Usage:
  .venv/bin/python scripts/build_youtube_shorts.py --days 1
  .venv/bin/python scripts/build_youtube_shorts.py --days 2,3,4,5,6,7,8,9
  .venv/bin/python scripts/build_youtube_shorts.py             # all 9 days
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DAYS_DIR = ROOT / "days"
ASSETS = ROOT / "assets"
OUT_DIR = ROOT / "output" / "shorts"
PUBLISH_JSON = ASSETS / "youtube" / "shorts_publish.json"
UPLOADED_STATE = ASSETS / "youtube" / "uploaded_state.json"

FONT_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Georgia.ttf"
FONT_ITALIC = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"

W, H = 1080, 1920
FPS = 30

# Shorts UI Safe Zone for text/cards (avoids top bar, right action column, bottom pill)
SAFE_X0 = 72
SAFE_X1 = 910
SAFE_W = SAFE_X1 - SAFE_X0  # 838 px
SAFE_CX = (SAFE_X0 + SAFE_X1) // 2  # 491 px

# Hero window horizontal geometry (centered for cinematic balance)
WIN_W = 1000
WIN_X = (W - WIN_W) // 2  # 40 px
WIN_RADIUS = 28

# Colors (warm candlelit storybook palette matching 4K series)
GOLD = (232, 198, 120, 255)
GOLD_SOFT = (232, 198, 120, 210)
GOLD_BG = (196, 148, 56, 240)
CREAM = (255, 247, 230, 255)
CREAM_DIM = (242, 230, 206, 238)
DARK_INK = (34, 22, 14, 255)
BURGUNDY_BG = (58, 22, 26, 232)
CARD_DARK = (22, 16, 20, 218)
SCRIM_ALPHA = 92
TOP_CX = W // 2  # Top header area (y=250..500) is clear of right-side Shorts buttons

# Evergreen titles (<= 85 chars, zero years, zero AI/GitHub references)
SHORT_TITLES = {
    1: "Novena de Aguinaldos Día 1 | El Verbo Eterno #Shorts",
    2: "Novena de Aguinaldos Día 2 | El Sí de María #Shorts",
    3: "Novena de Aguinaldos Día 3 | El Niño Jesús: Alma y Cuerpo #Shorts",
    4: "Novena de Aguinaldos Día 4 | La Oración del Niño Jesús #Shorts",
    5: "Novena de Aguinaldos Día 5 | La Espera de María #Shorts",
    6: "Novena de Aguinaldos Día 6 | El Censo y Belén #Shorts",
    7: "Novena de Aguinaldos Día 7 | El Viaje a Belén #Shorts",
    8: "Novena de Aguinaldos Día 8 | Sin Posada en Belén #Shorts",
    9: "Novena de Aguinaldos Día 9 | La Noche de Navidad #Shorts",
}

# 9 unique animated musical family Gozos scenes
ACT3_CLIPS = {
    1: ASSETS / "storyboard_video" / "s6" / "S6-13.mp4",
    2: ASSETS / "storyboard_video" / "pages" / "S6-13b.mp4",
    3: ASSETS / "storyboard_video" / "pages" / "S6-13c.mp4",
    4: ASSETS / "storyboard_video" / "pages" / "S6-13d.mp4",
    5: ASSETS / "storyboard_video" / "pages" / "S6-13e.mp4",
    6: ASSETS / "storyboard_video" / "pages" / "S6-13f.mp4",
    7: ASSETS / "storyboard_video" / "pages" / "S6-13g.mp4",
    8: ASSETS / "storyboard_video" / "pages" / "S6-13h.mp4",
    9: ASSETS / "storyboard_video" / "pages" / "S6-13i.mp4",
}

PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLdapk0_TyBXw"
GOZOS_AUDIO = ASSETS / "common" / "gozos_estribillo.mp3"
BED_ODD = ASSETS / "common" / "bed_recogimiento.mp3"
BED_EVEN = ASSETS / "common" / "bed_recogimiento_b.mp3"
ACT3_DUR = 7.8
XFADE_DUR = 0.4


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def wrap_to_width(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
    max_lines: int = 5,
) -> list[str]:
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    cur = words[0]
    for w in words[1:]:
        trial = f"{cur} {w}"
        bbox = draw.textbbox((0, 0), trial, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    if len(lines) > max_lines:
        return lines[:max_lines]
    return lines


def fit_text_block(
    draw: ImageDraw.ImageDraw,
    text: str,
    font_path: str,
    start_size: int,
    min_size: int,
    max_width: int,
    max_height: int,
    line_gap: int = 10,
    max_lines: int = 6,
) -> tuple[ImageFont.FreeTypeFont, list[str], int]:
    for size in range(start_size, min_size - 1, -2):
        font = load_font(font_path, size)
        lines = wrap_to_width(draw, text, font, max_width, max_lines=99)
        if len(lines) > max_lines:
            continue
        total_h = 0
        for i, ln in enumerate(lines):
            bb = draw.textbbox((0, 0), ln, font=font)
            total_h += (bb[3] - bb[1]) + (line_gap if i < len(lines) - 1 else 0)
        if total_h <= max_height:
            return font, lines, total_h
    font = load_font(font_path, min_size)
    lines = wrap_to_width(draw, text, font, max_width, max_lines=max_lines)
    total_h = sum(
        (draw.textbbox((0, 0), ln, font=font)[3] - draw.textbbox((0, 0), ln, font=font)[1])
        for ln in lines
    ) + line_gap * max(0, len(lines) - 1)
    return font, lines, total_h


def draw_centered_lines(
    draw: ImageDraw.ImageDraw,
    lines: list[str],
    font: ImageFont.FreeTypeFont,
    cx: int,
    top_y: int,
    fill: tuple[int, int, int, int],
    line_gap: int = 10,
    shadow: bool = True,
) -> int:
    y = top_y
    for i, ln in enumerate(lines):
        bb = draw.textbbox((0, 0), ln, font=font)
        tw = bb[2] - bb[0]
        th = bb[3] - bb[1]
        x = cx - tw // 2 - bb[0]
        ty = y - bb[1]
        if shadow:
            draw.text((x + 2, ty + 3), ln, font=font, fill=(0, 0, 0, 170))
        draw.text((x, ty), ln, font=font, fill=fill)
        y += th + (line_gap if i < len(lines) - 1 else 0)
    return y


def draw_pill(
    draw: ImageDraw.ImageDraw,
    text: str,
    cx: int,
    top_y: int,
    font_size: int = 24,
    bg: tuple[int, int, int, int] = GOLD_BG,
    fg: tuple[int, int, int, int] = DARK_INK,
    border: tuple[int, int, int, int] | None = (255, 240, 195, 230),
    pad_x: int = 30,
    pad_y: int = 11,
) -> int:
    font = load_font(FONT_BOLD, font_size)
    bb = draw.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    pw = tw + pad_x * 2
    ph = th + pad_y * 2
    x0 = cx - pw // 2
    draw.rounded_rectangle(
        [x0, top_y, x0 + pw, top_y + ph],
        radius=ph // 2,
        fill=bg,
        outline=border,
        width=2 if border else 0,
    )
    tx = cx - tw // 2 - bb[0]
    ty = top_y + pad_y - bb[1]
    draw.text((tx, ty), text, font=font, fill=fg)
    return top_y + ph


def make_base_overlay(win_y: int, win_h: int) -> Image.Image:
    """Create RGBA scrim overlay with transparent rounded cutout + crisp gold frame."""
    img = Image.new("RGBA", (W, H), (14, 10, 14, SCRIM_ALPHA))
    # Subtle darker gradient at very top and very bottom for crisp typography
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(0, 480):
        a = int(120 * (1 - y / 480))
        gd.line([(0, y), (W, y)], fill=(12, 8, 12, a))
    for y in range(1180, H):
        t = (y - 1180) / (H - 1180)
        a = int(145 * t)
        gd.line([(0, y), (W, y)], fill=(12, 8, 12, a))
    img = Image.alpha_composite(img, grad)

    # Punch transparent rounded hole for the sharp foreground hero window
    mask = Image.new("L", (W, H), 255)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle(
        [WIN_X, win_y, WIN_X + WIN_W, win_y + win_h],
        radius=WIN_RADIUS,
        fill=0,
    )
    r, g, b, a = img.split()
    a = Image.composite(a, Image.new("L", (W, H), 0), mask)
    img = Image.merge("RGBA", (r, g, b, a))

    # Crisp outer dark shadow + gold border around hero window
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        [WIN_X - 2, win_y - 2, WIN_X + WIN_W + 2, win_y + win_h + 2],
        radius=WIN_RADIUS + 2,
        outline=(10, 6, 8, 185),
        width=6,
    )
    d.rounded_rectangle(
        [WIN_X, win_y, WIN_X + WIN_W, win_y + win_h],
        radius=WIN_RADIUS,
        outline=GOLD,
        width=4,
    )
    return img


def render_act1_overlay(out_path: Path, day: int, data: dict) -> tuple[int, int]:
    win_y, win_h = 545, 650
    img = make_base_overlay(win_y, win_h)
    d = ImageDraw.Draw(img)

    # Top header centered over hero window (y=250..520 is clear of Shorts side icons)
    pill_bottom = draw_pill(d, f"DÍA {day}  •  NOVENA DE AGUINALDOS", TOP_CX, 256, font_size=23)

    title_font, title_lines, title_h = fit_text_block(
        d, data["title"], FONT_BOLD, start_size=44, min_size=30,
        max_width=900, max_height=130, line_gap=10, max_lines=3,
    )
    # Avoid single-word orphan on 2-line wrap by balancing manually when appropriate
    if len(title_lines) == 2 and len(title_lines[1].split()) == 1:
        words = data["title"].split()
        mid = max(1, len(words) // 2)
        title_lines = [" ".join(words[:mid]), " ".join(words[mid:])]
    ty = pill_bottom + 26
    ty_end = draw_centered_lines(d, title_lines, title_font, TOP_CX, ty, CREAM, line_gap=10)

    ca = data["church_anchor"]
    church_label = f"{ca['name']}  •  {ca['city']}"
    ch_font, ch_lines, _ = fit_text_block(
        d, church_label, FONT_ITALIC, start_size=27, min_size=21,
        max_width=900, max_height=60, line_gap=6, max_lines=2,
    )
    draw_centered_lines(d, ch_lines, ch_font, TOP_CX, ty_end + 14, GOLD, line_gap=6)

    # Bottom summary card inside safe zone (x=72..910, y=1235..1450)
    card_top, card_bot = 1235, 1450
    d.rounded_rectangle(
        [SAFE_X0, card_top, SAFE_X1, card_bot],
        radius=24, fill=CARD_DARK, outline=GOLD_SOFT, width=2,
    )
    sum_text = data["resumen_una_frase"]
    sf, slines, sh = fit_text_block(
        d, sum_text, FONT_REG, start_size=31, min_size=23,
        max_width=SAFE_W - 64, max_height=(card_bot - card_top) - 44, line_gap=10, max_lines=4,
    )
    draw_centered_lines(d, slines, sf, SAFE_CX, card_top + ((card_bot - card_top) - sh) // 2, CREAM_DIM, line_gap=10, shadow=False)

    img.save(out_path)
    return win_y, win_h


def render_act2_overlay(out_path: Path, day: int, data: dict) -> tuple[int, int]:
    win_y, win_h = 425, 625
    img = make_base_overlay(win_y, win_h)
    d = ImageDraw.Draw(img)

    # Top header centered over hero window
    pill_bottom = draw_pill(d, f"DÍA {day}  •  PARA REFLEXIONAR EN FAMILIA", TOP_CX, 272, font_size=22)
    sub_font = load_font(FONT_ITALIC, 28)
    draw_centered_lines(
        d, ["Una pregunta para conversar hoy"], sub_font, TOP_CX, pill_bottom + 20, GOLD, shadow=True
    )

    # Warm burgundy/gold reflection card inside safe zone (x=72..910, y=1092..1455)
    card_top, card_bot = 1092, 1455
    d.rounded_rectangle(
        [SAFE_X0, card_top, SAFE_X1, card_bot],
        radius=26, fill=BURGUNDY_BG, outline=GOLD, width=3,
    )
    # Small gold decorative divider bar near top of card
    d.rounded_rectangle([SAFE_CX - 54, card_top + 28, SAFE_CX + 54, card_top + 33], radius=3, fill=GOLD)

    q_text = f"«{data['family_question']}»"
    qf, qlines, qh = fit_text_block(
        d, q_text, FONT_REG, start_size=34, min_size=24,
        max_width=SAFE_W - 76, max_height=(card_bot - card_top) - 96, line_gap=13, max_lines=6,
    )
    inner_top = card_top + 54
    inner_h = (card_bot - 30) - inner_top
    draw_centered_lines(d, qlines, qf, SAFE_CX, inner_top + (inner_h - qh) // 2, CREAM, line_gap=13, shadow=False)

    img.save(out_path)
    return win_y, win_h


def render_act3_overlay(out_path: Path, day: int, data: dict) -> tuple[int, int]:
    win_y, win_h = 505, 640
    img = make_base_overlay(win_y, win_h)
    d = ImageDraw.Draw(img)

    # Top header centered over hero window
    pill_bottom = draw_pill(d, "GOZOS TRADICIONALES", TOP_CX, 255, font_size=23)
    lyric_lines = ["¡Ven, ven, ven!", "Ven a nuestras almas, Jesús"]
    lf = load_font(FONT_BOLD, 42)
    draw_centered_lines(d, lyric_lines, lf, TOP_CX, pill_bottom + 26, CREAM, line_gap=10)

    # High-contrast CTA card strictly inside safe zone (x=72..910, y=1195..1455)
    card_top, card_bot = 1195, 1455
    d.rounded_rectangle(
        [SAFE_X0, card_top, SAFE_X1, card_bot],
        radius=26, fill=CARD_DARK, outline=GOLD, width=3,
    )
    # Gold inner accent top pill
    cta_pill_b = draw_pill(
        d, f"NOVENA COMPLETA  •  DÍA {day}", SAFE_CX, card_top + 24,
        font_size=20, bg=(232, 198, 120, 40), fg=GOLD, border=GOLD_SOFT, pad_x=22, pad_y=7,
    )
    f1 = load_font(FONT_BOLD, 38)
    l1_end = draw_centered_lines(
        d, [f"Reza el Día {day} completo en 4K"], f1, SAFE_CX, cta_pill_b + 18, CREAM, shadow=False
    )
    f2 = load_font(FONT_REG, 25)
    l2_end = draw_centered_lines(
        d, ["Con voz familiar o solo música (Latín)"],
        f2, SAFE_CX, l1_end + 14, GOLD, line_gap=8, shadow=False,
    )
    # Bottom line with crisp vector downward arrow (no emoji/glyph tofu)
    label = "Toca el enlace abajo"
    f3 = load_font(FONT_BOLD, 24)
    bb = d.textbbox((0, 0), label, font=f3)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    arrow_w = 18
    gap = 12
    total_w = tw + gap + arrow_w
    row_x = SAFE_CX - total_w // 2
    row_y = l2_end + 16
    d.text((row_x - bb[0], row_y - bb[1]), label, font=f3, fill=CREAM_DIM)
    # Vector golden downward arrow stem + triangle
    ax = row_x + tw + gap + arrow_w // 2
    ay_top = row_y + 2
    ay_bot = row_y + th + 2
    d.line([(ax, ay_top), (ax, ay_bot - 7)], fill=GOLD, width=4)
    d.polygon([(ax - 8, ay_bot - 9), (ax + 8, ay_bot - 9), (ax, ay_bot + 1)], fill=GOLD)

    img.save(out_path)
    return win_y, win_h


def build_act_video(
    src_video: Path,
    overlay_png: Path,
    out_mp4: Path,
    duration: float,
    win_y: int,
    win_h: int,
    gentle_pan: bool = False,
) -> None:
    """Render one vertical act segment (video-only H.264 1080x1920 30fps)."""
    if gentle_pan:
        # Scale slightly wider than WIN_W so we can pan gently across the family
        fg_scale = f"scale=-2:{win_h}:flags=lanczos"
        fg_crop = f"crop={WIN_W}:{win_h}:x='(iw-{WIN_W})/2+((iw-{WIN_W})/2)*0.45*sin(t*0.75)':y=0"
    else:
        # Scale to cover WIN_W x WIN_H cleanly
        fg_scale = f"scale={WIN_W}:{win_h}:force_original_aspect_ratio=increase:flags=lanczos"
        fg_crop = f"crop={WIN_W}:{win_h}"

    fc = (
        f"[0:v]fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,"
        f"crop={W}:{H},gblur=sigma=24,eq=brightness=-0.16:saturation=1.12[bg];"
        f"[0:v]fps={FPS},{fg_scale},{fg_crop},eq=contrast=1.03:saturation=1.04[fg];"
        f"[bg][fg]overlay={WIN_X}:{win_y}:shortest=1[comp];"
        f"[comp][1:v]overlay=0:0:shortest=1,setsar=1,format=yuv420p[v]"
    )
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-stream_loop", "-1", "-i", str(src_video),
        "-loop", "1", "-i", str(overlay_png),
        "-t", f"{duration:.3f}",
        "-filter_complex", fc,
        "-map", "[v]", "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-r", str(FPS), "-pix_fmt", "yuv420p",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def build_short(day: int, full_video_id: str) -> dict:
    data = json.loads((DAYS_DIR / f"day_{day:02d}.json").read_text(encoding="utf-8"))
    church_id = data["church_anchor"]["id"]
    act1_vid = ASSETS / "common" / "churches" / f"{church_id}.mp4"
    act1_aud = ASSETS / f"dia_{day}" / "narration" / "S1-06.mp3"

    act2_vid = (
        ASSETS / "storyboard_video" / "pages" / "S4-01.mp4"
        if day == 2
        else ASSETS / "storyboard_video" / "pages" / f"D{day}-S4-01.mp4"
    )
    act2_aud = ASSETS / f"dia_{day}" / "narration" / "S4.07_2.mp3"

    act3_vid = ACT3_CLIPS[day]
    bed_aud = BED_ODD if day % 2 == 1 else BED_EVEN

    for p in (act1_vid, act1_aud, act2_vid, act2_aud, act3_vid, bed_aud, GOZOS_AUDIO):
        if not p.is_file():
            raise FileNotFoundError(f"Missing asset for Day {day}: {p}")

    d1_aud = ffprobe_duration(act1_aud)
    d2_aud = ffprobe_duration(act2_aud)
    act1_dur = round(d1_aud + 0.70, 3)
    act2_dur = round(d2_aud + 0.80, 3)
    act3_dur = ACT3_DUR

    # Total duration with two crossfades of XFADE_DUR each
    off1 = round(act1_dur - XFADE_DUR, 3)
    off2 = round(act1_dur + act2_dur - 2 * XFADE_DUR, 3)
    total_dur = round(off2 + act3_dur, 3)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = OUT_DIR / f"short_dia_{day}.mp4"

    with tempfile.TemporaryDirectory(prefix=f"short_d{day}_") as tmp:
        tp = Path(tmp)
        ov1, ov2, ov3 = tp / "ov1.png", tp / "ov2.png", tp / "ov3.png"
        v1, v2, v3 = tp / "v1.mp4", tp / "v2.mp4", tp / "v3.mp4"

        y1, h1 = render_act1_overlay(ov1, day, data)
        y2, h2 = render_act2_overlay(ov2, day, data)
        y3, h3 = render_act3_overlay(ov3, day, data)

        print(f"  [D{day}] Rendering acts ({act1_dur:.1f}s + {act2_dur:.1f}s + {act3_dur:.1f}s -> {total_dur:.2f}s)...", flush=True)
        build_act_video(act1_vid, ov1, v1, act1_dur, y1, h1, gentle_pan=False)
        build_act_video(act2_vid, ov2, v2, act2_dur, y2, h2, gentle_pan=False)
        build_act_video(act3_vid, ov3, v3, act3_dur, y3, h3, gentle_pan=True)

        # Combine video with smooth xfades + fade in/out, and mix audio cleanly
        v_fc = (
            f"[0:v][1:v]xfade=transition=fade:duration={XFADE_DUR}:offset={off1}[v12];"
            f"[v12][2:v]xfade=transition=fade:duration={XFADE_DUR}:offset={off2},"
            f"fade=t=in:st=0:d=0.35,fade=t=out:st={total_dur - 0.55:.3f}:d=0.55,format=yuv420p[vout]"
        )

        # Audio timings (milliseconds for adelay)
        a1_delay = 250
        a2_delay = int((off1 + 0.35) * 1000)
        a3_delay = int(off2 * 1000)
        bed_end = round(off2 + 0.35, 3)

        a_fc = (
            f"[3:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11,"
            f"adelay={a1_delay}|{a1_delay},apad=whole_dur={total_dur:.3f}[s1];"
            f"[4:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11,"
            f"adelay={a2_delay}|{a2_delay},apad=whole_dur={total_dur:.3f}[s2];"
            f"[5:a]atrim=start=2.0:end={2.0 + bed_end:.3f},asetpts=PTS-STARTPTS,"
            f"aresample=48000,volume=0.14,"
            f"afade=t=in:st=0:d=0.5,afade=t=out:st={bed_end - 0.55:.3f}:d=0.55,"
            f"apad=whole_dur={total_dur:.3f}[bed];"
            f"[6:a]atrim=start=0.0:end={act3_dur:.3f},asetpts=PTS-STARTPTS,"
            f"aresample=48000,loudnorm=I=-15:TP=-1.5:LRA=11,"
            f"afade=t=in:st=0:d=0.25,afade=t=out:st={act3_dur - 0.90:.3f}:d=0.90,"
            f"adelay={a3_delay}|{a3_delay},apad=whole_dur={total_dur:.3f}[goz];"
            f"[s1][s2][bed][goz]amix=inputs=4:normalize=0:dropout_transition=0,"
            f"alimiter=limit=0.95[aout]"
        )

        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(v1),
            "-i", str(v2),
            "-i", str(v3),
            "-i", str(act1_aud),
            "-i", str(act2_aud),
            "-i", str(bed_aud),
            "-i", str(GOZOS_AUDIO),
            "-filter_complex", f"{v_fc};{a_fc}",
            "-map", "[vout]", "-map", "[aout]",
            "-t", f"{total_dur:.3f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-r", str(FPS), "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
            "-movflags", "+faststart",
            str(out_mp4),
        ]
        subprocess.run(cmd, check=True)

    real_dur = ffprobe_duration(out_mp4)
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"  [D{day}] OK -> {out_mp4.relative_to(ROOT)} ({real_dur:.2f}s, {size_mb:.1f} MB)", flush=True)

    full_url = f"https://youtu.be/{full_video_id}"
    description = (
        f"{data['resumen_una_frase']}\n\n"
        f"Para reflexionar en familia:\n"
        f"«{data['family_question']}»\n\n"
        f"▶ Reza el Día {day} completo en 4K aquí: {full_url}\n"
        f"🎄 Novena completa (Días 1 al 9): {PLAYLIST_URL}\n\n"
        f"📖 ¿Prefieren leer ustedes en familia? En el video completo abre "
        f"Configuración → Pista de audio → Latín para escuchar solo música y gozos.\n\n"
        f"#NovenaDeAguinaldos #NavidadEnFamilia #GozosNavideños #NovenaColombiana #Shorts"
    )
    tags = [
        "novena de aguinaldos",
        f"dia {day} novena",
        "novena navideña",
        "gozos navideños",
        "navidad en familia",
        "novena colombiana",
        "pesebre",
        "villancicos",
        "shorts navidad",
    ]
    return {
        "day": day,
        "title": SHORT_TITLES[day],
        "description": description,
        "tags": tags,
        "video_path": str(out_mp4.relative_to(ROOT)),
        "duration_s": round(real_dur, 2),
        "size_mb": round(size_mb, 2),
        "full_video_id": full_video_id,
        "full_video_url": full_url,
        "church_id": church_id,
        "act3_clip": str(act3_vid.relative_to(ROOT)),
        "act_timings": {
            "act1_dur": act1_dur,
            "act2_start": off1,
            "act2_dur": act2_dur,
            "act3_start": off2,
            "act3_dur": act3_dur,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", default="1,2,3,4,5,6,7,8,9", help="Comma-separated days (1-9)")
    args = parser.parse_args()
    days = [int(x.strip()) for x in args.days.split(",") if x.strip()]

    uploaded = json.loads(UPLOADED_STATE.read_text(encoding="utf-8"))
    manifest = {"shorts": {}}
    if PUBLISH_JSON.is_file():
        manifest = json.loads(PUBLISH_JSON.read_text(encoding="utf-8"))
        manifest.setdefault("shorts", {})

    for d in days:
        full_vid = uploaded["days"][str(d)]["video_id"]
        entry = build_short(d, full_vid)
        manifest["shorts"][str(d)] = entry
        # Strict audience separation check (no AI/GitHub/years)
        blob = f"{entry['title']} {entry['description']} {' '.join(entry['tags'])}".lower()
        for banned in ("inteligencia artificial", "github", "elevenlabs", "ffmpeg", "2025", "2026", "2027", "gemini", "chatgpt"):
            if banned in blob:
                raise ValueError(f"Banned term {banned!r} leaked into Day {d} Short metadata!")

    PUBLISH_JSON.parent.mkdir(parents=True, exist_ok=True)
    PUBLISH_JSON.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Manifest saved -> {PUBLISH_JSON.relative_to(ROOT)}", flush=True)


if __name__ == "__main__":
    main()
