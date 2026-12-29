#!/usr/bin/env python3
"""Build output/storyboard.html: animatic + sectioned shot list for the whole day (blocks 1-9).

Usage: .venv/bin/python scripts/build_storyboard_view.py [--day 2]

Reads assets/storyboard/s1..s9/story.json (parts, shots, captions) and days/day_NN.json
(enunciado, resumen). Images are looked up by image id (S3-02 -> assets/storyboard/s3/S3-02.png);
missing ones render as placeholders. Local only (output/ is gitignored).
"""
import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SB = ROOT / "assets" / "storyboard"
OUT = ROOT / "output" / "storyboard.html"
BLOCK_NAMES = {
    1: "Bienvenida", 2: "Lector al azar", 3: "Oración para todos los días", 4: "Consideración del día",
    5: "Virgen y San José", 6: "Gozos", 7: "Niño Jesús", 8: "Misión del día", 9: "Compartir y cierre",
}
MAX_WORDS = 55
AVE_MARIA = "Dios te salve, María"  # 46 words, kept on one page on purpose
NATIVE_TEXT_BY_SHOT = {
    "S1-06": "s1/S1-06.png",
    "S3.00b": "s3/S3-00b_salve.png",
    "S3.02": "s3/S3-04.png",
    "S3.03": "s3/S3-03.png",
    "S3.05": "s3/S3-05.png",
    "S3.08": "s3/S3-03_gloria.png",
    "S4.02": "s4/S4-02_p1.png",
    "S4.04": "s4/S4-04_p1.png",
    "S4.05": "s4/S4-03_p1.png",
    "S4.07": "s4/S4-06.png",
    "S5.03": "s5/S5-01.png",
    "S5.06": "s5/S5-04_avemaria.png",
    "S5.07": "s5/S5-04_avemaria.png",
    "S5.08": "s5/S5-04_avemaria.png",
    "S5.10": "s5/S5-02_sanjose.png",
    "S5.12": "s5/S5-02_padrenuestro.png",
    "S5.13": "s5/S5-04_avemaria.png",
    "S5.14": "s5/S5-02_gloria.png",
    **{f"S6.{3 + 2 * i:02d}": f"s6/S6-{i + 1:02d}.png" for i in range(12)},
    "S7.06": "s7/S3-05_gloria.png",
    "S8.03": "s8/S8-02.png",
}
NATIVE_PAGES_BY_SHOT = {
    "S7.02": [("s7/S7-02_p1.png", 0.0), ("s7/S7-02_p2.png", 28.5)],
}
NATIVE_TEXT_BY_DAY_SHOT = {
    2: {"S4.07": "dia_2/book_pages_hd/D2-S4-07.png"},  # every day has its own "Para reflexionar" illustration (D-081)
    1: {
        "S1-06": "dia_1/book_pages_hd/D1-S1-06.png",
        "S4.02": "dia_1/book_pages_hd/D1-S4-02.png",
        "S4.04": "dia_1/book_pages_hd/D1-S4-04.png",
        "S4.05": "dia_1/book_pages_hd/D1-S4-05.png",
        "S4.07": "dia_1/book_pages_hd/D1-S4-07.png",
        "S8.03": "dia_1/book_pages_hd/D1-S8-02.png",
        "S8.04": "dia_1/book_pages_hd/D1-S8-02.png",
    },
    3: {
        "S1-06": "dia_3/book_pages_hd/D3-S1-06.png",
        "S4.02": "dia_3/book_pages_hd/D3-S4-02.png",
        "S4.04": "dia_3/book_pages_hd/D3-S4-04.png",
        "S4.05": "dia_3/book_pages_hd/D3-S4-05.png",
        "S4.07": "dia_3/book_pages_hd/D3-S4-07.png",
        "S8.03": "dia_3/book_pages_hd/D3-S8-02.png",
        "S8.04": "dia_3/book_pages_hd/D3-S8-02.png",
    },
}
DAY_SCENE_OVERRIDE = {
    1: {
        "S1-07": "dia_1/scenes_hd/D1-S1-07.png",
        "S4.01": "dia_1/scenes_hd/D1-S4-01.png",
        "S9.02b": "dia_1/scenes_hd/D1-S9-02.png",
        "S9.04": "dia_1/scenes_hd/D1-S9-03.png",
    },
    3: {
        "S4.01": "dia_3/scenes_hd/D3-S4-01.png",
        "S9.02b": "dia_3/scenes_hd/D3-S9-02.png",
        "S9.04": "dia_3/scenes_hd/D3-S9-03.png",
    },
}


def _register_generated_days() -> None:
    """Days 4-9 follow the Day 3 layout: pick up their pages and scenes from assets/dia_N when present."""
    page_ids = {"S1-06": "S1-06", "S4.02": "S4-02", "S4.04": "S4-04", "S4.05": "S4-05",
                "S4.07": "S4-07", "S8.03": "S8-02", "S8.04": "S8-02"}
    scene_ids = {"S4.01": "S4-01", "S9.02b": "S9-02", "S9.04": "S9-03"}
    for day in range(4, 10):
        base = ROOT / "assets" / f"dia_{day}"
        pages = {shot: f"dia_{day}/book_pages_hd/D{day}-{img}.png" for shot, img in page_ids.items()
                 if (base / "book_pages_hd" / f"D{day}-{img}.png").is_file()}
        scenes = {shot: f"dia_{day}/scenes_hd/D{day}-{img}.png" for shot, img in scene_ids.items()
                  if (base / "scenes_hd" / f"D{day}-{img}.png").is_file()}
        if pages:
            NATIVE_TEXT_BY_DAY_SHOT[day] = pages
        if scenes:
            DAY_SCENE_OVERRIDE[day] = scenes


_register_generated_days()


def _register_food_scenes() -> None:
    """Every day shows its own three typical dishes in the first half of the 'compartir' narration (D-082)."""
    for day in range(1, 10):
        rel = f"dia_{day}/scenes_hd/D{day}-S9-comidas.png"
        if (ROOT / "assets" / rel).is_file():
            DAY_SCENE_OVERRIDE.setdefault(day, {})["S9.02"] = rel


_register_food_scenes()


def fmt(seconds: float) -> str:
    return f"{int(seconds) // 60}:{int(seconds) % 60:02d}"


def fill(text: str, values: dict) -> str:
    for key, value in values.items():
        text = text.replace("{" + key + "}", value)
    return text


def image_folder(img_id: str) -> str:
    """S3-02 -> s3 (the folder that owns the image)."""
    return img_id.split("-")[0].lower()


