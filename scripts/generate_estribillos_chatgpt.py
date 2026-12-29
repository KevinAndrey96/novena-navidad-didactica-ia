# Run inside the browser-use harness:
#   /Users/kevinandrey/.local/bin/browser-use < scripts/generate_estribillos_chatgpt.py
# Optional env:
#   ONLY="S6-13b,S6-13d"   filter job IDs
#   FORCE=1                regenerate even if output exists
import base64
import hashlib
import json
import os
import re
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

root = Path.cwd()
CG_HOST = "chatgpt.com"
REFS = ["assets/storyboard_hd/s6/S6-13.png", "assets/storyboard/characters/FAMILIA.png"]

BASE_PREFIX = (
    "IMPORTANT: I attached 2 images showing our exact canonical family and cozy living room. "
    "Create a NEW Studio Ghibli 2D hand-painted watercolor scene of this EXACT SAME family "
    "(grandmother with round glasses & lavender cardigan, mother with brown ponytail, green eyes & mustard sweater, "
    "clean-shaven father in green plaid overshirt, boy with green eyes in burgundy hoodie, tiny ~4-year-old girl with two short pigtails & pink rainbow sweater, "
    "and white fluffy poodle with a SHORT, ROUND, PUFFY POM-POM BALL TAIL; NO ruanas, NO ponchos, NO hats, NO strangers). "
    "CRITICAL RULES: Include EXACTLY ONE single wooden nativity manger in the whole image (NEVER draw two mangers). "
    "Match the exact neutral-warm watercolor palette of the 1st attached image (clean cream tones, deep indigo starry night through the window, warm glowing lanterns) — "
    "DO NOT add any yellow, sepia, or amber tint. Wide 16:9 composition. NO text, NO letters. "
    "Scene: "
)

JOBS = [
    ("S6-13b", True,
     "Wide shot of the family joyfully singing Christmas carols and playing instruments around the single glowing wooden nativity manger on the back table: "
     "father strumming an acoustic guitar/tiple, mother shaking colorful wooden maracas, boy tapping a tambourine, grandmother smiling and clapping, tiny girl ringing small golden jingle bells, happy poodle sitting beside them with its short round puff ball tail."),
    ("S6-13d", False,
     "Warm medium-wide shot centered on the grandmother and tiny girl happily shaking colorful wooden maracas together in rhythm, while the boy plays a small red-and-wood festive snare drum beside the father strumming a guitar, and the mother sings warmly clapping hands. Single glowing nativity manger behind them."),
    ("S6-13e", False,
     "Joyful closer left-angle shot focused on the tiny ~4-year-old girl kneeling on the woven rug playing a bright colorful wooden xylophone/glockenspiel with mallets, the fluffy white poodle sitting right next to her tilting its head happily with its short ball tail, while mom, dad, boy, and grandma sing and clap behind them beside the single glowing nativity manger."),
    ("S6-13f", False,
     "Lively festive shot of the father playing an acoustic guitar and the boy playing a traditional wooden Colombian guacharaca/scraper with a small comb, the mother shaking a wooden tambourine, the grandmother tenderly hugging the tiny girl who sings happily with arms up, poodle smiling below. Single glowing nativity manger in the center background."),
    ("S6-13g", False,
     "Joyful standing semicircle in the cozy living room around the single illuminated nativity manger on the wooden table: the whole family gently holding warm paper Christmas lanterns while singing and shaking tambourines and maracas in celebration, poodle sitting happily in the foreground with short round puff ball tail."),
    ("S6-13h", False,
     "Warm intimate close-up angled from the right: the mother smiling brightly while playing an acoustic guitar and the tiny ~4-year-old girl joyfully shaking small golden jingle bells right beside her and the white fluffy poodle (short ball tail); the father, boy, and grandmother stand slightly behind clapping and shaking maracas near the single glowing nativity manger."),
    ("S6-13i", False,
     "Sweet musical shot: the boy happily playing a wooden recorder flute, the tiny girl swaying joyfully waving a small tambourine with colorful ribbons, the grandmother gently ringing a musical silver triangle, while the father and mother smile broadly clapping along. Single glowing nativity manger framed by paper lanterns."),
    ("S6-13j", False,
     "Cozy traditional Colombian Christmas scene seated on the woven rug around three glowing candles before the single wooden nativity manger: father and grandmother joyfully clicking wooden spoons together in traditional folk rhythm, mother shaking colorful maracas, boy tapping a tambourine, tiny girl clapping happily, poodle curled joyfully beside them with short round ball tail."),
    ("S6-13k", False,
     "Slightly elevated three-quarter wide view of the living room under glowing star-shaped paper lanterns and pine garlands: the whole family forms a joyful choir playing guitar, maracas, tambourine, and triangle while singing toward the starry indigo night window and the single glowing wooden nativity manger."),
    ("S6-13l", False,
     "Festive grand-finale shot: the entire family standing warmly together looking with tender joy toward the single brilliantly glowing nativity manger, softly lifting tambourine, maracas, and golden jingle bells in celebration, while the happy fluffy white poodle sits front-center smiling with its short round puff ball tail."),
]

