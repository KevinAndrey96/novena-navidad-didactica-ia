#!/usr/bin/env python3
"""Build evergreen, family-only English titles & descriptions for all 9 live 4K videos.

Reuses exact chapter timestamps from assets/youtube/publish.json.
Zero AI/GitHub/year leakage (strictly enforced).

Usage:
  .venv/bin/python scripts/build_english_metadata.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB_PATH = ROOT / "assets" / "youtube" / "publish.json"
OUT_PATH = ROOT / "assets" / "youtube" / "english_metadata.json"
PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLdapk0_TyBXw"

EN_TITLES = {
    1: "Colombian Christmas Novena Day 1 | Complete with Voices & Gozos (4K)",
    2: "Colombian Christmas Novena Day 2 | Mary's Yes · Voices & Gozos (4K)",
    3: "Colombian Christmas Novena Day 3 | The Infant Jesus · Voices & Gozos (4K)",
    4: "Colombian Christmas Novena Day 4 | Jesus Prays in Mary's Womb (4K)",
    5: "Colombian Christmas Novena Day 5 | Mary's Waiting · Voices & Gozos (4K)",
    6: "Colombian Christmas Novena Day 6 | The Census & Bethlehem (4K)",
    7: "Colombian Christmas Novena Day 7 | The Journey to Bethlehem (4K)",
    8: "Colombian Christmas Novena Day 8 | No Room at the Inn in Bethlehem (4K)",
    9: "Colombian Christmas Novena Day 9 | Christmas Night · Complete (4K)",
}

EN_SUMMARIES = {
    1: "On Day 1, we contemplate how the Eternal Word chooses to become man out of love to save us.",
    2: "On Day 2, the angel Gabriel asks Mary to be the mother of Jesus, and she answers yes with trust.",
    3: "On Day 3, we contemplate the glorious soul and tiny humble body of the Infant Jesus.",
    4: "On Day 4, the Infant Jesus prays in silence from Mary's womb, teaching us true humility.",
    5: "On Day 5, Mary joyfully awaits seeing the face of Jesus, showing us how to welcome Him.",
    6: "On Day 6, the census guides Mary and Joseph toward Bethlehem, where the Messiah is to be born.",
    7: "On Day 7, Mary and Joseph walk the long road to Bethlehem carrying the unborn Creator of the universe.",
    8: "On Day 8, doors close in Bethlehem, yet Mary and Joseph keep their serene peace in God.",
    9: "On Day 9, Jesus is born on Christmas Night in a simple grotto as angels and shepherds adore Him.",
}

CHURCH_EN = {
    1: "Salt Cathedral of Zipaquirá, Colombia",
    2: "Church of Our Lady of the Rosary, Villa de Leyva, Colombia",
    3: "Metropolitan Cathedral of Medellín, Colombia",
    4: "Cathedral Basilica of Santa Marta, Colombia",
    5: "La Ermita Church, Cali, Colombia",
    6: "Las Lajas Sanctuary, Ipiales, Colombia",
    7: "Basilica of the National Voto, Quito, Ecuador",
    8: "Metropolitan Cathedral of Caracas, Venezuela",
    9: "Monserrate Sanctuary, Bogotá, Colombia",
}

CHAPTER_MAP = [
    ("Bienvenida", "Welcome & Opening Intention"),
    ("Oración para todos", "Sign of the Cross, Salve Regina & Opening Prayer"),
    ("Consideración", "Daily Consideration & Family Reflection"),
    ("Virgen", "Prayer to Mary & Saint Joseph"),
    ("Gozos", "The 12 Gozos & Chorus (Come, Come, Come!)"),
    ("Niño Jesús", "Prayer to the Infant Jesus"),
    ("Misión", "Daily Family Mission (Choose 1–4)"),
    ("Cierre", "Closing, Sharing & Blessing"),
]

BANNED = ("inteligencia artificial", "artificial intelligence", "github", "elevenlabs", "ffmpeg", "gemini", "chatgpt", "2025", "2026", "2027", "2028")


def translate_chapter_line(line: str, day: int) -> str:
    m = re.match(r"^(\d{2}:\d{2})\s+(.*)$", line.strip())
    if not m:
        return line
    ts, label = m.groups()
    low = label.lower()
    for key, en in CHAPTER_MAP:
        if key.lower() in low:
            if key == "Consideración":
                return f"{ts} Day {day} Consideration & Reflection"
            return f"{ts} {en}"
    return f"{ts} {label}"


def main() -> None:
    pub = json.loads(PUB_PATH.read_text(encoding="utf-8"))
    out = {"days": {}}
    for v in pub["days"]:
        d = int(v["day"])
        orig_desc = v.get("description", "")
        chapter_lines = [
            translate_chapter_line(ln, d)
            for ln in orig_desc.splitlines()
            if re.match(r"^\d{2}:\d{2}\s+", ln.strip())
        ]
        chapters_block = "\n".join(chapter_lines)
        desc = (
            f"Pray Day {d} of the traditional Colombian Christmas Novena (Novena de Aguinaldos) "
            f"with your family in 4K UHD — with warm family narration, full Gozos, and English & Spanish subtitles.\n\n"
            f"{EN_SUMMARIES[d]}\n"
            f"Featured sanctuary: {CHURCH_EN[d]}.\n\n"
            f"Full 9-Day Playlist (Days 1–9): {PLAYLIST_URL}\n"
            f"Turn on English subtitles using CC in the player.\n\n"
            f"Chapters:\n{chapters_block}\n\n"
            f"#ChristmasNovena #NovenaDeAguinaldos #CatholicFamily #ColombianChristmas #Advent"
        )
        title = EN_TITLES[d]
        assert len(title) <= 100, f"Title too long on Day {d}: {len(title)}"
        blob = f"{title}\n{desc}".lower()
        for bad in BANNED:
            if bad in blob:
                raise ValueError(f"Banned term {bad!r} leaked into English metadata Day {d}")
        out["days"][str(d)] = {"day": d, "title": title, "description": desc, "chapters_count": len(chapter_lines)}

    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_PATH.relative_to(ROOT)} (9 days, zero banned terms)")


if __name__ == "__main__":
    main()
