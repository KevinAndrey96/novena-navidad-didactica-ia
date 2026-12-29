#!/usr/bin/env python3
"""Build English SRT subtitles (dia_1..9_en.srt) from Spanish SRTs + en_translations.json.

Preserves 100% identical cue indices and timestamps from assets/youtube/subtitles/dia_1..9.srt.
Runs strict QA checks (zero missing keys, zero overlaps, zero banned AI/year terms).

Usage:
  .venv/bin/python scripts/build_english_subtitles.py
"""
from __future__ import annotations

import json
import re
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB_DIR = ROOT / "assets" / "youtube" / "subtitles"
TRANS_PATH = SUB_DIR / "en_translations.json"

BANNED = ("github", "elevenlabs", "ffmpeg", "artificial intelligence", "inteligencia artificial", "2025", "2026", "2027", "gemini", "chatgpt")
TS_RE = re.compile(r"^(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})$")


def ts_to_ms(h: str, m: str, s: str, ms: str) -> int:
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)


def wrap_balanced(text: str, width: int = 44) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= width or not text:
        return text
    # Try balanced 2-line split first for Smart TV readability
    if len(text) <= width * 2 + 4:
        mid = len(text) // 2
        left_sp = text.rfind(" ", 0, mid + 6)
        right_sp = text.find(" ", max(0, mid - 5))
        candidates = [i for i in (left_sp, right_sp) if 0 < i < len(text) - 1]
        if candidates:
            split_at = min(candidates, key=lambda i: abs(i - mid))
            a, b = text[:split_at].strip(), text[split_at + 1:].strip()
            if len(a) <= width + 8 and len(b) <= width + 8:
                return f"{a}\n{b}"
    lines = textwrap.wrap(text, width=width, break_long_words=False, break_on_hyphens=False)
    return "\n".join(lines[:3])


def main() -> None:
    trans: dict[str, str] = json.loads(TRANS_PATH.read_text(encoding="utf-8"))
    missing: set[str] = set()

    for day in range(1, 10):
        src = SUB_DIR / f"dia_{day}.srt"
        dst = SUB_DIR / f"dia_{day}_en.srt"
        raw = src.read_text(encoding="utf-8").strip()
        blocks = re.split(r"\n\s*\n", raw)

        out_blocks: list[str] = []
        prev_end = -1
        for b in blocks:
            lines = b.splitlines()
            if len(lines) < 3:
                raise ValueError(f"Malformed SRT block in {src}: {b!r}")
            idx = lines[0].strip()
            ts_line = lines[1].strip()
            m = TS_RE.match(ts_line)
            if not m:
                raise ValueError(f"Invalid timestamp in {src}: {ts_line!r}")
            start_ms = ts_to_ms(*m.groups()[:4])
            end_ms = ts_to_ms(*m.groups()[4:])
            if start_ms < prev_end:
                raise ValueError(f"Timestamp overlap in {src} cue {idx}: {start_ms} < {prev_end}")
            prev_end = end_ms

            es_norm = re.sub(r"\s+", " ", " ".join(lines[2:])).strip()
            if es_norm not in trans:
                missing.add(es_norm)
                continue
            en_raw = trans[es_norm].strip()
            if not en_raw:
                # Intentional short-word fold into adjacent cue (e.g., split "de sentir,")
                en_wrapped = "…"
            else:
                en_wrapped = wrap_balanced(en_raw, width=44)
                low = en_wrapped.lower()
                for bad in BANNED:
                    if bad in low:
                        raise ValueError(f"Banned term {bad!r} in Day {day} cue {idx}: {en_wrapped!r}")

            out_blocks.append(f"{idx}\n{ts_line}\n{en_wrapped}")

        if missing:
            continue

        assert len(out_blocks) == len(blocks), f"Cue count mismatch on Day {day}"
        dst.write_text("\n\n".join(out_blocks) + "\n", encoding="utf-8")
        print(f"  OK -> {dst.relative_to(ROOT)} ({len(out_blocks)} cues, 0 overlaps)")

    if missing:
        print(f"ERROR: {len(missing)} missing translation keys:")
        for k in sorted(missing):
            print("  -", repr(k))
        raise SystemExit(1)

    print(f"Done: 9/9 English SRT files generated using {len(trans)} unique translations.")


if __name__ == "__main__":
    main()
