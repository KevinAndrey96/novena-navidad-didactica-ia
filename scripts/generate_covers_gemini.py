# Run inside the browser-use harness:
#   DAYS=2,3,4 browser-use < scripts/generate_covers_gemini.py
# Sends one YouTube cover illustration per day to the fixed Gemini conversation (only that tab is used).
# Each day: the same half-moon family composition, the day's church as a small background reference,
# and one day prop. The image has NO text; make_cover.py typesets the text afterwards.
# Saves assets/covers/dia_N/cover_base_gemini.png (raw) and logs it in assets/generation_log.json.
# Stops cleanly on Gemini "Limit reached" / "Límite alcanzado".
import base64
import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import re

def _gemini_url_part(r: Path) -> str:
    url = os.environ.get("GEMINI_URL", "").strip()
    if not url and (r / ".env").is_file():
        m = re.search(r"^GEMINI_URL=(.*)$", (r / ".env").read_text(encoding="utf-8"), re.M)
        url = m.group(1).strip() if m else ""
    url = re.sub(r"^https?://", "", url).strip("/")
    return url or "gemini.google.com/app"

root = Path.cwd()
PART = _gemini_url_part(root)
URL = "https://" + PART
days = [int(x) for x in os.environ.get("DAYS", "2,3,4,5,6,7,8,9").split(",")]
refs_common = [
    root / "assets/storyboard/characters/FAMILIA.png",
    root / "assets/storyboard_hd/s7/S7-03.png",
]

# One visual prop per day, drawn from the day's theme (English, for the image model).
PROPS = {
    2: "a single white lily in a small clay vase on the stone ledge, next to the candles",
    3: "a soft golden halo of light glowing above the nativity, a few tiny stars around it",
    4: "a small rosary and two quiet candles on the woven mat in front of the family",
    5: "two wooden shepherd staffs and a small lantern leaning against the stone wall",
    6: "three small wrapped gift boxes (gold, incense and myrrh) on the woven mat, and a distant bright star",
    7: "a small donkey resting beside the stone wall under the stars",
    8: "a small wooden workbench with carpentry tools and a loaf of bread, beside the stone wall",
    9: "a wreath of pine branches with a red ribbon hanging on the stone wall, and warm fairy lights",
}

MODEL_IMG_FILTER = "i=>i.complete&&i.naturalWidth>500&&i.naturalWidth/i.naturalHeight>1.5"
MODEL_SRCS_JS = "[...document.querySelectorAll('generated-image img, model-response img')].filter(" + MODEL_IMG_FILTER + ").map(i=>i.src)"
LAST_JS = "const imgs=[...document.querySelectorAll('generated-image img, model-response img')].filter(" + MODEL_IMG_FILTER + "); const i=imgs[imgs.length-1];"


def build_prompt(day_meta: dict, day: int) -> str:
    church = day_meta["church_anchor"]
    return (
        "Create an image, wide 16:9 landscape. Hand-painted 2D Studio Ghibli-inspired animation painting, NOT a photograph, NOT photorealistic, NOT a 3D render. "
        "The attached images are the character sheet and a canonical scene of THIS exact family, plus a reference photo of a church. Copy the family faces and clothes exactly. Do not invent new people. "
        "YouTube cover illustration: the family prays a Christmas novena at night, arranged in a SEMICIRCLE on the RIGHT half of the frame, all facing a small moss nativity placed in front of them, slightly right of center. "
        "COMPOSITION (important): the left 40 percent of the frame is ONLY empty deep indigo night sky and a few tiny stars. No person, no tree, no house, no object in that left band. "
        "The large golden eight-pointed Christmas star sits in the upper right, above the family. "
        f"In the far background, on the horizon at the upper right, a small painted silhouette of the {church['name']} in {church['city']}, Colombia, drawn after the attached church reference; small, not dominant, not touching the family. "
        f"Also in the scene: {PROPS[day]}. "
        "HANDS: nobody has palms pressed together and nobody is in a praying-hands pose. Neighbors hold hands with each other across the semicircle, fingers interlaced, arms relaxed. "
        "Exactly five humans plus one dog, all fully visible, none cropped, none hidden behind another, seen from the front or three-quarter view: "
        "grandmother with short chestnut hair, silver streaks, round glasses and a lilac shawl, at one end of the semicircle; "
        "mother with a high light-chestnut ponytail, mustard sweater and green eyes, next to the grandmother; "
        "father clean-shaven with NO beard, in a green plaid shirt, next to the mother; "
        "the boy, about 10, short dark hair, wine-maroon hoodie, green eyes, kneeling in the FRONT row near the nativity, head and torso fully in frame. He is mandatory. Do not omit or hide him; "
        "little girl with dark pigtails and a pink sweater with a small rainbow, kneeling in the front row beside the boy; "
        "small fluffy white curly French poodle with a tiny round pom-pom tail sitting beside the children. "
        "Everyone has their eyes closed in prayer, and the poodle also has its eyes closed. "
        "Neutral color, not yellow, not orange, not sepia. Painted gouache strokes, soft dark-brown pencil outlines, flat soft cel shading. "
        "No text, no letters, no numbers, no watermark, no logo, no ruanas, no hats, no extra villagers."
    )


