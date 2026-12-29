# Run inside the browser-use harness (helpers are pre-imported):
#   SETUP=1 browser-use < scripts/chatgpt_generate.py            # once: new chat + context pack
#   SECTION=s6 SHOT=S6-01 browser-use < scripts/chatgpt_generate.py
# Optional: EXTRA="text appended to the prompt", OUT_DIR=assets/storyboard_chatgpt (default).
# Uses ONE fixed ChatGPT conversation (CHATGPT_URL in .env) and only the ChatGPT tab.
import base64
import hashlib
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

root = Path.cwd()
env_path = root / ".env"
CG_HOST = "chatgpt.com"

CONTEXT_PACK = (
    "You are the image co-producer of the Novena de Aguinaldos (evergreen YouTube Christmas novena, 9 videos, Colombia first). "
    "All images are 16:9 landscape, hand-painted 2D Studio Ghibli-inspired storybook illustrations: visible gouache brush strokes, "
    "soft dark-brown pencil outlines, warm candlelight against deep indigo skies, flat soft cel shading, gentle film grain; "
    "never photographic, never 3D, never glossy. Images NEVER contain text, letters or numbers: any book page that must hold text stays blank cream paper. "
    "Keep this exact style and the same recurring family in every image of this conversation: grandmother with short chestnut-brown hair, round glasses and lilac cardigan; "
    "mother with a high chestnut ponytail, bright green eyes and mustard sweater; clean-shaven father with short dark hair and green plaid flannel; "
    "boy of about ten with short dark hair, green eyes and maroon hoodie; little girl of about five with pigtails and pink rainbow sweatshirt; "
    "and a small fluffy white curly French poodle with a tiny round pom-pom tail. "
    "When I send a scene, generate the image directly, wide 16:9, with no questions. Reply only OK now."
)


