# Run inside the browser-use harness (helpers are pre-imported):
#   SECTION=s1 SHOT=S1-01 browser-use < scripts/gemini_generate.py
# Optional: EXTRA="text appended to the prompt" and PREFIX_FILE for a reference note.
# Sends the shot prompt to the fixed Gemini conversation, waits for the new image
# and saves it as assets/storyboard/<section>/<SHOT>.png (only the Gemini tab is used).
import base64
import json
import os
import time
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
section = os.environ["SECTION"]
shot_id = os.environ["SHOT"]
extra = os.environ.get("EXTRA", "")
folder = root / "assets" / "storyboard" / section
data = json.loads((folder / "prompts.json").read_text(encoding="utf-8"))
shot = next(s for s in data["shots"] if s["id"] == shot_id)
STYLE_FIRST = (
    "Hand-painted 2D Studio Ghibli-inspired animation background painting, NOT a photograph, NOT photorealistic, NOT a 3D render. "
)
STYLE_LAST = (
    "Painted look everywhere: visible gouache brush strokes, soft dark-brown pencil outlines on every object, simplified painterly textures for wood, "
    "fabric, moss and food, flat soft cel shading, gentle film grain. No photographic detail, no glossy 3D materials, no depth-of-field blur, no realistic skin or fur."
)
prompt = "Create an image (16:9). " + STYLE_FIRST + shot["scene"] + " " + extra + " " + data["style_prompt"] + " " + STYLE_LAST
DOG_RULE = (
    "The small white curly French poodle has a tiny short pom-pom tail like a small round ball (never a long tail). "
    "If the people in the scene have their eyes closed, the poodle also has its eyes closed."
)
if "poodle" in prompt.lower():
    prompt = prompt + " " + DOG_RULE
prompt = " ".join(prompt.split())

tab = next((t for t in list_tabs() if GEMINI_URL_PART in t["url"]), None)
if tab is None:
    opened = new_tab("https://" + GEMINI_URL_PART)
    wait_for_load()
    for _ in range(10):
        wait(2)
        tab = next((t for t in list_tabs() if GEMINI_URL_PART in t["url"]), None)
        if tab:
            break
        if isinstance(opened, str) and opened:  # the tab we just opened may not be listed yet
            switch_tab(opened)
            if GEMINI_URL_PART in page_info().get("url", ""):
                tab = {"targetId": opened}
                break
    if tab is None:
        raise SystemExit("gemini tab did not open")
switch_tab(tab["targetId"])
activate_tab(tab["targetId"])
wait(1)


def assert_on_gemini():
    """Abort unless the controlled tab is the fixed Gemini conversation.

    Never type, press keys, click or take screenshots on any other tab (the browser is the
    user's everyday Chrome with personal sessions).
    """
    url = page_info().get("url", "")
    if GEMINI_URL_PART not in url:
        raise SystemExit("controlled tab is not the Gemini conversation; aborting without typing")


assert_on_gemini()

if not os.environ.get("GRAB_ONLY") and js("document.body.innerText.includes('Limit reached')"):
    raise SystemExit("LIMIT_REACHED: Gemini image limit hit; try again after it resets (see the banner in the chat)")

# Only 16:9 images count (ignores avatars, icons and portrait thumbnails).
IMG_FILTER = "i=>i.complete&&i.naturalWidth>500&&i.naturalWidth/i.naturalHeight>1.5"
COUNT_JS = "[...document.querySelectorAll('img')].filter(" + IMG_FILTER + ").length"

# Wait for the chat history to finish loading (count stable for 3 checks).
stable, last = 0, -1
for _ in range(20):
    now = js(COUNT_JS)
    stable = stable + 1 if now == last else 0
    last = now
    if stable >= 3:
        break
    wait(2)
before = last
grab_only = bool(os.environ.get("GRAB_ONLY"))  # save the last image already in the chat, without generating

if not grab_only:
    assert_on_gemini()
    focused = js("""(() => { const e=document.querySelector('rich-textarea .ql-editor'); if(!e) return false; e.focus(); return true; })()""")
    if not focused:
        raise SystemExit("gemini prompt box not found; aborting without typing")
    assert_on_gemini()
    type_text(prompt)
    wait(0.8)
    assert_on_gemini()
    press_key("Enter")

deadline = time.time() + 240
ok = grab_only
while time.time() < deadline and not ok:
    wait(5)
    try:
        now = js(COUNT_JS)
    except Exception:
        continue
    if now > before:
        ok = True
        break
if not ok:
    if GEMINI_URL_PART in page_info().get("url", ""):
        capture_screenshot(str(folder / f"{shot_id}_timeout.png"))
    raise SystemExit(f"no image for {shot_id}; see timeout screenshot if present")

wait(2)
assert_on_gemini()
from_end = int(os.environ.get("GRAB_FROM_END", "1"))  # 1 = newest image, 2 = the one before, ...
LAST_IMG = "const imgs=[...document.querySelectorAll('img')].filter(" + IMG_FILTER + f"); const i=imgs[imgs.length-{from_end}];"
CANVAS_JS = "(() => {" + LAST_IMG + " const c=document.createElement('canvas'); c.width=i.naturalWidth; c.height=i.naturalHeight; c.getContext('2d').drawImage(i,0,0); return c.toDataURL('image/png').split(',')[1]; })()"
FETCH_JS = "(async () => {" + LAST_IMG + " const b=await (await fetch(i.src,{credentials:'include'})).blob(); return await new Promise(r=>{const f=new FileReader(); f.onload=()=>r(f.result.split(',')[1]); f.readAsDataURL(b);}); })()"
RECT_JS = "(() => {" + LAST_IMG + " i.scrollIntoView({block:'center'}); const r=i.getBoundingClientRect(); return {x:r.x,y:r.y,width:r.width,height:r.height}; })()"
out = folder / f"{shot_id}.png"
try:
    out.write_bytes(base64.b64decode(js(CANVAS_JS)))
except Exception:
    try:
        out.write_bytes(base64.b64decode(js(FETCH_JS)))
    except Exception:
        # last resort: screenshot of the image element (viewport resolution)
        rect = js(RECT_JS)
        wait(1)
        rect = js(RECT_JS)
        shot = cdp("Page.captureScreenshot", format="png", clip={**rect, "scale": 2})
        out.write_bytes(base64.b64decode(shot["data"]))
import hashlib
from datetime import datetime, timezone

log_path = root / "assets" / "generation_log.json"
log = json.loads(log_path.read_text(encoding="utf-8"))
log["entries"][f"storyboard/{section}/{shot_id}"] = {
    "type": "image",
    "status": "done",
    "file": f"assets/storyboard/{section}/{shot_id}.png",
    "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
    "tool": "gemini-nano-banana-web",
    "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
}
log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("saved", shot_id)