def apply_day_variant(story: dict, day: int) -> dict:
    """Apply story["day_variants"][day]: replace shot fields, insert shots (duration_s) and retime."""
    variant = story.get("day_variants", {}).get(str(day))
    if not variant:
        return story
    story = json.loads(json.dumps(story))
    shots = story["shots"]
    for shot_id, patch in variant.get("replace", {}).items():
        next(s for s in shots if s["id"] == shot_id).update(patch)
    if variant.get("insert_after"):
        anchor = next(i for i, s in enumerate(shots) if s["id"] == variant["insert_after"]) + 1
        shots[anchor:anchor] = [dict(s) for s in variant.get("insert", [])]
    clock = 0.0
    for shot in shots:
        length = shot.pop("duration_s", None) or shot["end_s"] - shot["start_s"]
        shot["start_s"], shot["end_s"] = clock, clock + length
        clock += length
    story["total_s"] = clock
    by_id = {s["id"]: s for s in shots}
    for part in story["parts"]:
        if part["id"] == variant.get("part"):
            tail = part["shots"].index(variant["insert_after"]) + 1
            part["shots"][tail:tail] = [s["id"] for s in variant.get("insert", [])]
        part["start_s"] = by_id[part["shots"][0]]["start_s"]
        part["end_s"] = by_id[part["shots"][-1]]["end_s"]
    return story


def _native_img_url(rel: str) -> str:
    hd = ROOT / "assets" / "storyboard_text_hd" / rel
    return f"../assets/storyboard_text_hd/{rel}" if hd.is_file() else f"../assets/storyboard_text/{rel}"


def load_blocks(values: dict, day: int) -> list[dict]:
    churches_cfg = json.loads((ROOT / "assets" / "common" / "churches.json").read_text(encoding="utf-8"))
    churches_by_id = {c["id"]: c for c in churches_cfg.get("churches", [])}
    countries = {"CO": "Colombia", "EC": "Ecuador", "VE": "Venezuela"}
    day_church_id = churches_cfg.get("day_rotation_consideracion", {}).get(str(day), "")
    blocks = []
    offset = 0.0
    for n in range(1, 10):
        path = SB / f"s{n}" / "story.json"
        if not path.is_file():
            continue
        story = apply_day_variant(json.loads(path.read_text(encoding="utf-8")), day)
        if story.get("omit_from_day"):
            continue
        hud_from = 0.0
        hud = story.get("hud", BLOCK_NAMES[n].upper())
        if isinstance(hud, dict):  # block 1 keeps the HUD hidden during the montage
            hud_from, hud = hud["from_s"], fill(hud["text"], values).split("• ")[-1]
        shots = []
        for raw in story["shots"]:
            shot = json.loads(json.dumps(raw))
            img_id = day_church_id if (raw["id"] == "S1-01" and day_church_id) else shot.get("img", shot["id"])
            shot["img_id"] = img_id
            folder = image_folder(img_id)
            hd = ROOT / "assets" / "storyboard_hd" / folder / f"{img_id}.png"
            day_native_rel = NATIVE_TEXT_BY_DAY_SHOT.get(day, {}).get(shot["id"])
            day_scene_rel = DAY_SCENE_OVERRIDE.get(day, {}).get(shot["id"])
            multi_pages = NATIVE_PAGES_BY_SHOT.get(shot["id"])
            native_rel = NATIVE_TEXT_BY_SHOT.get(shot["id"])
            native_file = ROOT / "assets" / "storyboard_text" / native_rel if native_rel else None
            if day_native_rel and (ROOT / "assets" / day_native_rel).is_file():
                shot["img"] = f"../assets/{day_native_rel}"
                shot["exists"] = True
                shot["native_text"] = True
            elif day_scene_rel and (ROOT / "assets" / day_scene_rel).is_file():
                shot["img"] = f"../assets/{day_scene_rel}"
                shot["exists"] = True
                shot["native_text"] = False
            elif img_id.startswith(("co_", "ec_", "ve_")):
                church_lbl = ROOT / "assets" / "common" / "churches_labeled" / f"{img_id}.png"
                church_hd = ROOT / "assets" / "common" / "churches_hd" / f"{img_id}.png"
                church_vid = ROOT / "assets" / "common" / "churches" / f"{img_id}.mp4"
                chosen = church_lbl if church_lbl.is_file() else church_hd
                shot["img"] = f"../assets/common/{chosen.parent.name}/{img_id}.png"
                shot["exists"] = chosen.is_file()
                shot["native_text"] = False
                if church_vid.is_file() and church_vid.stat().st_size > 10000:
                    shot["video"] = f"../assets/common/churches/{img_id}.mp4"
                    c_meta = churches_by_id.get(img_id)
                    if c_meta:
                        shot["church_badge"] = {
                            "name": c_meta["name"],
                            "location": f"{c_meta['city']}, {countries.get(c_meta['country'], c_meta['country'])}",
                        }
            elif multi_pages and all((ROOT / "assets" / "storyboard_text" / rel).is_file() for rel, _ in multi_pages):
                shot["native_pages"] = [{"img": _native_img_url(rel), "at": at} for rel, at in multi_pages]
                shot["img"] = shot["native_pages"][0]["img"]
                shot["exists"] = True
                shot["native_text"] = True
            elif native_file and native_file.is_file():
                shot["img"] = _native_img_url(native_rel)
                shot["exists"] = True
                shot["native_text"] = True
            else:
                shot["img"] = f"../assets/storyboard_hd/{folder}/{img_id}.png" if hd.is_file() else f"../assets/storyboard/{folder}/{img_id}.png"
                shot["exists"] = (SB / image_folder(img_id) / f"{img_id}.png").is_file()
                shot["native_text"] = False
                sb_vid = ROOT / "assets" / "storyboard_video" / folder / f"{img_id}.mp4"
                if sb_vid.is_file() and sb_vid.stat().st_size > 10000:
                    shot["video"] = f"../assets/storyboard_video/{folder}/{img_id}.mp4"
            cover_vid = ROOT / "assets" / "storyboard_video" / "covers" / f"D{day}-S1-06.mp4"
            if shot["id"] == "S1-06" and cover_vid.is_file() and cover_vid.stat().st_size > 10000:
                shot["video"] = f"../assets/storyboard_video/covers/D{day}-S1-06.mp4"
            if "video" not in shot and shot.get("native_text") and not shot.get("native_pages"):
                # animated clips that already carry the typeset page (e.g. the composited gozos)
                comp_vid = ROOT / "assets" / "storyboard_video" / folder / f"{img_id}.mp4"
                if comp_vid.is_file() and comp_vid.stat().st_size > 10000:
                    shot["video"] = f"../assets/storyboard_video/{folder}/{img_id}.mp4"
            shot["start_s"] += offset
            shot["end_s"] += offset
            shot["what"] = fill(shot["what"], values)
            for cap in shot["captions"]:
                for field in ("text", "title"):
                    if field in cap:
                        cap[field] = fill(cap[field], values)
            if any(c["kind"] == "libro" for c in shot["captions"]):
                bx = shot.get("left_page_box") or [0.13, 0.14, 0.34, 0.72]
                x = max(0.13, bx[0])
                y = max(0.14, bx[1])
                w = min(bx[2], 0.47 - x)
                h = min(bx[3], 0.86 - y)
                shot["left_page_box"] = [round(x, 3), round(y, 3), round(w, 3), round(h, 3)]
            shots.append(shot)
        parts = []
        for part in story["parts"]:
            part = dict(part)
            part["start_s"] += offset
            part["end_s"] += offset
            parts.append(part)
        total = float(story["total_s"])
        blocks.append({
            "n": n, "name": story.get("title", BLOCK_NAMES[n]), "hud": hud, "hud_from": hud_from,
            "start_s": offset, "end_s": offset + total, "parts": parts, "shots": shots,
        })
        offset += total
    return blocks


