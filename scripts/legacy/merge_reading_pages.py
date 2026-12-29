#!/usr/bin/env python3
"""Merge consecutive reading shots into one shot with fewer, longer pages.

Usage: python3 scripts/merge_reading_pages.py
Idempotent: groups whose first shot id is already merged (marker "merged") are skipped.
"""
import itertools
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAX_WORDS = 55
OLD_BOX = [0.12, 0.17, 0.35, 0.66]
NEW_BOX = [0.09, 0.12, 0.40, 0.76]
# (block, [shot ids], image, repaginate)
GROUPS = [
    (3, ["S3.03", "S3.04"], "S3-03", True),
    (3, ["S3.05", "S3.06"], "S3-05", True),
    (3, ["S3.08", "S3.09", "S3.10"], None, False),
    (4, ["S4.02", "S4.03"], "S4-02", True),
    (4, ["S4.04", "S4.05", "S4.06"], "S4-04", True),
    (5, ["S5.03", "S5.04", "S5.05"], "S5-01", True),
    (5, ["S5.10", "S5.11"], "S5-02", True),
    (7, ["S7.02", "S7.03", "S7.04", "S7.05"], "S7-02", True),
    (7, ["S7.06", "S7.07", "S7.08"], None, False),
]


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?;:])\s+|\n", text)
    return [p.strip() for p in parts if p.strip()]


def paginate(text: str) -> list[str]:
    """Split on sentence ends into the fewest pages, minimising the longest page."""
    sents = sentences(text)
    counts = [len(x.split()) for x in sents]
    pages_n = max(1, math.ceil(sum(counts) / MAX_WORDS))
    while True:
        best = None
        for cuts in itertools.combinations(range(1, len(sents)), pages_n - 1):
            bounds = (0, *cuts, len(sents))
            sizes = [sum(counts[bounds[i]:bounds[i + 1]]) for i in range(pages_n)]
            score = (max(sizes), max(sizes) - min(sizes))
            if best is None or score < best[0]:
                best = (score, bounds)
        if best[0][0] <= MAX_WORDS or pages_n >= len(sents):
            break
        pages_n += 1
    bounds = best[1]
    return [" ".join(sents[bounds[i]:bounds[i + 1]]) for i in range(pages_n)]


def retime(shot: dict, texts: list[str]) -> None:
    """Rebuild the page and voice captions of a shot from the given reading text."""
    dur = shot["end_s"] - shot["start_s"]
    voice_kind = next((c["kind"] for c in shot["captions"] if c["kind"] in ("narracion", "lector")), "narracion")
    title = next((c.get("title", "") for c in shot["captions"] if c["kind"] == "libro"), "")
    keep = [c for c in shot["captions"] if c["kind"] not in ("libro", "narracion", "lector")]
    pages = paginate(" ".join(texts))
    total = sum(len(p.split()) for p in pages)
    done = 0
    for k, page in enumerate(pages):
        at = round(1.0 + (done / total) * (dur - 2.0), 1) if k else 1.0
        done += len(page.split())
        keep += [{"at": at, "kind": "libro", "title": title if k == 0 else "", "text": page},
                 {"at": at, "kind": voice_kind, "text": page}]
    shot["captions"] = sorted(keep, key=lambda c: c["at"])


def merge(story: dict, ids: list[str], img: str | None, repaginate: bool) -> None:
    by_id = {s["id"]: s for s in story["shots"]}
    first = by_id[ids[0]]
    if first.get("merged"):
        if repaginate:  # re-run pagination with the current limits
            retime(first, [c["text"] for c in first["captions"] if c["kind"] == "libro"])
        return
    group = [by_id[i] for i in ids]
    last = group[-1]
    start, end = first["start_s"], last["end_s"]
    dur = end - start
    caps, texts, title, voice_kind = [], [], "", "narracion"
    for shot in group:
        off = shot["start_s"] - start
        has_book = any(c["kind"] == "libro" for c in shot["captions"])
        for c in shot["captions"]:
            if repaginate and has_book and c["kind"] in ("libro", "narracion", "lector"):
                if c["kind"] == "libro":
                    texts.append(c["text"]); title = title or c.get("title", "")
                else:
                    voice_kind = c["kind"]
                continue
            new = dict(c); new["at"] = round(c["at"] + off, 1)
            if c["kind"] == "libro" and any(x["kind"] == "libro" and x["text"] == c["text"] for x in caps):
                continue
            caps.append(new)
    first_caps = caps
    caps.sort(key=lambda c: c["at"])
    first["captions"] = caps
    first["end_s"] = end
    first["merged"] = ids
    if repaginate:
        retime(first, texts)
    first["book"] = True
    if img:
        first["img"] = img
    first["what"] = first["what"] if len(group) == 1 else first["what"] + " (plano continuo, el texto cambia de página sin cambiar la ilustración)"
    story["shots"] = [s for s in story["shots"] if s["id"] not in ids[1:]]
    for part in story["parts"]:
        part["shots"] = [i for i in part["shots"] if i not in ids[1:]]


def main() -> None:
    for n in range(1, 10):
        path = ROOT / "assets" / "storyboard" / f"s{n}" / "story.json"
        story = json.loads(path.read_text(encoding="utf-8"))
        for block, ids, img, repag in GROUPS:
            if block == n:
                merge(story, ids, img, repag)
        for shot in story["shots"]:
            if shot.get("left_page_box") == OLD_BOX:
                shot["left_page_box"] = NEW_BOX
        path.write_text(json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"s{n}: {len(story['shots'])} planos")


if __name__ == "__main__":
    main()
