# Run inside the browser-use harness:
#   /Users/kevinandrey/.local/bin/browser-use < scripts/fix_qa_images_chatgpt.py
# Optional env:
#   ONLY="S6-00,S6-13b"   filter job IDs
#   FORCE=1               regenerate even if target already saved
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


def env_get(key):
    m = re.search(rf"^{key}=(.*)$", (root / ".env").read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else ""


JOBS = [
    {
        "id": "S6-00",
        "refs": ["assets/storyboard_hd/s6/S6-00.png", "assets/storyboard/characters/FAMILIA.png"],
        "out": "assets/storyboard/s6/S6-00.png",
        "bak": "assets/storyboard/s6/S6-00_v1_cola_larga_bak.png",
        "prompt": (
            "IMPORTANT: I attached 2 images. The 1st image is the exact illustration to edit. The 2nd image is our canonical family reference sheet. "
            "Edit ONLY the tail of the small white fluffy poodle wearing round glasses: change its tail so it is a SHORT, ROUND, PUFFY POM-POM BALL TAIL (like in the 2nd reference image), NOT a long curved tail. "
            "Keep EVERY other detail 100% identical: all 5 family members, their faces, clothes, songbooks, dog's round glasses, nativity manger, candles, starry window, colors, and Studio Ghibli 2D watercolor style. "
            "COLOR RULE: Keep the exact original neutral-warm palette — DO NOT add any yellow, sepia, or amber tint. Output wide 16:9. NO text or letters."
        ),
    },
    {
        "id": "S6-13b",
        "refs": ["assets/storyboard_hd/s6/S6-13.png", "assets/storyboard/characters/FAMILIA.png"],
        "out": "assets/storyboard/s6/S6-13b.png",
        "bak": None,
        "prompt": (
            "IMPORTANT: I attached 2 images showing our exact canonical family and living room around the nativity manger. "
            "Create a NEW Studio Ghibli 2D hand-painted watercolor scene of this EXACT SAME family (grandmother with round glasses & lavender cardigan, mother with brown ponytail, green eyes & mustard sweater, clean-shaven father in green plaid overshirt, boy with green eyes in burgundy hoodie, tiny ~4-year-old girl with two pigtails & pink rainbow sweater, and white fluffy poodle with short round pom-pom ball tail; NO ruanas, NO hats, NO strangers) joyfully singing Christmas carols AND playing traditional Colombian instruments around the glowing wooden nativity manger: "
            "father strumming an acoustic guitar/tiple, mother shaking colorful wooden maracas, boy tapping a tambourine, grandmother smiling and clapping, tiny girl joyfully ringing small jingle bells, poodle happy with short puff ball tail. "
            "Same cozy living room at night with paper lanterns, poinsettias, and starry blue indigo window. "
            "COLOR RULE: Match the exact neutral-warm watercolor palette of the 1st attached image — DO NOT add any yellow, sepia, or amber tint. Output wide 16:9. NO text or letters."
        ),
    },
    {
        "id": "S6-13c",
        "refs": ["assets/storyboard_hd/s6/S6-13.png", "assets/storyboard/characters/FAMILIA.png"],
        "out": "assets/storyboard/s6/S6-13c.png",
        "bak": None,
        "prompt": (
            "IMPORTANT: I attached 2 images showing our exact canonical family and living room around the nativity manger. "
            "Create a NEW closer, joyful medium shot in Studio Ghibli 2D hand-painted watercolor style of this EXACT SAME family (grandmother with round glasses & lavender cardigan, mother with brown ponytail, green eyes & mustard sweater, clean-shaven father in green plaid overshirt, boy with green eyes in burgundy hoodie, tiny ~4-year-old girl with two pigtails & pink rainbow sweater, and white fluffy poodle with short round pom-pom ball tail; NO ruanas, NO hats, NO strangers) singing together in the living room by the glowing nativity manger: "
            "the boy joyfully playing a musical triangle, the tiny girl cheerfully shaking a small wooden tambourine with ribbons, the mother and grandmother clapping and singing warmly, the father smiling and keeping rhythm with wooden claves/maracas, the white poodle looking up happily with its short puff ball tail. "
            "COLOR RULE: Match the exact neutral-warm watercolor palette of the 1st attached image — DO NOT add any yellow, sepia, or amber tint. Output wide 16:9. NO text or letters."
        ),
    },
    {
        "id": "S7-02b",
        "refs": ["assets/storyboard_hd/s7/S7-02b.png"],
        "out": "assets/storyboard/s7/S7-02b.png",
        "bak": "assets/storyboard/s7/S7-02b_v1_ojo_bak.png",
        "prompt": (
            "Edit this exact uploaded open storybook image. Keep the entire book, blank cream left page, wooden table, candlelight, floral borders, stable, Mary, Joseph, star, and sky 100% identical without changing anything. "
            "Fix ONLY Baby Jesus's eyes in the wooden manger: draw BOTH eyes gently, peacefully, and symmetrically CLOSED in calm sleep with tiny soft curved eyelashes and a serene peaceful smile (no open or asymmetrical eyes). "
            "COLOR RULE: Keep the exact original clean cream parchment and deep indigo blue palette — DO NOT add any yellow, sepia, or amber tint. Output wide 16:9. NO text or letters."
        ),
    },
    {
        "id": "S7-06_gloria_base",
        "refs": ["assets/storyboard/s3/S3-05.png"],
        "out": "assets/storyboard/s7/S7-06_gloria_base.png",
        "bak": None,
        "prompt": (
            "Edit this exact uploaded open storybook image. Keep the entire book, wooden table, candlelight, floral borders, and the BLANK cream left page 100% identical and EMPTY (ZERO text or letters anywhere). "
            "Replace ONLY the RIGHT page illustration with a COMPLETELY NEW, joyful Studio Ghibli 2D watercolor scene: a luminous choir of sweet little cherubic angels in soft white robes with warm glowing golden wings floating peacefully above the rolling indigo hills of Bethlehem under a starry night sky and radiant rays of golden starlight. Do NOT include a stable, manger, chapel, or family — just the serene heavenly angel choir over the quiet hills so it is visually unique from all other pages. "
            "COLOR RULE: Match the exact neutral-warm watercolor palette (clean cream parchment, deep indigo night sky, soft golden light) — DO NOT add any yellow, sepia, or amber tint. Output wide 16:9. NO text or letters."
        ),
    },
    {
        "id": "D7-S8-02",
        "refs": ["assets/dia_7/book_clean_hd/D7-S8-02.png", "assets/storyboard/characters/FAMILIA.png"],
        "out": "assets/dia_7/book_clean_hd/D7-S8-02.png",
        "bak": "assets/dia_7/book_clean_hd/D7-S8-02_v1_nina_grande_bak.png",
        "prompt": (
            "IMPORTANT: I attached 2 images. The 1st image is the open storybook page with 4 comic vignettes on the right page and a BLANK cream left page. The 2nd image is our canonical family reference sheet. "
            "Keep the wooden table, candle, ink bottle, feather, blank cream left page (ZERO text), floral borders, and the FIRST THREE vignettes (top-left baking cookies, top-right giving bread to grandpa, bottom-left visiting grandma) 100% identical without changing them. "
            "Edit ONLY the BOTTOM-RIGHT vignette (the family bathing the white fluffy poodle in the metal tub): make the little girl MUCH SMALLER so she matches the exact tiny ~4-year-old toddler proportions from the 2nd reference image (significantly shorter and smaller head/body than her older brother in the burgundy hoodie, wearing her two short pigtails and pink rainbow sweater). Keep the father, mother, brother, and poodle with short round ball tail identical. "
            "COLOR RULE: Match the exact original clean neutral-warm palette — DO NOT add any yellow, sepia, or amber tint. Output wide 16:9. NO text or letters."
        ),
    },
    {
        "id": "S6-13g",
        "refs": ["assets/storyboard_hd/s6/S6-13g.png", "assets/storyboard_hd/s6/S6-13f.png"],
        "out": "assets/storyboard/s6/S6-13g.png",
        "bak": None,
        "prompt": (
            "IMPORTANT: I attached 2 images. The 1st image is the exact illustration to edit. The 2nd image shows the EXACT CORRECT tiny tail of our white poodle. "
            "Edit ONLY the white fluffy poodle's tail in the 1st image: completely erase the thin curved stem/stalk tail sticking out behind the dog and replace it with ONLY a tiny, short, round, fluffy white cotton-ball puff sitting flush directly against the poodle's rump (NO curved stem, NO stalk, NO lion tail — literally just one small round puff ball flush against its body like in the 2nd reference image), seamlessly restoring the mother's blue jeans leg and wooden floor/rug behind where the stalk was. "
            "Keep EVERY other detail of the 1st image 100% identical (all 5 family members, faces, hands, poses, clothes, instruments, single nativity manger, candles, lanterns, starry window, colors, and Studio Ghibli 2D watercolor style). "
            "COLOR RULE: Keep the EXACT original neutral-warm palette of the 1st image — DO NOT add any yellow, sepia, or amber tint. Output wide 16:9. NO text or letters."
        ),
    },
    {
        "id": "S6-13h",
        "refs": ["assets/storyboard_hd/s6/S6-13h.png", "assets/storyboard_hd/s6/S6-13f.png"],
        "out": "assets/storyboard/s6/S6-13h.png",
        "bak": None,
        "prompt": (
            "IMPORTANT: I attached 2 images. The 1st image is the exact illustration to edit. The 2nd image shows the EXACT CORRECT tiny tail of our white poodle. "
            "Edit ONLY the white fluffy poodle's tail in the 1st image: completely erase the thin curved stem/stalk tail sticking out behind the dog and replace it with ONLY a tiny, short, round, fluffy white cotton-ball puff sitting flush directly against the poodle's rump (NO curved stem, NO stalk, NO lion tail — literally just one small round puff ball flush against its body like in the 2nd reference image), seamlessly restoring the grandmother's brown trousers and woven rug/armchair edge behind where the stalk was. "
            "Keep EVERY other detail of the 1st image 100% identical (all 5 family members, faces, hands, poses, clothes, instruments, single nativity manger, candles, lanterns, starry window, colors, and Studio Ghibli 2D watercolor style). "
            "COLOR RULE: Keep the EXACT original neutral-warm palette of the 1st image — DO NOT add any yellow, sepia, or amber tint. Output wide 16:9. NO text or letters."
        ),
    },
    {
        "id": "S6-13l",
        "refs": ["assets/storyboard_hd/s6/S6-13l.png", "assets/storyboard_hd/s6/S6-13f.png"],
        "out": "assets/storyboard/s6/S6-13l.png",
        "bak": None,
        "prompt": (
            "IMPORTANT: I attached 2 images. The 1st image is the exact illustration to edit. The 2nd image shows the EXACT CORRECT tiny tail of our white poodle. "
            "Edit ONLY the white fluffy poodle's tail in the 1st image: completely erase the thin curved stem/stalk tail sticking out behind the dog and replace it with ONLY a tiny, short, round, fluffy white cotton-ball puff sitting flush directly against the poodle's rump (NO curved stem, NO stalk, NO lion tail — literally just one small round puff ball flush against its body like in the 2nd reference image), seamlessly restoring the grandmother's brown trousers and living room background behind where the stalk was. "
            "Keep EVERY other detail of the 1st image 100% identical (all 5 family members, faces, hands, poses, clothes, instruments, single nativity manger, candles, lanterns, starry window, colors, and Studio Ghibli 2D watercolor style). "
            "COLOR RULE: Keep the EXACT original neutral-warm palette of the 1st image — DO NOT add any yellow, sepia, or amber tint. Output wide 16:9. NO text or letters."
        ),
    },
]

only = [x.strip() for x in os.environ.get("ONLY", "").split(",") if x.strip()]
force = bool(os.environ.get("FORCE"))
targets = [j for j in JOBS if (not only or j["id"] in only)]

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

for idx, job in enumerate(targets):
    jid = job["id"]
    out = root / job["out"]
    if job["bak"] and out.exists():
        bak = root / job["bak"]
        if not bak.exists():
            shutil.copy2(out, bak)
            print("BACKUP", jid, "->", bak.name, flush=True)
    if out.exists() and not job["bak"] and not force:
        print("SKIP", jid, "(exists)", flush=True)
        continue
    if is_limit_reached():
        print("CHATGPT_LIMIT_REACHED remaining=", [t["id"] for t in targets[idx:]], flush=True)
        break

    upload_paths = [str(root / p) for p in job["refs"]]
    for p in upload_paths:
        if not Path(p).is_file():
            raise SystemExit(f"Missing ref for {jid}: {p}")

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
    type_text(job["prompt"])
    wait(2.5)
    # Wait up to 20s for Send button to become enabled after file uploads settle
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
                print("CHATGPT_LIMIT_REACHED remaining=", [t["id"] for t in targets[idx:]], flush=True)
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
        raise SystemExit(1)

    wait(2)
    LAST_IMG = "const imgs=[...document.querySelectorAll('img')].filter(" + IMG_FILTER + "); const i=imgs[imgs.length-1];"
    CANVAS_JS = "(() => {" + LAST_IMG + " const c=document.createElement('canvas'); c.width=i.naturalWidth; c.height=i.naturalHeight; c.getContext('2d').drawImage(i,0,0); return c.toDataURL('image/png').split(',')[1]; })()"
    FETCH_JS = "(async () => {" + LAST_IMG + " const b=await (await fetch(i.src,{credentials:'include'})).blob(); return await new Promise(r=>{const f=new FileReader(); f.onload=()=>r(f.result.split(',')[1]); f.readAsDataURL(b);}); })()"
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        out.write_bytes(base64.b64decode(js(CANVAS_JS)))
    except Exception:
        out.write_bytes(base64.b64decode(js(FETCH_JS)))

    log["entries"][f"qa_fix/{jid}"] = {
        "type": "image",
        "status": "done",
        "file": str(out.relative_to(root)),
        "prompt_sha256": hashlib.sha256(job["prompt"].encode("utf-8")).hexdigest(),
        "tool": "chatgpt-images-web",
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("SAVED", jid, out.stat().st_size, flush=True)
