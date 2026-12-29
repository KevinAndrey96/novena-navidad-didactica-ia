# Run inside the browser-use harness:
#   REF=assets/common/churches_hd/co_medellin.png \
#   OUT=assets/common/churches/co_medellin.mp4 \
#   LOG_KEY=churches_video/co_medellin \
#   PROMPT="..." \
#   /Users/kevinandrey/.local/bin/browser-use < scripts/gemini_animate.py
#
# Uses the fixed Gemini conversation's "Create video" tool to animate a clean 1080p keyframe
# without touching Google Flow credits. Stops cleanly on "Limit reached" / "Límite alcanzado".
import base64
import hashlib
import json
import os
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

def _gemini_url_part(r: Path) -> str:
    url = os.environ.get("GEMINI_URL", "").strip()
    if not url and (r / ".env").is_file():
        m = re.search(r"^GEMINI_URL=(.*)$", (r / ".env").read_text(encoding="utf-8"), re.M)
        url = m.group(1).strip() if m else ""
    url = re.sub(r"^https?://", "", url).strip("/")
    return url or "gemini.google.com/app"

root = Path.cwd()
GEMINI_URL_PART = _gemini_url_part(root)

ref = Path(os.environ["REF"])
if not ref.is_absolute():
    ref = root / ref
out = Path(os.environ["OUT"])
if not out.is_absolute():
    out = root / out
prompt = os.environ["PROMPT"]
log_key = os.environ.get("LOG_KEY", f"video/{out.stem}")
force = bool(os.environ.get("FORCE"))

if out.is_file() and out.stat().st_size > 10000 and not force:
    print("SKIP (already exists):", out, flush=True)
    raise SystemExit(0)

if not ref.is_file():
    raise SystemExit(f"Missing reference keyframe: {ref}")

VIDEO_SRCS_JS = """(() => {
  const vids = [...document.querySelectorAll('video')];
  return vids.map(v => {
    const s = v.currentSrc || v.src || (v.querySelector('source') ? v.querySelector('source').src : '');
    return s || '';
  }).filter(Boolean);
})()"""


def ensure_gemini_tab():
    # Open a fresh Gemini home tab for Create video and pin this session to it (leaves the fixed image chat intact).
    tab_id = new_tab("https://gemini.google.com/app")
    wait_for_load()
    wait(4.0)
    if isinstance(tab_id, str) and tab_id:
        switch_tab(tab_id)
        activate_tab(tab_id)
    wait(2.0)


def assert_on_gemini(allow_new_chat=True):
    url = page_info().get("url", "")
    if "gemini.google.com/app" not in url:
        raise SystemExit(f"controlled tab is not Gemini ({url}); aborting")


def is_limit_reached():
    return bool(js("""(() => {
      const txt = document.body.innerText || '';
      return /limit reached|límite alcanzado|you've reached your video|alcanzaste tu límite/i.test(txt);
    })()"""))


def wait_stable_videos():
    stable, last = 0, []
    for _ in range(10):
        now = js(VIDEO_SRCS_JS)
        stable = stable + 1 if len(now) == len(last) else 0
        last = now
        if stable >= 3:
            break
        wait(1)
    return set(last)


out.parent.mkdir(parents=True, exist_ok=True)
ensure_gemini_tab()
assert_on_gemini()

if is_limit_reached() and not os.environ.get("TRY_ANYWAY"):
    # The general usage banner can stay up (images) while the daily video quota still works; use TRY_ANYWAY=1 to test.
    print("GEMINI_LIMIT_REACHED before submit", flush=True)
    raise SystemExit(2)

before_vids = wait_stable_videos()
print("BEFORE_VIDEOS:", len(before_vids), flush=True)

