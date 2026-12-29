#!/usr/bin/env python3
"""Render every on-screen text of a novena day as transparent 1920x1080 PNGs.

ffmpeg here has no drawtext/subtitles, so text is drawn with Pillow and composited
with the overlay filter. Output per clip: overlays_NN.txt with lines "png start end".
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LAYOUT = "assets/common/book/layout.json"
END = 99999

STATUS_LABELS = [
    "BIENVENIDA",
    "LECTOR AL AZAR",
    "ORACIÓN",
    "CONSIDERACIÓN",
    "VIRGEN Y SAN JOSÉ",
    "GOZOS",
    "NIÑO JESÚS",
    "MISIÓN DEL DÍA",
    "VILLANCICO Y COMPARTIR",
]


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(fnt, text, max_w):
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for word in words:
            trial = f"{cur} {word}".strip()
            if fnt.getlength(trial) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def new_canvas(size):
    return Image.new("RGBA", tuple(size), (0, 0, 0, 0))


def draw_block(canvas, lines, fnt, x, y, fill, gap, center_w=None, box=None, pad=0, stroke=0, stroke_fill=None):
    """Draw lines at (x, y). Returns the y after the block."""
    draw = ImageDraw.Draw(canvas)
    heights = [fnt.getbbox(line or " ")[3] for line in lines]
    line_h = max(heights) if heights else 0
    total_h = len(lines) * line_h + max(len(lines) - 1, 0) * gap
    widths = [fnt.getlength(line) for line in lines]
    if box is not None:
        bw = max(widths) if widths else 0
        left = x + ((center_w - bw) / 2 if center_w else 0)
        draw.rounded_rectangle(
            (left - pad, y - pad, left + bw + pad, y + total_h + pad), radius=18, fill=box
        )
    cy = y
    for line, w in zip(lines, widths):
        lx = x + ((center_w - w) / 2 if center_w else 0)
        draw.text((lx, cy), line, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        cy += line_h + gap
    return cy


def save(canvas, path):
    canvas.save(path)
    return str(path)


def render_hud(layout, day, idx, out):
    fnt = font(layout["fonts"]["ui"], layout["hud"]["size_px"])
    canvas = new_canvas(layout["canvas"])
    draw_block(
        canvas, [f"DÍA {day} • {STATUS_LABELS[idx - 1]}"], fnt,
        layout["hud"]["x"], layout["hud"]["y"], (255, 255, 255, 255), 0,
        box=(0, 0, 0, 140), pad=10, stroke=2, stroke_fill=(0, 0, 0, 220),
    )
    return save(canvas, out)


def page_text_png(layout, blocks, out):
    """blocks: list of (text, size_px). Rendered inside the left page rect."""
    pt = layout["page_text"]
    page = layout["book"]["left_page"]
    canvas = new_canvas(layout["canvas"])
    fnt_by_size = {}
    laid = []
    total_h = 0
    for text, size in blocks:
        fnt = fnt_by_size.setdefault(size, font(layout["fonts"]["page"], size))
        lines = wrap(fnt, text, page["w"])
        laid.append((lines, fnt))
        total_h += len(lines) * fnt.getbbox("Ag")[3] + (len(lines) - 1) * pt["line_gap_px"] + 3 * pt["line_gap_px"]
    if total_h > page["h"]:
        raise SystemExit(f"page text overflows the page ({total_h}px > {page['h']}px): {blocks[0][0][:40]}")
    if pt["backing"]:
        pad = pt["backing_padding_px"]
        ImageDraw.Draw(canvas).rounded_rectangle(
            (page["x"] - pad, page["y"] - pad, page["x"] + page["w"] + pad, page["y"] + page["h"] + pad),
            radius=24, fill=tuple(pt["backing_rgba"]),
        )
    y = page["y"]
    for lines, fnt in laid:
        y = draw_block(canvas, lines, fnt, page["x"], y, tuple(pt["ink_rgba"]), pt["line_gap_px"])
        y += 3 * pt["line_gap_px"]
    return save(canvas, out)


def render_missions(layout, missions, out):
    spread = layout["book"]["spread"]
    mp = layout["mission_panel"]
    fnt = font(layout["fonts"]["page"], mp["size_px"])
    pt = layout["page_text"]
    canvas = new_canvas(layout["canvas"])
    laid = [wrap(fnt, f"{i}. {m['texto']}", spread["w"]) for i, m in enumerate(missions, start=1)]
    line_h = fnt.getbbox("Ag")[3]
    total_h = sum(len(l) * line_h + (len(l) - 1) * pt["line_gap_px"] for l in laid) + (len(laid) - 1) * mp["gap_px"]
    if total_h > spread["h"]:
        raise SystemExit(f"missions overflow the spread ({total_h}px > {spread['h']}px)")
    pad = pt["backing_padding_px"]
    ImageDraw.Draw(canvas).rounded_rectangle(
        (spread["x"] - pad, spread["y"] - pad, spread["x"] + spread["w"] + pad, spread["y"] + spread["h"] + pad),
        radius=24, fill=tuple(pt["backing_rgba"]),
    )
    y = spread["y"]
    for lines in laid:
        y = draw_block(canvas, lines, fnt, spread["x"], y, tuple(pt["ink_rgba"]), pt["line_gap_px"])
        y += mp["gap_px"]
    return save(canvas, out)


def parse_srt(path):
    text = Path(path).read_text(encoding="utf-8").strip()
    cues = []
    for block in re.split(r"\n\s*\n", text):
        rows = block.strip().split("\n")
        if len(rows) < 3:
            continue
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", rows[1])
        if not m:
            continue
        g = [int(v) for v in m.groups()]
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        cues.append((start, end, " ".join(rows[2:])))
    return cues


def render_karaoke(layout, cues, out_dir):
    k = layout["karaoke"]
    fnt = font(layout["fonts"]["karaoke"], k["size_px"])
    w, h = layout["canvas"]
    entries = []
    for i, (start, end, text) in enumerate(cues, start=1):
        lines = wrap(fnt, text, k["max_width_px"])
        line_h = fnt.getbbox("Ag")[3]
        block_h = len(lines) * line_h + (len(lines) - 1) * 8
        canvas = new_canvas(layout["canvas"])
        y = h - k["bottom_margin_px"] - block_h
        draw_block(
            canvas, lines, fnt, 0, y, (255, 255, 255, 255), 8, center_w=w,
            box=(0, 0, 0, 170), pad=18, stroke=3, stroke_fill=(0, 0, 0, 255),
        )
        entries.append((save(canvas, out_dir / f"karaoke_{i:02d}.png"), start, end))
    return entries


def write_manifest(path, entries):
    with open(path, "w", encoding="utf-8") as fh:
        for png, start, end in entries:
            fh.write(f"{png} {start:.3f} {end:.3f}\n")


def main() -> int:
    if len(sys.argv) != 4:
        print("usage: render_overlays.py <repo_root> <day> <work_dir>", file=sys.stderr)
        return 2
    root, day, work = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
    work.mkdir(parents=True, exist_ok=True)
    layout = load_json(root / LAYOUT)
    sb = load_json(root / "storyboard.json")
    day_data = load_json(root / f"days/day_{day:02d}.json")
    welcome = sb["common"]["bienvenida"]
    tl = welcome["timeline"]
    pt = layout["page_text"]
    manifests = {i: [] for i in range(1, 10)}

    for idx in range(1, 10):
        hud_from = tl["hud_from_s"] if idx == 1 else 0
        manifests[idx].append((render_hud(layout, day, idx, work / f"hud_{idx:02d}.png"), hud_from, END))

    card = page_text_png(
        layout,
        [(day_data["enunciado"], pt["title_px"]), (day_data["resumen_una_frase"], pt["body_px"])],
        work / "card_day.png",
    )
    manifests[1].append((card, tl["card_from_s"], tl["card_until_s"]))

    intention = welcome["intencion"]["on_screen_es"]
    intent_png = page_text_png(layout, [(intention, pt["body_px"])], work / "intention.png")
    manifests[1].append((intent_png, tl["intention_from_s"], tl["intention_until_s"]))

    missions = load_json(root / "assets/common/misiones_del_dia.json")["by_day"][str(day)]["misiones"]
    manifests[8].append((render_missions(layout, missions, work / "missions.png"), 0, END))

    cues = parse_srt(root / "assets/common/gozos.srt")
    manifests[6].extend(render_karaoke(layout, cues, work))

    for idx, entries in manifests.items():
        write_manifest(work / f"overlays_{idx:02d}.txt", entries)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