def assert_on_gemini():
    """Re-focus the Gemini tab if Chrome switched away; abort without typing if it cannot be found."""
    if PART in page_info().get("url", ""):
        return
    target = next((t for t in list_tabs() if PART in t.get("url", "")), None)
    if target is not None:
        switch_tab(target["targetId"])
        activate_tab(target["targetId"])
        wait(1)
    if PART not in page_info().get("url", ""):
        raise SystemExit("controlled tab is not the Gemini conversation; aborting without typing")


def limit_reached() -> bool:
    tail = js("document.body.innerText.slice(-500)")
    return "Limit reached" in tail or "Límite alcanzado" in tail


def run_day(day: int, grab_only: bool = False) -> bool:
    day_meta = json.loads((root / "days" / f"day_{day:02d}.json").read_text(encoding="utf-8"))
    out = root / "assets" / "covers" / f"dia_{day}" / "cover_base_gemini.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    church_ref = root / day_meta["church_anchor"]["image"]
    refs = refs_common + [church_ref]
    prompt = build_prompt(day_meta, day)

    assert_on_gemini()
    if limit_reached():
        print("GEMINI_LIMIT_REACHED before day", day, flush=True)
        return False

    stable, last = 0, []
    for _ in range(12):
        now = js(MODEL_SRCS_JS)
        stable = stable + 1 if len(now) == len(last) else 0
        last = now
        if stable >= 3:
            break
        wait(1)
    before = set(last)

    if not grab_only:
        inputs = js("""[...document.querySelectorAll('input[type="file"]')].map(i => i.accept || '')""")
        sel = 'input[type="file"][accept*="image"]' if any("image" in (a or "") for a in inputs) else 'input[type="file"]'
        upload_file(sel, [str(p) for p in refs])
        for _ in range(25):
            wait(1)
            if js("document.querySelectorAll('img[src^=\"blob:\"], img[src^=\"data:\"], [class*=\"preview\"] img').length") >= len(refs):
                break
        wait(2)

        assert_on_gemini()
        focused = js("""(() => { const e=document.querySelector('rich-textarea .ql-editor'); if(!e) return false; e.focus(); return true; })()""")
        if not focused:
            raise SystemExit(f"gemini prompt box not found for day {day}")
        assert_on_gemini()
        type_text(prompt)
        wait(0.8)
        assert_on_gemini()
        press_key("Enter")
        print("SUBMITTED day", day, flush=True)

    deadline = time.time() + 300
    ok = False
    while time.time() < deadline:
        wait(5)
        try:
            assert_on_gemini()
            if limit_reached():
                print("GEMINI_LIMIT_REACHED during day", day, flush=True)
                return False
            if grab_only or set(js(MODEL_SRCS_JS)) - before:
                ok = True
                break
        except SystemExit:
            raise
        except Exception:
            continue
    if not ok:
        capture_screenshot(str(out.parent / "cover_gemini_timeout.png"))
        raise SystemExit(f"no image for day {day}; see cover_gemini_timeout.png")

    wait(2.5)
    assert_on_gemini()
    try:
        raw = base64.b64decode(js("(() => {" + LAST_JS + " const c=document.createElement('canvas'); c.width=i.naturalWidth; c.height=i.naturalHeight; c.getContext('2d').drawImage(i,0,0); return c.toDataURL('image/png').split(',')[1]; })()"))
    except Exception:
        raw = base64.b64decode(js("(async () => {" + LAST_JS + " const b=await (await fetch(i.src,{credentials:'include'})).blob(); return await new Promise(r=>{const f=new FileReader(); f.onload=()=>r(f.result.split(',')[1]); f.readAsDataURL(b);}); })()"))
    out.write_bytes(raw)

    log_path = root / "assets" / "generation_log.json"
    log = json.loads(log_path.read_text(encoding="utf-8"))
    log["entries"][f"covers/dia_{day}/cover_base_gemini"] = {
        "type": "image",
        "status": "done",
        "file": f"assets/covers/dia_{day}/cover_base_gemini.png",
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "tool": "gemini-nano-banana-web",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("SAVED day", day, out.stat().st_size, flush=True)
    return True


tab = next((t for t in list_tabs() if PART in t.get("url", "")), None)
if tab is None:
    opened = new_tab(URL)
    wait_for_load()
    for _ in range(12):
        wait(2)
        tab = next((t for t in list_tabs() if PART in t.get("url", "")), None)
        if tab:
            break
        if isinstance(opened, str) and opened:
            switch_tab(opened)
            if PART in page_info().get("url", ""):
                tab = {"targetId": opened}
                break
    if tab is None:
        raise SystemExit("gemini tab did not open")
switch_tab(tab["targetId"])
activate_tab(tab["targetId"])
wait(3)
assert_on_gemini()

grab_day = os.environ.get("GRAB_DAY")  # save the day already sent to Gemini, without sending it again
if grab_day:
    run_day(int(grab_day), grab_only=True)
    days = [d for d in days if d != int(grab_day)]
for d in days:
    if not run_day(d):
        break
    wait(4)
print("DONE covers", days, flush=True)
