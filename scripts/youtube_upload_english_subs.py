#!/usr/bin/env python3
"""Upload and publish English .srt subtitles on live 4K YouTube videos via browser-use.

Verified against YouTube Studio's unified language modal:
  Add language -> English -> Manual subtitles -> Add -> Upload file ->
  With timing -> Continue (hooked #captions-file-loader) -> Publish

IMPORTANT: browser-use runs via exec(), so NO `if __name__ == "__main__":` guard.

Usage:
  DAYS=2,3,4,5,6,7,8,9 /Users/kevinandrey/.local/bin/browser-use < scripts/youtube_upload_english_subs.py
"""
from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path.cwd()
SUB_DIR = ROOT / "assets" / "youtube" / "subtitles"
STATE_PATH = ROOT / "assets" / "youtube" / "uploaded_state.json"
DAYS = [int(x.strip()) for x in os.environ.get("DAYS", "2,3,4,5,6,7,8,9").split(",") if x.strip()]
FORCE = os.environ.get("FORCE", "0").strip() == "1"


def load_state() -> dict:
    return json.loads(STATE_PATH.read_text(encoding="utf-8"))


def save_state(st: dict) -> None:
    STATE_PATH.write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def open_fresh_studio_tab(url: str) -> str:
    old_ids = [t["targetId"] for t in list_tabs() if "studio.youtube.com" in t.get("url", "")]
    tid = new_tab(url)
    switch_tab(tid)
    activate_tab(tid)
    for oid in old_ids:
        if oid != tid:
            try:
                close_tab(oid)
            except Exception:
                pass
    wait_for_load()
    wait(3.2)
    return tid


def read_all_translation_rows() -> list[str]:
    return js("""(() => [...document.querySelectorAll('ytgn-video-translation-row')].map(r => (r.innerText||'').replace(/\\s+/g,' ').trim()))()""") or []


def english_published(rows: list[str]) -> bool:
    for r in rows:
        low = r.lower()
        if (low.startswith("english ") or low.startswith("inglés ")) and ("published" in low or "publicado" in low):
            return True
    return False


def open_english_dialog() -> bool:
    rows = read_all_translation_rows()
    # If English row already exists, click its language button to open the editor modal
    if any(r.lower().startswith("english ") or r.lower().startswith("inglés ") for r in rows):
        return bool(js("""(() => {
            for (const row of document.querySelectorAll('ytgn-video-translation-row')) {
                const t = (row.innerText || '').trim().toLowerCase();
                if (t.startsWith('english ') || t.startsWith('inglés ')) {
                    const b = row.querySelector('button.language-display-name') || row;
                    b.click();
                    return true;
                }
            }
            return false;
        })()"""))

    # Otherwise click Add language ONCE (only if menu isn't already open)
    menu_open = js("""(() => [...document.querySelectorAll('tp-yt-paper-item, ytcp-ve[role="option"]')].some(e => {
        const r = e.getBoundingClientRect();
        const t = (e.innerText || '').trim();
        return r.width > 0 && r.height > 0 && (/^english$/i.test(t) || /^ingl[eé]s$/i.test(t));
    }))()""")
    if not menu_open:
        clicked = js("""(() => {
            const btn = document.querySelector('#add-translations-button button') ||
                        document.querySelector('#add-translations-button');
            if (!btn) return false;
            btn.scrollIntoView({block:'center'});
            btn.click();
            return true;
        })()""")
        if not clicked:
            print("  ERROR: #add-translations-button not found", flush=True)
            return False
        wait(1.0)

    for _ in range(12):
        picked = js("""(() => {
            for (const el of document.querySelectorAll('tp-yt-paper-item, ytcp-ve[role="option"]')) {
                const r = el.getBoundingClientRect();
                if (r.width === 0 || r.height === 0) continue;
                const t = (el.innerText || '').trim();
                if (/^english$/i.test(t) || /^ingl[eé]s$/i.test(t)) {
                    el.scrollIntoView({block:'center'});
                    el.click();
                    return t;
                }
            }
            return null;
        })()""")
        if picked:
            wait(1.8)
            return True
        wait(0.4)
    return False


def click_manual_subtitles_add() -> bool:
    for _ in range(12):
        res = js("""(() => {
            const dlg = [...document.querySelectorAll('tp-yt-paper-dialog')].find(d => d.getBoundingClientRect().width > 0 && /manual subtitles|subt[ií]tulos manuales/i.test(d.innerText||''));
            if (!dlg) return null;
            const row = [...dlg.querySelectorAll('tr, div, li')].find(e => e.children.length >= 2 && /manual subtitles|subt[ií]tulos manuales/i.test(e.innerText || '') && (e.innerText||'').length < 90);
            const btn = row ? [...row.querySelectorAll('ytcp-button, button')].find(b => b.getBoundingClientRect().width > 0) : null;
            if (btn) { btn.scrollIntoView({block:'center'}); btn.click(); return true; }
            return null;
        })()""")
        if res:
            wait(1.8)
            return True
        wait(0.5)
    return False


