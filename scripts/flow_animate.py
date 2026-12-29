# Stages (driver: scripts/flow_animate_run.py): STAGE=prep (upload+prompt) -> submit (Enter, separate session) -> STAGE=finish.
# Run inside the browser-use harness:
#   REF=assets/storyboard_hd/s7/S7-01.png \
#   OUT=assets/storyboard_video/s7/S7-01.mp4 \
#   LOG_KEY=storyboard_video/s7/S7-01 \
#   PROMPT="..." \
#   BU_NAME=flow browser-use < scripts/flow_animate.py
#
# Animates a keyframe in Google Flow (flow.google.com): Home -> "Animate image" -> upload -> prompt
# -> Start generation -> approve the cost dialog ("costing N credits", N <= MAX_CREDITS) -> download.
# Never clicks Upgrade / Buy / Payment / "Always approve". Stops on credit or quota errors.
import base64
import hashlib
import json
import os
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

root = Path.cwd()
FLOW_HOST = "flow.google.com"
MAX_CREDITS = int(os.environ.get("MAX_CREDITS", "12"))

ref = Path(os.environ["REF"])
if not ref.is_absolute():
    ref = root / ref
out = Path(os.environ["OUT"])
if not out.is_absolute():
    out = root / out
prompt = os.environ["PROMPT"]
log_key = os.environ.get("LOG_KEY", f"flow_video/{out.stem}")
force = bool(os.environ.get("FORCE"))

if out.is_file() and out.stat().st_size > 10000 and not force:
    print("SKIP (already exists):", out, flush=True)
    raise SystemExit(0)
if not ref.is_file():
    raise SystemExit(f"missing reference keyframe: {ref}")
out.parent.mkdir(parents=True, exist_ok=True)
shots = Path("/tmp/flowshots")
shots.mkdir(exist_ok=True)


def nudge():
    # Flow ignores input and serves a stale DOM in a hidden tab until a screenshot forces a repaint
    capture_screenshot(str(shots / "flow_nudge.png"))
    wait(0.8)


def body():
    nudge()
    return js("document.body.innerText")


def assert_on_flow():
    if FLOW_HOST not in page_info().get("url", ""):
        raise SystemExit("controlled tab is not Google Flow; aborting")


def center(expr):
    return js("(() => { const el = (" + expr + "); if (!el) return null; const r = el.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()")


# FLOW_HOME pins the Google account (e.g. https://flow.google.com/?authuser=name@example.com) when several are signed in
FLOW_HOME = os.environ.get("FLOW_HOME", "https://flow.google.com/")
tab = next((t for t in list_tabs() if FLOW_HOST in t.get("url", "")), None)
if tab is None:
    new_tab(FLOW_HOME)
    wait(8)
    tab = next((t for t in list_tabs() if FLOW_HOST in t.get("url", "")), None)
    if tab is None:
        raise SystemExit("flow tab did not open")
switch_tab(tab["targetId"])
wait(0.5)

