# Run inside the browser-use harness (helpers are pre-imported):
#   /Users/kevinandrey/.local/bin/browser-use < scripts/generate_churches_gemini.py
# Optional env:
#   ONLY="co_zipaquira,co_villa_leyva"   (comma-separated church IDs)
#   FORCE=1                              (regenerate even if PNG already exists)
# Generates the 9 active anchor churches from assets/common/churches.json in Studio Ghibli
# 2D hand-painted style via the fixed Gemini thread and saves clean keyframes to
# assets/common/churches/<id>.png.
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
GEMINI_URL_PART = _gemini_url_part(root)
churches_path = root / "assets" / "common" / "churches.json"
churches_data = json.loads(churches_path.read_text(encoding="utf-8"))
by_id = {c["id"]: c for c in churches_data["churches"]}

only = [x.strip() for x in os.environ.get("ONLY", "").split(",") if x.strip()]
force = bool(os.environ.get("FORCE"))

STYLE_FIRST = (
    "Hand-painted 2D Studio Ghibli-inspired animation background painting, "
    "NOT a photograph, NOT photorealistic, NOT a 3D render. "
)
STYLE_LAST = (
    "Painted look everywhere: visible gouache brush strokes, soft dark-brown pencil outlines on architecture, "
    "foliage and clouds, simplified painterly textures, flat soft cel shading, gentle watercolor paper grain. "
    "No photographic detail, no glossy 3D materials. Keep the lower-right corner calm and uncluttered for an editorial location badge. "
    "Absolutely NO text, NO letters, NO numbers, NO signs, NO logos, NO watermarks anywhere in the image."
)
IMG_FILTER = "i=>i.complete&&i.naturalWidth>500&&i.naturalWidth/i.naturalHeight>1.5"
COUNT_JS = "[...document.querySelectorAll('img')].filter(" + IMG_FILTER + ").length"


def ensure_gemini_tab():
    tab = next((t for t in list_tabs() if GEMINI_URL_PART in t["url"]), None)
    if tab is None:
        opened = new_tab("https://" + GEMINI_URL_PART)
        wait_for_load()
        for _ in range(12):
            wait(2)
            tab = next((t for t in list_tabs() if GEMINI_URL_PART in t["url"]), None)
            if tab:
                break
            if isinstance(opened, str) and opened:
                switch_tab(opened)
                if GEMINI_URL_PART in page_info().get("url", ""):
                    tab = {"targetId": opened}
                    break
        if tab is None:
            raise SystemExit("gemini tab did not open")
    switch_tab(tab["targetId"])
    activate_tab(tab["targetId"])
    wait(1.5)


def assert_on_gemini():
    url = page_info().get("url", "")
    if GEMINI_URL_PART not in url:
        raise SystemExit("controlled tab is not the Gemini conversation; aborting without typing")


def wait_stable_count():
    stable, last = 0, -1
    for _ in range(20):
        now = js(COUNT_JS)
        stable = stable + 1 if now == last else 0
        last = now
        if stable >= 3:
            break
        wait(1.5)
    return last


def is_limit_reached():
    return bool(js("document.body.innerText.includes('Limit reached') || document.body.innerText.includes('Límite alcanzado')"))


ensure_gemini_tab()
assert_on_gemini()

out_dir = root / "assets" / "common" / "churches"
out_dir.mkdir(parents=True, exist_ok=True)
log_path = root / "assets" / "generation_log.json"
log = json.loads(log_path.read_text(encoding="utf-8"))

targets = [cid for cid in churches_data["novena_nine"] if not only or cid in only]
generated_count = 0

for idx, cid in enumerate(targets):
    church = by_id[cid]
    out = out_dir / f"{cid}.png"
    if out.is_file() and not force:
        print("SKIP", cid, flush=True)
        continue

    assert_on_gemini()
    if is_limit_reached():
        remaining = [c for c in targets[idx:] if force or not (out_dir / f"{c}.png").is_file()]
        print(f"LIMIT_REACHED after {generated_count} churches; remaining: {remaining}", flush=True)
        break

    scene = church["image_prompt"].replace("educational storybook realism", "warm hand-painted storybook illustration")
    prompt = " ".join((
        "Create an image (16:9). "
        + STYLE_FIRST
        + scene
        + " "
        + churches_data["style_suffix_image"]
        + " "
        + STYLE_LAST
    ).split())

    before = wait_stable_count()
    focused = js("""(() => { const e=document.querySelector('rich-textarea .ql-editor'); if(!e) return false; e.focus(); return true; })()""")
    if not focused:
        raise SystemExit(f"gemini prompt box not found for {cid}; aborting without typing")

    assert_on_gemini()
    type_text(prompt)
    wait(0.8)
    assert_on_gemini()
    press_key("Enter")

    deadline = time.time() + 240
    ok = False
    while time.time() < deadline and not ok:
        wait(5)
        try:
            if is_limit_reached():
                remaining = [c for c in targets[idx:] if force or not (out_dir / f"{c}.png").is_file()]
                print(f"LIMIT_REACHED after {generated_count} churches; remaining: {remaining}", flush=True)
                ok = None
                break
            now = js(COUNT_JS)
        except Exception:
            continue
        if now > before:
            ok = True
            break

    if ok is None:
        break
    if not ok:
        if GEMINI_URL_PART in page_info().get("url", ""):
            capture_screenshot(str(out_dir / f"{cid}_timeout.png"))
        raise SystemExit(f"no image for {cid}; see timeout screenshot if present")

    wait(2)
    assert_on_gemini()
    LAST_IMG = "const imgs=[...document.querySelectorAll('img')].filter(" + IMG_FILTER + "); const i=imgs[imgs.length-1];"
    CANVAS_JS = "(() => {" + LAST_IMG + " const c=document.createElement('canvas'); c.width=i.naturalWidth; c.height=i.naturalHeight; c.getContext('2d').drawImage(i,0,0); return c.toDataURL('image/png').split(',')[1]; })()"
    FETCH_JS = "(async () => {" + LAST_IMG + " const b=await (await fetch(i.src,{credentials:'include'})).blob(); return await new Promise(r=>{const f=new FileReader(); f.onload=()=>r(f.result.split(',')[1]); f.readAsDataURL(b);}); })()"
    RECT_JS = "(() => {" + LAST_IMG + " i.scrollIntoView({block:'center'}); const r=i.getBoundingClientRect(); return {x:r.x,y:r.y,width:r.width,height:r.height}; })()"

    try:
        out.write_bytes(base64.b64decode(js(CANVAS_JS)))
    except Exception:
        try:
            out.write_bytes(base64.b64decode(js(FETCH_JS)))
        except Exception:
            rect = js(RECT_JS)
            wait(1)
            rect = js(RECT_JS)
            shot = cdp("Page.captureScreenshot", format="png", clip={**rect, "scale": 2})
            out.write_bytes(base64.b64decode(shot["data"]))

    church["assets"]["status"] = "image_done"
    churches_path.write_text(json.dumps(churches_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    log["entries"][f"common/churches/{cid}"] = {
        "type": "image",
        "status": "done",
        "file": f"assets/common/churches/{cid}.png",
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "tool": "gemini-nano-banana-web",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    generated_count += 1
    print("SAVED", cid, out.stat().st_size, flush=True)
    wait(4)

print("DONE churches generated:", generated_count, flush=True)
