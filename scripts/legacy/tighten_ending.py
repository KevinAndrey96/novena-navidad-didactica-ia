#!/usr/bin/env python3
"""Tighten the prayer, mission and closing scenes to the real length of each day's voices (D-082).

* Benignísimo Dios (S3.03 / S3.05): the second reading starts right after the first one ends.
* Niño Jesús (S7.01 / S7.09): 4 s of silence for the petition, then the closing sign of the cross.
* Misión del día (S8): no silence between the scenes.
* Compartir (S9): the "compartir" narration is split in two scenes (typical dishes, then the family
  sharing), then goodbye, thanks and a short end screen.

Day 2 is the base day of the story files; every other day gets `duration_s` and its own caption times in
`day_variants`.

    .venv/bin/python scripts/tighten_ending.py
    .venv/bin/python scripts/validate.py --sync
"""
import copy
import json
import re
import subprocess
from pathlib import Path

from tighten_pauses import BASE_DAY, DAYS, ROOT, retime

DAY_ONLY = {"S3.00c", "S9.03", "S9.05"}  # common/ holds another day's words for these
PETITION_SILENCE_S = 4.0
FOODS = ROOT / "assets" / "common" / "comidas_tipicas.json"
SHORT_NAMES = {
    "co_natilla": "Natilla", "co_bunuelos": "Buñuelos", "co_mute": "Mute santandereano", "co_arroz_coco": "Arroz con coco",
    "co_encocado_pescado": "Encocado de pescado", "co_carne_llanera": "Carne a la llanera", "co_tamal": "Tamal",
    "co_cuy_asado": "Cuy asado", "co_manoco": "Mañoco", "co_ajiaco": "Ajiaco santafereño", "co_bandeja_paisa": "Bandeja paisa",
    "co_lechona": "Lechona tolimense", "co_sancocho_gallina": "Sancocho de gallina", "ec_hornado": "Hornado",
    "co_ponche_navideno": "Ponche navideño", "ve_hallaca": "Hallaca",
}


