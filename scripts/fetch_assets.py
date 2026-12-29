#!/usr/bin/env python3
"""Download, verify (SHA-256), and extract the reproducible asset packs from the private GitHub Release.

Requires: GitHub CLI (`gh`) authenticated with access to the private assets repo.

Usage:
  .venv/bin/python scripts/fetch_assets.py
  .venv/bin/python scripts/fetch_assets.py --only audio
  .venv/bin/python scripts/fetch_assets.py --repo KevinAndrey96/novena-navidad-assets --tag v1.0.0
  .venv/bin/python scripts/fetch_assets.py --dry-run
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT / ".env"
DEFAULT_REPO = "KevinAndrey96/novena-navidad-assets"
DEFAULT_TAG = "v1.0.0"


def env_get(key: str, default: str = "") -> str:
    if key in os.environ and os.environ[key].strip():
        return os.environ[key].strip()
    if ENV_PATH.is_file():
        m = re.search(rf"^{re.escape(key)}=(.*)$", ENV_PATH.read_text(encoding="utf-8"), re.M)
        if m and m.group(1).strip():
            return m.group(1).strip()
    return default


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_checksums(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) == 2:
            out[parts[1].lstrip("*").strip()] = parts[0].strip()
    return out


def safe_extract(archive: Path, dest_root: Path) -> int:
    root_resolved = dest_root.resolve()
    count = 0
    with tarfile.open(archive, "r:gz") as tf:
        members = tf.getmembers()
        for m in members:
            target = (root_resolved / m.name).resolve()
            if not str(target).startswith(str(root_resolved) + os.sep) and target != root_resolved:
                raise SystemExit(f"SECURITY ERROR: unsafe path in archive {archive.name}: {m.name}")
            if m.issym() or m.islnk():
                raise SystemExit(f"SECURITY ERROR: symlink/hardlink rejected in {archive.name}: {m.name}")
        tf.extractall(path=root_resolved, members=members)
        count = sum(1 for m in members if m.isfile())
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Restore Novena de Aguinaldos 4K runtime assets from GitHub Release.")
    parser.add_argument("--repo", default=env_get("ASSETS_REPO", DEFAULT_REPO), help="Private GitHub repo (owner/name)")
    parser.add_argument("--tag", default=env_get("ASSETS_TAG", DEFAULT_TAG), help="Release tag (e.g. v1.0.0)")
    parser.add_argument("--only", choices=("all", "visuals", "video", "images", "audio"), default="all")
    parser.add_argument("--keep-archives", action="store_true", help="Keep downloaded tar.gz files in assets/downloads/")
    parser.add_argument("--dry-run", action="store_true", help="Print actions without downloading")
    args = parser.parse_args()

    if not shutil.which("gh"):
        raise SystemExit("ERROR: `gh` CLI is required. Install it (https://cli.github.com/) and run `gh auth login`.")

    if args.only == "all":
        want = ["video", "images", "audio"]
    elif args.only == "visuals":
        want = ["video", "images"]
    else:
        want = [args.only]

    archives = [f"novena-assets-{k}-{args.tag}.tar.gz" for k in want]
    dl_dir = ROOT / "assets" / "downloads" / f"release_{args.tag}"

    print(f"Source : https://github.com/{args.repo}/releases/tag/{args.tag}")
    print(f"Packs  : {', '.join(archives)}")
    print(f"Dest   : {ROOT}")

    if args.dry_run:
        print("DRY RUN — no files downloaded or extracted.")
        return

    dl_dir.mkdir(parents=True, exist_ok=True)
    patterns = ["SHA256SUMS.txt", *archives]
    cmd = ["gh", "release", "download", args.tag, "--repo", args.repo, "--dir", str(dl_dir), "--clobber"]
    for pat in patterns:
        cmd.extend(["--pattern", pat])
    print("Downloading release assets via gh CLI...", flush=True)
    subprocess.run(cmd, check=True)

    checksums = parse_checksums(dl_dir / "SHA256SUMS.txt")
    for name in archives:
        p = dl_dir / name
        if not p.is_file():
            raise SystemExit(f"ERROR: Missing downloaded archive: {p}")
        expected = checksums.get(name)
        if not expected:
            raise SystemExit(f"ERROR: No SHA-256 entry for {name} in SHA256SUMS.txt")
        actual = sha256_file(p)
        if actual != expected:
            raise SystemExit(f"ERROR: SHA-256 mismatch for {name}\n  expected: {expected}\n  actual  : {actual}")
        print(f"OK SHA-256 verified: {name}")

    total_files = 0
    for name in archives:
        p = dl_dir / name
        print(f"Extracting {name}...", flush=True)
        n = safe_extract(p, ROOT)
        total_files += n
        print(f"  -> extracted {n} files")

    if not args.keep_archives:
        shutil.rmtree(dl_dir, ignore_errors=True)
        print("Cleaned temporary download archives.")

    print(f"\nSUCCESS: Restored {total_files} runtime asset files.")
    validate_script = ROOT / "scripts" / "validate.py"
    if validate_script.is_file():
        print("Running scripts/validate.py --sync...")
        subprocess.run([sys.executable, str(validate_script), "--sync"], check=True)


if __name__ == "__main__":
    main()
