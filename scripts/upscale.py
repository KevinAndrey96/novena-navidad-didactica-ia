#!/usr/bin/env python3
"""Upscale storyboard, native-text book, and church images to 1920x1080 (Real-ESRGAN anime model).

Usage: .venv/bin/python scripts/upscale.py [--target storyboard|text|churches|all] [--only ID ...] [--force]

Runs Real-ESRGAN x4 anime (tools/realesrgan, painted-art model) and writes 1920x1080 PNGs.
Skips images whose HD copy is newer than the source. Backups (*_v1_, *_v2_) and *_timeout.png
are ignored.
"""
import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BIN = ROOT / "tools" / "realesrgan" / "realesrgan-ncnn-vulkan"
MODEL = "realesrgan-x4plus-anime"
TARGET = (1920, 1080)

TARGETS = {
    "storyboard": (ROOT / "assets" / "storyboard", "s[1-9]/S*.png", ROOT / "assets" / "storyboard_hd", True),
    "text": (ROOT / "assets" / "storyboard_text", "s[1-9]/*.png", ROOT / "assets" / "storyboard_text_hd", True),
    "churches": (ROOT / "assets" / "common" / "churches", "*.png", ROOT / "assets" / "common" / "churches_hd", False),
}


def candidates(target_name: str, only: set[str]) -> list[tuple[Path, Path]]:
    src, pattern, dst, nested = TARGETS[target_name]
    pairs = []
    if not src.is_dir():
        return pairs
    for path in sorted(src.glob(pattern)):
        if re.search(r"_v\d+", path.stem) or path.stem.endswith("_timeout"):
            continue
        if only and path.stem not in only:
            continue
        out = (dst / path.parent.name / path.name) if nested else (dst / path.name)
        pairs.append((path, out))
    return pairs


def upscale(path: Path, out: Path, force: bool) -> str:
    if out.is_file() and out.stat().st_mtime >= path.stat().st_mtime and not force:
        return "skip"
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        big = Path(tmp) / "x4.png"
        for attempt in range(3):  # the Vulkan binary sometimes crashes on the first try
            result = subprocess.run([str(BIN), "-i", str(path), "-o", str(big), "-n", MODEL, "-s", "4",
                                     "-m", str(BIN.parent / "models")], capture_output=True)
            if result.returncode == 0 and big.is_file():
                break
        else:
            return "failed"
        with Image.open(big) as image:
            image.convert("RGB").resize(TARGET, Image.LANCZOS).save(out, optimize=True)
    return "ok"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=[*TARGETS.keys(), "all"], default="storyboard")
    parser.add_argument("--only", nargs="*", default=[])
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if not BIN.is_file():
        print(f"missing {BIN}; download Real-ESRGAN ncnn-vulkan (see docs/PIPELINE.md)", file=sys.stderr)
        return 1
    names = list(TARGETS.keys()) if args.target == "all" else [args.target]
    only = set(args.only)
    total = 0
    for name in names:
        pairs = candidates(name, only)
        dst = TARGETS[name][2]
        for path, out in pairs:
            print(f"[{name}] {path.stem}: {upscale(path, out, args.force)}", flush=True)
        print(f"[{name}] {len(pairs)} images checked -> {dst}")
        total += len(pairs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
