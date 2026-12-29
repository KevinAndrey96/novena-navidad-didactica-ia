#!/usr/bin/env python3
"""Post-process the per-day narration so every clip fits its window (D-069).

1. Mission and closing clips use the fixed pace chosen in D-067 (S8.* x1.15, S9.01-03 x1.10). Clips copied from
   the common files already have it; clips recorded later by another voice get it here.
2. Any clip that still ends less than 0.3 s before the next narration (or the end of the block) is sped up
   just enough (ffmpeg atempo, at most x1.12) so it fits.

Originals are kept as *_pre_tempo.mp3 / *_pre_fit.mp3 and the log entry records `post_process`.
Run: .venv/bin/python scripts/fit_narration.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import reading_plan  # noqa: E402

LOG_PATH = ROOT / "assets" / "generation_log.json"
FIXED_TEMPO = {**{f"S8.0{i}": 1.15 for i in range(1, 6)}, **{f"S9.0{i}": 1.10 for i in range(1, 4)}}
MAX_FIT = 1.12
MARGIN = 1.005  # keep a hair of room after rounding


def probe(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)], text=True
    )
    return round(float(out.strip()), 3)


def atempo(src: Path, dst: Path, factor: float) -> None:
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-filter:a", f"atempo={factor:.4f}", "-c:a", "libmp3lame", "-q:a", "2", str(dst)],
        check=True,
    )


def backup(path: Path, suffix: str) -> None:
    bak = path.with_name(f"{path.stem}_{suffix}{path.suffix}")
    if not bak.exists():
        shutil.copy2(path, bak)


def inherited(entry: dict, by_file: dict[str, dict]) -> str | None:
    seen = 0
    while entry and seen < 6:
        if entry.get("post_process"):
            return entry["post_process"]
        entry = by_file.get(entry.get("reused_from", ""))
        seen += 1
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    log = json.loads(LOG_PATH.read_text(encoding="utf-8"))
    entries = log["entries"]
    by_file = {e["file"]: e for e in entries.values() if e.get("type") == "narration_tts" and e.get("file")}
    plan = json.loads((ROOT / "days" / "reading_plan.json").read_text(encoding="utf-8"))["days"]
    changed = 0
    unfit: list[str] = []
    # Decide from the state before touching anything: copies of a raw clip must not look "already tempoed"
    # just because their source gets processed first.
    tempo_before = {rel: inherited(e, by_file) for rel, e in by_file.items()}
    for day in reading_plan.DAYS:
        clips = reading_plan.load_day_clips(day)
        for c in clips:
            rel = f"assets/dia_{day}/narration/{c['stem']}.mp3"
            path = ROOT / rel
            entry = by_file.get(rel)
            if not path.is_file() or entry is None:
                continue
            base_stem = c["stem"].split("_")[0]
            # 1) fixed pace for S8/S9 clips that do not have it yet
            fixed = FIXED_TEMPO.get(base_stem)
            tempo_note = tempo_before.get(rel)
            if fixed and not tempo_note:
                print(f"d{day} {c['stem']:9} fixed tempo x{fixed} ({plan[str(day)][c['stem']]})")
                if not args.dry_run:
                    backup(path, "pre_tempo")
                    tmp = path.with_suffix(".tmp.mp3")
                    atempo(path.with_name(f"{path.stem}_pre_tempo{path.suffix}"), tmp, fixed)
                    tmp.replace(path)
                    entry["post_process"] = f"ffmpeg atempo {fixed} (D-067); original kept as *_pre_tempo.mp3"
                    entry["duration_s"] = probe(path)
                    changed += 1
            elif tempo_note and not entry.get("post_process"):
                entry["post_process"] = tempo_note
            # 2) fit to the window
            dur = entry["duration_s"] if not args.dry_run or not fixed or tempo_note else entry["duration_s"] / (fixed or 1)
            if dur > c["window_s"] + 1e-6:
                need = dur / c["window_s"] * MARGIN
                if need <= MAX_FIT:
                    print(f"d{day} {c['stem']:9} fit x{need:.3f} ({dur:.2f}s > {c['window_s']:.2f}s)")
                    if not args.dry_run:
                        backup(path, "pre_fit")
                        tmp = path.with_suffix(".tmp.mp3")
                        atempo(path, tmp, need)
                        tmp.replace(path)
                        entry["post_process"] = (entry.get("post_process", "") + f" + atempo {need:.3f} fit (D-069)").strip(" +")
                        entry["duration_s"] = probe(path)
                        changed += 1
                else:
                    unfit.append(f"d{day} {c['stem']} needs x{need:.2f}")
    if not args.dry_run:
        LOG_PATH.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"changed={changed} unfit={unfit}")


if __name__ == "__main__":
    main()