def page_warnings(blocks: list[dict]) -> list[str]:
    warnings = []
    for block in blocks:
        for shot in block["shots"]:
            for cap in shot["captions"]:
                if cap["kind"] == "libro":
                    count = len((cap.get("title", "") + " " + cap["text"]).split())
                    if count > MAX_WORDS and not cap["text"].startswith(AVE_MARIA):  # never split the Ave Maria
                        warnings.append(f"{shot['id']}: {count} palabras en la página (máximo {MAX_WORDS})")
    return warnings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=int, default=2)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    out_path = args.out if args.out.is_absolute() else (ROOT / args.out)

    day = json.loads((ROOT / "days" / f"day_{args.day:02d}.json").read_text(encoding="utf-8"))
    values = {
        "day": str(args.day),
        "day_title": day["title"],
        "enunciado": day["enunciado"],
        "resumen": day["resumen_una_frase"],
        "enunciado_narracion": day["enunciado_narration_es"],
    }
    blocks = load_blocks(values, args.day)
    shots = [s for b in blocks for s in b["shots"]]
    missing = sorted({s["img_id"] for s in shots if not s["exists"]})
    warnings = page_warnings(blocks)
    for warning in warnings:
        print("warning:", warning)

    beds = {
        name: f"../assets/common/bed_{name}.mp3"
        for name in ("recogimiento", "gozos", "hogar")
        if (ROOT / "assets" / "common" / f"bed_{name}.mp3").is_file()
    }
    churches_data = json.loads((ROOT / "assets" / "common" / "churches.json").read_text(encoding="utf-8"))
    by_cid = {c["id"]: c for c in churches_data["churches"]}
    churches = []
    for day_str, cid in sorted(churches_data["day_rotation_consideracion"].items(), key=lambda kv: int(kv[0])):
        c = by_cid[cid]
        rel = None
        for folder in ("churches_labeled", "churches_hd", "churches"):
            if (ROOT / "assets" / "common" / folder / f"{cid}.png").is_file():
                rel = f"../assets/common/{folder}/{cid}.png"
                break
        churches.append({
            "day": int(day_str), "id": cid, "name": c["name"],
            "city": c["city"], "country": c["country"], "img": rel or "", "exists": bool(rel),
        })
    data = {
        "day": args.day, "day_title": day["title"], "total_s": blocks[-1]["end_s"],
        "blocks": blocks, "missing_images": missing, "word_warnings": warnings, "beds": beds, "churches": churches,
    }
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page = TEMPLATE.replace("__DATA__", payload)
    page = page.replace("__TITLE__", html.escape(f"Storyboard · Día {args.day}: {day['title']}"))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(page, encoding="utf-8")
    print(f"storyboard view: {out_path}")
    print(f"total {fmt(data['total_s'])} · {len(shots)} planos · {len(missing)} imágenes nuevas pendientes")
    for b in blocks:
        print(f"  bloque {b['n']} {b['name']}: {fmt(b['start_s'])}–{fmt(b['end_s'])} ({int(b['end_s'] - b['start_s'])} s, {len(b['shots'])} planos)")
    return 0


