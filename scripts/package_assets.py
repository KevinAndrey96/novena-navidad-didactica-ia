#!/usr/bin/env python3
"""Package the exact runtime assets required to reproduce all 9 4K videos bit-for-bit.

Creates 3 clean tar.gz archives (each well below GitHub Releases' 2 GiB limit) plus
SHA256SUMS.txt and MANIFEST_<tag>.json without modifying or deleting anything in assets/.

Excludes backups/raws/work dirs: *_bak*, *_old*, *_prev*, *_anterior*, *_amarillo*,
rechazados*, flow_raw, gemini_raw, *_work*, .DS_Store.

Usage:
  .venv/bin/python scripts/package_assets.py --out /path/to/out_dir [--tag v1.0.0]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import tarfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_ARCHIVE_BYTES = int(1.90 * 1024 * 1024 * 1024)  # 1.90 GiB safety margin under 2 GiB cap

EXCLUDE_SUBSTRINGS = (
    "_bak",
    "_old",
    "_prev",
    "_anterior",
    "_amarillo",
    "rechazados",
    "flow_raw",
    "gemini_raw",
    "_work",
    "_missing",
    "_timeout",
    ".DS_Store",
)

MUSIC_FILES = (
    "assets/common/bed_recogimiento.mp3",
    "assets/common/bed_recogimiento_b.mp3",
    "assets/common/bed_gozos.mp3",
    "assets/common/gozos_estribillo.mp3",
    "assets/common/outro_cierre.mp3",
    "assets/common/outro_novena_finale.mp3",
)


def is_clean(path: Path) -> bool:
    rel = path.relative_to(ROOT).as_posix()
    return not any(tok in rel for tok in EXCLUDE_SUBSTRINGS)


def collect_files(paths: list[Path], exts: set[str] | None = None) -> list[Path]:
    found: set[Path] = set()
    for target in paths:
        if not target.exists():
            continue
        if target.is_file():
            if is_clean(target) and (exts is None or target.suffix.lower() in exts):
                found.add(target)
        else:
            for f in target.rglob("*"):
                if f.is_file() and is_clean(f) and (exts is None or f.suffix.lower() in exts):
                    found.add(f)
    return sorted(found, key=lambda p: p.relative_to(ROOT).as_posix())


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_required_assets(all_rels: set[str]) -> None:
    missing: list[str] = []
    # Music beds
    for m in MUSIC_FILES:
        if m not in all_rels:
            missing.append(m)
    # Counter MP4 & family reference
    for req in (
        "assets/common/lector_azar_counter.mp4",
        "assets/storyboard/characters/FAMILIA.png",
    ):
        if req not in all_rels:
            missing.append(req)
    # 9 days must have narration + book_pages_hd + scenes_hd
    for d in range(1, 10):
        prefix = f"assets/dia_{d}/"
        if not any(r.startswith(prefix + "narration/") and r.endswith(".mp3") for r in all_rels):
            missing.append(f"{prefix}narration/*.mp3")
        if not any(r.startswith(prefix + "book_pages_hd/") and r.endswith(".png") for r in all_rels):
            missing.append(f"{prefix}book_pages_hd/*.png")
        if not any(r.startswith(prefix + "scenes_hd/") and r.endswith(".png") for r in all_rels):
            missing.append(f"{prefix}scenes_hd/*.png")
    # All 12 unique estribillos (S6-13 in s6/, S6-13b..l in pages/)
    for st in ["S6-13"] + [f"S6-13{ch}" for ch in "bcdefghijkl"]:
        if not (
            f"assets/storyboard_video/s6/{st}.mp4" in all_rels
            or f"assets/storyboard_video/pages/{st}.mp4" in all_rels
        ):
            missing.append(f"assets/storyboard_video/(s6|pages)/{st}.mp4")
    # 9 churches labeled PNGs
    churches = json.loads((ROOT / "assets/common/churches.json").read_text(encoding="utf-8"))
    for cid in churches["day_rotation_consideracion"].values():
        p = f"assets/common/churches_labeled/{cid}.png"
        if p not in all_rels:
            missing.append(p)
    if missing:
        raise SystemExit(f"ERROR: Missing required runtime assets:\n  - " + "\n  - ".join(missing))


def build_archive(out_path: Path, files: list[Path], compresslevel: int = 1) -> tuple[int, str]:
    with tarfile.open(out_path, "w:gz", compresslevel=compresslevel) as tf:
        for f in files:
            arcname = f.relative_to(ROOT).as_posix()
            tf.add(f, arcname=arcname, recursive=False)
    sz = out_path.stat().st_size
    if sz > MAX_ARCHIVE_BYTES:
        raise SystemExit(
            f"ERROR: {out_path.name} is {sz / (1024**3):.2f} GiB (exceeds safety limit {MAX_ARCHIVE_BYTES / (1024**3):.2f} GiB)"
        )
    digest = sha256_file(out_path)
    return sz, digest


def main() -> None:
    parser = argparse.ArgumentParser(description="Package runtime assets for private GitHub Release backup.")
    parser.add_argument("--out", required=True, help="Output directory for archives & checksums")
    parser.add_argument("--tag", default="v1.0.0", help="Release tag version (default: v1.0.0)")
    args = parser.parse_args()

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    video_files = collect_files(
        [
            ROOT / "assets/storyboard_video",
            ROOT / "assets/common/churches",
            ROOT / "assets/common/lector_azar_counter.mp4",
        ],
        exts={".mp4"},
    )
    image_files = collect_files(
        [
            ROOT / "assets/storyboard_hd",
            ROOT / "assets/storyboard_text_hd",
            ROOT / "assets/storyboard/characters/FAMILIA.png",
            ROOT / "assets/covers_tone_hd",
            ROOT / "assets/common/churches",
            ROOT / "assets/common/churches_hd",
            ROOT / "assets/common/churches_labeled",
            ROOT / "assets/common/book_clean_hd",
            *[ROOT / f"assets/dia_{d}/book_clean_hd" for d in range(1, 10)],
            *[ROOT / f"assets/dia_{d}/book_pages_hd" for d in range(1, 10)],
            *[ROOT / f"assets/dia_{d}/scenes_hd" for d in range(1, 10)],
        ],
        exts={".png", ".jpg", ".jpeg"},
    )
    audio_files = collect_files(
        [
            *[ROOT / f"assets/dia_{d}/narration" for d in range(1, 10)],
            ROOT / "assets/common/narration",
            *[ROOT / m for m in MUSIC_FILES],
        ],
        exts={".mp3", ".wav"},
    )

    all_rels = {f.relative_to(ROOT).as_posix() for f in (video_files + image_files + audio_files)}
    verify_required_assets(all_rels)
    print(f"Verified required runtime assets across all 9 days ({len(all_rels)} files total).")

    packs = [
        (f"novena-assets-video-{args.tag}.tar.gz", video_files, 1),
        (f"novena-assets-images-{args.tag}.tar.gz", image_files, 1),
        (f"novena-assets-audio-{args.tag}.tar.gz", audio_files, 1),
    ]

    checksum_lines: list[str] = []
    manifest_packs: list[dict] = []
    total_archive_bytes = 0

    for name, files, lvl in packs:
        raw_bytes = sum(f.stat().st_size for f in files)
        out_path = out_dir / name
        print(f"Packing {name} ({len(files)} files, {raw_bytes / (1024**2):.1f} MB raw)...", flush=True)
        sz, digest = build_archive(out_path, files, compresslevel=lvl)
        total_archive_bytes += sz
        print(f"  -> {sz / (1024**2):.1f} MB compressed | sha256:{digest[:12]}...", flush=True)
        checksum_lines.append(f"{digest}  {name}")
        manifest_packs.append(
            {
                "name": name,
                "file_count": len(files),
                "raw_bytes": raw_bytes,
                "archive_bytes": sz,
                "sha256": digest,
            }
        )

    sums_path = out_dir / "SHA256SUMS.txt"
    sums_path.write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")

    manifest = {
        "project": "novena-navidad-didactica",
        "tag": args.tag,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "total_files": len(all_rels),
        "total_archive_bytes": total_archive_bytes,
        "excluded_patterns": list(EXCLUDE_SUBSTRINGS),
        "packs": manifest_packs,
    }
    manifest_path = out_dir / f"MANIFEST_{args.tag}.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"\nDONE! Total archive size: {total_archive_bytes / (1024**2):.1f} MB ({total_archive_bytes / (1024**3):.2f} GiB)")
    print(f"Checksums: {sums_path}")
    print(f"Manifest : {manifest_path}")


if __name__ == "__main__":
    main()
