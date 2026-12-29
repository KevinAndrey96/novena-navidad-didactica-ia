#!/usr/bin/env python3
"""Time the consideration reading (S4.02, S4.04, S4.05) from its voice so it flows without silences.

The consideration is one continuous reading split over 3 book pages. Each reader fragment starts
right after the previous one ends (a short breath inside a page, a slightly longer one across a
page turn) and every page lasts exactly as long as its voice.

Fragment lengths come from the recorded clips (assets/dia_N/narration/S4.0x_k.mp3, or
assets/common/narration for Day 2). Unrecorded fragments are estimated from the words per second
measured on the recorded ones; re-run this script after recording them.

Writes duration_s and caption times into the day_variants of assets/storyboard/s4/story.json
(Day 2 lives in the base shots) and rewrites the stale "persona sorteada" reader cues.

Usage: .venv/bin/python scripts/retime_readings.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S4_PATH = ROOT / "assets" / "storyboard" / "s4" / "story.json"
READING_IDS = ("S4.02", "S4.04", "S4.05")
BASE_DAY = 2
FIRST_HEAD_S = 1.0  # S4.02 opens with a fade from the day's church
PAGE_HEAD_S = 0.5
BREATH_S = 0.4
PAGE_TAIL_S = 0.4
LAST_TAIL_S = 1.5
FALLBACK_WPS = 2.6
CUE_FIRST = "Lee una persona de la familia; los demás escuchan"
CUE_NEXT = "Sigue leyendo la misma persona; los demás escuchan"


def probe(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)], text=True
    )
    return float(out.strip())


def clip_path(day: int, shot_id: str, index: int, count: int) -> Path | None:
    stem = f"{shot_id}_{index}" if count > 1 else shot_id
    folders = [ROOT / "assets" / f"dia_{day}" / "narration"]
    if day == BASE_DAY:
        folders.append(ROOT / "assets" / "common" / "narration")
    for folder in folders:
        path = folder / f"{stem}.mp3"
        if path.is_file():
            return path
    return None


def reading_shots(story: dict, day: int) -> dict[str, dict]:
    """Shots S4.02/04/05 as the day sees them (variant fields over the base shot)."""
    base = {s["id"]: s for s in story["shots"]}
    patch = story.get("day_variants", {}).get(str(day), {}).get("replace", {}) if day != BASE_DAY else {}
    return {sid: patch.get(sid) or base[sid] for sid in READING_IDS}


def fragments(shot: dict) -> list[dict]:
    return [c for c in shot["captions"] if c["kind"] == "lector"]


def measured_wps(story: dict) -> float:
    words, seconds = 0, 0.0
    for day in range(1, 10):
        for sid, shot in reading_shots(story, day).items():
            frags = fragments(shot)
            for k, cap in enumerate(frags, start=1):
                path = clip_path(day, sid, k, len(frags))
                if path is not None:
                    words += len(cap["text"].split())
                    seconds += probe(path)
    return words / seconds if seconds else FALLBACK_WPS


def retime_shot(day: int, sid: str, shot: dict, wps: float) -> tuple[float, list[str]]:
    """Rewrite caption times of one page; return its new length and a report."""
    frags = fragments(shot)
    head = FIRST_HEAD_S if sid == READING_IDS[0] else PAGE_HEAD_S
    tail = LAST_TAIL_S if sid == READING_IDS[-1] else PAGE_TAIL_S
    starts, report, clock = [], [], head
    for k, cap in enumerate(frags, start=1):
        path = clip_path(day, sid, k, len(frags))
        length = probe(path) if path else len(cap["text"].split()) / wps
        starts.append(round(clock, 2))
        report.append(f"{sid}_{k} at {clock:5.2f} len {length:5.2f} ({'clip' if path else 'estimate'})")
        clock += length + (BREATH_S if k < len(frags) else 0)
    for k, cap_start in enumerate(starts):
        text = frags[k]["text"]
        for cap in shot["captions"]:
            if cap["kind"] in ("libro", "lector") and cap["text"] == text:
                cap["at"] = cap_start
    cue = {"at": round(starts[0] + 1.0, 2), "kind": "familia", "text": CUE_FIRST if sid == READING_IDS[0] else CUE_NEXT}
    shot["captions"] = [c for c in shot["captions"] if c["kind"] != "familia"]
    shot["captions"].insert(next(i for i, c in enumerate(shot["captions"]) if c["kind"] == "lector") + 1, cue)
    return round(clock + tail, 2), report


def reclock_base(story: dict, lengths: dict[str, float]) -> None:
    clock = 0.0
    for shot in story["shots"]:
        length = lengths.get(shot["id"], shot["end_s"] - shot["start_s"])
        shot["start_s"], shot["end_s"] = round(clock, 2), round(clock + length, 2)
        clock += length
    story["total_s"] = round(clock, 2)
    by_id = {s["id"]: s for s in story["shots"]}
    for part in story["parts"]:
        part["start_s"] = by_id[part["shots"][0]]["start_s"]
        part["end_s"] = by_id[part["shots"][-1]]["end_s"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    story = json.loads(S4_PATH.read_text(encoding="utf-8"))
    wps = measured_wps(story)
    print(f"words per second (recorded clips): {wps:.2f}")
    for day in range(1, 10):
        shots = reading_shots(story, day)
        lengths: dict[str, float] = {}
        for sid, shot in shots.items():
            lengths[sid], report = retime_shot(day, sid, shot, wps)
            if day != BASE_DAY:
                shot["duration_s"] = lengths[sid]
            print(f"day {day} " + " | ".join(report) + f" -> page {lengths[sid]:.2f}s")
        if day == BASE_DAY:
            reclock_base(story, lengths)
    intros = [next(s for s in story["shots"] if s["id"] == "S4.01")]
    intros += [v["replace"]["S4.01"] for v in story.get("day_variants", {}).values() if "S4.01" in v.get("replace", {})]
    for intro in intros:
        for cap in intro.get("captions", []):
            if cap["kind"] == "familia" and "sorteado" in cap["text"]:
                cap["text"] = "Quien va a leer toma el libreto"
    for part in story["parts"]:
        if "purpose" in part:
            part["purpose"] = part["purpose"].replace("Lee la persona sorteada", "Lee una persona de la familia")
    if args.dry_run:
        return 0
    S4_PATH.write_text(json.dumps(story, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("updated", S4_PATH.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