STAGE = os.environ.get("STAGE", "finish")  # prep | finish (submit runs in its own harness session, see flow_animate_run.py)
if STAGE == "prep":
    # 1. clean Home, open the "Animate image" card
    goto_url(FLOW_HOME)
    wait(8)
    assert_on_flow()
    opened = False
    for _ in range(4):
        js("(() => { const b = [...document.querySelectorAll('button')].find(x => /^(Animate image|Animar imagen|Animar imagem)/i.test((x.innerText||'').trim())); if (b) b.click(); })()")
        for _ in range(8):
            wait(1.5)
            low = body().lower()
            if any(k in low for k in ("bring an image to life", "vida a una imagen", "vida a uma imagem", "dê vida")):
                opened = True
                break
        if opened:
            break
    if not opened:
        capture_screenshot(str(shots / "flow_no_composer.png"))
        raise SystemExit("ABORT: Animate image composer did not open")

    # 2. attach the keyframe
    for attempt in range(4):
        js("(() => { const b = [...document.querySelectorAll('button')].find(x => /Add your image|Agrega tu imagen|Añade tu imagen|Añadir (tu )?imagen|Adicione sua imagem|Adicionar (sua )?imagem/i.test(x.innerText||'')); if (b) b.click(); })()")
        wait(2)
        if js("document.querySelectorAll('input[type=\"file\"]').length"):
            break
        add = center("[...document.querySelectorAll('button')].find(x => /Add your image|Agrega tu imagen|Añade tu imagen|Añadir (tu )?imagen|Adicione sua imagem|Adicionar (sua )?imagem/i.test(x.innerText||''))")
        if add:
            click_at_xy(add[0], add[1])
            wait(2)
            if js("document.querySelectorAll('input[type=\"file\"]').length"):
                break
    if not js("document.querySelectorAll('input[type=\"file\"]').length"):
        capture_screenshot(str(shots / "flow_no_input.png"))
        raise SystemExit("ABORT: file input not found")
    upload_file('input[type="file"]', [str(ref)])
    wait(3)
    agree = center("[...document.querySelectorAll('button')].find(x => /^(Acepto|Aceito|Aceitar|Concordo|I agree|Agree|Accept)$/i.test((x.innerText||'').trim()))")
    if agree:
        capture_screenshot(str(shots / "flow_rights_modal.png"))
        raise SystemExit("ABORT: RIGHTS_NOTICE_REQUIRED (click Acepto / I agree in Chrome)")
    wait(5)
    labels = js("[...document.querySelectorAll('button')].map(b=>b.getAttribute('aria-label')||'').join('|')")
    if not re.search(r"Remove uploaded image|(Quitar|Eliminar|Quita|Elimina) (la )?imagen|(Remover|Excluir) (a )?imagem", labels):
        capture_screenshot(str(shots / "flow_no_attach.png"))
        raise SystemExit(f"ABORT: image not attached (button labels: {labels})")

    # 3. prompt
    if not js("(() => { const e = document.querySelector('[contenteditable=\"true\"], textarea'); if (!e) return false; e.focus(); return true; })()"):
        raise SystemExit("ABORT: prompt input not found")
    type_text(prompt)
    wait(15)

    # 4. submit (Enter, then the arrow button), approve the cost dialog only when it is within budget
    assert_on_flow()
    start = center('document.querySelector(\'button[aria-label="Start generation"]:not([disabled]), button[aria-label="Iniciar generación"]:not([disabled]), button[aria-label="Iniciar geração"]:not([disabled])\')')
    if not start:
        capture_screenshot(str(shots / "flow_no_start.png"))
        raise SystemExit("ABORT: start button unavailable")
    print("PREP_DONE", flush=True)
    raise SystemExit(0)

assert_on_flow()
switch_tab(tab["targetId"])
print("FLOW_SUBMITTED", flush=True)

approved = False
cost = None
for _ in range(15):
    wait(2)
    switch_tab(tab["targetId"])
    txt = body()
    m = re.search(r"costing (\d+) credits|(?:por|custa|custar[áa]|costar[áa]|cuesta|costo de|coste de)\s+(\d+)\s+(?:cr[ée]ditos|puntos)", txt, re.IGNORECASE)
    if m:
        cost = int(m.group(1) or m.group(2))
        if cost > MAX_CREDITS:
            capture_screenshot(str(shots / "flow_cost_too_high.png"))
            raise SystemExit(f"ABORT: cost {cost} credits exceeds {MAX_CREDITS}")
        btn = center("[...document.querySelectorAll('button')].find(x => /(Approve|Aprobar|Aprovar)$/.test((x.innerText||'').trim()) && !/Always|Siempre|Sempre/.test(x.innerText))")
        if not btn:
            raise SystemExit("ABORT: approve button not found")
        nudge()
        click_at_xy(btn[0], btn[1])
        print("APPROVED credits=", cost, flush=True)
        approved = True
        break
    if any(k in txt.lower() for k in ("not enough credits", "out of credits", "upgrade to continue", "créditos insuficientes", "sin créditos", "no tienes suficientes créditos", "puntos insuficientes", "sin puntos", "no tienes suficientes puntos", "sem créditos", "não há créditos suficientes", "fazer upgrade para continuar")):
        capture_screenshot(str(shots / "flow_credits.png"))
        raise SystemExit("STOP credits")