# 1. Activate "Create video" from the "Upload and tools" menu (MUST succeed before submitting!)
def is_create_video_active():
    return bool(js("""(() => {
      const chips = [...document.querySelectorAll('button, [role="button"], mat-chip, [class*="chip"], [class*="tool"]')];
      return chips.some(e => {
        const t = (e.innerText || '').trim().toLowerCase();
        const a = (e.getAttribute('aria-label') || '').toLowerCase();
        return (/deselect.*video|remove.*video|quitar.*video|desactivar.*video/.test(a)) ||
               ((t === 'video' || t === 'videos' || t === 'create video' || t === 'crear video') && e.closest('input-container, .input-area, [class*="input"], form, rich-textarea, .bottom-container'));
      });
    })()"""))


if not is_create_video_active():
    opened_menu = js("""(() => {
      const btns = [...document.querySelectorAll('button')];
      const t = btns.find(b => /upload and tools|herramientas|subir y herramientas/i.test((b.innerText||'') + ' ' + (b.getAttribute('aria-label')||'')));
      if (t) { t.click(); return true; }
      return false;
    })()""")
    print("OPENED_TOOLS_MENU:", opened_menu, flush=True)
    wait(1.2)
    clicked_cv = js("""(() => {
      const els = [...document.querySelectorAll('[role="menuitem"], [role="option"], [role="menu"] button, [role="menu"] div, button')];
      const hits = els.filter(e => {
        const t = (e.innerText || '').trim().toLowerCase();
        return (t.includes('create video') || t.includes('crear video')) && t.length < 60 && e.offsetParent !== null;
      });
      if (!hits.length) return 'NOT_FOUND';
      // Prefer innermost matching clickable element
      hits.sort((a, b) => a.innerText.length - b.innerText.length);
      hits[0].click();
      return hits[0].tagName + ':' + hits[0].innerText.trim().replace(/\\n/g, ' ');
    })()""")
    print("CLICKED_CREATE_VIDEO:", clicked_cv, flush=True)
    wait(1.8)

# Handle Gemini's "Start a new chat?" confirmation modal for Create video
confirmed_new = js("""(() => {
  const btns = [...document.querySelectorAll('button')].filter(b => b.offsetParent !== null);
  const nc = btns.find(b => /^(new chat|nuevo chat)$/i.test((b.innerText || '').trim()));
  if (nc && document.body.innerText.toLowerCase().includes('selecting this tool')) {
    nc.click();
    return 'CLICKED_NEW_CHAT';
  }
  return 'NO_MODAL';
})()""")
print("NEW_CHAT_MODAL:", confirmed_new, flush=True)
if confirmed_new == 'CLICKED_NEW_CHAT':
    wait(3.0)

assert_on_gemini(allow_new_chat=True)
active_check = is_create_video_active()
print("CREATE_VIDEO_ACTIVE_CHECK:", active_check, "URL:", page_info().get("url", ""), flush=True)
if not active_check:
    # Dump visible input-area buttons/chips so we can inspect immediately without submitting wrong prompt
    debug_info = js("""[...document.querySelectorAll('button, [role="button"], mat-chip')].filter(e => e.offsetParent !== null).map(e => ({t:(e.innerText||'').trim().replace(/\\n/g,' ').slice(0,40), a:(e.getAttribute('aria-label')||'').slice(0,40)})).slice(-25)""")
    print("UI_TAIL_BUTTONS:", debug_info, flush=True)
    capture_screenshot(str(out.parent / f"{out.stem}_create_video_missing.png"))
    raise SystemExit("ABORT: Create video mode was NOT confirmed active — refusing to submit prompt.")

# Check if selecting Create video opened a notice/limit banner
body_tail = js("document.body.innerText.slice(-400)")
print("COMPOSER_STATE:", body_tail.replace("\n", " | ")[:260], flush=True)
if is_limit_reached():
    print("GEMINI_LIMIT_REACHED after selecting Create video", flush=True)
    raise SystemExit(2)

# 2. Upload clean keyframe image
inputs_info = js("""[...document.querySelectorAll('input[type="file"]')].map(i => i.accept || '')""")
print("FILE_INPUTS:", inputs_info, flush=True)
upload_sel = 'input[type="file"][accept*="image"]' if any("image" in a for a in inputs_info) else 'input[type="file"]'
upload_file(upload_sel, [str(ref)])
for _ in range(20):
    wait(1)
    if js("document.querySelectorAll('img[src^=\"blob:\"], img[src^=\"data:\"], [class*=\"preview\"] img').length >= 1"):
        break
