#!/usr/bin/env python3
"""Build music-only («Sin voz / Lee la familia») alternative audio tracks for YouTube Multi-Language Audio.

Produces exact-duration stereo tracks containing:
  - Alternating ambient beds (bed_recogimiento.mp3 + bed_recogimiento_b.mp3, crossfaded 2.0 s)
  - Gozos bed (bed_gozos.mp3) during block 6
  - All 12 Gozos chorus songs (gozos_estribillo.mp3) at the exact timestamps of each live video
  - Closing bed (outro_cierre.mp3; Día 9 uses outro_novena_finale.mp3) during block 9
  - ZERO narration voice clips (so families can read aloud together on the SAME YouTube URL!)

Usage:
  .venv/bin/python scripts/build_music_only_audio.py --days 1
  .venv/bin/python scripts/build_music_only_audio.py --all
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_full_day as rfd  # noqa: E402


def build_day(day: int, out_dir: Path, fmt: str = "m4a", bed_vol_db: float = -12.0, target_dur: float | None = None) -> Path:
    day_data = json.loads((ROOT / "days" / f"day_{day:02d}.json").read_text(encoding="utf-8"))
    values = {
        "day": str(day),
        "day_title": day_data["title"],
        "enunciado": day_data["enunciado"],
        "resumen": day_data["resumen_una_frase"],
        "enunciado_narracion": day_data["enunciado_narration_es"],
    }
    blocks = rfd.load_blocks(values, day)
    timeline_s = float(blocks[-1]["end_s"])
    total_s = float(target_dur) if target_dur else timeline_s

    work_dir = out_dir / f".work_sin_voz_d{day}"
    work_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"dia_{day}_sin_voz.{fmt}"

    try:
        # Collect clip durations strictly to preserve exact estribillo_starts() timing (zero voice mixed!).
        clips = rfd.collect_narration_clips(blocks, day)
        starts = rfd.estribillo_starts(blocks, clips)

        # Build silent stereo stem of exact duration total_s
        silent_wav = work_dir / "silent_stem.wav"
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                "-t", f"{total_s:.3f}",
                "-c:a", "pcm_s16le",
                str(silent_wav),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )

        # Overlay the 12 Gozos chorus songs cleanly on the silent stem (no narration!)
        fg_stem = silent_wav
        estribillo = ROOT / "assets" / "common" / "gozos_estribillo.mp3"
        if estribillo.is_file() and starts:
            fg_stem = rfd.overlay_estribillo(silent_wav, estribillo, starts, total_s, work_dir)

        # Build exact same timeline music bed as the narrated master
        bed_path = rfd.resolve_recogimiento_bed(day)
        bed_alt_name = "bed_recogimiento_b.mp3" if bed_path.name == "bed_recogimiento.mp3" else "bed_recogimiento.mp3"
        bed_alt_path = ROOT / "assets" / "common" / bed_alt_name
        bed_gozos_path = ROOT / "assets" / "common" / "bed_gozos.mp3"
        bed_cierre_path = rfd.resolve_cierre_bed(day)
        gozo_block = next((b for b in blocks if int(b["n"]) == 6), None)
        cierre_block = next((b for b in blocks if int(b["n"]) == 9), None)

        timeline_bed = rfd.build_timeline_bed(
            bed_path,
            bed_gozos_path if bed_gozos_path.is_file() else None,
            float(gozo_block["start_s"]) if gozo_block else 0.0,
            float(gozo_block["end_s"]) if gozo_block else 0.0,
            total_s,
            work_dir,
            bed_cierre=bed_cierre_path if bed_cierre_path.is_file() else None,
            cierre_start=float(cierre_block["start_s"]) if cierre_block else 0.0,
            cierre_end=float(cierre_block["end_s"]) if cierre_block else 0.0,
            bed_alt=bed_alt_path if bed_alt_path.is_file() else None,
        )

        # Mix: ambient bed softly at bed_vol_db, gently ducked under gozos_estribillo.mp3
        fade_out_a = max(total_s - 3.0, 0.0)
        fc = (
            f"[0:a]atrim=0:{timeline_s:.3f},asetpts=PTS-STARTPTS,apad=whole_dur={total_s:.3f},asplit=2[fg][sc];"
            f"[1:a]atrim=0:{timeline_s:.3f},asetpts=PTS-STARTPTS,apad=whole_dur={total_s:.3f},"
            f"volume={bed_vol_db:.1f}dB,afade=t=in:st=0:d=2.0,afade=t=out:st={fade_out_a:.2f}:d=3.0[bg];"
            f"[bg][sc]sidechaincompress=threshold=0.02:ratio=6.0:attack=40:release=400[ducked];"
            f"[fg][ducked]amix=inputs=2:duration=first:normalize=0:dropout_transition=2,"
            f"alimiter=limit=0.841:level=disabled[mixout]"
        )
        fc_file = work_dir / "sin_voz.filter.txt"
        fc_file.write_text(fc, encoding="utf-8")

        codec_args = (
            ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
            if fmt == "m4a"
            else (["-c:a", "libmp3lame", "-b:a", "192k"] if fmt == "mp3" else ["-c:a", "pcm_s16le"])
        )
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(fg_stem),
                "-i", str(timeline_bed),
                "-filter_complex_script", str(fc_file),
                "-map", "[mixout]",
                "-ar", "48000", "-ac", "2",
                *codec_args,
                "-t", f"{total_s:.3f}",
                str(out_path),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )

        actual_s = rfd.ffprobe_duration(out_path)
        drift = actual_s - total_s
        mb = out_path.stat().st_size / (1024 * 1024)
        print(f"Day {day}: {out_path.name} | {actual_s:.2f}s (target {total_s:.2f}s, drift {drift:+.2f}s) | {mb:.1f} MB | {len(starts)} gozos chorus plays")
        if abs(drift) > 0.25:
            raise SystemExit(f"ERROR: Duration drift {drift:+.2f}s exceeds 0.25s on Day {day}")
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)

    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build music-only («Sin voz») alternative audio tracks.")
    parser.add_argument("--days", default="1", help="Comma-separated day numbers (e.g. 1,2,3)")
    parser.add_argument("--all", action="store_true", help="Build all 9 days")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "output" / "audio_sin_voz")
    parser.add_argument("--format", choices=("m4a", "mp3", "wav"), default="m4a")
    parser.add_argument("--target-dur", type=float, default=None, help="Exact target duration override (single day)")
    args = parser.parse_args()

    days = list(range(1, 10)) if args.all else [int(x.strip()) for x in args.days.split(",") if x.strip()]
    out_dir = args.out_dir if args.out_dir.is_absolute() else (ROOT / args.out_dir)
    for d in days:
        build_day(d, out_dir, fmt=args.format, target_dur=args.target_dur if len(days) == 1 else None)


if __name__ == "__main__":
    main()
