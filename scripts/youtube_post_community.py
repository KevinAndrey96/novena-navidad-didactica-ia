#!/usr/bin/env python3
"""Publish ONE evergreen, family-only Community Post on @KevinAndrey96/posts.

ZERO AI / GitHub / year mentions (strict audience separation D-120).
IMPORTANT: browser-use runs via exec(), so NO `if __name__ == "__main__":` guard.

Usage:
  LATIN_OK=1 /Users/kevinandrey/.local/bin/browser-use < scripts/youtube_post_community.py
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.cwd()
STATE_PATH = ROOT / "assets" / "youtube" / "uploaded_state.json"
IMG_PATH = str((ROOT / "assets" / "youtube" / "thumbnails" / "dia_9.jpg").resolve())
LATIN_OK = os.environ.get("LATIN_OK", "0").strip() == "1"

POST_TEXT = (
    "🎄✨ ¡La Novena de Aguinaldos completa ya está disponible en 4K para rezar en familia!\n\n"
    "Encuentra los 9 días en orden (Día 1 al Día 9), con voces cálidas, gozos completos, "
    "9 santuarios representativos, reflexiones diarias y misiones para compartir en casa:\n"
    "▶ https://www.youtube.com/playlist?list=PLdapk0_TyBXw\n\n"
    "• Subtítulos disponibles en español e inglés (botón CC) para familias bilingües.\n"
    + (
        "• ¿Prefieren leer ustedes en familia? Abre ⚙️ Configuración → Pista de audio → Latín "
        "para escuchar solo música y gozos.\n"
        if LATIN_OK
        else ""
    )
    + "• También puedes compartir los 9 Shorts diarios desde la pestaña Shorts del canal.\n\n"
    "¡Que la paz y la alegría del Niño Jesús acompañen siempre a cada hogar! ❤️🙏\n"
    "#NovenaDeAguinaldos #NavidadEnFamilia #GozosNavideños"
)

for bad in ("inteligencia artificial", "artificial intelligence", "github", "elevenlabs", "ffmpeg", "2025", "2026", "2027"):
    if bad in POST_TEXT.lower():
        raise ValueError(f"Banned term {bad!r} in Community Post!")

tid = new_tab("https://www.youtube.com/@KevinAndrey96/posts")
switch_tab(tid)
activate_tab(tid)
wait_for_load()
wait(3.5)

# Open post composer textbox
clicked = js("""(() => {
    const area = document.querySelector('#placeholder-area, ytd-backstage-post-dialog-renderer #contenteditable-root, div[contenteditable="true"][aria-label*="post" i], div[contenteditable="true"][aria-label*="publicación" i]');
    if (area) { area.scrollIntoView({block:'center'}); area.click(); return 'clicked_area'; }
    return null;
})()""")
print("OPEN COMPOSER:", clicked, flush=True)
wait(1.5)

# Hook file input and attach dia_9.jpg via Image button
js("""(() => {
    window.__capturedPostImg = null;
    if (!window.__origInputClick) {
        window.__origInputClick = HTMLInputElement.prototype.click;
        HTMLInputElement.prototype.click = function() {
            if (this.type === 'file') { window.__capturedPostImg = this; return; }
            return window.__origInputClick.apply(this, arguments);
        };
    }
})()""")

img_btn = js("""(() => {
    const b = [...document.querySelectorAll('ytd-backstage-post-dialog-renderer button, ytd-backstage-post-dialog-renderer ytcp-icon-button, button[aria-label*="image" i], button[aria-label*="imagen" i]')]
        .find(e => e.getBoundingClientRect().width > 0 && /image|imagen/i.test((e.innerText||'') + ' ' + (e.getAttribute('aria-label')||'')));
    if (b) { b.click(); return (b.innerText || b.getAttribute('aria-label') || 'ok').trim(); }
    return null;
})()""")
print("IMAGE BTN:", img_btn, flush=True)
wait(1.2)

oid = cdp("Runtime.evaluate", expression="window.__capturedPostImg").get("result", {}).get("objectId")
if not oid:
    robj = cdp("Runtime.evaluate", expression="""(() => {
        const inputs = [...document.querySelectorAll('input[type="file"]')];
        return inputs.find(i => (i.accept||'').includes('image')) || inputs[0] || null;
    })()""")
    oid = robj.get("result", {}).get("objectId")
if oid:
    cdp("DOM.setFileInputFiles", objectId=oid, files=[IMG_PATH])
    print("ATTACHED IMAGE:", IMG_PATH, flush=True)
    wait(3.5)

# Focus text area and insert post text
focused = js("""(() => {
    const el = [...document.querySelectorAll('div#contenteditable-root[contenteditable="true"], div[contenteditable="true"]')]
        .find(e => e.getBoundingClientRect().width > 0);
    if (!el) return false;
    el.focus(); el.click();
    return true;
})()""")
print("TEXTAREA FOCUSED:", focused, flush=True)
if focused:
    cdp("Input.insertText", text=POST_TEXT)
    wait(1.0)
    js("""(() => {
        const el = [...document.querySelectorAll('div#contenteditable-root[contenteditable="true"], div[contenteditable="true"]')]
            .find(e => e.getBoundingClientRect().width > 0);
        if (el) { el.dispatchEvent(new Event('input', {bubbles:true})); }
    })()""")

wait(1.5)
# Click Post button
posted = js("""(() => {
    const btn = [...document.querySelectorAll('#submit-button button, button[aria-label="Post"], button[aria-label="Publicar"]')]
        .find(b => b.getBoundingClientRect().width > 0 && !b.disabled);
    if (btn) { btn.click(); return 'clicked_post'; }
    const anyb = [...document.querySelectorAll('ytd-button-renderer#submit-button button, ytd-backstage-post-dialog-renderer button')]
        .find(b => b.getBoundingClientRect().width > 0 && /^(post|publicar)$/i.test((b.innerText||'').trim()) && !b.disabled);
    if (anyb) { anyb.click(); return 'clicked_post_alt'; }
    return 'no_post_btn';
})()""")
print("SUBMIT POST:", posted, flush=True)
wait(4.5)

if "clicked_post" in str(posted):
    st = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    st["community_post"] = {
        "published": True,
        "url": "https://www.youtube.com/@KevinAndrey96/posts",
        "posted_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    STATE_PATH.write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Saved community_post state.", flush=True)
