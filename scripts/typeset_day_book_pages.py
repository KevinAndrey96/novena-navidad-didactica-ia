#!/usr/bin/env python3
"""Typeset perspective-matched Spanish letterpress text onto blank Day N book spreads.

Reads clean 1920x1080 spreads from assets/dia_{day}/book_clean_hd/<ID>.png,
renders typography onto a 2x supersampled canvas in vintage dark-brown ink (#352314)
with warm terracotta drop caps (#9b3822), applies a 3/4 trapezoidal perspective warp
matching each spread's left-page floral border, and composites via multiply blending
so paper grain and candlelight glow naturally through the ink.

Usage:
  .venv/bin/python scripts/typeset_day_book_pages.py --day 1
"""
import argparse
import itertools
import json
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

from build_storyboard_view import apply_day_variant
from page_warp import warp_to_page, window_aspect

ROOT = Path(__file__).resolve().parent.parent
FONT_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Georgia.ttf"
FONT_ITALIC = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"

INK_DARK = (50, 32, 18)
INK_MED = (86, 56, 32)
INK_ACCENT = (158, 54, 34)
INK_RULE = (150, 108, 58)

# Target trapezoidal safe box inside left-page floral border on 1920x1080 spreads:
# (top-left, top-right, bottom-right, bottom-left)
QUAD_S4_02 = [(258, 178), (842, 172), (836, 836), (212, 844)]
QUAD_S4_06 = [(275, 195), (818, 190), (818, 825), (218, 832)]
QUAD_S8_02_FLAT = [(285, 222), (875, 222), (875, 868), (285, 868)]

SHEET_W, SHEET_H = 1180, 1340


def perspective_coeffs(dst_quad: list[tuple[float, float]], src_quad: list[tuple[float, float]]) -> list[float]:
    """Solve 8-coefficient perspective transform mapping dst_quad -> src_quad."""
    matrix = []
    for (x, y), (u, v) in zip(dst_quad, src_quad):
        matrix.append([x, y, 1, 0, 0, 0, -u * x, -u * y, u])
        matrix.append([0, 0, 0, x, y, 1, -v * x, -v * y, v])
    n = 8
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(matrix[r][col]))
        matrix[col], matrix[piv] = matrix[piv], matrix[col]
        div = matrix[col][col]
        for j in range(col, n + 1):
            matrix[col][j] /= div
        for r in range(n):
            if r != col:
                factor = matrix[r][col]
                for j in range(col, n + 1):
                    matrix[r][j] -= factor * matrix[col][j]
    return [matrix[r][n] for r in range(n)]


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines: list[str] = []
    for para in text.split("\n"):
        if not para.strip():
            lines.append("")
            continue
        cur = ""
        for word in para.split():
            trial = f"{cur} {word}".strip()
            if draw.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def draw_ornamental_rule(draw: ImageDraw.ImageDraw, cx: int, y: int, half_w: int = 230) -> None:
    draw.line((cx - half_w, y, cx - 34, y), fill=INK_RULE, width=4)
    draw.line((cx + 34, y, cx + half_w, y), fill=INK_RULE, width=4)
    # Diamond center ornament
    pts = [(cx, y - 12), (cx + 14, y), (cx, y + 12), (cx - 14, y)]
    draw.polygon(pts, fill=INK_ACCENT)
    draw.ellipse((cx - 26, y - 4, cx - 18, y + 4), fill=INK_RULE)
    draw.ellipse((cx + 18, y - 4, cx + 26, y + 4), fill=INK_RULE)


def draw_justified_line(
    draw: ImageDraw.ImageDraw, words: list[str], x: int, y: int, target_w: int,
    fnt: ImageFont.FreeTypeFont, fill: tuple[int, int, int], justify: bool
) -> None:
    if not words:
        return
    if not justify or len(words) == 1:
        draw.text((x, y), " ".join(words), font=fnt, fill=fill)
        return
    words_w = sum(draw.textlength(w, font=fnt) for w in words)
    gap = (target_w - words_w) / (len(words) - 1)
    if gap > draw.textlength(" ", font=fnt) * 4.5:
        draw.text((x, y), " ".join(words), font=fnt, fill=fill)
        return
    cx = float(x)
    for w in words:
        draw.text((round(cx), y), w, font=fnt, fill=fill)
        cx += draw.textlength(w, font=fnt) + gap


