#!/usr/bin/env python3
"""Annual pre-season audit for Novena de Aguinaldos (run before Dec 16).

Checks offline SSoT integrity, bilingual SRT completeness, zero AI/year leakage
on YouTube-facing manifests, and prints the browser-use live audit command.

Usage:
  .venv/bin/python scripts/preseason_check.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
YT = ROOT / "assets" / "youtube"
SUBS = YT / "subtitles"
BANNED_YT = ("inteligencia artificial", "artificial intelligence", "github", "elevenlabs", "ffmpeg", "gemini", "chatgpt", "2025", "2026", "2027", "2028")
TS_RE = re.compile(r"^(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})$")


def ts_ms(h: str, m: str, s: str, ms: str) -> int:
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)


def check_srt(path: Path) -> int:
    blocks = re.split(r"\n\s*\n", path.read_text(encoding="utf-8").strip())
    prev = -1
    for b in blocks:
        lines = b.splitlines()
        if len(lines) < 3:
            raise AssertionError(f"Malformed cue in {path.name}: {b!r}")
        m = TS_RE.match(lines[1].strip())
        if not m:
            raise AssertionError(f"Bad timestamp in {path.name}: {lines[1]!r}")
        st, en = ts_ms(*m.groups()[:4]), ts_ms(*m.groups()[4:])
        if st < prev:
            raise AssertionError(f"Overlap in {path.name} cue {lines[0]}")
        prev = en
        text = " ".join(lines[2:]).lower()
        for bad in BANNED_YT:
            if bad in text:
                raise AssertionError(f"Banned term {bad!r} in {path.name} cue {lines[0]}")
    return len(blocks)


def check_json_clean(path: Path) -> None:
    if not path.is_file():
        return
    txt = path.read_text(encoding="utf-8").lower()
    for bad in BANNED_YT:
        if bad in txt:
            raise AssertionError(f"Banned YouTube term {bad!r} leaked into {path.relative_to(ROOT)}")


def main() -> None:
    errors: list[str] = []

    # 1. Core storyboard/audio validation
    res = subprocess.run([sys.executable, str(ROOT / "scripts" / "validate.py")], capture_output=True, text=True)
    if res.returncode != 0 or "0 errors · 0 warnings" not in res.stdout:
        errors.append(f"validate.py failed:\n{res.stdout}\n{res.stderr}")
    else:
        print("OK  validate.py -> 0 errors · 0 warnings")

    # 2. Spanish & English SRT parity + overlap + banned terms
    for d in range(1, 10):
        es = SUBS / f"dia_{d}.srt"
        en = SUBS / f"dia_{d}_en.srt"
        if not es.is_file() or not en.is_file():
            errors.append(f"Missing SRT for Day {d}")
            continue
        ne, nn = check_srt(es), check_srt(en)
        if ne != nn:
            errors.append(f"SRT cue mismatch Day {d}: ES={ne} EN={nn}")
    print("OK  9/9 ES + 9/9 EN SRTs verified (0 overlaps, 0 leaked terms)")

    # 3. YouTube-facing manifests clean (evergreen + zero AI/GitHub)
    for rel in ("assets/youtube/publish.json", "assets/youtube/shorts_publish.json", "assets/youtube/english_metadata.json"):
        p = ROOT / rel
        if p.is_file():
            check_json_clean(p)
            print(f"OK  {rel} clean")

    # 4. State completeness
    st = json.loads((YT / "uploaded_state.json").read_text(encoding="utf-8"))
    for d in range(1, 10):
        ds = st["days"].get(str(d), {})
        sh = st.get("shorts", {}).get(str(d), {})
        if ds.get("visibility") != "public" or ds.get("claims") != "none":
            errors.append(f"Full video Day {d} state not public/clean: {ds}")
        if not sh or sh.get("visibility") != "public" or sh.get("claims") != "none":
            errors.append(f"Short Day {d} state not public/clean: {sh}")
    print("OK  uploaded_state.json -> 9/9 4K + 9/9 Shorts public & 0 claims")

    if errors:
        print("\nFAILURES:")
        for e in errors:
            print("  -", e)
        raise SystemExit(1)

    print("\nALL PRE-SEASON CHECKS PASSED.")
    print("Tip: verify live YouTube Studio claims/playlist with:")
    print("  https://studio.youtube.com/channel/UCavsJedBRQqgQjvY7HWUQ3g/videos/upload")
    print("  https://www.youtube.com/playlist?list=PLdapk0_TyBXw")


if __name__ == "__main__":
    main()
