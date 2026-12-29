#!/usr/bin/env python3
"""Export 1080p master MP4s to crisp 4K (3840x2160) for YouTube / Smart TV.

Uses Apple Silicon VideoToolbox HEVC hardware encoding (hevc_videotoolbox) by default
(~1.5–2 min per 20-min video on Apple M2 Pro) so YouTube unlocks the higher-bitrate
VP9/AV1 4K tier and displays the 4K badge on Smart TVs.

Usage:
  .venv/bin/python scripts/export_youtube_4k.py --days 9 --dry-run
  .venv/bin/python scripts/export_youtube_4k.py --days 9
  .venv/bin/python scripts/export_youtube_4k.py --all
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def build_cmd(
    src: Path,
    dst: Path,
    quality: int,
    software: bool,
) -> list[str]:
    vf = "scale=3840:2160:flags=lanczos,unsharp=3:3:0.35:3:3:0.0,format=yuv420p"
    cmd = [
        "ffmpeg", "-y",
        "-i", str(src),
        "-map", "0:v:0",
        "-map", "0:a:0",
        "-map_metadata", "0",
        "-map_chapters", "0",
        "-vf", vf,
    ]
    if software:
        cmd += ["-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p"]
    else:
        cmd += [
            "-c:v", "hevc_videotoolbox",
            "-q:v", str(quality),
            "-tag:v", "hvc1",
            "-allow_sw", "1",
        ]
    cmd += [
        "-c:a", "copy",
        "-movflags", "+faststart",
        str(dst),
    ]
    return cmd


def main() -> int:
    parser = argparse.ArgumentParser(description="Export 1080p Novena MP4s to 4K for YouTube/Smart TV.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--days", nargs="+", type=int, help="Day numbers to export (1–9).")
    group.add_argument("--all", action="store_true", help="Export all 9 days.")
    parser.add_argument("--in-dir", type=Path, default=ROOT / "output", help="Directory with dia_N_final.mp4.")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "output" / "youtube_4k", help="Output directory for 4K MP4s.")
    parser.add_argument("--quality", type=int, default=68, help="hevc_videotoolbox -q:v quality (1–100, default 68).")
    parser.add_argument("--software", action="store_true", help="Use CPU libx264 instead of Apple VideoToolbox HEVC.")
    parser.add_argument("--dry-run", action="store_true", help="Print ffmpeg commands without encoding.")
    args = parser.parse_args()

    if not 1 <= args.quality <= 100:
        print("Error: --quality must be between 1 and 100.", file=sys.stderr)
        return 2

    days = list(range(1, 10)) if args.all else sorted(set(args.days))
    for d in days:
        if not 1 <= d <= 9:
            print(f"Error: invalid day {d} (expected 1–9).", file=sys.stderr)
            return 2

    if not args.dry_run:
        args.out_dir.mkdir(parents=True, exist_ok=True)

    for d in days:
        src = args.in_dir / f"dia_{d}_final.mp4"
        dst = args.out_dir / f"dia_{d}_4k.mp4"
        if not src.is_file():
            print(f"MISSING input for Day {d}: {src}", file=sys.stderr)
            return 1
        cmd = build_cmd(src, dst, args.quality, args.software)
        print(f"=== Day {d}: {src.name} -> {dst} ===")
        print(" ".join(cmd))
        if not args.dry_run:
            subprocess.run(cmd, check=True)
            size_gb = dst.stat().st_size / 1e9
            print(f"DONE Day {d}: {dst} ({size_gb:.2f} GB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
