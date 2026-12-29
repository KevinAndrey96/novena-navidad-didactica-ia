#!/usr/bin/env python3
"""Remove dead time around the narration of the opening scenes (D-081).

Each listed shot gets: a short lead-in before the voice, and an end `tail` seconds after the voice
finishes. Clip lengths differ per day, so Day 2 (the base day of the story files) sets the shot length
in story.json and every other day gets `duration_s` in its day_variants.

    .venv/bin/python scripts/tighten_pauses.py
    .venv/bin/python scripts/validate.py --sync
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE_DAY = 2
DAYS = range(1, 10)

# section -> shot id -> (voice lead-in seconds, seconds of silence kept after the voice)
SHOTS = {
    "s1": {"S1-10": (0.5, 0.6), "S1-11": (0.3, 0.6)},
    "s3": {"S3.00a": (0.5, 0.9), "S3.00c": (0.5, 0.7), "S3.01": (0.5, 0.6), "S3.02": (0.5, 0.6)},
}
DAY_SPECIFIC_CLIPS = {"S3.00c"}  # no fallback to assets/common: it would speak another day's intention


def clip_seconds(day: int, shot_id: str) -> float | None:
    own = ROOT / "assets" / f"dia_{day}" / "narration" / f"{shot_id}.mp3"
    common = ROOT / "assets" / "common" / "narration" / f"{shot_id}.mp3"
    path = own if own.is_file() else (None if shot_id in DAY_SPECIFIC_CLIPS else (common if common.is_file() else None))
    if path is None:
        return None
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def retime_captions(shot_id: str, captions: list[dict], lead: float, voice_s: float) -> list[dict]:
    """Move the captions with the voice: everything at or after the old voice start shifts by the lead-in change."""
    narr = [c["at"] for c in captions if c["kind"] == "narracion"]
    if not narr:
        return captions
    delta = lead - min(narr)
    old_start = min(narr)
    out = []
    for cap in captions:
        cap = dict(cap)
        if cap["at"] >= old_start - 1e-9:
            cap["at"] = round(cap["at"] + delta, 2)
        if cap["kind"] == "familia" and shot_id == "S3.01":
            cap["at"] = 1.5
        if cap["kind"] == "familia" and shot_id == "S3.00c":
            cap["at"] = round(lead + 0.6 * voice_s, 1)
        out.append(cap)
    return out


def shot_length(day: int, shot_id: str, lead: float, tail: float, fallback: float) -> float:
    voice = clip_seconds(day, shot_id)
    return fallback if voice is None else round(lead + voice + tail, 2)


def retime(story: dict) -> None:
    clock = 0.0
    for shot in story["shots"]:
        length = shot["end_s"] - shot["start_s"]
        shot["start_s"], shot["end_s"] = round(clock, 2), round(clock + length, 2)
        clock += length
    story["total_s"] = round(clock, 2)
    by_id = {s["id"]: s for s in story["shots"]}
    for part in story["parts"]:
        part["start_s"] = by_id[part["shots"][0]]["start_s"]
        part["end_s"] = by_id[part["shots"][-1]]["end_s"]


def process(section: str, specs: dict[str, tuple[float, float]]) -> None:
    path = ROOT / "assets" / "storyboard" / section / "story.json"
    story = json.loads(path.read_text(encoding="utf-8"))
    by_id = {s["id"]: s for s in story["shots"]}
    variants = story.setdefault("day_variants", {})
    for shot_id, (lead, tail) in specs.items():
        shot = by_id[shot_id]
        voice_base = clip_seconds(BASE_DAY, shot_id) or 0.0
        shot["captions"] = retime_captions(shot_id, shot["captions"], lead, voice_base)
        base_len = shot_length(BASE_DAY, shot_id, lead, tail, shot["end_s"] - shot["start_s"])
        shot["end_s"] = round(shot["start_s"] + base_len, 2)
        for day in DAYS:
            replace = variants.setdefault(str(day), {"note": f"Día {day}: tiempos ajustados a la duración de su voz.", "replace": {}})["replace"]
            patch = replace.setdefault(shot_id, {})
            voice = clip_seconds(day, shot_id)
            if "captions" in patch:
                patch["captions"] = retime_captions(shot_id, patch["captions"], lead, voice or voice_base)
            if day != BASE_DAY or "captions" in patch:
                patch["duration_s"] = shot_length(day, shot_id, lead, tail, base_len)
            if not patch:
                del replace[shot_id]
    retime(story)
    for day in list(variants):
        if not variants[day].get("replace"):
            del variants[day]
    path.write_text(json.dumps(story, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{section}: total {story['total_s']} s")


def main() -> int:
    for section, specs in SHOTS.items():
        process(section, specs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