def env_get(key):
    m = re.search(rf"^{key}=(.*)$", env_path.read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else ""


def env_set(key, value):
    s = env_path.read_text(encoding="utf-8")
    s = re.sub(rf"^{key}=.*$", f"{key}={value}", s, flags=re.M)
    env_path.write_text(s, encoding="utf-8")


MY_TAB = {"id": ""}


def assert_on_chatgpt():
    """Re-select our ChatGPT tab and abort unless it is ChatGPT. Never type, click or capture on another tab."""
    if MY_TAB["id"]:
        switch_tab(MY_TAB["id"])
    if CG_HOST not in page_info().get("url", ""):
        raise SystemExit("controlled tab is not ChatGPT; aborting without typing")


def find_tab(url):
    conv = url.split(CG_HOST)[-1]
    return next((t for t in list_tabs() if CG_HOST in t["url"] and (not conv or conv in t["url"])), None)


setup = bool(os.environ.get("SETUP"))
chat_url = env_get("CHATGPT_URL")
if setup and os.environ.get("TAB_ID"):  # reuse a ChatGPT tab that is already open
    MY_TAB["id"] = os.environ["TAB_ID"]
    switch_tab(MY_TAB["id"])
    assert_on_chatgpt()
    cdp("Page.navigate", url="https://chatgpt.com/")
    wait_for_load()
    wait(3)
elif setup:
    MY_TAB["id"] = new_tab("https://chatgpt.com/")
    wait_for_load()
    wait(3)
elif chat_url:
    tab = find_tab(chat_url)
    if tab is None:
        other = next((t for t in list_tabs() if CG_HOST in t["url"]), None)
        if other is not None:  # a ChatGPT tab on another page: go back to the fixed conversation
            switch_tab(other["targetId"])
            assert CG_HOST in page_info().get("url", "")
            cdp("Page.navigate", url=chat_url)
            wait_for_load()
            wait(3)
            tab = other
    if tab is None:
        MY_TAB["id"] = new_tab(chat_url)
        wait_for_load()
        wait(3)
    else:
        MY_TAB["id"] = tab["targetId"]
        switch_tab(MY_TAB["id"])
        activate_tab(MY_TAB["id"])
else:
    raise SystemExit("CHATGPT_URL is empty; run with SETUP=1 first")
assert_on_chatgpt()


def attach(paths):
    assert_on_chatgpt()
    upload_file("input[type=file]", paths)
    for _ in range(20):  # wait until every thumbnail is attached and the send button is enabled
        wait(1)
        if js("!!document.querySelector('button[data-testid=\"send-button\"]:not([disabled])') || document.querySelectorAll('[data-testid*=\"attachment\"], [class*=\"attachment\"]').length>=" + str(len(paths))):
            break
    wait(3)


def send(text, files=None):
    assert_on_chatgpt()
    ok = js("""(() => { const e=document.querySelector('#prompt-textarea, .ProseMirror'); if(!e) return false; e.focus(); return true; })()""")
    if not ok:
        raise SystemExit("chatgpt prompt box not found; aborting without typing")
    if setup:  # clear any leftover draft in the fresh chat composer (it was backed up before)
        press_key("Meta+a")
        press_key("Backspace")
        wait(0.5)
    assert_on_chatgpt()
    if files:
        attach(files)
        js("(document.querySelector('#prompt-textarea, .ProseMirror')||{focus(){}}).focus()")
    assert_on_chatgpt()
    type_text(text)
    wait(1)
    assert_on_chatgpt()
    clicked = js("""(() => { const b=document.querySelector('button[data-testid="send-button"]') || [...document.querySelectorAll('button')].find(x=>/^(Enviar|Send)/i.test(x.getAttribute('aria-label')||'')); if(!b||b.disabled) return false; b.click(); return true; })()""")
    if not clicked:
        press_key("Enter")


def streaming():
    return js("!!document.querySelector('button[data-testid=\"stop-button\"], button[aria-label*=\"Stop\"], button[aria-label*=\"Parar\"]')")


def wait_idle(timeout):
    deadline = time.time() + timeout
    wait(4)
    while time.time() < deadline:
        if not streaming():
            return True
        wait(3)
    return False


if setup:
    send(CONTEXT_PACK)
    if not wait_idle(90):
        raise SystemExit("context pack reply did not finish")
    wait(2)
    url = page_info().get("url", "")
    if "/c/" not in url:
        raise SystemExit("conversation url not assigned yet: " + url)
    env_set("CHATGPT_URL", url)
    print("CHATGPT_URL", url)
    raise SystemExit(0)

section = os.environ["SECTION"]
shot_id = os.environ["SHOT"]
extra = os.environ.get("EXTRA", "")
out_name = os.environ.get("OUT_NAME", shot_id)
out_dir = root / os.environ.get("OUT_DIR", "assets/storyboard_chatgpt") / section
out_dir.mkdir(parents=True, exist_ok=True)
data = json.loads((root / "assets" / "storyboard" / section / "prompts.json").read_text(encoding="utf-8"))
shot = next(s for s in data["shots"] if s["id"] == shot_id)
refs = [str(root / r) for r in os.environ.get("REF", "").split(",") if r]
COLOR_FIX = (
    "COLOR GRADING: neutral white balance, muted soft watercolor palette, NOT yellow, NOT orange, NOT sepia, no golden color cast over the whole image. "
    "Paper and walls are pale cream and off-white, shadows lean cool blue-indigo, night windows are deep blue; warm light stays confined to small candle glows. "
    "Flat Studio Ghibli character design: simple expressive faces, thin soft brown pencil outlines, little gradient, gentle cel shading."
)
REF_NOTE = (
    "The attached image(s) are references: match their exact color palette, paper tone, line weight and painting style, and keep the same characters when they appear; "
    "only the scene is new. " if refs else ""
)
prompt = (
    "Generate an image, wide 16:9 landscape. " + REF_NOTE + shot["scene"] + " " + extra + " " + data["style_prompt"]
    + " Hand-painted 2D Studio Ghibli look with gouache brush strokes and pencil outlines, not photographic, not 3D. No text anywhere. " + COLOR_FIX
)
if "poodle" in prompt.lower():
    prompt += " The poodle has a tiny round pom-pom tail; if the people have closed eyes, so does the poodle."
prompt = " ".join(prompt.split())

IMG_FILTER = "i=>i.complete&&i.naturalWidth>700&&i.naturalWidth/i.naturalHeight>1.3&&!i.closest('nav')&&/gerad|generat/i.test(i.alt||'')"
SRCS_JS = "[...document.querySelectorAll('img')].filter(" + IMG_FILTER + ").map(i=>i.src)"
stable, last = 0, -1
for _ in range(15):  # wait for the chat history to finish rendering
    now = len(js(SRCS_JS))
    stable = stable + 1 if now == last else 0
    last = now
    if stable >= 3:
        break
    wait(2)
before = set(js(SRCS_JS))  # ChatGPT drops old images from the DOM, so compare sources, not counts

grab_only = bool(os.environ.get("GRAB_ONLY"))  # save the newest image already in the chat, without generating
if not grab_only:
    send(prompt, refs)
deadline = time.time() + 600
ok = grab_only
while time.time() < deadline and not ok:
    wait(5)
    try:
        if set(js(SRCS_JS)) - before and not streaming():
            ok = True
            break
    except Exception:
        continue
if not ok:
    assert_on_chatgpt()
    capture_screenshot(str(out_dir / f"{out_name}_timeout.png"))
    raise SystemExit(f"no image for {shot_id}; see timeout screenshot")

wait(3)
assert_on_chatgpt()
LAST_IMG = "const imgs=[...document.querySelectorAll('img')].filter(" + IMG_FILTER + "); const i=imgs[imgs.length-" + os.environ.get("GRAB_FROM_END", "1") + "];"
CANVAS_JS = "(() => {" + LAST_IMG + " const c=document.createElement('canvas'); c.width=i.naturalWidth; c.height=i.naturalHeight; c.getContext('2d').drawImage(i,0,0); return c.toDataURL('image/png').split(',')[1]; })()"
FETCH_JS = "(async () => {" + LAST_IMG + " const b=await (await fetch(i.src,{credentials:'include'})).blob(); return await new Promise(r=>{const f=new FileReader(); f.onload=()=>r(f.result.split(',')[1]); f.readAsDataURL(b);}); })()"
RECT_JS = "(() => {" + LAST_IMG + " i.scrollIntoView({block:'center'}); const r=i.getBoundingClientRect(); return {x:r.x,y:r.y,width:r.width,height:r.height}; })()"
out = out_dir / f"{out_name}.png"
try:
    out.write_bytes(base64.b64decode(js(CANVAS_JS)))
except Exception:
    try:
        out.write_bytes(base64.b64decode(js(FETCH_JS)))
    except Exception:
        rect = js(RECT_JS)
        wait(1)
        rect = js(RECT_JS)
        shot_png = cdp("Page.captureScreenshot", format="png", clip={**rect, "scale": 2})
        out.write_bytes(base64.b64decode(shot_png["data"]))

log_path = root / "assets" / "generation_log.json"
log = json.loads(log_path.read_text(encoding="utf-8"))
log["entries"][f"storyboard_chatgpt/{section}/{out_name}"] = {
    "type": "image",
    "status": "done",
    "file": str(out.relative_to(root)),
    "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
    "tool": "chatgpt-images-web",
    "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
}
log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("saved", out)
