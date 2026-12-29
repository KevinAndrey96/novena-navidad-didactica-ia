# Run inside the browser-use harness:
#   /Users/kevinandrey/.local/bin/browser-use < scripts/generate_book_pages_chatgpt.py
# Optional env:
#   ONLY="s3/S3-05.png,s5/S5-01.png"   (substring match against output path)
#   FORCE=1                            (regenerate even if output already exists)
import base64
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

root = Path.cwd()
sys.path.insert(0, str(root / "scripts"))
from book_pages_spec import build_items, build_prompt  # noqa: E402

ITEMS = build_items()
CG_HOST = "chatgpt.com"


def env_get(key):
    m = re.search(rf"^{key}=(.*)$", (root / ".env").read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else ""


only = [x.strip() for x in os.environ.get("ONLY", "").split(",") if x.strip()]
force = bool(os.environ.get("FORCE"))

chat_url = env_get("CHATGPT_URL")
conv = chat_url.split(CG_HOST)[-1] if chat_url else ""
tab = next((t for t in list_tabs() if CG_HOST in t["url"] and (not conv or conv in t["url"])), None)
if tab is None:
    tab = next((t for t in list_tabs() if CG_HOST in t["url"]), None)
if tab is None:
    if not chat_url:
        raise SystemExit("ChatGPT tab not found and CHATGPT_URL empty")
    tid = new_tab(chat_url)
    switch_tab(tid)
    activate_tab(tid)
    wait_for_load()
    wait(3)
else:
    switch_tab(tab["targetId"])
    activate_tab(tab["targetId"])
assert CG_HOST in page_info().get("url", "")

IMG_FILTER = "i=>i.complete&&i.naturalWidth>700&&i.naturalWidth/i.naturalHeight>1.3&&!i.closest('nav')&&/^(imagem|imagen|generated image)/i.test((i.alt||'').trim())"
SRCS_JS = "[...document.querySelectorAll('img')].filter(" + IMG_FILTER + ").map(i=>i.src)"


def streaming():
    return js("!!document.querySelector('button[data-testid=\"stop-button\"], button[aria-label*=\"Stop\"], button[aria-label*=\"Parar\"]')")


def is_limit_reached():
    return bool(js("""(() => {
        const msgs = [...document.querySelectorAll('[data-message-author-role="assistant"], article')];
        const last = (msgs.length ? msgs[msgs.length - 1].innerText : '').toLowerCase();
        return last.includes('limite de criação de imagens') || last.includes('límite de creación') || last.includes('image creation limit') || last.includes('reached your image creation limit');
    })()"""))


log_path = root / "assets" / "generation_log.json"
log = json.loads(log_path.read_text(encoding="utf-8"))

if only:
    by_out = {item["out"]: item for item in ITEMS}
    targets = []
    seen = set()
    for pat in only:
        for item in ITEMS:
            if pat in item["out"] and item["out"] not in seen:
                targets.append(item)
                seen.add(item["out"])
else:
    targets = ITEMS
for idx, item in enumerate(targets):
    out_rel = item["out"]
    ref_rel = item["ref"]
    out = root / "assets" / "storyboard_text" / out_rel
    if out.exists() and not force:
        print("SKIP", out_rel)
        continue
    if is_limit_reached():
        print("CHATGPT_LIMIT_REACHED remaining=", [t["out"] for t in targets[idx:]], flush=True)
        break
    out.parent.mkdir(parents=True, exist_ok=True)
    ref = root / "assets" / "storyboard" / ref_rel
    extra_refs = [root / "assets" / "storyboard" / r for r in item.get("extra_refs", [])]
    upload_paths = [str(ref)] + [str(p) for p in extra_refs]
    for p in upload_paths:
        if not Path(p).is_file():
            raise SystemExit(f"Missing reference image: {p}")
    prompt = build_prompt(item)
    if extra_refs:
        prompt = (
            f"IMPORTANT: I attached {len(upload_paths)} images. "
            "The 1st image is the open storybook base to edit (keep its layout, table, cream paper, color temperature, and floral borders exact). "
            "The remaining attached reference images show the ONLY canonical family characters allowed on the right page — match their exact faces, hair, clothing, and little white poodle faithfully without inventing different people or adding ruanas/hats. "
            + prompt
        )
    before = set(js(SRCS_JS))

    upload_file("input[type=file]", upload_paths)
    for _ in range(30):
        wait(1)
        att = js("document.querySelectorAll('[data-testid*=\"attachment\"], [class*=\"attachment\"], button[aria-label*=\"Remove\"], button[aria-label*=\"Remover\"], button[aria-label*=\"Eliminar\"]').length")
        if att >= len(upload_paths):
            break
    wait(3)

    js("(() => { const e=document.querySelector('#prompt-textarea, .ProseMirror'); if(e){ e.scrollIntoView({block:'center'}); e.click(); e.focus(); } })()")
    wait(0.4)
    press_key("Meta+a")
    press_key("Backspace")
    wait(0.3)
    type_text(prompt)
    wait(1.0)
    entered_len = js("(() => { const e=document.querySelector('#prompt-textarea, .ProseMirror'); return e ? e.innerText.trim().length : 0; })()")
    print("PROMPT_LEN:", out_rel, entered_len, flush=True)
    if entered_len < 40:
        raise SystemExit(f"PROMPT_NOT_ENTERED {out_rel} len={entered_len}")
    clicked = js("(() => { const b=document.querySelector('button[data-testid=\"send-button\"]'); if(!b||b.disabled) return false; b.click(); return true; })()")
    if not clicked:
        press_key("Enter")
    print("SENT:", out_rel, clicked, flush=True)

    deadline = time.time() + 300
    ok = False
    wait(5)
    while time.time() < deadline:
        try:
            if is_limit_reached():
                print("CHATGPT_LIMIT_REACHED remaining=", [t["out"] for t in targets[idx:]], flush=True)
                ok = None
                break
            if (set(js(SRCS_JS)) - before) and not streaming():
                ok = True
                break
        except Exception:
            pass
        wait(4)

    if ok is None:
        break
    if not ok:
        print("STOPPED_TIMEOUT", out_rel)
        raise SystemExit(1)

    wait(2)
    LAST_IMG = "const imgs=[...document.querySelectorAll('img')].filter(" + IMG_FILTER + "); const i=imgs[imgs.length-1];"
    CANVAS_JS = "(() => {" + LAST_IMG + " const c=document.createElement('canvas'); c.width=i.naturalWidth; c.height=i.naturalHeight; c.getContext('2d').drawImage(i,0,0); return c.toDataURL('image/png').split(',')[1]; })()"
    FETCH_JS = "(async () => {" + LAST_IMG + " const b=await (await fetch(i.src,{credentials:'include'})).blob(); return await new Promise(r=>{const f=new FileReader(); f.onload=()=>r(f.result.split(',')[1]); f.readAsDataURL(b);}); })()"
    try:
        out.write_bytes(base64.b64decode(js(CANVAS_JS)))
    except Exception:
        out.write_bytes(base64.b64decode(js(FETCH_JS)))

    log["entries"][f"storyboard_text/{out_rel}"] = {
        "type": "image",
        "status": "done",
        "file": str(out.relative_to(root)),
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "tool": "chatgpt-images-web",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("SAVED", out_rel, out.stat().st_size, flush=True)