TEMPLATE = r"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>__TITLE__</title>
<style>
  :root { --paper:#fbf5e9; --ink:#2b1d12; --line:#eadcc0; }
  body { font-family:-apple-system,"Helvetica Neue",Arial,sans-serif; margin:0 auto; max-width:1180px; padding:0 20px 60px; color:var(--ink); background:var(--paper); }
  h1 { margin:24px 0 4px; } h2 { margin:44px 0 6px; border-bottom:2px solid #d9c49a; padding-bottom:6px; scroll-margin-top:60px; } h3 { margin:22px 0 2px; }
  .muted { color:#7a6a55; } a { color:#8a5a00; }
  #nav { position:sticky; top:0; z-index:20; background:rgba(251,245,233,.96); border-bottom:1px solid var(--line); padding:8px 0; display:flex; gap:6px; flex-wrap:wrap; font-size:13px; }
  #nav a { text-decoration:none; padding:3px 9px; border-radius:12px; color:#fff; }
  #stage { position:relative; width:100%; aspect-ratio:16/9; background:#000; overflow:hidden; border-radius:10px; container-type:inline-size; margin-top:12px; }
  .shot { position:absolute; inset:0; opacity:0; transition:opacity .8s ease; overflow:hidden; }
  .shot.on { opacity:1; }
  .zoom { position:absolute; inset:0; will-change:transform; }
  .zoom img, .zoom video { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
  .church-badge { position:absolute; right:10%; bottom:10%; background:rgba(16,11,8,.92); border:1.5px solid rgba(234,198,126,.92); border-left:.28cqw solid rgba(234,198,126,.98); border-radius:.8cqw; padding:.75cqw 1.2cqw .75cqw 1.1cqw; box-shadow:0 .6cqw 1.8cqw rgba(0,0,0,.65); pointer-events:none; text-align:left; }
  .church-badge .cn { font:700 1.45cqw/1.15 Georgia,serif; color:#fffaf0; text-shadow:0 .1cqw .25cqw rgba(0,0,0,.9); }
  .church-badge .cl { font:400 1.15cqw/1.2 Georgia,serif; color:#fce09c; margin-top:.18cqw; text-shadow:0 .1cqw .25cqw rgba(0,0,0,.9); }
  .zoom img.npage { opacity:0; transition:opacity .6s ease; }
  .zoom img.npage.on { opacity:1; }
  .ph { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; text-align:center; color:#cdd6ff; font-size:2cqw; padding:6%;
        background:radial-gradient(circle at 50% 30%, #25306b, #0b1033 70%); }
  .mockbook { position:absolute; inset:7% 6%; display:flex; border-radius:1cqw; overflow:hidden; box-shadow:0 0 3cqw #000; }
  .mockbook .l { flex:0 0 50%; background:#f3e8cc; } .mockbook .r { flex:0 0 50%; box-sizing:border-box; background:radial-gradient(circle at 50% 35%, #2f3d85, #101744 75%); display:flex; align-items:center; justify-content:center; text-align:center; color:#cdd6ff; font-size:1.8cqw; padding:4%; }
  .page { position:absolute; box-sizing:border-box; font-family:Georgia,"Times New Roman",serif; font-weight:700; color:#3b2a1a; opacity:0; transition:opacity 1s ease; display:flex; flex-direction:column; justify-content:center; gap:.9cqw; padding:.7cqw; overflow:hidden; white-space:pre-line; }
  .page.on { opacity:1; } .page .t { line-height:1.15; } .page .b { line-height:1.25; font-weight:600; }
  #hud { position:absolute; left:6%; top:6%; font:700 1.6cqw/1 Arial,sans-serif; letter-spacing:.06em; color:#fffaf0; background:rgba(16,11,8,.92); padding:.7cqw 1.2cqw; border-radius:.6cqw; opacity:0; transition:opacity .8s; border:1.5px solid rgba(234,198,126,.88); }
  #chip { position:absolute; right:3%; top:4%; font:600 1.2cqw Arial,sans-serif; color:#fff; background:rgba(16,11,8,.86); padding:.5cqw 1cqw; border-radius:.6cqw; max-width:48%; text-align:right; border:1px solid rgba(234,198,126,.45); }
  #title { position:absolute; left:8%; right:8%; bottom:10%; text-align:center; font:700 3.2cqw/1.22 Georgia,serif; color:#fffaf0; opacity:0; transition:opacity .5s; white-space:pre-line; pointer-events:none; }
  #title.centered { top:50%; bottom:auto; transform:translateY(-50%); }
  #title .title-pill { display:inline-block; background:rgba(16,11,8,.92); border:2px solid rgba(234,198,126,.92); border-radius:1.2cqw; padding:1.0cqw 2.4cqw; box-shadow:0 .8cqw 2.4cqw rgba(0,0,0,.75); color:#fffaf0; text-shadow:0 .14cqw .35cqw rgba(0,0,0,.9); max-width:86%; }
  #title .eyebrow { display:block; font-size:.54em; font-weight:700; letter-spacing:.1em; text-transform:uppercase; color:#fce09c; margin-bottom:.35cqw; }
  #title .day-card { display:inline-block; background:rgba(16,11,8,.92); border:2px solid rgba(234,198,126,.92); border-radius:1.2cqw; padding:1.8cqw 3cqw; box-shadow:0 .8cqw 2.4cqw rgba(0,0,0,.75); max-width:78%; text-shadow:0 .14cqw .35cqw rgba(0,0,0,.9); }
  #title .day-tag { display:block; font:700 2.3cqw/1.1 Georgia,serif; letter-spacing:.12em; text-transform:uppercase; color:#f2d28b; margin-bottom:.4cqw; }
  #title .day-main { display:block; font:700 4.8cqw/1.15 Georgia,serif; color:#fff7e0; }
  #title .day-sub { display:block; font:600 1.95cqw/1.35 Georgia,serif; color:#f5e6c8; margin:.8cqw auto 0; max-width:44ch; white-space:normal; }
  #title.small { top:auto; left:auto; right:6%; bottom:10%; font-size:2.0cqw; background:none; border:none; padding:0; }
  #title.small .title-pill { padding:.6cqw 1.4cqw; border-radius:.7cqw; white-space:nowrap; border-left:.35cqw solid rgba(234,198,126,.95); }
  #reflectcard { position:absolute; left:50%; top:50%; transform:translate(-50%,-50%); width:min(64%, 64cqw); background:rgba(16,11,8,.92); border:2px solid rgba(234,198,126,.92); border-radius:1.4cqw; padding:2.4cqw 3cqw; box-shadow:0 1cqw 3cqw rgba(0,0,0,.65); text-align:center; opacity:0; transition:opacity .5s; pointer-events:none; }
  #reflectcard.left { left:7%; width:40%; transform:translateY(-50%); text-align:left; }
  #reflectcard .rt { font:700 3.2cqw/1.15 Georgia,serif; color:#fff6e5; }
  #reflectcard .rrule { height:1.5px; background:rgba(235,200,130,.6); margin:1.1cqw auto; width:58%; }
  #reflectcard.left .rrule { margin:1.1cqw 0; width:72%; }
  #reflectcard .rb { font:600 2.1cqw/1.4 Georgia,serif; color:#f7e8cc; white-space:pre-line; }
  .medallion { position:absolute; left:72.9%; top:50.1%; transform:translate(-50%,-50%); text-align:center; font:700 8.5cqw/1 Georgia,serif; color:#f6d78a; text-shadow:0 0 2.2cqw rgba(246,215,138,.7), 0 .3cqw .9cqw #000; pointer-events:none; letter-spacing:.02em; }
  .medallion.intro { font-size:5.2cqw; color:#f2d28b; }
  #repbadge { position:absolute; right:6%; bottom:10%; font:700 1.85cqw/1.15 Georgia,serif; color:#fff6e5; background:rgba(16,11,8,.92); border:1.5px solid rgba(234,198,126,.88); border-left:.35cqw solid rgba(234,198,126,.95); padding:.65cqw 1.3cqw; border-radius:.6cqw; box-shadow:0 .4cqw 1.2cqw rgba(0,0,0,.55); opacity:0; transition:opacity .4s; white-space:nowrap; }
  #turncue { position:absolute; left:29%; bottom:10%; transform:translateX(-50%); font:700 1.85cqw/1.15 Arial,sans-serif; color:#fff7e0; background:rgba(139,58,34,.92); border:1.5px solid rgba(235,200,130,.85); padding:.6cqw 1.4cqw; border-radius:999px; box-shadow:0 .4cqw 1.4cqw rgba(0,0,0,.55); opacity:0; transition:opacity .35s; white-space:nowrap; }
  #subs { position:absolute; left:8%; right:8%; bottom:8%; text-align:center; }
  #subs .n { display:inline-block; font:600 2.4cqw/1.3 Arial,sans-serif; color:#fff; background:rgba(0,0,0,.74); padding:.5cqw 1.3cqw; border-radius:.7cqw; }
  #subs .r { background:rgba(120,70,10,.85); }
  #notes { position:absolute; left:4%; bottom:2%; right:4%; display:flex; gap:.8cqw; flex-wrap:wrap; }
  #notes span { font:italic 1.25cqw Arial,sans-serif; padding:.3cqw .9cqw; border-radius:.5cqw; color:#fff; }
  #notes .amb { background:rgba(120,90,10,.8); } #notes .fam { background:rgba(15,100,95,.85); font-style:normal; font-weight:600; } #notes .read { background:rgba(43,108,176,.85); }
  #bar { display:flex; gap:2px; margin:10px 0 0; height:30px; } #bar div { display:flex; align-items:center; justify-content:center; font-size:11px; color:#fff; cursor:pointer; position:relative; overflow:hidden; white-space:nowrap; }
  #bar .fill { position:absolute; left:0; top:0; bottom:0; background:rgba(255,255,255,.3); width:0; }
  #ctl { display:flex; gap:12px; align-items:center; margin:10px 0; flex-wrap:wrap; }
  #ctl button { font-size:16px; padding:6px 16px; border-radius:6px; border:1px solid #c9b68a; background:#fff7e0; cursor:pointer; }
  #seek { flex:1; min-width:240px; } #time { font-variant-numeric:tabular-nums; min-width:104px; }
  table.sum { border-collapse:collapse; font-size:14px; background:#fffaf0; margin:10px 0; } table.sum th, table.sum td { text-align:left; padding:5px 12px; border-bottom:1px solid var(--line); } table.sum th { background:#f2e6cc; }
  .warn { background:#fff1d6; border:1px solid #e3b95f; border-radius:8px; padding:8px 12px; font-size:13px; margin:10px 0; }
  .head { display:flex; gap:10px; align-items:baseline; flex-wrap:wrap; } .tag { font-size:12px; font-weight:700; padding:2px 8px; border-radius:10px; color:#fff; } .scope { background:#6b5a3d; }
  .grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(340px,1fr)); gap:16px; margin-top:12px; }
  figure { margin:0; background:#fffaf0; border:1px solid var(--line); border-radius:8px; padding:8px; font-size:14px; cursor:pointer; }
  figure img, figure .phs { width:100%; aspect-ratio:16/9; object-fit:cover; border-radius:4px; display:block; background:#e9dcc0; }
  figure .phs { display:flex; align-items:center; justify-content:center; text-align:center; color:#cdd6ff; background:#1b2354; font-size:13px; padding:10px; }
  figcaption { margin-top:6px; } .sound { color:#7a6a55; font-size:13px; margin:4px 0; }
  .cap { margin:3px 0; font-size:13px; line-height:1.35; white-space:pre-line; } .k { display:inline-block; font-size:11px; font-weight:700; padding:1px 7px; border-radius:9px; margin-right:6px; color:#fff; }
  .k-narracion { background:#2b6cb0; } .k-lector { background:#b4651e; } .k-pantalla { background:#7a3fb0; } .k-libro { background:#3a7d5c; } .k-ambiente { background:#a07a1a; } .k-familia { background:#0f6460; }
  .imgtag { font-size:11px; font-weight:700; padding:1px 7px; border-radius:9px; margin-left:6px; } .reuse { background:#dfe9d6; color:#335b1f; } .new { background:#ffe2c2; color:#8a4300; }
  .c1 { background:#a2683a; } .c2 { background:#b8863b; } .c3 { background:#4b5aa8; } .c4 { background:#3a7d5c; } .c5 { background:#7d4b8f; } .c6 { background:#b0464f; } .c7 { background:#3c7f93; } .c8 { background:#6e7a2f; } .c9 { background:#8a5a2b; }
  #player:fullscreen { background:#000; display:flex; align-items:center; justify-content:center; max-width:none; width:100vw; height:100vh; }
  #player:fullscreen #stage { width:min(100vw, calc(100vh * 16 / 9)); margin:0; border-radius:0; }
  #player:fullscreen #bar, #player:fullscreen #ctl { position:absolute; left:0; right:0; opacity:0; transition:opacity .3s; margin:0; }
  #player:fullscreen #bar { bottom:58px; height:24px; } #player:fullscreen #ctl { bottom:0; background:rgba(0,0,0,.78); color:#fff; padding:10px 16px; }
  #player.show #bar, #player.show #ctl { opacity:1; } #player:fullscreen:not(.show) { cursor:none; }
</style>
</head>
<body>
<h1 id="h1"></h1>
<p class="muted">Animática sin voz real: las imágenes aún no están animadas y las que faltan aparecen como marcadores. Los textos del libro los dibuja el sistema, no la IA. <b>Atajos:</b> espacio = pausa, ← → = 15 s atrás/adelante, F = pantalla completa. <a href="preview.html">Volver al progreso</a></p>
<div id="nav"></div>

<div id="player">
<div id="stage">
  <div id="shots"></div>
  <div id="hud"></div><div id="chip"></div><div id="reflectcard"><div class="rt"></div><div class="rrule"></div><div class="rb"></div></div><div id="title"></div><div id="repbadge"></div><div id="turncue"></div><div id="subs"></div><div id="notes"></div>
</div>
<div id="bar"></div>
<div id="ctl">
  <button id="play">▶ Reproducir</button>
  <button id="back15" title="Retroceder 15 segundos (←)">⟲ 15 s</button>
  <button id="fwd15" title="Adelantar 15 segundos (→)">15 s ⟳</button>
  <input id="seek" type="range" min="0" max="100" step="0.1" value="0">
  <span id="time">0:00</span>
  <label>Velocidad <select id="speed"><option value="1">1×</option><option value="2">2×</option><option value="4">4×</option><option value="8">8×</option></select></label>
  <label><input id="music" type="checkbox" checked> 🎵 Música</label>
  <input id="vol" type="range" min="0" max="1" step="0.02" value="0.22" title="Volumen de música" style="width:90px">
  <label><input id="voice" type="checkbox"> Voz de prueba del navegador</label>
  <label><input id="showsubs" type="checkbox"> Subtítulos</label>
  <button id="full" title="Pantalla completa (F)">⛶ Pantalla completa</button>
</div>
</div>
<div id="summary"></div>
<div id="parts"></div>
<div id="churches"></div>

<script>
const D = __DATA__;
const $ = (id) => document.getElementById(id);
const fmt = (s) => Math.floor(s/60) + ":" + String(Math.floor(s%60)).padStart(2,"0");
const clamp = (x,a,b) => Math.min(b, Math.max(a, x));
const esc = (t) => String(t).replace(/[&<>]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));
const SHOTS = D.blocks.flatMap(b => b.shots.map(s => Object.assign(s, {block: b.n})));
const PARTS = D.blocks.flatMap(b => b.parts.map(p => Object.assign(p, {block: b.n})));
$("h1").textContent = `Storyboard · Día ${D.day}: ${D.day_title} · ${fmt(D.total_s)}`;
$("seek").max = D.total_s;

// ---- nav, bar, summary ----
D.blocks.forEach(b => {
  const a = document.createElement("a"); a.href = "#b" + b.n; a.className = "c" + b.n; a.textContent = `${b.n} · ${b.name}`; $("nav").appendChild(a);
  const d = document.createElement("div"); d.className = "c" + b.n; d.style.flex = b.end_s - b.start_s; d.title = b.name;
  d.innerHTML = `<span class="fill" id="fill-${b.n}"></span><span style="position:relative">${b.n}</span>`; d.onclick = () => seek(b.start_s); $("bar").appendChild(d);
});
let sum = `<table class="sum"><tr><th>Bloque</th><th>Duración</th><th>Capítulo</th><th>Planos</th></tr>` +
  D.blocks.map(b => `<tr><td>${b.n} · ${esc(b.name)}</td><td>${fmt(b.end_s-b.start_s)}</td><td>${fmt(b.start_s)}</td><td>${b.shots.length}</td></tr>`).join("") +
  `<tr><th>Total</th><th>${fmt(D.total_s)}</th><th></th><th>${SHOTS.length}</th></tr></table>`;
sum += `<p class="muted">Imágenes nuevas por generar: <b>${D.missing_images.length}</b> (${D.missing_images.join(", ") || "ninguna"}). Las demás se reutilizan o ya existen.</p>`;
if (D.word_warnings.length) sum += `<div class="warn">⚠ Páginas con más de 55 palabras: ${D.word_warnings.map(esc).join(" · ")}</div>`;
sum += `<div class="warn" id="fitwarn" style="display:none"></div>`;
$("summary").innerHTML = sum;

// ---- stage ----
const BASE = {t: 3.6, b: 3.0};  // cqw; 1cqw = 19.2 px in a 1920 wide video (3.0 = 58 px)
SHOTS.forEach((s) => {
  const el = document.createElement("div"); el.className = "shot"; el.id = "shot-" + s.id;
  const z = document.createElement("div"); z.className = "zoom";
  if (s.video) {
    const v = document.createElement("video");
    v.src = s.video; v.poster = s.img; v.muted = true; v.loop = true; v.playsInline = true; v.preload = "auto";
    v.id = "vid-" + s.id;
    z.appendChild(v);
  } else if (s.native_pages) {
    s.native_pages.forEach((np, k) => {
      const i = document.createElement("img"); i.src = np.img; i.className = "npage" + (k === 0 ? " on" : ""); i.id = `npage-${s.id}-${k}`; z.appendChild(i);
    });
  } else if (s.exists) { const i = document.createElement("img"); i.src = s.img; z.appendChild(i); }
  else if (s.book) {
    z.innerHTML = `<div class="ph" style="background:#3a2a1a"></div><div class="mockbook"><div class="l"></div><div class="r">${esc(s.img_id)} · imagen nueva por generar<br>${esc(s.what)}</div></div>`;
  } else { const p = document.createElement("div"); p.className = "ph"; p.textContent = s.img_id + " · imagen nueva por generar · " + s.what; z.appendChild(p); }
  if (s.church_badge) {
    const cb = document.createElement("div");
    cb.className = "church-badge";
    cb.innerHTML = `<div class="cn">${esc(s.church_badge.name)}</div><div class="cl">${esc(s.church_badge.location)}</div>`;
    el.appendChild(cb);
  }
  if (!s.native_text) {
    s.captions.filter(c => c.kind === "libro").forEach((c, k) => {
      const pg = document.createElement("div"); pg.className = "page"; pg.id = `page-${s.id}-${k}`;
      const [x,y,w,h] = s.left_page_box; Object.assign(pg.style, {left:x*100+"%", top:y*100+"%", width:w*100+"%", height:h*100+"%"});
      pg.innerHTML = `<div class="t"></div><div class="b"></div>`;
      pg.querySelector(".t").textContent = c.title || ""; pg.querySelector(".b").textContent = c.text || "";
      pg.dataset.shot = s.id; z.appendChild(pg);
    });
  }
  if (s.counter_mode) {
    const m = document.createElement("div");
    m.className = "medallion" + (s.counter_mode === "intro" ? " intro" : "");
    m.id = "med-" + s.id;
    m.textContent = s.counter_mode === "intro" ? "1–50" : "";
    z.appendChild(m);
  }
  el.appendChild(z); $("shots").appendChild(el);
});
const SHUFFLED_50 = (() => {
  const arr = Array.from({length: 50}, (_, i) => i + 1);
  let seed = 20261218;
  for (let i = arr.length - 1; i > 0; i--) {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    const j = seed % (i + 1);
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
})();

// shrink page text until it fits; report pages that would be too small on a TV
function fitPages() {
  const small = [];
  document.querySelectorAll(".page").forEach(pg => {
    const t = pg.querySelector(".t"), b = pg.querySelector(".b"); let scale = 1;
    const apply = () => { t.style.fontSize = BASE.t*scale + "cqw"; b.style.fontSize = BASE.b*scale + "cqw"; };
    apply(); const was = pg.style.visibility; pg.style.visibility = "hidden";
    while (pg.scrollHeight > pg.clientHeight + 1 && scale > 0.26) { scale -= 0.03; apply(); }
    pg.style.visibility = was;
    const tvPx = BASE.b * scale * 19.2; if (tvPx < 50) small.push(`${pg.dataset.shot} (${Math.round(tvPx)} px)`);
  });
  const w = $("fitwarn");
  if (small.length) { w.style.display = "block"; w.innerHTML = `⚠ Letra pequeña en TV (equivale a menos de 50 px; meta ≥ 50 px): ${small.join(" · ")}. Conviene dividir en más páginas o ampliar la caja de texto.`; }
}
fitPages(); window.addEventListener("resize", fitPages);

// ---- section list ----
const kinds = {narracion:"Voz del video", lector:"Lee la familia", pantalla:"En pantalla", reflexion:"Tarjeta", libro:"En el libro", ambiente:"Sonido / nota", familia:"La familia hace"};
D.blocks.forEach((b) => {
  const sec = document.createElement("section");
  let inner = `<h2 id="b${b.n}" class="head"><span>Bloque ${b.n} · ${esc(b.name)}</span><span class="tag c${b.n}">${fmt(b.start_s)}–${fmt(b.end_s)}</span><span class="tag scope">${fmt(b.end_s-b.start_s)}</span></h2>`;
  b.parts.forEach(p => {
    const cards = p.shots.map(id => {
      const s = SHOTS.find(x => x.id === id);
      const caps = s.captions.map(c => `<div class="cap"><span class="k k-${c.kind}">${kinds[c.kind]}</span>${c.title ? "<b>"+esc(c.title)+"</b> — " : ""}${esc(c.text)}</div>`).join("");
      const pic = s.exists ? `<img src="${s.img}">` : `<div class="phs">${esc(s.img_id)} · imagen nueva por generar</div>`;
      const tag = s.video
        ? `<span class="imgtag reuse">🎬 animado · ${esc(s.img_id)}</span>`
        : (s.exists ? `<span class="imgtag reuse">imagen lista · ${esc(s.img_id)}</span>` : `<span class="imgtag new">imagen nueva · ${esc(s.img_id)}</span>`);
      return `<figure onclick="seek(${s.start_s}); window.scrollTo({top:0,behavior:'smooth'})">${pic}<figcaption><b>${esc(s.id)}</b> · ${fmt(s.start_s)}–${fmt(s.end_s)} (${Math.round(s.end_s-s.start_s)} s) ${tag}<br>${esc(s.what)}<div class="sound">🔊 ${esc(s.sound)}</div>${caps}</figcaption></figure>`;
    }).join("");
    inner += `<h3>${esc(p.id)} · ${esc(p.name)} <span class="tag c${b.n}">${fmt(p.start_s)}–${fmt(p.end_s)}</span> <span class="tag scope">${esc(p.scope)}</span></h3><p class="muted">${esc(p.purpose)}</p><div class="grid">${cards}</div>`;
  });
  sec.innerHTML = inner; $("parts").appendChild(sec);
});
if (D.churches && D.churches.length) {
  const ready = D.churches.filter(c => c.exists).length;
  const ccards = D.churches.map(c => {
    const pic = c.exists ? `<img src="${c.img}">` : `<div class="phs">${esc(c.id)} · pendiente</div>`;
    const tag = c.exists ? `<span class="imgtag reuse">Día ${c.day}</span>` : `<span class="imgtag new">Día ${c.day} · pendiente</span>`;
    return `<figure style="cursor:default">${pic}<figcaption><b>${esc(c.name)}</b> ${tag}<br><span class="muted">${esc(c.city)} (${esc(c.country)})</span></figcaption></figure>`;
  }).join("");
  $("churches").innerHTML = `<h2 id="iglesias" class="head"><span>Iglesias Ancla (Días 1–9)</span><span class="tag scope">${ready}/${D.churches.length} listas</span></h2><div class="grid">${ccards}</div>`;
}

// ---- playback ----
let t = 0, playing = false, last = 0, speed = 1, curShot = null; const spoken = new Set();
const BED_BY_BLOCK = {1:"hogar", 2:"hogar", 3:"recogimiento", 4:"recogimiento", 5:"recogimiento", 6:"gozos", 7:"recogimiento", 8:"hogar", 9:"hogar"};
const BED_START_BY_BLOCK = {1:0, 2:0, 3:0, 4:26, 5:116, 6:76, 7:76, 8:0, 9:0};
const bgm = new Audio(); bgm.loop = true; let bgmSrc = ""; let bgmVol = parseFloat($("vol").value); let lastBlock = null; let pendingStart = null;
bgm.addEventListener("loadedmetadata", () => {
  if (pendingStart !== null && isFinite(bgm.duration)) {
    bgm.currentTime = clamp(pendingStart, 0, Math.max(0, bgm.duration - 1));
    pendingStart = null;
  }
});
const hasBeds = Object.keys(D.beds || {}).length > 0;
if (!hasBeds) { $("music").checked = false; $("music").disabled = true; $("vol").disabled = true; }
function syncAudio(cur) {
  if (!hasBeds || !cur) return;
  const key = BED_BY_BLOCK[cur.block] || "recogimiento";
  const usingSpecific = !!D.beds[key];
  const src = D.beds[key] || D.beds.recogimiento || "";
  const changedSrc = src && bgmSrc !== src;
  if (changedSrc) { bgmSrc = src; bgm.src = src; bgm.volume = clamp(bgmVol, 0, 1); }
  if (lastBlock !== cur.block) {
    lastBlock = cur.block;
    const startAt = usingSpecific && key !== "recogimiento" ? 0 : (BED_START_BY_BLOCK[cur.block] || 0);
    if (bgm.readyState >= 1 && isFinite(bgm.duration) && !changedSrc) {
      bgm.currentTime = clamp(startAt, 0, Math.max(0, bgm.duration - 1));
    } else {
      pendingStart = startAt;
    }
  }
  if (playing && $("music").checked && src) { if (bgm.paused) bgm.play().catch(() => {}); }
  else if (!bgm.paused) { bgm.pause(); }
}
const motion = (m, p) => {
  switch (m) {
    case "zoom_in_down": return {s:1+.15*p, ox:50, oy:20+60*p, tx:0};
    case "zoom_in_up":   return {s:1+.15*p, ox:50, oy:80-60*p, tx:0};
    case "pan_right":    return {s:1.1, ox:50, oy:50, tx:3-6*p};
    case "slow_drift":   return {s:1.03+.04*p, ox:50, oy:50, tx:-1*p};
    case "static":       return {s:1, ox:50, oy:50, tx:0};
    default:             return {s:1+.1*p, ox:50, oy:50, tx:0};
  }
};
function render() {
  const cur = SHOTS.find(s => t >= s.start_s && t < s.end_s) || SHOTS[SHOTS.length-1];
  curShot = cur; syncAudio(cur);
  const blk = D.blocks.find(b => b.n === cur.block), part = PARTS.find(p => p.shots.includes(cur.id));
  SHOTS.forEach(s => {
    const el = $("shot-" + s.id); el.classList.toggle("on", s === cur);
    const vid = $("vid-" + s.id);
    if (s === cur) {
      if (vid) {
        el.firstChild.style.transformOrigin = "50% 50%";
        el.firstChild.style.transform = "scale(1)";
        if (isFinite(vid.duration) && vid.duration > 0) {
          const targetT = Math.max(0, t - s.start_s) % vid.duration;
          if (!playing || Math.abs(vid.currentTime - targetT) > 0.6) vid.currentTime = targetT;
        }
        if (playing) { if (vid.paused) vid.play().catch(() => {}); }
        else if (!vid.paused) { vid.pause(); }
      } else {
        const p = clamp((t - s.start_s) / (s.end_s - s.start_s), 0, 1), m = motion(s.motion, p);
        el.firstChild.style.transformOrigin = `${m.ox}% ${m.oy}%`; el.firstChild.style.transform = `translateX(${m.tx}%) scale(${m.s})`;
      }
    } else if (vid && !vid.paused) {
      vid.pause();
    }
  });
  if (cur.counter_mode === "run") {
    const mel = $("med-" + cur.id);
    if (mel) {
      const idx = Math.floor(Math.max(0, t - cur.start_s) * 9) % SHUFFLED_50.length;
      mel.textContent = String(SHUFFLED_50[idx]);
    }
  }
  $("chip").textContent = `Bloque ${blk.n} · ${blk.name} — ${part.id} ${part.name}`;
  $("hud").textContent = `DÍA ${D.day} • ${(part && part.hud) || blk.hud}`; $("hud").style.opacity = (t - blk.start_s) >= blk.hud_from ? 1 : 0;
  D.blocks.forEach(b => $("fill-"+b.n).style.width = (clamp((t-b.start_s)/(b.end_s-b.start_s),0,1)*100)+"%");
  let narr = null, lect = null, pant = "", repBadge = "", turnCue = "", amb = "", fam = "", libro = null, refl = null;
  cur.captions.forEach(c => {
    if (t < cur.start_s + c.at) return;
    if (c.kind === "narracion") narr = c.text;
    if (c.kind === "lector") lect = c.text;
    if (c.kind === "pantalla") {
      if (/\d+\/\d+/.test(c.text)) { repBadge = c.text; turnCue = ""; }
      else if (/responde la familia/i.test(c.text)) { turnCue = c.text; }
      else { pant = c.text; }
    }
    if (c.kind === "ambiente") amb = c.text;
    if (c.kind === "familia") fam = c.text;
    if (c.kind === "libro") libro = c;
    if (c.kind === "reflexion") refl = c;
  });
  const norm = (x) => (x || "").replace(/\s+/g, " ").trim();
  const onPage = (txt) => libro && txt && norm(libro.text).includes(norm(txt).slice(0, 40));
  let subs = "", notes = "";
  if (narr && !onPage(narr)) subs = `<span class="n">${esc(narr)}</span>`;
  else if (narr) notes += `<span class="read">🎙 La voz lee la página</span>`;
  if (lect && !onPage(lect)) subs = `<span class="n r">🗣 ${esc(lect)}</span>`;
  else if (lect) notes += `<span class="read">🗣 Lee una persona de la familia</span>`;
  if (fam) notes += `<span class="fam">👨‍👩‍👧 ${esc(fam)}</span>`;
  if (amb) notes += `<span class="amb">🔊 ${esc(amb)}</span>`;
  $("subs").innerHTML = $("showsubs").checked ? subs : ""; $("notes").innerHTML = notes;
  const rc = $("reflectcard");
  if (refl) {
    rc.classList.toggle("left", !!cur.counter_mode);
    rc.querySelector(".rt").textContent = refl.title || "";
    rc.querySelector(".rb").textContent = refl.text || "";
    rc.style.opacity = 1;
  } else {
    rc.style.opacity = 0;
  }
  const tel = $("title");
  let isDayCard = false;
  if (pant.startsWith("(Opcional)\n")) {
    const rest = pant.slice("(Opcional)\n".length);
    tel.innerHTML = `<span class="title-pill"><span class="eyebrow">(Opcional)</span>${esc(rest)}</span>`;
  } else if (pant.startsWith("Día ") && pant.split("\n").length >= 3) {
    isDayCard = true;
    const parts = pant.split("\n");
    tel.innerHTML = `<span class="day-card"><span class="day-tag">${esc(parts[0])}</span><span class="day-main">${esc(parts[1])}</span><span class="day-sub">${esc(parts.slice(2).join(" "))}</span></span>`;
  } else if (pant) {
    tel.innerHTML = `<span class="title-pill">${esc(pant)}</span>`;
  } else {
    tel.innerHTML = "";
  }
  tel.style.opacity = pant ? 1 : 0;
  tel.classList.toggle("centered", isDayCard);
  tel.classList.toggle("small", !!libro);
  $("repbadge").textContent = repBadge; $("repbadge").style.opacity = repBadge ? 1 : 0;
  $("turncue").textContent = turnCue; $("turncue").style.opacity = turnCue ? 1 : 0;
  SHOTS.forEach(s => {  // only the latest page of a shot is visible (page turn)
    if (s.native_pages) {
      let latest = 0;
      s.native_pages.forEach((np, k) => { if (t >= s.start_s + np.at) latest = k; });
      s.native_pages.forEach((np, k) => { const el = $(`npage-${s.id}-${k}`); if (el) el.classList.toggle("on", s === cur && k === latest); });
    }
    if (s.native_text) return;
    const pages = s.captions.filter(c => c.kind === "libro"); let latest = -1;
    pages.forEach((c, k) => { if (t >= s.start_s + c.at) latest = k; });
    pages.forEach((c, k) => { const pg = $(`page-${s.id}-${k}`); if (pg) pg.classList.toggle("on", s === cur && k === latest); });
  });
  if ($("voice").checked && playing && "speechSynthesis" in window) {
    cur.captions.forEach((c, i) => {
      const key = cur.id + ":" + i;
      if ((c.kind === "narracion" || c.kind === "lector") && !spoken.has(key) && t >= cur.start_s + c.at) {
        spoken.add(key); const u = new SpeechSynthesisUtterance(c.text); u.lang = "es-CO"; u.rate = 0.95; speechSynthesis.speak(u);
      }
    });
  }
  $("seek").value = t; $("time").textContent = `${fmt(t)} / ${fmt(D.total_s)}`;
}
function seek(x) {
  t = clamp(x, 0, D.total_s - 0.01); spoken.clear();
  if ("speechSynthesis" in window) speechSynthesis.cancel();
  SHOTS.forEach(s => s.captions.forEach((c, i) => { if (s.start_s + c.at < t) spoken.add(s.id + ":" + i); }));
  render();
}
function tick(now) {
  if (playing) { t += ((now - last) / 1000) * speed; if (t >= D.total_s) { t = D.total_s - .01; playing = false; $("play").textContent = "▶ Reproducir"; } render(); }
  if (hasBeds) {
    const baseVol = parseFloat($("vol").value);
    const snd = (curShot && curShot.sound || "").toLowerCase();
    const duck = snd.includes("silencio") || snd.includes("casi inaudible") || snd.includes("coro");
    const targetVol = duck ? baseVol * 0.2 : baseVol;
    bgmVol += (targetVol - bgmVol) * 0.12;
    bgm.volume = clamp(bgmVol, 0, 1);
  }
  last = now; requestAnimationFrame(tick);
}
$("play").onclick = () => { playing = !playing; $("play").textContent = playing ? "⏸ Pausa" : "▶ Reproducir"; if (!playing && "speechSynthesis" in window) speechSynthesis.cancel(); syncAudio(curShot); };
$("music").onchange = () => syncAudio(curShot);
$("showsubs").onchange = () => render();
$("vol").oninput = () => { bgmVol = parseFloat($("vol").value); bgm.volume = clamp(bgmVol, 0, 1); };
$("back15").onclick = () => seek(t - 15);
$("fwd15").onclick = () => seek(t + 15);
const player = $("player");
let hideTimer = null;
const wake = () => { player.classList.add("show"); clearTimeout(hideTimer); hideTimer = setTimeout(() => { if (document.fullscreenElement && playing) player.classList.remove("show"); }, 3000); };
const toggleFull = () => { if (document.fullscreenElement) document.exitFullscreen(); else player.requestFullscreen().catch(() => {}); };
$("full").onclick = toggleFull;
player.addEventListener("mousemove", wake); player.addEventListener("click", wake);
document.addEventListener("fullscreenchange", () => { if (document.fullscreenElement) wake(); else player.classList.remove("show"); fitPages(); });
document.addEventListener("keydown", (e) => {
  if (["INPUT", "SELECT"].includes(e.target.tagName) && e.key !== "f") return;
  if (e.key === " ") { e.preventDefault(); $("play").click(); wake(); }
  else if (e.key === "ArrowLeft") { seek(t - 15); wake(); }
  else if (e.key === "ArrowRight") { seek(t + 15); wake(); }
  else if (e.key === "f" || e.key === "F") toggleFull();
});
$("seek").oninput = (e) => seek(parseFloat(e.target.value));
$("speed").onchange = (e) => { speed = parseFloat(e.target.value); };
render(); requestAnimationFrame(tick);
const startAt = location.hash.match(/t=([\d.]+)/); if (startAt) seek(parseFloat(startAt[1]));  // e.g. storyboard.html#t=300
</script>
</body>
</html>
"""

if __name__ == "__main__":
    raise SystemExit(main())