def upload_and_publish_srt(srt_path: str) -> bool:
    # 1. Click "Upload file" inside ytve-captions-editor-modal
    up_ok = False
    for _ in range(15):
        up_ok = bool(js("""(() => {
            const m = document.querySelector('ytve-captions-editor-modal') || document;
            const b = [...m.querySelectorAll('button, ytcp-button')].find(e => {
                const r = e.getBoundingClientRect();
                const t = (e.innerText||'').trim().toLowerCase();
                return r.width > 0 && (t === 'upload file' || t === 'subir archivo');
            });
            if (b) { b.click(); return true; }
            return false;
        })()"""))
        if up_ok:
            break
        wait(0.5)
    if not up_ok:
        print("  ERROR: Upload file button not found", flush=True)
        return False
    wait(1.0)

    # 2. Hook file input click so native OS dialog never opens
    js("""(() => {
        window.__capturedFileInput = null;
        if (!window.__origInputClick) {
            window.__origInputClick = HTMLInputElement.prototype.click;
            HTMLInputElement.prototype.click = function() {
                if (this.type === 'file') {
                    window.__capturedFileInput = this;
                    return;
                }
                return window.__origInputClick.apply(this, arguments);
            };
        }
    })()""")

    # 3. Ensure "With timing" selected and click "Continue"
    cont_ok = js("""(() => {
        const dlg = [...document.querySelectorAll('tp-yt-paper-dialog')].find(d => d.getBoundingClientRect().width > 0 && /with timing|con marcas/i.test(d.innerText||''));
        if (!dlg) return false;
        const r = [...dlg.querySelectorAll('tp-yt-paper-radio-button')].find(x => /with timing|con marcas/i.test(x.innerText||''));
        if (r) r.click();
        const b = [...dlg.querySelectorAll('ytcp-button, button')].find(x => /^(continue|continuar)$/i.test((x.innerText||'').trim()));
        if (b) { b.click(); return true; }
        return false;
    })()""")
    if not cont_ok:
        print("  ERROR: Continue button not found in With timing dialog", flush=True)
        return False
    wait(1.0)

    robj = cdp("Runtime.evaluate", expression="window.__capturedFileInput")
    oid = robj.get("result", {}).get("objectId")
    if not oid:
        # Fallback directly to ytve-captions-editor-upload-dialog's file loader
        robj = cdp("Runtime.evaluate", expression="document.querySelector('ytve-captions-editor-upload-dialog #captions-file-loader')")
        oid = robj.get("result", {}).get("objectId")
    if not oid:
        print("  ERROR: No file input captured for SRT", flush=True)
        return False

    cdp("DOM.setFileInputFiles", objectId=oid, files=[str(srt_path)])

    # 4. Wait for Publish button enabled & click it
    pub_clicked = False
    for attempt in range(25):
        wait(0.8)
        st = js("""(() => {
            const m = document.querySelector('ytve-captions-editor-modal') || document;
            const pub = [...m.querySelectorAll('ytcp-button#publish-button, ytcp-button')].find(b => b.id === 'publish-button' || /^(publish|publicar)$/i.test((b.innerText||'').trim()));
            if (!pub) return 'no_pub';
            const dis = pub.hasAttribute('disabled') || pub.getAttribute('aria-disabled') === 'true';
            return dis ? 'disabled' : ('ready:' + m.querySelectorAll('textarea').length);
        })()""")
        if isinstance(st, str) and st.startswith("ready:"):
            cues_n = int(st.split(":")[1])
            if cues_n >= 5 or attempt >= 5:
                js("""(() => {
                    const m = document.querySelector('ytve-captions-editor-modal') || document;
                    const pub = [...m.querySelectorAll('ytcp-button#publish-button, ytcp-button')].find(b => b.id === 'publish-button' || /^(publish|publicar)$/i.test((b.innerText||'').trim()));
                    if (pub) pub.click();
                })()""")
                pub_clicked = True
                print(f"  Publish clicked (textareas={cues_n})", flush=True)
                break
    wait(3.8)
    return pub_clicked


def process_day(day: int, state: dict) -> tuple[bool, list[str]]:
    vid = state["days"][str(day)]["video_id"]
    srt_path = str((SUB_DIR / f"dia_{day}_en.srt").resolve())
    assert Path(srt_path).is_file(), f"Missing {srt_path}"

    print(f"\n=== DAY {day} ENGLISH SUBS ({vid}) ===", flush=True)
    open_fresh_studio_tab(f"https://studio.youtube.com/video/{vid}/translations")
    wait(1.5)
    rows = read_all_translation_rows()
    print(f"  Before: {rows}", flush=True)
    if english_published(rows) and not FORCE:
        state["days"][str(day)]["english_subtitles"] = True
        save_state(state)
        return True, rows

    if not open_english_dialog():
        print("  ERROR: Could not open English dialog", flush=True)
        return False, rows
    if not click_manual_subtitles_add():
        print("  ERROR: Could not click Manual subtitles -> Add", flush=True)
        return False, rows
    if not upload_and_publish_srt(srt_path):
        return False, rows

    open_fresh_studio_tab(f"https://studio.youtube.com/video/{vid}/translations")
    wait(1.5)
    after = read_all_translation_rows()
    print(f"  After:  {after}", flush=True)
    ok = english_published(after)
    if ok:
        state["days"][str(day)]["english_subtitles"] = True
        save_state(state)
    return ok, after


state = load_state()
# Mark Day 1 verified from pilot
if 1 not in DAYS and state["days"]["1"].get("video_id") == "4Szx5dj5brU":
    state["days"]["1"]["english_subtitles"] = True
    save_state(state)

summary = {}
latin_status = {}
for d in DAYS:
    ok, rows = process_day(d, state)
    summary[d] = ok
    lat = next((r for r in rows if r.lower().startswith("latin") or r.lower().startswith("latín")), "none")
    latin_status[d] = lat
print("\nENGLISH SUBS SUMMARY:", summary, flush=True)
print("LATIN AUDIO STATUS OBSERVED:", json.dumps(latin_status, ensure_ascii=False, indent=2), flush=True)