if not approved:
    print("NO_COST_DIALOG (assuming auto approval)", flush=True)

# 5. wait for the video tile (play_circle icon in the Library), open it and read the video source
flow_tab_id = tab["targetId"]
deadline = time.time() + 900
src = None
last = 0.0
while time.time() < deadline:
    wait(10)
    try:
        switch_tab(flow_tab_id)
        assert_on_flow()
        txt = body()
        low = txt.lower()
        if any(k in low for k in ("not enough credits", "out of credits", "upgrade to continue", "créditos insuficientes", "sin créditos", "no tienes suficientes créditos", "puntos insuficientes", "sin puntos", "no tienes suficientes puntos", "sem créditos", "não há créditos suficientes", "fazer upgrade para continuar")):
            capture_screenshot(str(shots / "flow_credits.png"))
            raise SystemExit("STOP credits")
        if not approved:
            m2 = re.search(r"costing (\d+) credits|(?:por|custa|custar[áa]|costar[áa]|cuesta|costo de|coste de)\s+(\d+)\s+(?:cr[ée]ditos|puntos)", txt, re.IGNORECASE)
            if m2:
                cost = int(m2.group(1) or m2.group(2))
                if cost > MAX_CREDITS:
                    capture_screenshot(str(shots / "flow_cost_too_high.png"))
                    raise SystemExit(f"ABORT: cost {cost} credits exceeds {MAX_CREDITS}")
                btn = center("[...document.querySelectorAll('button')].find(x => /(Approve|Aprobar|Aprovar)$/.test((x.innerText||'').trim()) && !/Always|Siempre|Sempre/.test(x.innerText))")
                if btn:
                    nudge()
                    click_at_xy(btn[0], btn[1])
                    print("APPROVED (late) credits=", cost, flush=True)
                    approved = True
                    continue
        if "/edit/" in page_info().get("url", ""):
            src = js("(() => { const v = document.querySelector('video'); const s = v ? (v.currentSrc || v.src) : null; return s && s.includes('flow-content.google') ? s : null; })()")
            if src:
                break
        elif "play_circle" in txt:
            tile = center("[...document.querySelectorAll('video, img')].find(i => { const r = i.getBoundingClientRect(); let p = i; for (let k = 0; k < 4 && p; k++) { if ((p.innerText || '').includes('play_circle')) return r.width > 150 && r.height > 100; p = p.parentElement; } return false; })")
            if tile:
                nudge()
                click_at_xy(tile[0], tile[1])
                wait(5)
            src = js("(() => { const v = document.querySelector('video'); const s = v ? (v.currentSrc || v.src) : null; return s && s.includes('flow-content.google') ? s : null; })()")
            if src:
                break
        if time.time() - last > 60:
            last = time.time()
            print("POLL:", txt[-160:].replace("\n", " | "), flush=True)
    except SystemExit:
        raise
    except Exception as exc:
        print("POLL_ERR:", exc, flush=True)
if not src:
    capture_screenshot(str(shots / "flow_timeout.png"))
    raise SystemExit("ABORT: timed out waiting for Flow video")
wait(2)

b64 = js("""(async () => { const r = await fetch(%s); const b = new Uint8Array(await r.arrayBuffer()); let s=''; for (let i=0;i<b.length;i+=32768) s+=String.fromCharCode.apply(null,b.subarray(i,i+32768)); return btoa(s); })()""" % json.dumps(src))
data = base64.b64decode(b64)
out.write_bytes(data)
print("SAVED_FLOW_MP4:", out, len(data), "bytes", flush=True)

dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(out)], text=True).strip())
print("FFPROBE_DURATION_S:", dur, flush=True)

log_path = root / "assets" / "generation_log.json"
log = json.loads(log_path.read_text(encoding="utf-8"))
log["entries"][log_key] = {
    "type": "video",
    "status": "done",
    "file": str(out.relative_to(root)) if out.is_relative_to(root) else str(out),
    "ref": str(ref.relative_to(root)) if ref.is_relative_to(root) else str(ref),
    "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
    "duration_s": round(dur, 3),
    "credits": cost,
    "tool": "google-flow-veo-3.1-lite",
    "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
}
log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("DONE flow animate:", out, flush=True)
