# Run inside the browser-use harness:
#   MANIFEST=/path/to/jobs.json /Users/kevinandrey/.local/bin/browser-use < scripts/generate_day_assets_gemini.py
# Optional env:
#   FORCE=1   (regenerate even if output file already exists)
#
# Uploads each job's reference PNG to the fixed Gemini conversation, asks Gemini to edit/generate
# the image according to the prompt, waits for the new generated image inside model responses,
# saves PNG bytes to the job's `out` path, and records sha256 metadata in assets/generation_log.json.
# Stops cleanly if Gemini shows "Limit reached" / "Límite alcanzado".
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
manifest_path = Path(os.environ["MANIFEST"])
jobs = json.loads(manifest_path.read_text(encoding="utf-8"))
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
saved_count = 0

for idx, job in enumerate(jobs):
    jid = job["id"]
    # "refs" (list) attaches several reference images in order; "ref" keeps the single-image jobs working.
    ref_paths = [Path(p) for p in (job.get("refs") or [job["ref"]])]
    ref_paths = [p if p.is_absolute() else root / p for p in ref_paths]
    ref_paths = [p for p in ref_paths if p.is_file()]
    out = Path(job["out"])
    if not out.is_absolute():
        out = root / out
    prompt = job["prompt"]

    if out.exists() and not force:
        print("SKIP", jid, out, flush=True)
        continue

    assert_on_gemini()
    if is_limit_reached():
        print("GEMINI_LIMIT_REACHED remaining=", [j["id"] for j in jobs[idx:]], flush=True)
        break

    out.parent.mkdir(parents=True, exist_ok=True)
    before_srcs = wait_stable_model_srcs()

    if ref_paths:
        upload_file('input[type="file"][accept*="image"]', [str(p) for p in ref_paths])
        for _ in range(20):
            wait(1)
            if js("document.querySelectorAll('img[src^=\"blob:\"], img[src^=\"data:\"], [class*=\"preview\"] img').length >= " + str(len(ref_paths))):
                break
        wait(2.5 + len(ref_paths))

    assert_on_gemini()
    focused = js("""(() => { const e=document.querySelector('rich-textarea .ql-editor'); if(!e) return false; e.focus(); return true; })()""")
    if not focused:
        raise SystemExit(f"gemini prompt box not found for {jid}")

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
                print("GEMINI_LIMIT_REACHED remaining=", [j["id"] for j in jobs[idx:]], flush=True)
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
        print("STOPPED_TIMEOUT", jid, flush=True)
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

    rel_out = str(out.relative_to(root)) if out.is_relative_to(root) else str(out)
    log["entries"][f"day_assets/{jid}"] = {
        "type": "image",
        "status": "done",
        "file": rel_out,
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "tool": "gemini-nano-banana-web",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    saved_count += 1
    print("SAVED", jid, out.stat().st_size, flush=True)
    wait(4)

print("DONE gemini day assets:", saved_count, flush=True)
