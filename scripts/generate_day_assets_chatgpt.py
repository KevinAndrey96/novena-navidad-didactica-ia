# Run inside the browser-use harness (use BU_NAME so it does not fight other harness scripts):
#   BU_NAME=cg MANIFEST=assets/dia_5/gemini_jobs.json /Users/kevinandrey/.local/bin/browser-use < scripts/generate_day_assets_chatgpt.py
# Optional env:
#   FORCE=1          regenerate even if the output file already exists
#   ONLY=D7-S4-04,.. only these job ids
#   LIMIT=N          stop after N saved images
#
# Same manifest as generate_day_assets_gemini.py ([{id, ref, out, prompt}]). For each job it attaches the
# job reference (+ FAMILIA.png and a canonical scene when the family or poodle appears), sends the prompt to
# the fixed ChatGPT conversation (CHATGPT_URL) and saves the generated image to `out`.
# Metadata goes to assets/chatgpt_day_assets_log.json (not generation_log.json: other scripts rewrite that file).
# Stops cleanly when ChatGPT reports the image limit.
import base64
import hashlib
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

root = Path.cwd()
CG_HOST = "chatgpt.com"
FAMILY_REF = "assets/storyboard/characters/FAMILIA.png"
CANON_SCENE = "assets/storyboard/s7/S7-03.png"
LOG_PATH = root / "assets" / "chatgpt_day_assets_log.json"

manifest_path = Path(os.environ["MANIFEST"])
jobs = json.loads(manifest_path.read_text(encoding="utf-8"))
force = bool(os.environ.get("FORCE"))
only = {x.strip() for x in os.environ.get("ONLY", "").split(",") if x.strip()}
limit = int(os.environ.get("LIMIT", "0") or 0)


