"""Shared book-page items and typesetting prompt builder for ChatGPT and Gemini."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_day_values(day: int = 2) -> dict:
    d = json.loads((ROOT / "days" / f"day_{day:02d}.json").read_text(encoding="utf-8"))
    return {
        "day": str(day),
        "day_title": d["title"],
        "enunciado": d["enunciado"],
        "resumen": d["resumen_una_frase"],
    }


def load_shot_libro(sec: str, shot_id: str, day: int = 2) -> tuple[str, str]:
    story = json.loads((ROOT / "assets" / "storyboard" / sec / "story.json").read_text(encoding="utf-8"))
    sh = next(s for s in story["shots"] if s["id"] == shot_id)
    pages = [c for c in sh["captions"] if c["kind"] == "libro"]
    title = next((c.get("title", "").strip() for c in pages if c.get("title")), "")
    joined = " ".join(c["text"].strip() for c in pages)
    for k, v in load_day_values(day).items():
        title = title.replace("{" + k + "}", v)
        joined = joined.replace("{" + k + "}", v)
    return title, joined


def strip_amen(text: str) -> tuple[str, str]:
    t = text.strip()
    if t.endswith("Amén."):
        return t[:-5].rstrip(" \n"), "Amén."
    return t, ""


AVE_SPLIT = (
    "Dios te salve, María, llena eres de gracia; el Señor es contigo. "
    "Bendita tú eres entre todas las mujeres, y bendito es el fruto de tu vientre, Jesús.",
    "Santa María, Madre de Dios, ruega por nosotros los pecadores, ahora y en la hora de nuestra muerte.",
    "Amén.",
)
PADRE_SPLIT = (
    "Padre nuestro, que estás en el cielo, santificado sea tu Nombre; "
    "venga a nosotros tu reino; hágase tu voluntad en la tierra como en el cielo.",
    "Danos hoy nuestro pan de cada día; perdona nuestras ofensas, "
    "como también nosotros perdonamos a los que nos ofenden; "
    "no nos dejes caer en la tentación, y líbranos del mal.",
    "Amén.",
)
GLORIA_SPLIT = (
    "Gloria al Padre, / Gloria al Hijo, / Gloria al Espíritu Santo.",
    "Como era en un principio, ahora y siempre, / por los siglos de los siglos.",
    "Amén.",
)


def build_items() -> list[dict]:
    s1_06_t, s1_06_b = load_shot_libro("s1", "S1-06")
    s3_00b_t, s3_00b_b = load_shot_libro("s3", "S3.00b")
    s3_02_t, s3_02_b = load_shot_libro("s3", "S3.02")
    s3_03_t, s3_03_b = load_shot_libro("s3", "S3.03")
    s3_05_t, s3_05_b = load_shot_libro("s3", "S3.05")

    s4_02_t, s4_02_b = load_shot_libro("s4", "S4.02")
    s4_04_t, s4_04_b = load_shot_libro("s4", "S4.04")
    s4_05_t, s4_05_b = load_shot_libro("s4", "S4.05")
    s4_07_t, s4_07_b = load_shot_libro("s4", "S4.07")

    s5_03_t, s5_03_b = load_shot_libro("s5", "S5.03")
    s5_10_t, s5_10_b = load_shot_libro("s5", "S5.10")

    # S7.02 pages are not part of this spec any more: see typeset_prayer_pages.py (D-080).

    s8_03_t, s8_03_b = load_shot_libro("s8", "S8.03")

    gozo_items = []
    for idx, shot_num in enumerate(range(3, 26, 2), start=1):
        gt, gb = load_shot_libro("s6", f"S6.{shot_num:02d}")
        gozo_items.append({
            "out": f"s6/S6-{idx:02d}.png",
            "ref": f"s6/S6-{idx:02d}.png",
            "title": gt,
            "body": gb,
            "drop_cap": True,
            "amen_centered": False,
            "resp_split": None,
        })

    return [
        {"out": "s1/S1-06.png", "ref": "s1/S1-06.png", "title": s1_06_t, "body": s1_06_b, "drop_cap": False, "amen_centered": False, "resp_split": None},
        {"out": "s3/S3-00b_salve.png", "ref": "s5/S5-salve.png", "title": s3_00b_t, "body": s3_00b_b, "drop_cap": True, "amen_centered": False, "resp_split": None},
        {"out": "s3/S3-03.png", "ref": "s3/S3-03.png", "title": s3_03_t, "body": s3_03_b, "drop_cap": True, "amen_centered": False, "resp_split": None},
        {"out": "s3/S3-05.png", "ref": "s3/S3-05.png", "title": s3_05_t, "body": s3_05_b, "drop_cap": False, "amen_centered": False, "resp_split": None},
        {"out": "s3/S3-04.png", "ref": "s3/S3-04.png", "title": s3_02_t, "body": s3_02_b, "drop_cap": False, "amen_centered": False, "resp_split": None},
        {"out": "s3/S3-03_gloria.png", "ref": "s3/S3-03.png", "title": "", "body": "", "drop_cap": True, "amen_centered": True, "resp_split": GLORIA_SPLIT},

        {"out": "s4/S4-02_p1.png", "ref": "s4/S4-02.png", "title": s4_02_t, "body": s4_02_b, "drop_cap": True, "amen_centered": False, "resp_split": None},
        {"out": "s4/S4-04_p1.png", "ref": "s4/S4-04.png", "title": "", "body": s4_04_b, "drop_cap": True, "amen_centered": False, "resp_split": None},
        {"out": "s4/S4-03_p1.png", "ref": "s4/S4-03.png", "title": "", "body": s4_05_b, "drop_cap": True, "amen_centered": False, "resp_split": None},
        {"out": "s4/S4-06.png", "ref": "s4/S4-06.png", "title": s4_07_t, "body": s4_07_b, "drop_cap": False, "amen_centered": False, "resp_split": None},

        {"out": "s5/S5-01.png", "ref": "s5/S5-01.png", "title": s5_03_t, "body": s5_03_b, "drop_cap": True, "amen_centered": False, "resp_split": None},
        {"out": "s5/S5-04_avemaria.png", "ref": "s5/S5-04.png", "title": "", "body": "", "drop_cap": True, "amen_centered": True, "resp_split": AVE_SPLIT},
        {"out": "s5/S5-02_sanjose.png", "ref": "s5/S5-02.png", "title": s5_10_t or "Oración a San José", "body": s5_10_b, "drop_cap": True, "amen_centered": True, "resp_split": None},
        {"out": "s5/S5-02_padrenuestro.png", "ref": "s5/S5-02.png", "title": "", "body": "", "drop_cap": True, "amen_centered": True, "resp_split": PADRE_SPLIT},
        {"out": "s5/S5-02_gloria.png", "ref": "s5/S5-02.png", "title": "", "body": "", "drop_cap": True, "amen_centered": True, "resp_split": GLORIA_SPLIT},

        # s7/S7-02_p1/p2 (Oración al Niño Jesús) are typeset by typeset_prayer_pages.py from their own clean spreads (D-080).
        {"out": "s7/S3-05_gloria.png", "ref": "s3/S3-05.png", "title": "", "body": "", "drop_cap": True, "amen_centered": True, "resp_split": GLORIA_SPLIT},
        {"out": "s8/S8-02.png", "ref": "s8/S8-02.png", "title": s8_03_t or "Misión del día", "body": s8_03_b, "drop_cap": False, "amen_centered": False, "resp_split": None},
    ] + gozo_items


def drop_cap_instruction(text: str, drop_cap: bool) -> str:
    if not drop_cap:
        return "NO ornate drop cap (just normal storybook body typography), "
    first_alpha = next((c for c in text if c.isalpha()), "")
    if not first_alpha:
        return "NO ornate drop cap (just normal storybook body typography), "
    if text.startswith("¡"):
        return (
            f'an ornate warm red-brown decorative storybook drop cap "{first_alpha}" for the first letter '
            f'(with the opening "¡" neatly placed right before the large ornate "{first_alpha}" so the opening word reads naturally), '
        )
    return f'an ornate warm red-brown decorative storybook drop cap "{first_alpha}" for the first letter, '


PERSPECTIVE_RULE = (
    "CRITICAL PERSPECTIVE & CURVATURE MATCH: Look carefully at the angle of this open book and its cream left page borders—the book sits in 3/4 perspective so the left page is slightly trapezoidal (narrower at the top, wider toward the bottom, with a curved arch into the center spine). "
    "Warp and align every line of text, drop cap, ornamental rule, and title to follow the EXACT 3/4 trapezoidal slant, perspective vanishing angle, and physical paper curvature of the left page margins so the printed ink sits congruently inside the floral border—NEVER place stiff flat upright rectangular text onto an angled page."
)


def build_prompt(item: dict) -> str:
    title = item["title"]
    drop_cap = item["drop_cap"]
    resp_split = item.get("resp_split")
    amen_centered = item.get("amen_centered")

    if resp_split:
        narr_txt, fam_txt, amen = resp_split
        clean_narr = " / ".join(line.strip() for line in narr_txt.splitlines() if line.strip())
        clean_fam = " / ".join(line.strip() for line in fam_txt.splitlines() if line.strip())
        cap_instr = drop_cap_instruction(clean_narr, drop_cap)
        break_instr = ' (start a new line at each "/", without printing the "/" character)' if (" / " in clean_narr or " / " in clean_fam) else ""
        return " ".join((
            "Edit this exact uploaded storybook image. Keep the entire book, wooden table, candlelight, colors, floral borders, and the right-page illustration 100% identical without changing anything. "
            "On the blank cream left page ONLY, typeset the responsive Spanish prayer below so it looks NATIVELY PRINTED onto the physical paper of this storybook "
            "(vintage letterpress ink absorbed into cream paper texture, subtle natural page curvature and soft gutter shadow across the ink, warm candlelight shading matching the paper, "
            f"{cap_instr}"
            "classic legible storybook serif font, well-fitted inside the floral border with generous clean margins, large and sharp enough to read from a TV sofa, NOT flat digital overlay text). "
            f"{PERSPECTIVE_RULE} "
            "Lay out TWO clearly separated sections on the left page: "
            f'First paragraph (dark brown ink #3b2a1a): "{clean_narr}". '
            "Then a generous blank vertical space and a thin delicate horizontal ornamental divider line. "
            'Below the divider, a small warm terracotta-red italic heading "Responde la familia:" (#8b3a22), '
            f'followed by the response paragraph in warm dark burgundy-brown ink (#6b2919) so the family immediately knows this is what they say: "{clean_fam}"{break_instr}. '
            f'At the bottom, finish with "{amen}" centered on its own line flanked by small delicate dot ornaments "· {amen} ·". '
            "Output wide 16:9. Do not skip, invent, or misspell a single word, punctuation mark, or Spanish accent."
        ).split())

    clean_body = " / ".join(line.strip() for line in item["body"].splitlines() if line.strip())
    amen_line = ""
    if amen_centered:
        clean_body, amen = strip_amen(clean_body)
        if amen:
            amen_line = f' At the very bottom below the paragraph, add "{amen}" centered on its own line flanked by tiny delicate dot ornaments "· {amen} ·" (do not repeat {amen} inside the paragraph above).'
    has_breaks = " / " in clean_body
    cap_instr = drop_cap_instruction(clean_body, drop_cap)
    title_instr = f'Title centered at the top with a subtle ornamental divider underneath: "{title}" — Body: ' if title else "Body: "
    break_instr = ' (start a new line at each "/", without printing the "/" character)' if has_breaks else ""
    right_edit = item.get("right_page_edit")
    base_rule = (
        f"Edit this exact uploaded storybook image. Keep the entire book, wooden table, candlelight, colors, and floral borders 100% identical. Replace the RIGHT page illustration with {right_edit}. "
        if right_edit else
        "Edit this exact uploaded storybook image. Keep the entire book, wooden table, candlelight, colors, floral borders, and the right-page illustration 100% identical without changing anything. "
    )
    return " ".join((
        base_rule +
        "On the blank cream left page ONLY, typeset the exact Spanish text below so it looks NATIVELY PRINTED onto the physical paper of this storybook "
        "(vintage letterpress dark brown ink #3b2a1a absorbed into the cream paper texture, subtle natural page curvature and soft gutter shadow across the ink, "
        f"warm candlelight shading matching the paper, {cap_instr}"
        "classic legible storybook serif font, well-fitted inside the floral border with generous clean margins, large and sharp enough to read from a TV sofa, NOT flat digital overlay text). "
        f"{PERSPECTIVE_RULE} "
        f'Text to print: {title_instr}"{clean_body}"{break_instr}.{amen_line} '
        "Output wide 16:9. Do not skip, invent, or misspell a single word, punctuation mark, or Spanish accent."
    ).split())