def clip(day: int, stem: str) -> float:
    base = stem.split("_")[0]
    own = ROOT / "assets" / f"dia_{day}" / "narration" / f"{stem}.mp3"
    common = ROOT / "assets" / "common" / "narration" / f"{stem}.mp3"
    path = own if own.is_file() else (None if base in DAY_ONLY else common)
    if path is None or not path.is_file():
        raise SystemExit(f"missing narration {stem} for day {day}")
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def sentence_break(day: int, stem: str) -> float:
    """Middle of the longest pause inside a clip (between its two sentences), in seconds."""
    path = ROOT / "assets" / f"dia_{day}" / "narration" / f"{stem}.mp3"
    total = clip(day, stem)
    log = subprocess.run(["ffmpeg", "-i", str(path), "-af", "silencedetect=noise=-35dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    pauses = [(s, e) for s, e in zip(starts, ends) if 0.25 * total < (s + e) / 2 < 0.75 * total]
    if not pauses:
        return round(total * 0.5, 2)
    s, e = max(pauses, key=lambda p: p[1] - p[0])
    return round((s + e) / 2, 2)


def set_at(caps: list[dict], kind: str, at: float, nth: int = 0, text: str | None = None) -> None:
    matches = [c for c in caps if c["kind"] == kind]
    if nth < len(matches):
        matches[nth]["at"] = round(at, 2)
        if text is not None:
            matches[nth]["text"] = text


def foods_label(day: int) -> str:
    table = json.loads(FOODS.read_text(encoding="utf-8"))["seleccion"]["por_dia"][str(day)]
    return "Hoy en la mesa\n" + " · ".join(SHORT_NAMES[x] for x in table)


def r(x: float) -> float:
    return round(x, 2)


# Each rule returns (shot length in seconds, edits applied in place to that day's captions).
def rule_s3_03(day: int, caps: list[dict]) -> float:
    d1, d2 = clip(day, "S3.03_1"), clip(day, "S3.03_2")
    at1 = 0.5
    at2 = r(at1 + d1 + 0.35)
    set_at(caps, "libro", at1, 0), set_at(caps, "narracion", at1, 0), set_at(caps, "familia", at1 + 1.0, 0)
    set_at(caps, "libro", at2, 1), set_at(caps, "narracion", at2, 1), set_at(caps, "familia", at2 + 1.5, 1)
    return r(at2 + d2 + 0.25)


def rule_s3_05(day: int, caps: list[dict]) -> float:
    d, lead = clip(day, "S3.05"), 0.3
    set_at(caps, "libro", lead), set_at(caps, "narracion", lead)
    set_at(caps, "familia", lead + 1.0, 0), set_at(caps, "familia", lead + d * 0.5, 1)
    return r(lead + d + 0.6)


def rule_s7_01(day: int, caps: list[dict]) -> float:
    d = clip(day, "S7.01")
    set_at(caps, "narracion", 0.5), set_at(caps, "pantalla", 0.5)
    return r(max(0.5 + d + 0.5, 3.0))


def rule_s7_09(day: int, caps: list[dict]) -> float:
    d1, d2 = clip(day, "S7.09_1"), clip(day, "S7.09_2")
    end1 = 0.5 + d1
    at2 = r(end1 + PETITION_SILENCE_S)
    set_at(caps, "narracion", 0.5, 0), set_at(caps, "familia", end1 + 0.3, 0), set_at(caps, "pantalla", end1 + 1.0, 0)
    set_at(caps, "narracion", at2, 1), set_at(caps, "pantalla", at2, 1), set_at(caps, "familia", at2, 1)
    return r(at2 + d2 + 0.8)


def simple(stem: str, lead: float, tail: float, minimum: float = 0.0):
    def rule(day: int, caps: list[dict]) -> float:
        d = clip(day, stem)
        for kind in ("narracion", "pantalla", "libro", "reflexion"):
            set_at(caps, kind, lead)
        return r(max(lead + d + tail, minimum))
    return rule


def rule_s8_04(day: int, caps: list[dict]) -> float:
    length = simple("S8.04", 0.3, 0.4)(day, caps)
    set_at(caps, "familia", min(4.5, length - 1.5))
    return length


def rule_s8_05(day: int, caps: list[dict]) -> float:
    d, lead = clip(day, "S8.05"), 0.3
    set_at(caps, "narracion", lead)
    set_at(caps, "familia", lead + d + 0.3)
    return r(lead + d + 0.3 + 1.8)


def rule_s9_01(day: int, caps: list[dict]) -> float:
    d = clip(day, "S9.01")
    set_at(caps, "narracion", 0.5), set_at(caps, "pantalla", 0.5), set_at(caps, "familia", 0.5 + d * 0.5)
    return r(0.5 + d + 0.5)


def rule_s9_02(day: int, caps: list[dict]) -> float:
    set_at(caps, "narracion", 0.4)
    set_at(caps, "pantalla", 0.4, 0, foods_label(day))
    return r(0.4 + sentence_break(day, "S9.02"))


def rule_s9_02b(day: int, caps: list[dict]) -> float:
    d = clip(day, "S9.02")
    set_at(caps, "pantalla", 0.2), set_at(caps, "familia", 0.6)
    return r(d - sentence_break(day, "S9.02") + 0.6)


def rule_s9_05(day: int, caps: list[dict]) -> float:
    d = clip(day, "S9.05")
    set_at(caps, "narracion", 0.4), set_at(caps, "pantalla", 0.9)
    return r(max(0.4 + d + 0.6, 3.6))


def rule_s9_06(day: int, caps: list[dict]) -> float:
    return 10.0


RULES = {
    "s3": {"S3.03": rule_s3_03, "S3.05": rule_s3_05},
    "s7": {"S7.01": rule_s7_01, "S7.09": rule_s7_09},
    "s8": {"S8.01": simple("S8.01", 0.5, 0.4), "S8.02": simple("S8.02", 0.5, 0.4), "S8.03": simple("S8.03", 0.5, 0.3),
           "S8.04": rule_s8_04, "S8.05": rule_s8_05},
    "s9": {"S9.01": rule_s9_01, "S9.02": rule_s9_02, "S9.02b": rule_s9_02b, "S9.05": rule_s9_05,
           "S9.03": simple("S9.03", 0.4, 0.9), "S9.06": rule_s9_06},
}


def process(section: str, rules: dict) -> None:
    path = ROOT / "assets" / "storyboard" / section / "story.json"
    story = json.loads(path.read_text(encoding="utf-8"))
    by_id = {s["id"]: s for s in story["shots"]}
    variants = story.setdefault("day_variants", {})
    for shot_id, rule in rules.items():
        shot = by_id[shot_id]
        # base day first, so the other days start from the already adjusted base captions
        for day in [BASE_DAY] + [d for d in DAYS if d != BASE_DAY]:
            replace = variants.setdefault(str(day), {"note": f"Día {day}: tiempos ajustados a la duración de su voz.", "replace": {}})["replace"]
            patch = replace.setdefault(shot_id, {})
            caps = copy.deepcopy(patch.get("captions") or shot["captions"])
            length = rule(day, caps)
            if day == BASE_DAY and "captions" not in patch:
                shot["captions"] = caps
                shot["end_s"] = r(shot["start_s"] + length)
                if not patch:
                    del replace[shot_id]
                continue
            patch["captions"] = caps
            patch["duration_s"] = length
            if day == BASE_DAY:
                shot["end_s"] = r(shot["start_s"] + length)
    retime(story)
    for day in list(variants):
        if not variants[day].get("replace"):
            del variants[day]
    path.write_text(json.dumps(story, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{section}: total {story['total_s']} s")


def main() -> int:
    for section, rules in RULES.items():
        process(section, rules)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