def env_get(key):
    m = re.search(rf"^{key}=(.*)$", (root / ".env").read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else ""


chat_url = env_get("CHATGPT_URL")
conv = chat_url.split(CG_HOST)[-1] if chat_url else ""
tab = next((t for t in list_tabs() if CG_HOST in t["url"] and (not conv or conv in t["url"])), None)
if tab is None:
    raise SystemExit("ChatGPT conversation tab not found; open CHATGPT_URL first")
switch_tab(tab["targetId"])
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


def uses_family(prompt):
    low = prompt.lower()
    return any(k in low for k in ("family", "poodle", "grandmother", "boy", "mother"))


def read_log():
    return json.loads(LOG_PATH.read_text(encoding="utf-8")) if LOG_PATH.is_file() else {}


saved = 0
for idx, job in enumerate(jobs):
    jid = job["id"]
    if only and jid not in only:
        continue
    out = Path(job["out"])
    if not out.is_absolute():
        out = root / out
    if out.exists() and not force:
        print("SKIP", jid, flush=True)
        continue
    if limit and saved >= limit:
        print("STOP LIMIT", limit, flush=True)
        break
    if is_limit_reached():
        print("CHATGPT_LIMIT_REACHED remaining=", [j["id"] for j in jobs[idx:]], flush=True)
        break

    ref = Path(job["ref"])
    if not ref.is_absolute():
        ref = root / ref
    uploads = [ref]
    if uses_family(job["prompt"]):
        uploads += [root / FAMILY_REF]  # the job ref is already a canonical family scene; 3 refs made ChatGPT 10x slower
    for p in uploads:
        if not p.is_file():
            raise SystemExit(f"Missing reference image: {p}")

    intro = (
        f"I attached {len(uploads)} reference image(s). The 1st is the previous-day scene to keep the same open storybook angle, "
        "floral border, cream paper and painting style exact. "
    )
    if len(uploads) > 1:
        intro += (
            "The 2nd is the ONLY canonical family characters sheet (grandmother, mother with green eyes, clean-shaven father, "
            "boy with green eyes, little girl, white poodle with a pom-pom tail): match their faces, hair and clothes exactly, "
            "closed eyes for everyone including the poodle when praying. "
        )
    prompt = intro + job["prompt"] + " Generate the image directly, wide 16:9, with no questions."

    out.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(10):  # drop attachments left over from an interrupted run
        left = js("(() => { const bs=[...document.querySelectorAll('button[aria-label*=\"Remover\"], button[aria-label*=\"Remove\"], button[aria-label*=\"Eliminar\"]')]; if(!bs.length) return 0; bs[0].click(); return bs.length; })()")
        if not left:
            break
        wait(0.8)
    before = set(js(SRCS_JS))
    upload_file("input[type=file]", [str(p) for p in uploads])
    for _ in range(30):
        wait(1)
        att = js("document.querySelectorAll('[data-testid*=\"attachment\"], [class*=\"attachment\"], button[aria-label*=\"Remove\"], button[aria-label*=\"Remover\"], button[aria-label*=\"Eliminar\"]').length")
        if att >= len(uploads):
            break
    wait(3)

    js("(() => { const e=document.querySelector('#prompt-textarea, .ProseMirror'); if(e){ e.scrollIntoView({block:'center'}); e.click(); e.focus(); } })()")
    wait(0.4)
    press_key("Meta+a")
    press_key("Backspace")
    wait(0.3)
    type_text(prompt)
    wait(1.0)
    entered = js("(() => { const e=document.querySelector('#prompt-textarea, .ProseMirror'); return e ? e.innerText.trim().length : 0; })()")
    if entered < 40:
        raise SystemExit(f"PROMPT_NOT_ENTERED {jid} len={entered}")
    clicked = js("(() => { const b=document.querySelector('button[data-testid=\"send-button\"]'); if(!b||b.disabled) return false; b.click(); return true; })()")
    if not clicked:
        press_key("Enter")
    print("SENT", jid, len(uploads), "refs", flush=True)

    deadline = time.time() + 600
    ok = False
    first_seen = 0.0
    wait(8)
    while time.time() < deadline:
        try:
            if is_limit_reached():
                print("CHATGPT_LIMIT_REACHED remaining=", [j["id"] for j in jobs[idx:]], flush=True)
                ok = None
                break
            if set(js(SRCS_JS)) - before:
                first_seen = first_seen or time.time()
                # a stale stop button in a hidden tab can look like streaming forever; accept after 45 s
                if not streaming() or time.time() - first_seen > 45:
                    ok = True
                    break
        except Exception:
            pass
        wait(4)
    if ok is None:
        break
    if not ok:
        print("STOPPED_TIMEOUT", jid, flush=True)
        raise SystemExit(1)

    wait(2)
    LAST_IMG = "const imgs=[...document.querySelectorAll('img')].filter(" + IMG_FILTER + "); const i=imgs[imgs.length-1];"
    CANVAS_JS = "(() => {" + LAST_IMG + " const c=document.createElement('canvas'); c.width=i.naturalWidth; c.height=i.naturalHeight; c.getContext('2d').drawImage(i,0,0); return c.toDataURL('image/png').split(',')[1]; })()"
    FETCH_JS = "(async () => {" + LAST_IMG + " const b=await (await fetch(i.src,{credentials:'include'})).blob(); return await new Promise(r=>{const f=new FileReader(); f.onload=()=>r(f.result.split(',')[1]); f.readAsDataURL(b);}); })()"
    try:
        out.write_bytes(base64.b64decode(js(CANVAS_JS)))
    except Exception:
        out.write_bytes(base64.b64decode(js(FETCH_JS)))

    log = read_log()
    log[jid] = {
        "file": str(out.relative_to(root)),
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "refs": [str(p.relative_to(root)) for p in uploads],
        "tool": "chatgpt-images-web",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    LOG_PATH.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    saved += 1
    print("SAVED", jid, out.stat().st_size, flush=True)
    wait(4)

print("DONE chatgpt day assets:", saved, flush=True)
