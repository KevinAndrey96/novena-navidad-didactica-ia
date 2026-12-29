#!/usr/bin/env python3
"""Inventory of every image shown in the 9 daily videos and whether it is animated (docs/ANIMATION_PLAN.md).

  build   refresh assets/animation_manifest.json from the real render blocks (keeps prompts, engine, status, notes)
  status  write docs/ANIMATION_STATUS.md from the manifest and the files on disk
  apply   read the review text exported by output/galeria_animaciones.html on stdin (approved, notes, loop mode)

Clips of pages live in assets/storyboard_video/pages/<image stem>.mp4 (found by render_full_day.resolve_page_video).
Status: pendiente -> generado (raw clip on disk) -> colocado (composited clip on disk) -> aprobado (producer set it).

Usage: .venv/bin/python scripts/animation_manifest.py build|status|apply
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_full_day as rfd  # noqa: E402

MANIFEST = ROOT / "assets" / "animation_manifest.json"
STATUS_DOC = ROOT / "docs" / "ANIMATION_STATUS.md"
GOZO_REVIEW = ROOT / "assets" / "gozo_review.json"
PAGES_DIR = ROOT / "assets" / "storyboard_video" / "pages"
CREDITS = {"gemini": 0, "flow720": 12, "flow360": 4}


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


def inventory() -> dict[str, dict]:
    """Every image of every day with its segments, from the same blocks the render uses."""
    items: dict[str, dict] = {}
    for day in range(1, 10):
        d = json.loads((ROOT / "days" / f"day_{day:02d}.json").read_text(encoding="utf-8"))
        values = {
            "day": str(day), "day_title": d["title"], "enunciado": d["enunciado"],
            "resumen": d["resumen_una_frase"], "enunciado_narracion": d["enunciado_narration_es"],
        }
        for block in rfd.load_blocks(values, day):
            for seg in rfd.expand_shot_segments(block):
                if not seg["img"]:
                    continue
                path = rfd.resolve_local_path(seg["img"])
                it = items.setdefault(path.stem, {"path": path, "days": set(), "blocks": set(), "seconds": defaultdict(float), "img_ids": set(), "segs": set()})
                it["segs"].add((day, seg["id"]))
                it["days"].add(day)
                it["blocks"].add(int(block["n"]))
                it["seconds"][day] += seg["end_s"] - seg["start_s"]
                it["img_ids"].add(seg.get("img_id", ""))
    return items


# Clean (blank left page) image of pages whose base cannot be guessed from the file name.
BASE_OVERRIDES = {
    "S3-00b_salve": "assets/storyboard_hd/s5/S5-salve.png",
    # typeset_common_pages reads the clean spread from storyboard_hd/<ref> (book_pages_spec ref), typeset_prayer_pages from S7-02a/b
    "S4-02_p1": "assets/storyboard_hd/s4/S4-02.png",
    "S4-03_p1": "assets/storyboard_hd/s4/S4-03.png",
    "S4-04_p1": "assets/storyboard_hd/s4/S4-04.png",
    "S5-02_sanjose": "assets/storyboard_hd/s5/S5-02.png",
    "S7-02_p1": "assets/storyboard_hd/s7/S7-02a.png",
    "S7-02_p2": "assets/storyboard_hd/s7/S7-02b.png",
}


def clean_base(path: Path) -> str:
    """Best guess of the clean (blank left page) image a book page was typeset from; empty if unknown."""
    stem = path.stem
    if stem in BASE_OVERRIDES:
        return BASE_OVERRIDES[stem]
    guesses = [path.parent.parent / "storyboard_hd" / path.parent.name / path.name]
    guesses += [ROOT / "assets" / "storyboard_hd" / path.parent.name / path.name]
    m = stem.split("-")[0]
    if m.startswith("D") and m[1:].isdigit():
        guesses.append(ROOT / "assets" / f"dia_{m[1:]}" / "book_clean_hd" / path.name)
    try:
        import typeset_response_pages as trp
        key = f"{path.parent.name}/{path.name}"
        if key in trp.PAGES:
            guesses.insert(0, ROOT / "assets" / trp.PAGES[key][0])
    except Exception:  # noqa: BLE001 - optional hint only
        pass
    for g in guesses:
        if g.is_file():
            return rel(g)
    return ""


def group_of(it: dict) -> str:
    if len(it["days"]) > 1:
        return "A"
    return "B" if 4 in it["blocks"] else "C"


def default_engine(group: str) -> str:
    return {"A": "gemini", "B": "flow720", "C": "flow360"}[group]


def existing_animated() -> list[dict]:
    """Clips that were animated before the page manifest (covers, gozos, churches, early shots)."""
    rows: list[dict] = []
    sv = ROOT / "assets" / "storyboard_video"
    for p in sorted((sv / "covers").glob("D*-S1-06.mp4")):
        rows.append({"id": p.stem, "kind": "portada", "file": rel(p)})
    for p in sorted((sv / "s6").glob("S6-*.mp4")):
        if "_bak" not in p.stem:
            rows.append({"id": p.stem, "kind": "gozo", "file": rel(p)})
    for p in sorted((ROOT / "assets" / "common" / "churches").glob("*.mp4")):
        rows.append({"id": p.stem, "kind": "iglesia", "file": rel(p)})
    for folder in ("s1", "s7"):
        for p in sorted((sv / folder).glob("S*.mp4")):
            rows.append({"id": p.stem, "kind": "escena", "file": rel(p)})
    return rows


def build() -> None:
    old = {}
    if MANIFEST.is_file():
        old = {e["id"]: e for e in json.loads(MANIFEST.read_text(encoding="utf-8"))["pages"]}
    pages = []
    for stem, it in sorted(inventory().items()):
        grp = group_of(it)
        is_book = "storyboard_text_hd" in str(it["path"]) or "book_pages_hd" in str(it["path"])
        days = sorted(it["days"])
        per_day = sum(it["seconds"].values()) / len(days)
        prev = old.get(stem, {})
        pages.append({
            "id": stem,
            "image": rel(it["path"]),
            "type": "libro" if is_book else "escena",
            "group": grp,
            "days": days,
            "blocks": sorted(it["blocks"]),
            "seconds_per_day": round(per_day, 1),
            "base": prev.get("base") or (clean_base(it["path"]) if is_book else rel(it["path"])),
            "engine": prev.get("engine") or default_engine(grp),
            "prompt": prev.get("prompt", ""),
            "loop": prev.get("loop", "pingpong"),
            "approved": prev.get("approved", False),
            "notes": prev.get("notes", ""),
            "animated_before": _legacy_animated(it),
        })
    MANIFEST.write_text(json.dumps({"pages": pages}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"manifest: {len(pages)} pages -> {rel(MANIFEST)}")


def _legacy_animated(it: dict) -> bool:
    """Some page shown by the render already resolves to a clip (church, gozo, cover, early shot)."""
    if rfd.resolve_page_video(rel(it["path"])):
        return False
    by_id = any(rfd.resolve_video_override(i) for i in it["img_ids"] if i)
    by_cover = any(rfd.resolve_cover_video(day, seg_id) for day, seg_id in it["segs"])
    return by_id or by_cover


def state_of(entry: dict) -> str:
    out = PAGES_DIR / f"{entry['id']}.mp4"
    raw_dir = PAGES_DIR / "gemini_raw"
    if entry.get("approved") and out.is_file():
        return "aprobado"
    if out.is_file():
        return "colocado"
    if (raw_dir / f"{entry['id']}.mp4").is_file() or (PAGES_DIR / "flow_raw" / f"{entry['id']}.mp4").is_file():
        return "generado"
    return "pendiente"


def status() -> None:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))["pages"]
    pending = [e for e in data if state_of(e) == "pendiente" and not e["animated_before"]]
    done = [e for e in data if state_of(e) != "pendiente"]
    legacy = [e for e in data if e["animated_before"]]
    sec_total = sum(e["seconds_per_day"] * len(e["days"]) for e in data)
    sec_anim = sum(e["seconds_per_day"] * len(e["days"]) for e in done + legacy)
    lines = [
        "# Estado de las animaciones",
        "",
        "Generado por `scripts/animation_manifest.py status` a partir de `assets/animation_manifest.json` y los archivos en disco. No editar a mano.",
        "Estados: **pendiente** · **generado** (clip crudo en disco) · **colocado** (clip con texto en `assets/storyboard_video/pages/`) · **aprobado** (el productor lo aprobó).",
        "",
        "## Resumen",
        "",
        f"- Imágenes distintas que aparecen en los 9 videos: **{len(data)}**.",
        f"- Animadas con este plan: **{len(done)}**. Ya tenían clip por otra vía (portada, gozo, iglesia, escena): **{len(legacy)}**. Pendientes: **{len(pending)}**.",
        f"- Tiempo en pantalla de estas imágenes animado: **{100 * sec_anim / sec_total:.0f} %** ({sec_anim / 60:.0f} de {sec_total / 60:.0f} min sumando los 9 días).",
    ]
    for grp, name, eng in (("A", "A · Comunes a los 9 días", "gemini"), ("B", "B · Consideración del día", "flow720"), ("C", "C · Misión y cierre", "flow360")):
        rows = [e for e in data if e["group"] == grp]
        credits = sum(CREDITS[e["engine"]] for e in rows if state_of(e) == "pendiente" and not e["animated_before"])
        lines += ["", f"## {name}", "", f"Pendientes: {sum(1 for e in rows if e in pending)} de {len(rows)} · créditos de Flow por gastar con el motor previsto: **{credits}**", ""]
        lines += ["| Imagen | Tipo | Días | s/día | Motor | Estado |", "|---|---|---|---|---|---|"]
        for e in sorted(rows, key=lambda x: -x["seconds_per_day"] * len(x["days"])):
            st = "animada antes" if e["animated_before"] else state_of(e)
            lines.append(f"| `{e['id']}` | {e['type']} | {len(e['days'])} | {e['seconds_per_day']} | {e['engine']} | {st} |")
    lines += ["", "## Clips que ya existían antes del plan", "", "| Clip | Tipo |", "|---|---|"]
    for r in existing_animated():
        lines.append(f"| `{r['file']}` | {r['kind']} |")
    STATUS_DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"status -> {rel(STATUS_DOC)}  animated {100 * sec_anim / sec_total:.0f}%  pending {len(pending)}")


def apply_review(text: str) -> None:
    """Apply the text exported by galeria_animaciones.html (APROBAR / REHACER / BUCLE sections) to the manifest."""
    doc = json.loads(MANIFEST.read_text(encoding="utf-8"))
    by_id = {e["id"]: e for e in doc["pages"]}
    gozos = json.loads(GOZO_REVIEW.read_text(encoding="utf-8")) if GOZO_REVIEW.is_file() else {}
    # gozo clips are not manifest pages: ids look like gozo_S6-05 and live in assets/gozo_review.json
    for n in range(1, 13):
        by_id[f"gozo_S6-{n:02d}"] = gozos.setdefault(f"S6-{n:02d}", {})
    section, changes = "", []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("("):
            continue
        if line.upper().startswith("APROBAR:"):
            section = "ok"
            line = line.split(":", 1)[1].strip()
            if not line or line.startswith("("):
                continue
        elif line.upper() in ("REHACER:", "BUCLE:"):
            section = line.upper().rstrip(":")
            continue
        if section == "ok":
            for pid in (p.strip() for p in line.split(",")):
                if pid in by_id:
                    by_id[pid]["approved"] = True
                    changes.append(f"aprobada {pid}")
        elif section == "REHACER":
            pid, _, note = (p.strip() for p in line.partition("|"))
            if pid in by_id:
                by_id[pid]["approved"] = False
                by_id[pid]["notes"] = f"rehacer: {note}" if note else "rehacer"
                changes.append(f"rehacer {pid}")
        elif section == "BUCLE":
            pid, _, mode = (p.strip() for p in line.partition("="))
            if pid in by_id and mode in ("pingpong", "crossfade"):
                by_id[pid]["loop"] = mode
                changes.append(f"bucle {pid} = {mode}")
    MANIFEST.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    GOZO_REVIEW.write_text(json.dumps({k: v for k, v in gozos.items() if v}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("\n".join(changes) or "sin cambios")


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build()
    elif cmd == "status":
        status()
    elif cmd == "apply":
        apply_review(sys.stdin.read())
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
