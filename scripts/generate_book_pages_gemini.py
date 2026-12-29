# Run inside the browser-use harness:
#   FORCE=1 ONLY="s7/S3-05_gloria.png,s6/S6-01.png" /Users/kevinandrey/.local/bin/browser-use < scripts/generate_book_pages_gemini.py
# Uploads the clean book PNG to the fixed Gemini conversation, asks Gemini to typeset
# perspective-congruent Spanish letterpress text on the blank left page, and saves to
# assets/storyboard_text/<out_rel>. Stops cleanly on Limit reached.
import base64
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

root = Path.cwd()
sys.path.insert(0, str(root / "scripts"))
from book_pages_spec import build_items, build_prompt  # noqa: E402

import re

def _gemini_url_part(r: Path) -> str:
    url = os.environ.get("GEMINI_URL", "").strip()
    if not url and (r / ".env").is_file():
        m = re.search(r"^GEMINI_URL=(.*)$", (r / ".env").read_text(encoding="utf-8"), re.M)
        url = m.group(1).strip() if m else ""
    url = re.sub(r"^https?://", "", url).strip("/")
    return url or "gemini.google.com/app"

GEMINI_URL_PART = _gemini_url_part(root)
ITEMS = build_items()

only = [x.strip() for x in os.environ.get("ONLY", "").split(",") if x.strip()]
force = bool(os.environ.get("FORCE"))

# Match ONLY Gemini's generated output images inside model responses (never user uploads).
MODEL_IMG_FILTER = "i=>i.complete&&i.naturalWidth>500&&i.naturalWidth/i.naturalHeight>1.5"
MODEL_SRCS_JS = "[...document.querySelectorAll('generated-image img, model-response img')].filter(" + MODEL_IMG_FILTER + ").map(i=>i.src)"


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
    if GEMINI_URL_PART not in page_info().get("url", ""):
        raise SystemExit("controlled tab is not the Gemini conversation; aborting")


def is_limit_reached():
    return bool(js("document.body.innerText.includes('Limit reached') || document.body.innerText.includes('Límite alcanzado')"))


def wait_stable_model_srcs():
    stable, last = 0, []
    for _ in range(15):
        now = js(MODEL_SRCS_JS)
        stable = stable + 1 if len(now) == len(last) else 0
        last = now
        if stable >= 3:
            break
        wait(1)
    return set(last)


ensure_gemini_tab()
assert_on_gemini()

log_path = root / "assets" / "generation_log.json"
log = json.loads(log_path.read_text(encoding="utf-8"))

if only:
    targets = []
    seen = set()
    for pat in only:
        for item in ITEMS:
            if pat in item["out"] and item["out"] not in seen:
                targets.append(item)
                seen.add(item["out"])
else:
    targets = ITEMS
saved_count = 0

for idx, item in enumerate(targets):
    out_rel = item["out"]
    ref_rel = item["ref"]
    out = root / "assets" / "storyboard_text" / out_rel
    if out.exists() and not force:
        print("SKIP", out_rel, flush=True)
        continue

    assert_on_gemini()
    if is_limit_reached():
        print("GEMINI_LIMIT_REACHED remaining=", [t["out"] for t in targets[idx:]], flush=True)
        break

    out.parent.mkdir(parents=True, exist_ok=True)
    ref = root / "assets" / "storyboard" / ref_rel
    prompt = build_prompt(item)
    before_srcs = wait_stable_model_srcs()

    upload_file('input[type="file"][accept*="image"]', [str(ref)])
    for _ in range(15):
        wait(1)
        if js("document.querySelectorAll('img[src^=\"blob:\"], img[src^=\"data:\"], [class*=\"preview\"] img').length >= 1"):
            break
    wait(2.5)

    assert_on_gemini()
    focused = js("""(() => { const e=document.querySelector('rich-textarea .ql-editor'); if(!e) return false; e.focus(); return true; })()""")
    if not focused:
        raise SystemExit(f"gemini prompt box not found for {out_rel}")

    assert_on_gemini()
    type_text(prompt)
    wait(0.8)
    assert_on_gemini()
    press_key("Enter")

    deadline = time.time() + 240
    ok = False
    while time.time() < deadline:
        wait(5)
        try:
            if is_limit_reached():
                print("GEMINI_LIMIT_REACHED remaining=", [t["out"] for t in targets[idx:]], flush=True)
                ok = None
                break
            now_srcs = set(js(MODEL_SRCS_JS))
            if now_srcs - before_srcs:
                ok = True
                break
        except Exception:
            continue

    if ok is None:
        break
    if not ok:
        capture_screenshot(str(out.parent / f"{out.stem}_gemini_timeout.png"))
        print("STOPPED_TIMEOUT", out_rel, flush=True)
        raise SystemExit(1)

    wait(2.5)
    assert_on_gemini()
    LAST_IMG = "const imgs=[...document.querySelectorAll('generated-image img, model-response img')].filter(" + MODEL_IMG_FILTER + "); const i=imgs[imgs.length-1];"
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

    log["entries"][f"storyboard_text/{out_rel}"] = {
        "type": "image",
        "status": "done",
        "file": str(out.relative_to(root)),
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "tool": "gemini-nano-banana-web",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    saved_count += 1
    print("SAVED", out_rel, out.stat().st_size, flush=True)
    wait(4)

print("DONE gemini book pages:", saved_count, flush=True)