only = [x.strip() for x in os.environ.get("ONLY", "").split(",") if x.strip()]
force = bool(os.environ.get("FORCE"))
targets = [j for j in JOBS if (not only or j[0] in only)]

def env_get(key):
    m = re.search(rf"^{key}=(.*)$", (root / ".env").read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else ""

chat_url = env_get("CHATGPT_URL")
conv = chat_url.split(CG_HOST)[-1] if chat_url else ""
tab = next((t for t in list_tabs() if CG_HOST in t["url"] and (not conv or conv in t["url"])), None)
if tab is None:
    tab = next((t for t in list_tabs() if CG_HOST in t["url"]), None)
if tab is None:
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

upload_paths = [str(root / p) for p in REFS]
for p in upload_paths:
    if not Path(p).is_file():
        raise SystemExit(f"Missing ref: {p}")

log_path = root / "assets" / "generation_log.json"
log = json.loads(log_path.read_text(encoding="utf-8"))

for idx, (jid, is_bak, scene_desc) in enumerate(targets):
    out = root / "assets" / "storyboard" / "s6" / f"{jid}.png"
    if is_bak and out.exists():
        bak = root / "assets" / "storyboard" / "s6" / f"{jid}_v1_doble_pesebre_bak.png"
        if not bak.exists():
            shutil.copy2(out, bak)
            print("BACKUP", jid, "->", bak.name, flush=True)
    elif out.exists() and not force:
        print("SKIP", jid, "(exists)", flush=True)
        continue

    if is_limit_reached():
        print("CHATGPT_LIMIT_REACHED remaining=", [t[0] for t in targets[idx:]], flush=True)
        break

    prompt = BASE_PREFIX + scene_desc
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
    wait(2.5)

    clicked = False
    for _ in range(20):
        clicked = js("(() => { const b=document.querySelector('button[data-testid=\"send-button\"], button[aria-label*=\"Enviar\"], button[aria-label*=\"Send\"]'); if(!b||b.disabled) return false; b.click(); return true; })()")
        if clicked:
            break
        wait(1.0)
    if not clicked:
        press_key("Enter")
    print("SENT:", jid, clicked, flush=True)

    deadline = time.time() + 300
    ok = False
    wait(5)
    while time.time() < deadline:
        try:
            if is_limit_reached():
                print("CHATGPT_LIMIT_REACHED remaining=", [t[0] for t in targets[idx:]], flush=True)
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
        print("STOPPED_TIMEOUT", jid, flush=True)
        break

    wait(2)
    LAST_IMG = "const imgs=[...document.querySelectorAll('img')].filter(" + IMG_FILTER + "); const i=imgs[imgs.length-1];"
    CANVAS_JS = "(() => {" + LAST_IMG + " const c=document.createElement('canvas'); c.width=i.naturalWidth; c.height=i.naturalHeight; c.getContext('2d').drawImage(i,0,0); return c.toDataURL('image/png').split(',')[1]; })()"
    FETCH_JS = "(async () => {" + LAST_IMG + " const b=await (await fetch(i.src,{credentials:'include'})).blob(); return await new Promise(r=>{const f=new FileReader(); f.onload=()=>r(f.result.split(',')[1]); f.readAsDataURL(b);}); })()"
    try:
        out.write_bytes(base64.b64decode(js(CANVAS_JS)))
    except Exception:
        out.write_bytes(base64.b64decode(js(FETCH_JS)))

    log["entries"][f"estribillos/{jid}"] = {
        "type": "image",
        "status": "done",
        "file": str(out.relative_to(root)),
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "tool": "chatgpt-images-web",
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("SAVED", jid, out.stat().st_size, flush=True)