def break_paragraph(
    draw: ImageDraw.ImageDraw, words: list[str], fnt: ImageFont.FreeTypeFont, width_of_row, widow_penalty: float = 40.0
) -> list[tuple[list[str], int]]:
    """Minimum-raggedness line breaking: lines come out evenly filled so justified spacing stays even.

    width_of_row(row_index) gives the usable width of each row (rows beside a drop cap are narrower).
    Returns [(words, row_width)].
    """
    n = len(words)
    space = draw.textlength(" ", font=fnt)
    wlen = [draw.textlength(w, font=fnt) for w in words]
    inf = float("inf")
    best: dict[tuple[int, int], tuple[float, tuple[int, int] | None]] = {(0, 0): (0.0, None)}
    for i in range(n):
        for r in range(0, 80):
            if (i, r) not in best:
                continue
            base_cost = best[(i, r)][0]
            max_w = width_of_row(r)
            total = 0.0
            for j in range(i, n):
                total += wlen[j] + (space if j > i else 0)
                if total > max_w and j > i:
                    break
                last = j == n - 1
                slack = max(max_w - total, 0.0)
                if last:
                    cost = widow_penalty if j == i and n > 1 else 0.0
                    if total < 0.28 * max_w:
                        cost += 6.0
                else:
                    cost = 100.0 * (slack / max_w) ** 2
                    if total > max_w:
                        cost += 1e6
                key = (j + 1, r + 1)
                cand = base_cost + cost
                if cand < best.get(key, (inf, None))[0]:
                    best[key] = (cand, (i, r))
    ends = [(c, r) for (i, r), (c, _) in best.items() if i == n]
    _, r_end = min(ends)
    rows: list[tuple[list[str], int]] = []
    key = (n, r_end)
    while best[key][1] is not None:
        prev = best[key][1]
        rows.append((words[prev[0]:key[0]], width_of_row(prev[1])))
        key = prev
    rows.reverse()
    return rows


