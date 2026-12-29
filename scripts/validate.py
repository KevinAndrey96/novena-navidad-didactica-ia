#!/usr/bin/env python3
"""Validate the project data and keep storyboard.json in sync with the story files.

Usage: .venv/bin/python scripts/validate.py [--sync]

Source of truth (see docs/SOURCE_OF_TRUTH.md):
  assets/storyboard/sN/story.json  -> timing, captions, parts (what happens, when)
  assets/storyboard/sN/prompts.json -> image prompts
  days/day_NN.json                 -> per-day content
  days/consideraciones_tradicionales.json -> traditional consideration texts

Checks: JSON validity, contiguous shots, parts cover shots, total_s, unique ids, book pages
<= 55 words, narration pace, image prompts for every image id, images on disk (info), days_index
titles. There are no total-duration limits on purpose. With --sync it rewrites the derived
numbers in storyboard.json (chapters, total, days_index titles).
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SB = ROOT / "assets" / "storyboard"
MAX_WORDS = 55
AVE_MARIA = "Dios te salve, María"
# Prayers the family chose to fit in fewer, denser pages (D-080): shot id -> max words per libro page.
PAGE_WORD_LIMIT_BY_SHOT = {"S7.02": 80}
# One narration clip spread over two scenes: the words-per-second check only sees half of it.
SPLIT_NARRATION_SHOTS = {"S9.02"}
MAX_WORDS_PER_SECOND = 3.2  # narration faster than this is hard to follow aloud
NARRATION_MIN_GAP_S = 0.3  # narration must end >= 0.3s before next narration or block end
BLOCK_IDS = ["bienvenida", "lector_azar", "oracion_todos_los_dias", "consideracion",
             "oracion_virgen_jose", "gozos", "oracion_nino", "mision_dia", "villancico"]


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.info: list[str] = []


def load(path: Path, report: Report) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        report.errors.append(f"{path.relative_to(ROOT)}: {exc}")
        return None


def mmss(seconds: float) -> str:
    return f"{int(seconds) // 60:02d}:{int(seconds) % 60:02d}"


def check_story(n: int, story: dict, report: Report) -> None:
    where = f"s{n}"
    shots = story["shots"]
    ids = [shot["id"] for shot in shots]
    if len(ids) != len(set(ids)):
        report.errors.append(f"{where}: duplicate shot ids")
    cursor = 0.0
    for shot in shots:
        if abs(shot["start_s"] - cursor) > 0.01:
            report.errors.append(f"{where} {shot['id']}: starts at {shot['start_s']} but previous ends at {cursor}")
        if shot["end_s"] <= shot["start_s"]:
            report.errors.append(f"{where} {shot['id']}: non-positive duration")
        cursor = shot["end_s"]
        check_captions(where, shot, report)
    if abs(cursor - story["total_s"]) > 0.01:
        report.errors.append(f"{where}: total_s {story['total_s']} but last shot ends at {cursor}")
    covered = [sid for part in story["parts"] for sid in part["shots"]]
    if sorted(covered) != sorted(ids):
        report.errors.append(f"{where}: parts do not cover the shots exactly")
    by_id = {shot["id"]: shot for shot in shots}
    for part in story["parts"]:
        members = [by_id[sid] for sid in part["shots"] if sid in by_id]
        if members and (abs(part["start_s"] - members[0]["start_s"]) > 0.01 or abs(part["end_s"] - members[-1]["end_s"]) > 0.01):
            report.errors.append(f"{where} part {part['id']}: times do not match its shots")


def check_captions(where: str, shot: dict, report: Report) -> None:
    duration = shot["end_s"] - shot["start_s"]
    spoken = 0
    for cap in shot["captions"]:
        if cap["at"] >= duration:
            report.errors.append(f"{where} {shot['id']}: caption at {cap['at']} s after the shot ends")
        if cap["kind"] == "libro":
            count = len(cap["text"].split())  # body only: the page title is a heading, not reading text
            limit = PAGE_WORD_LIMIT_BY_SHOT.get(shot["id"], MAX_WORDS)
            if count > limit and not cap["text"].startswith(AVE_MARIA):
                report.errors.append(f"{where} {shot['id']}: book page with {count} words (max {limit})")
        if cap["kind"] in ("narracion", "lector"):
            spoken += len(cap["text"].split())
    voiced = [c for c in shot["captions"] if c["kind"] in ("narracion", "lector")]
    if spoken and voiced and shot["id"] not in SPLIT_NARRATION_SHOTS:
        window = duration - min(c["at"] for c in voiced)
        if window > 0 and spoken / window > MAX_WORDS_PER_SECOND:
            report.warnings.append(f"{where} {shot['id']}: {spoken} words in {window:.0f} s ({spoken / window:.1f} words/s, hard to read aloud)")


def check_images(n: int, story: dict, report: Report) -> None:
    prompts = load(SB / f"s{n}" / "prompts.json", report)
    known = {shot["id"] for shot in prompts["shots"]} if prompts else set()
    missing = set()
    for shot in story["shots"]:
        img = shot.get("img", shot["id"])
        owner = img.split("-")[0].lower()
        if owner == f"s{n}" and img not in known:
            report.errors.append(f"s{n} {shot['id']}: image {img} has no prompt in prompts.json")
        if not (SB / owner / f"{img}.png").is_file():
            missing.add(img)
    if missing:
        report.info.append(f"s{n}: {len(missing)} images not generated yet: {', '.join(sorted(missing))}")


def check_days(report: Report) -> list[dict]:
    days = []
    for number in range(1, 10):
        day = load(ROOT / "days" / f"day_{number:02d}.json", report)
        if day:
            days.append(day)
    return days


def load_log_durations() -> dict[str, float]:
    log_path = ROOT / "assets" / "generation_log.json"
    if not log_path.is_file():
        return {}
    try:
        entries = json.loads(log_path.read_text(encoding="utf-8")).get("entries", {})
    except (OSError, json.JSONDecodeError):
        return {}
    out: dict[str, float] = {}
    for entry in entries.values():
        rel = entry.get("file")
        dur = entry.get("duration_s")
        if rel and isinstance(dur, (int, float)):
            out[rel] = float(dur)
    return out


def narration_starts(story: dict) -> list[tuple[str, float]]:
    """(clip stem, absolute start second) of every narration in a story, sorted by time."""
    narrs: list[tuple[str, float]] = []
    for shot in story.get("shots", []):
        if not shot.get("speaker"):
            continue
        narr_caps = [
            cap for cap in shot.get("captions", [])
            if cap.get("kind") == "narracion" and cap.get("text", "").strip()
        ]
        multi = len(narr_caps) > 1
        for idx, cap in enumerate(narr_caps, start=1):
            stem = f"{shot['id']}_{idx}" if multi else shot["id"]
            narrs.append((stem, float(shot["start_s"]) + float(cap.get("at", 0.0))))
    narrs.sort(key=lambda item: item[1])
    return narrs


def check_narration_fit(n: int, story: dict, durations: dict[str, float], report: Report) -> None:
    """Warn if a narration MP3 ends less than 0.3s before the next narration or block end.

    Each day is checked against its own timings (day_variants) and its own clips; the common
    clips are checked against the base story.
    """
    from build_storyboard_view import apply_day_variant

    targets = []
    for day_dir in sorted((ROOT / "assets").glob("dia_*")):
        day = int(day_dir.name.split("_")[1])
        targets.append((day_dir.name, apply_day_variant(story, day), f"assets/{day_dir.name}/narration/{{sid}}.mp3"))
    # common clips are only a fallback: older copies are ignored once every day owns its recording
    if not all((ROOT / "assets" / f"dia_{d}" / "narration").is_dir() for d in range(1, 10)):
        targets.append(("common", story, "assets/common/narration/{sid}.mp3"))
    for _, variant, template in targets:
        narrs = narration_starts(variant)
        block_end = float(variant["total_s"])
        for i, (sid, at_abs) in enumerate(narrs):
            limit = narrs[i + 1][1] if i + 1 < len(narrs) else block_end
            max_end = limit - NARRATION_MIN_GAP_S
            rel = template.format(sid=sid)
            dur = durations.get(rel)
            if dur is None or not (ROOT / rel).is_file():
                continue
            end_s = at_abs + dur
            if end_s > max_end:
                report.warnings.append(
                    f"s{n} {sid} ({rel}): narration ends at {end_s:.2f}s > limit {max_end:.2f}s (margin {max_end - end_s:+.2f}s)"
                )


def total_seconds(report: Report) -> tuple[float, list[float]]:
    starts, offset = [], 0.0
    durations = load_log_durations()
    for n in range(1, 10):
        story = load(SB / f"s{n}" / "story.json", report)
        if story is None:
            starts.append(offset)
            continue
        check_story(n, story, report)
        check_images(n, story, report)
        check_narration_fit(n, story, durations, report)
        starts.append(offset)
        if not story.get("omit_from_day"):
            offset += float(story["total_s"])
    return offset, starts


def runshow_table(starts: list[float]) -> str:
    rows = ["| # | Bloque | Duración | Capítulo YouTube | Planos |", "|---|--------|----------|------------------|--------|"]
    for index in range(9):
        story = json.loads((SB / f"s{index + 1}" / "story.json").read_text(encoding="utf-8"))
        if story.get("omit_from_day"):
            rows.append(f"| {index + 1} | {story['title']} | quitado | — | — |")
            continue
        total = int(story["total_s"])
        rows.append(f"| {index + 1} | {story['title']} | {total // 60}:{total % 60:02d} | `{mmss(starts[index])}` | {len(story['shots'])} |")
    return "\n".join(rows)


def sync_structure_doc(total: float, starts: list[float], report: Report) -> None:
    path = ROOT / "docs" / "STRUCTURE.md"
    text = path.read_text(encoding="utf-8")
    start, end = "<!-- AUTO:RUNSHOW -->", "<!-- /AUTO:RUNSHOW -->"
    if start not in text or end not in text:
        report.warnings.append("docs/STRUCTURE.md has no AUTO:RUNSHOW markers")
        return
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    minutes, seconds = divmod(int(total), 60)
    block = f"{start}\nDuración actual del Día 2: **{minutes}:{seconds:02d}** (suma de los planos; se actualiza con `validate.py --sync`).\n\n{runshow_table(starts)}\n{end}"
    path.write_text(head + block + tail, encoding="utf-8")
    report.info.append("docs/STRUCTURE.md run-of-show table synced")


def sync(total: float, starts: list[float], days: list[dict], report: Report) -> None:
    path = ROOT / "storyboard.json"
    data = load(path, report)
    if data is None:
        return
    for index, chapter in enumerate(data["chapters_template"]):
        chapter["at"] = mmss(starts[index])
    data["composition"]["total_planned_s"] = int(total)
    data["project"]["duration_min_s"] = None
    data["project"]["duration_max_s"] = None
    data["project"]["duration_note"] = "free length; no fixed limits (see docs/DECISION_LOG.md D-047)"
    for entry in data["days_index"]:
        day = next((d for d in days if d["day"] == entry["day"]), None)
        if day:
            entry["title"] = day["title"]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report.info.append("storyboard.json synced (chapters, total, days_index)")
    sync_structure_doc(total, starts, report)


def check_sync(total: float, starts: list[float], days: list[dict], report: Report) -> None:
    data = load(ROOT / "storyboard.json", report)
    if data is None:
        return
    if data["composition"].get("total_planned_s") != int(total):
        report.warnings.append(f"storyboard.json total_planned_s {data['composition'].get('total_planned_s')} != stories {int(total)} (run --sync)")
    for index, chapter in enumerate(data["chapters_template"]):
        if chapter["at"] != mmss(starts[index]):
            report.warnings.append(f"storyboard.json chapter {chapter['id']} at {chapter['at']} != {mmss(starts[index])} (run --sync)")
    for entry in data["days_index"]:
        day = next((d for d in days if d["day"] == entry["day"]), None)
        if day and day["title"] != entry["title"]:
            report.warnings.append(f"storyboard.json days_index day {entry['day']} title '{entry['title']}' != '{day['title']}' (run --sync)")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sync", action="store_true")
    args = parser.parse_args()
    report = Report()
    days = check_days(report)
    total, starts = total_seconds(report)
    if args.sync:
        sync(total, starts, days, report)
    else:
        check_sync(total, starts, days, report)
    for label, items in (("ERROR", report.errors), ("WARN", report.warnings), ("INFO", report.info)):
        for item in items:
            print(f"{label}: {item}")
    print(f"total {mmss(total)} ({int(total)} s) · {len(report.errors)} errors · {len(report.warnings)} warnings")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