wait(2.5)

assert_on_gemini(allow_new_chat=True)
focused = js("""(() => { const e=document.querySelector('rich-textarea .ql-editor'); if(!e) return false; e.focus(); return true; })()""")
if not focused:
    raise SystemExit("gemini prompt box not found")

assert_on_gemini(allow_new_chat=True)
press_key("Meta+a")
press_key("Backspace")
wait(0.4)
type_text(prompt)
wait(0.8)
assert_on_gemini(allow_new_chat=True)
sent = js("""(() => { const b = document.querySelector('button.send-button, button[aria-label*="Send"], button[aria-label*="Enviar"]'); if (!b || b.disabled) return false; b.click(); return true; })()""")
if not sent:
    press_key("Enter")
print("SUBMITTED video generation prompt, waiting up to 360s...", flush=True)

deadline = time.time() + 360
new_src = None
last_log = 0.0
while time.time() < deadline:
    wait(6)
    try:
        assert_on_gemini(allow_new_chat=True)
        if is_limit_reached():
            print("GEMINI_LIMIT_REACHED during generation", flush=True)
            raise SystemExit(2)
        now_vids = set(js(VIDEO_SRCS_JS))
        diff = now_vids - before_vids
        if diff:
            new_src = sorted(diff)[-1]
            print("FOUND_NEW_VIDEO_SRC:", new_src[:120], flush=True)
            break
        # Log latest response text snippet occasionally to catch refusals/credit notices
        if time.time() - last_log > 30:
            last_log = time.time()
            snippet = js("""(() => {
              const rs = [...document.querySelectorAll('model-response')];
              return rs.length ? rs[rs.length-1].innerText.slice(0, 220) : '';
            })()""")
            print("POLL:", snippet.replace("\n", " | "), flush=True)
            if re.search(r"can't generate|cannot generate|no puedo generar|upgrade to|suscríb|out of video|no tienes|credits? remaining", snippet, re.I):
                print("GEMINI_REFUSED_OR_QUOTA:", snippet, flush=True)
                capture_screenshot(str(out.parent / f"{out.stem}_gemini_notice.png"))
                raise SystemExit(3)
    except SystemExit:
        raise
    except Exception as exc:
        print("POLL_ERR:", exc, flush=True)
        continue

if not new_src:
    capture_screenshot(str(out.parent / f"{out.stem}_gemini_video_timeout.png"))
    print("STOPPED_TIMEOUT waiting for video", flush=True)
    raise SystemExit(1)

wait(3.0)
out.parent.mkdir(parents=True, exist_ok=True)
# Download via authenticated fetch inside the Gemini tab
b64 = js(f"""(async () => {{
  const res = await fetch({json.dumps(new_src)}, {{credentials: 'include'}});
  if (!res.ok) throw new Error('HTTP ' + res.status);
  const b = await res.blob();
  return await new Promise(r => {{
    const f = new FileReader();
    f.onload = () => r(f.result.split(',')[1]);
    f.readAsDataURL(b);
  }});
}})()""")
raw = base64.b64decode(b64)
out.write_bytes(raw)
print("SAVED_MP4:", out, len(raw), "bytes", flush=True)

# Validate with ffprobe
dur_out = subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(out)],
    text=True,
).strip()
dur_s = float(dur_out)
print("FFPROBE_DURATION_S:", dur_s, flush=True)

log_path = root / "assets" / "generation_log.json"
log = json.loads(log_path.read_text(encoding="utf-8"))
log["entries"][log_key] = {
    "type": "video",
    "status": "done",
    "file": str(out.relative_to(root)) if out.is_relative_to(root) else str(out),
    "ref": str(ref.relative_to(root)) if ref.is_relative_to(root) else str(ref),
    "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
    "duration_s": round(dur_s, 3),
    "tool": "gemini-web-create-video",
    "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
}
log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("DONE gemini animate:", out, flush=True)