def balance_title(draw: ImageDraw.ImageDraw, lines: list[str], fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    """Split any title line that is too wide into two lines of similar width."""
    out: list[str] = []
    for line in lines:
        words = line.split()
        if draw.textlength(line, font=fnt) <= max_w or len(words) < 2:
            out.append(line)
            continue
        cut = min(range(1, len(words)), key=lambda i: max(
            draw.textlength(" ".join(words[:i]), font=fnt), draw.textlength(" ".join(words[i:]), font=fnt)))
        out += [" ".join(words[:cut]), " ".join(words[cut:])]
    return out


def render_dropcap_prose(
    sheet: Image.Image, paragraphs: list[str], title_lines: list[str] | None = None, dropcap: bool = True,
    max_size: int = 66, amen: bool = False, ragged: bool = False, leading: float = 1.42, fill_pad: int = 120,
    margin_x: int = 56, center_lines: bool = False, center_dx: int = 0, center_dy: int = 0,
    top_min: int = 40,
) -> None:
    """Render storybook drop-cap prose centred vertically.

    Justified as a squared block by default; ragged=True sets it flush left, which avoids the
    wide word gaps justification opens in long readings at large sizes.
    """
    dr = ImageDraw.Draw(sheet)
    sheet_w, sheet_h = sheet.size
    text_w = sheet_w - 2 * margin_x
    # Centred lines: the initial letter becomes a larger accent letter inside the first line (no drop cap).
    inline_init = center_lines and dropcap and paragraphs[0][0].isalpha()

    chosen = None
    for body_sz in range(max_size, 34, -1):
        f_body = ImageFont.truetype(FONT_REG, body_sz)
        f_title = ImageFont.truetype(FONT_BOLD, body_sz + 8)
        titles = balance_title(dr, title_lines, f_title, text_w) if title_lines else []
        f_drop = ImageFont.truetype(FONT_BOLD, int(body_sz * 2.55))
        line_h = int(body_sz * leading)
        para_gap = int(body_sz * 0.46)

        p0 = paragraphs[0]
        use_drop = dropcap and p0[0].isalpha() and not center_lines  # no drop cap after an opening ¡ ¿ «
        drop_char = p0[0] if use_drop else ""
        rest0 = p0[1:].lstrip() if use_drop else p0
        drop_bbox = dr.textbbox((0, 0), drop_char or "A", font=f_drop)
        drop_w = ((drop_bbox[2] - drop_bbox[0]) + 12) if use_drop else 0
        drop_rows = 2 if use_drop else 0

        y_sim = int(body_sz * 1.9) if amen else 0
        if titles:
            y_sim += len(titles) * int((body_sz + 8) * 1.32) + 44
        layout_blocks = []
        for pi, ptxt in enumerate(paragraphs):
            words = (rest0 if pi == 0 else ptxt).split()
            drop_here = pi == 0 and use_drop

            def width_of_row(r: int, drop_here=drop_here) -> float:
                return text_w - drop_w if (drop_here and r < drop_rows) else text_w

            rows = break_paragraph(dr, words, f_body, width_of_row)
            layout_blocks.append(rows)
            y_sim += len(rows) * line_h
            if pi < len(paragraphs) - 1:
                y_sim += para_gap

        if y_sim <= sheet_h - fill_pad:
            chosen = (body_sz, f_body, f_title, f_drop, line_h, para_gap, drop_char, drop_bbox, drop_w, layout_blocks, y_sim, titles)
            break

    assert chosen is not None, "Text could not fit sheet bounds"
    body_sz, f_body, f_title, f_drop, line_h, para_gap, drop_char, drop_bbox, drop_w, layout_blocks, total_h, titles = chosen
    # center_dy: negative raises the block on the page.
    cy = max(top_min, (sheet_h - total_h) // 2 + center_dy)

    if titles:
        for tl in titles:
            tw = dr.textlength(tl, font=f_title)
            dr.text(((sheet_w - tw) / 2 + center_dx, cy), tl, font=f_title, fill=INK_ACCENT)
            cy += int((body_sz + 8) * 1.32)
        draw_ornamental_rule(dr, sheet_w // 2 + center_dx, cy + 12, half_w=200)
        cy += 44

    for pi, rows in enumerate(layout_blocks):
        if pi == 0 and drop_char:
            dc_x = margin_x - drop_bbox[0] + 2
            dc_y = cy - drop_bbox[1] + 4
            dr.text((dc_x, dc_y), drop_char, font=f_drop, fill=INK_ACCENT)
        for ri, (rwords, row_w) in enumerate(rows):
            beside_drop = pi == 0 and bool(drop_char) and ri < 2
            is_last = ri == len(rows) - 1
            if center_lines and pi == 0 and ri == 0 and inline_init:
                f_init = ImageFont.truetype(FONT_BOLD, int(body_sz * 1.22))
                first, tail = rwords[0], " ".join(rwords[1:])
                w_init = dr.textlength(first[0], font=f_init)
                w_first = dr.textlength(first[1:], font=f_body)
                w_tail = dr.textlength(" " + tail, font=f_body) if tail else 0
                x = (sheet_w - (w_init + w_first + w_tail)) / 2 + center_dx
                base_y = cy + f_body.getmetrics()[0]
                dr.text((x, base_y), first[0], font=f_init, fill=INK_ACCENT, anchor="ls")
                dr.text((x + w_init, base_y), first[1:] + (" " + tail if tail else ""), font=f_body, fill=INK_DARK, anchor="ls")
            elif center_lines:
                line_w = dr.textlength(" ".join(rwords), font=f_body)
                rx = (sheet_w - line_w) / 2 + center_dx
                draw_justified_line(dr, rwords, int(rx), cy, int(line_w), f_body, INK_DARK, justify=False)
            else:
                rx = margin_x + (drop_w if beside_drop else 0)
                draw_justified_line(dr, rwords, rx, cy, int(row_w), f_body, INK_DARK, justify=not (is_last or ragged))
            cy += line_h
        cy += para_gap
    if amen:
        f_amen = ImageFont.truetype(FONT_ITALIC, body_sz)
        label = "·  Amén.  ·"
        dr.text(((sheet_w - dr.textlength(label, font=f_amen)) / 2 + center_dx, cy + int(body_sz * 0.35)), label, font=f_amen, fill=INK_DARK)
    print("prose body_sz", body_sz, "on a", f"{sheet_w}x{sheet_h}", "sheet")


def balanced_lines(dr: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int, max_lines: int = 4, colon_break: bool = False) -> list[str]:
    """Split text into the fewest lines that fit max_w, as even as possible (breaks after a colon first)."""
    if colon_break and ": " in text and dr.textlength(text, font=fnt) > max_w:
        head, tail = text.split(": ", 1)
        return [head + ":"] + balanced_lines(dr, tail, fnt, max_w, max_lines - 1, colon_break)
    words = text.split()
    for n in range(1, min(max_lines, len(words)) + 1):
        best: tuple[float, list[str]] | None = None
        for cuts in itertools.combinations(range(1, len(words)), n - 1):
            bounds = [0, *cuts, len(words)]
            lines = [" ".join(words[bounds[i]:bounds[i + 1]]) for i in range(n)]
            widths = [dr.textlength(line, font=fnt) for line in lines]
            if max(widths) > max_w:
                continue
            spread = max(widths) - min(widths)
            if best is None or spread < best[0]:
                best = (spread, lines)
        if best is not None:
            return best[1]
    return [text]


def render_centered_spread(
    sheet: Image.Image, title_lines: list[str], body: str, title_size: int = 68, body_size: int = 56, fit: bool = False,
    cover: bool = False,
) -> None:
    """Centered title + body. With fit=True the body grows to the largest size that fills the page."""
    dr = ImageDraw.Draw(sheet)
    margin_x = 70 if fit else 96
    max_w = SHEET_W - 2 * margin_x
    sizes = range(100, 44, -2) if fit else [body_size]
    for bsz in sizes:
        tsz = int(bsz * (1.1 if cover else 1.2)) if fit else title_size
        f_t = ImageFont.truetype(FONT_BOLD, tsz)
        f_b = ImageFont.truetype(FONT_REG, bsz)
        t_line_h = int(tsz * 1.34)
        b_line_h = int(bsz * 1.46)
        blines = balanced_lines(dr, body, f_b, max_w, max_lines=7) if cover else wrap_lines(dr, body, f_b, max_w)
        wrapped_title: list[str] = []
        for tl in title_lines:
            wrapped_title.extend(balanced_lines(dr, tl, f_t, max_w, colon_break=True) if cover else wrap_lines(dr, tl, f_t, max_w))
        total_h = len(wrapped_title) * t_line_h + 76 + sum(b_line_h if l else b_line_h // 2 for l in blines)
        if not fit or total_h <= SHEET_H - 120:
            break
    cy = max(60, (SHEET_H - total_h) // 2)

    for ti, tl in enumerate(wrapped_title):
        tw = dr.textlength(tl, font=f_t)
        dr.text(((SHEET_W - tw) / 2, cy), tl, font=f_t, fill=INK_ACCENT if cover and ti == 0 else INK_DARK)
        cy += t_line_h
    draw_ornamental_rule(dr, SHEET_W // 2, cy + 28, half_w=240)
    cy += 76
    for ln in blines:
        if not ln:
            cy += b_line_h // 2
            continue
        lw = dr.textlength(ln, font=f_b)
        dr.text(((SHEET_W - lw) / 2, cy), ln, font=f_b, fill=INK_DARK)
        cy += b_line_h
    print("centered body_sz", bsz, "screen px ~", bsz // 2)


def render_missions_spread(sheet: Image.Image, title: str, missions: list[str]) -> None:
    dr = ImageDraw.Draw(sheet)
    margin_x = 70
    f_t = ImageFont.truetype(FONT_BOLD, 74)
    for bsz in range(76, 40, -2):
        f_num = ImageFont.truetype(FONT_BOLD, bsz + 4)
        f_b = ImageFont.truetype(FONT_REG, bsz)
        num_col = int(bsz * 1.25)
        max_w = SHEET_W - 2 * margin_x - num_col
        line_h = int(bsz * 1.36)
        item_gap = int(bsz * 0.55)
        wrapped_items = [wrap_lines(dr, m, f_b, max_w) for m in missions]
        total_h = 90 + 70 + sum(len(lines) * line_h for lines in wrapped_items) + (len(missions) - 1) * item_gap
        if total_h <= SHEET_H - 110:
            break
    cy = max(60, (SHEET_H - total_h) // 2)

    tw = dr.textlength(title, font=f_t)
    dr.text(((SHEET_W - tw) / 2, cy), title, font=f_t, fill=INK_DARK)
    cy += 90
    draw_ornamental_rule(dr, SHEET_W // 2, cy + 16, half_w=230)
    cy += 70

    for idx, lines in enumerate(wrapped_items, 1):
        dr.text((margin_x, cy - 2), f"{idx}.", font=f_num, fill=INK_ACCENT)
        for ln in lines:
            dr.text((margin_x + num_col, cy), ln, font=f_b, fill=INK_DARK)
            cy += line_h
        cy += item_gap
    print("missions body_sz", bsz, "screen px ~", bsz // 2)


def warp_and_composite(base_path: Path, out_path: Path, sheet: Image.Image, dst_quad=None) -> None:
    """Place the flat text sheet on the page, following the page's real curvature."""
    warp_to_page(base_path, out_path, sheet)
    print("Typeset:", out_path)


GOZO_QUAD = [(232, 170), (872, 166), (866, 846), (190, 852)]
GOZO_BOW_X = 0  # the floral border tilts in perspective but does not bow sideways
GOZO_BOW_Y = 12  # px the page arches upward at the horizontal center (domed book page)


def warp_curved(base_path: Path, out_path: Path, sheet: Image.Image, dst_quad=None, bow_y: float = 0) -> None:
    """Kept for the callers that pass a legacy quad: the curvature now comes from the page itself."""
    warp_to_page(base_path, out_path, sheet)
    print("Typeset curved:", out_path)


GOZO_VERSES: dict[int, list[list[str]]] = {
    1: [["¡Oh, Sapiencia suma", "del Dios soberano,", "que a infantil alcance", "te rebajas sacro!"],
        ["¡Oh, Divino Niño,", "ven para enseñarnos", "la prudencia que hace", "verdaderos sabios!"]],
    2: [["¡Oh, Adonai potente", "que a Moisés hablando,", "de Israel al pueblo", "diste los mandatos!"],
        ["¡Ah, ven prontamente", "para rescatarnos,", "y que un Niño débil", "muestre fuerte brazo!"]],
    3: [["¡Oh, raíz sagrada", "de Jesé que en lo alto", "presentas al orbe", "tu fragante nardo!"],
        ["¡Dulcísimo Niño,", "que has sido llamado", "lirio de los valles,", "bella flor del campo!"]],
    4: [["¡Llave de David", "que abre al desterrado", "las cerradas puertas", "del regio palacio!"],
        ["¡Sácanos, oh Niño,", "con tu blanca mano,", "de la cárcel triste", "que labró el pecado!"]],
    5: [["¡Oh, lumbre de Oriente,", "sol de eternos rayos,", "que entre las tinieblas", "tu esplendor veamos!"],
        ["¡Niño tan precioso,", "dicha del cristiano,", "luzca la sonrisa", "de tus dulces labios!"]],
    6: [["¡Espejo sin mancha,", "Santo de los santos,", "sin igual imagen", "del Dios soberano!"],
        ["¡Borra nuestras culpas,", "salva al desterrado", "y en forma de niño", "da al mísero amparo!"]],
    7: [["¡Rey de las naciones,", "Emmanuel preclaro,", "de Israel anhelo,", "Pastor del rebaño!"],
        ["¡Niño que apacientas", "con suave cayado", "ya la oveja arisca,", "ya el cordero manso!"]],
    8: [["¡Ábranse los cielos", "y llueva de lo alto", "bienhechor rocío", "como riego santo!"],
        ["¡Ven, hermoso Niño,", "ven, Dios humanado!", "¡Luce, hermosa estrella!", "¡Brota, flor del campo!"]],
    9: [["¡Ven, que ya María", "previene sus brazos,", "do su Niño vean", "en tiempo cercano!"],
        ["¡Ven, que ya José,", "con anhelo sacro,", "se dispone a hacerse", "de tu amor sagrario!"]],
    10: [["¡Del débil auxilio,", "del doliente amparo,", "consuelo del triste,", "luz del desterrado!"],
         ["¡Vida de mi vida,", "mi dueño adorado,", "mi constante amigo,", "mi divino hermano!"]],
    11: [["¡Véante mis ojos,", "de ti enamorados!", "¡Bese ya tus plantas,", "bese ya tus manos!"],
         ["¡Prosternado en tierra", "te tiendo los brazos,", "y aún más que mis frases", "te dice mi llanto!"]],
    12: [["¡Ven, Salvador nuestro,", "por quien suspiramos!"],
         ["¡Ven a nuestras almas,", "ven, no tardes tanto!"]],
}


def render_gozo_verses(sheet: Image.Image, stanzas: list[list[str]]) -> None:
    """Render a Gozo as centered verse (sung prose): one verse per line, stanzas separated by a gap."""
    dr = ImageDraw.Draw(sheet)
    max_w = SHEET_W - 2 * 70
    n_lines = sum(len(st) for st in stanzas)
    chosen = None
    for body_sz in range(104, 40, -2):
        f_body = ImageFont.truetype(FONT_REG, body_sz)
        line_h = int(body_sz * 1.5)
        gap = int(body_sz * 0.9) if len(stanzas) > 1 else 0
        widest = max(dr.textlength(v, font=f_body) for st in stanzas for v in st)
        total_h = n_lines * line_h + gap * (len(stanzas) - 1)
        if widest <= max_w and total_h <= SHEET_H - 130:
            chosen = (body_sz, f_body, line_h, gap, total_h)
            break
    assert chosen is not None, "Gozo verses did not fit"
    body_sz, f_body, line_h, gap, total_h = chosen
    cy = (SHEET_H - total_h) // 2
    for si, st in enumerate(stanzas):
        for v in st:
            w = dr.textlength(v, font=f_body)
            dr.text(((SHEET_W - w) / 2, cy), v, font=f_body, fill=INK_DARK)
            cy += line_h
        if si < len(stanzas) - 1:
            cy += gap
    print("gozo body_sz", body_sz, "screen px ~", body_sz // 2)


READING_IDS = ("S4.02", "S4.04", "S4.05")
READING_MARGINS = (0.06, 0.07, 0.08)  # side, top, bottom: closer to the vines than short pages
READING_LEADING = 1.32
READING_MAX_SIZE = 72  # a short last page must not dwarf the rest of the same reading


def split_paragraphs(text: str, source_paragraphs: list[str]) -> list[str]:
    """Restore the traditional paragraph breaks inside the text of one page."""
    flat = " ".join(text.split())
    for para in source_paragraphs[:-1]:
        ending = " ".join(para.split())[-40:]
        at = flat.find(ending)
        if at >= 0 and at + len(ending) < len(flat):
            cut = at + len(ending)
            flat = flat[:cut] + "\n" + flat[cut:].lstrip()
    return [p.strip() for p in flat.split("\n") if p.strip()]


def reading_pages(day: int, source_paragraphs: list[str]) -> dict[str, tuple[str, list[str]]]:
    """Title and paragraphs of the 3 consideration pages, taken from the day's libro captions."""
    story = json.loads((ROOT / "assets" / "storyboard" / "s4" / "story.json").read_text(encoding="utf-8"))
    shots = {s["id"]: s for s in apply_day_variant(story, day)["shots"]}
    pages = {}
    for sid in READING_IDS:
        caps = [c for c in shots[sid]["captions"] if c["kind"] == "libro"]
        title = caps[0].get("title", "").replace("{day}", str(day))
        pages[sid] = (title, split_paragraphs(" ".join(c["text"] for c in caps), source_paragraphs))
    return pages


def fitted_sheet(base_path: Path, margins: tuple[float, float, float] | None = None, regular: bool = False) -> Image.Image:
    """Blank sheet shaped like the page's text window, so the warp never squeezes the letters."""
    aspect = window_aspect(base_path, margins, regular=regular)
    return Image.new("RGB", (SHEET_W, round(SHEET_W / aspect)), (255, 255, 255))


def render_reading_page(sheet: Image.Image, title: str, paragraphs: list[str],
                        max_size: int = READING_MAX_SIZE, fill_pad: int = 120,
                        leading: float = READING_LEADING, center_dy: int = 0,
                        center_lines: bool = False, center_dx: int = 0,
                        margin_x: int = 56) -> None:
    """One page of a long reading: flush-left prose as large as the page allows; drop cap only on page 1."""
    render_dropcap_prose(
        sheet, paragraphs, title_lines=[title] if title else None, dropcap=bool(title),
        max_size=max_size, ragged=True, leading=leading, fill_pad=fill_pad,
        center_dy=center_dy, center_lines=center_lines, center_dx=center_dx, margin_x=margin_x,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=int, default=1)
    parser.add_argument("--gozos", nargs="*", type=int, default=[])
    parser.add_argument("--day2-common", action="store_true", help="retypeset the common Day 2 reflection and missions pages")
    args = parser.parse_args()

    if args.day2_common:
        day2 = json.loads((ROOT / "days" / "day_02.json").read_text(encoding="utf-8"))
        miss = json.loads((ROOT / "assets" / "common" / "misiones_del_dia.json").read_text(encoding="utf-8"))["by_day"]["2"]["misiones"]
        s = Image.new("RGB", (SHEET_W, SHEET_H), (255, 255, 255))
        render_centered_spread(s, ["Para reflexionar"], day2["family_question"], fit=True)
        warp_curved(ROOT / "assets/storyboard_hd/s4/S4-06.png", ROOT / "assets/storyboard_text_hd/s4/S4-06.png", s, QUAD_S4_06, bow_y=10)
        s = Image.new("RGB", (SHEET_W, SHEET_H), (255, 255, 255))
        render_missions_spread(s, "Misiones del Día 2", [m["texto"] for m in miss])
        warp_curved(ROOT / "assets/storyboard_hd/s8/S8-02.png", ROOT / "assets/storyboard_text_hd/s8/S8-02.png", s, QUAD_S8_02_FLAT, bow_y=0)
        for rel in ("s4/S4-06.png", "s8/S8-02.png"):
            Image.open(ROOT / "assets/storyboard_text_hd" / rel).save(ROOT / "assets/storyboard_text" / rel, optimize=True)
        return 0

    if args.gozos:
        s6 = json.loads((ROOT / "assets" / "storyboard" / "s6" / "story.json").read_text(encoding="utf-8"))
        by_id = {s["id"]: s for s in s6["shots"]}
        for g in args.gozos:
            sid = f"S6.{3 + 2 * (g - 1):02d}"
            txt = next(c["text"] for c in by_id[sid]["captions"] if c["kind"] == "libro")
            base = ROOT / "assets" / "storyboard_hd" / "s6" / f"S6-{g:02d}.png"
            out_hd = ROOT / "assets" / "storyboard_text_hd" / "s6" / f"S6-{g:02d}.png"
            out_raw = ROOT / "assets" / "storyboard_text" / "s6" / f"S6-{g:02d}.png"
            sheet = Image.new("RGB", (SHEET_W, SHEET_H), (255, 255, 255))
            stanzas = GOZO_VERSES[g]
            joined = " ".join(v for st in stanzas for v in st)
            assert joined == txt, f"gozo {g} verses differ from book text"
            render_gozo_verses(sheet, stanzas)
            warp_curved(base, out_hd, sheet, GOZO_QUAD)
            out_raw.parent.mkdir(parents=True, exist_ok=True)
            Image.open(out_hd).save(out_raw, optimize=True)
            print("Gozo synced:", out_raw)
        return 0

    day = json.loads((ROOT / "days" / f"day_{args.day:02d}.json").read_text(encoding="utf-8"))
    cons = json.loads((ROOT / "days" / "consideraciones_tradicionales.json").read_text(encoding="utf-8"))["dias"][str(args.day)]
    misiones = json.loads((ROOT / "assets" / "common" / "misiones_del_dia.json").read_text(encoding="utf-8"))["by_day"][str(args.day)]["misiones"]

    clean_dir = ROOT / "assets" / f"dia_{args.day}" / "book_clean_hd"
    out_dir = ROOT / "assets" / f"dia_{args.day}" / "book_pages_hd"

    # 1. D{day}-S1-06 (Libro del día)
    s = Image.new("RGB", (SHEET_W, SHEET_H), (255, 255, 255))
    render_centered_spread(
        s,
        [f"Día {args.day}:", day["title"]],
        day["resumen_una_frase"],
        fit=True,
    )
    warp_curved(clean_dir / f"D{args.day}-S1-06.png", out_dir / f"D{args.day}-S1-06.png", s, QUAD_S4_02, bow_y=10)

    # Negative center_dy raises the block (sheet pixels). Centred consideration pages.
    READING_DY = {
        ("1", "S4.02"): -100, ("1", "S4.04"): -100, ("1", "S4.05"): -100,
        ("3", "S4.02"): -15, ("3", "S4.04"): -15, ("3", "S4.05"): -15,
        ("4", "S4.02"): -30, ("4", "S4.04"): -30, ("4", "S4.05"): -30,
        ("5", "S4.02"): -40, ("5", "S4.04"): -30, ("5", "S4.05"): -15,
        ("6", "S4.02"): -30, ("6", "S4.04"): -30, ("6", "S4.05"): -30,
        ("7", "S4.02"): -50, ("7", "S4.04"): -50, ("7", "S4.05"): -50,
        ("8", "S4.02"): -40, ("8", "S4.04"): -30, ("8", "S4.05"): -10,
        ("9", "S4.02"): -50, ("9", "S4.04"): -50, ("9", "S4.05"): -50,
    }
    READING_CENTER = {
        ("1", "S4.02"), ("1", "S4.04"), ("1", "S4.05"),
        ("3", "S4.02"), ("3", "S4.04"), ("3", "S4.05"),
        ("4", "S4.02"), ("4", "S4.04"), ("4", "S4.05"),
        ("5", "S4.02"), ("5", "S4.04"), ("5", "S4.05"),
        ("6", "S4.02"), ("6", "S4.04"), ("6", "S4.05"),
        ("7", "S4.02"), ("7", "S4.04"), ("7", "S4.05"),
        ("8", "S4.02"), ("8", "S4.04"), ("8", "S4.05"),
        ("9", "S4.02"), ("9", "S4.04"), ("9", "S4.05"),
    }
    READING_DX = {
        ("1", "S4.02"): 30, ("1", "S4.04"): 30, ("1", "S4.05"): 30,
        ("3", "S4.02"): 30, ("3", "S4.04"): 30, ("3", "S4.05"): 30,
        ("4", "S4.02"): 30, ("4", "S4.04"): 30, ("4", "S4.05"): 30,
        ("5", "S4.02"): 30, ("5", "S4.04"): 30, ("5", "S4.05"): 30,
        ("6", "S4.02"): 30, ("6", "S4.04"): 30, ("6", "S4.05"): 30,
        ("7", "S4.02"): 30, ("7", "S4.04"): 30, ("7", "S4.05"): 30,
        ("8", "S4.02"): 30, ("8", "S4.04"): 30, ("8", "S4.05"): 30,
        ("9", "S4.02"): 30, ("9", "S4.04"): 30, ("9", "S4.05"): 30,
    }
    READING_MARGIN = {
        ("1", "S4.02"): 72, ("1", "S4.04"): 72, ("1", "S4.05"): 72,
        ("3", "S4.02"): 72, ("3", "S4.04"): 72, ("3", "S4.05"): 72,
        ("4", "S4.02"): 72, ("4", "S4.04"): 72, ("4", "S4.05"): 72,
        ("5", "S4.02"): 72, ("5", "S4.04"): 72, ("5", "S4.05"): 72,
        ("6", "S4.02"): 72, ("6", "S4.04"): 72, ("6", "S4.05"): 72,
        ("7", "S4.02"): 72, ("7", "S4.04"): 72, ("7", "S4.05"): 72,
        ("8", "S4.02"): 72, ("8", "S4.04"): 72, ("8", "S4.05"): 72,
        ("9", "S4.02"): 72, ("9", "S4.04"): 72, ("9", "S4.05"): 72,
    }

    for sid, (title, paragraphs) in reading_pages(args.day, cons["parrafos"]).items():
        key = (str(args.day), sid)
        base = clean_dir / f"D{args.day}-{sid.replace('.', '-')}.png"
        s = fitted_sheet(base, READING_MARGINS, regular=True)
        render_reading_page(
            s, title, paragraphs,
            center_dy=READING_DY.get(key, 0),
            center_lines=key in READING_CENTER,
            center_dx=READING_DX.get(key, 0),
            margin_x=READING_MARGIN.get(key, 56),
        )
        warp_to_page(base, out_dir / base.name, s, margins=READING_MARGINS, regular=True)
        print("Typeset reading:", out_dir / base.name)

    # Reflection page (S4.07)
    s = Image.new("RGB", (SHEET_W, SHEET_H), (255, 255, 255))
    render_centered_spread(
        s,
        ["Para reflexionar"],
        day["family_question"],
        fit=True,
    )
    warp_curved(clean_dir / f"D{args.day}-S4-07.png", out_dir / f"D{args.day}-S4-07.png", s, QUAD_S4_06, bow_y=10)

    # Missions page (S8.03)
    s = Image.new("RGB", (SHEET_W, SHEET_H), (255, 255, 255))
    render_missions_spread(s, f"Misiones del Día {args.day}", [m["texto"] for m in misiones])
    m_quad = QUAD_S8_02_FLAT if args.day >= 3 else QUAD_S4_02
    warp_and_composite(clean_dir / f"D{args.day}-S8-02.png", out_dir / f"D{args.day}-S8-02.png", s, m_quad)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
