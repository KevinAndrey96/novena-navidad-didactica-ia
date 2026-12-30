#!/usr/bin/env python3
"""Publish translated English titles & descriptions on all 9 live 4K videos via browser-use.

IMPORTANT: browser-use runs via exec(), so NO `if __name__ == "__main__":` guard.

Usage:
  DAYS=1 /Users/kevinandrey/.local/bin/browser-use < scripts/youtube_upload_english_meta.py
  DAYS=2,3,4,5,6,7,8,9 /Users/kevinandrey/.local/bin/browser-use < scripts/youtube_upload_english_meta.py
"""
from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path.cwd()
META_PATH = ROOT / "assets" / "youtube" / "english_metadata.json"
STATE_PATH = ROOT / "assets" / "youtube" / "uploaded_state.json"
DAYS = [int(x.strip()) for x in os.environ.get("DAYS", "1,2,3,4,5,6,7,8,9").split(",") if x.strip()]


def load_state() -> dict:
    return json.loads(STATE_PATH.read_text(encoding="utf-8"))


def save_state(st: dict) -> None:
    STATE_PATH.write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def open_fresh_studio_tab(url: str) -> str:
    old = [t["targetId"] for t in list_tabs() if "studio.youtube.com" in t.get("url", "")]
    tid = new_tab(url)
    switch_tab(tid)
    activate_tab(tid)
    for o in old:
        if o != tid:
            try:
                close_tab(o)
            except Exception:
                pass
    wait_for_load()
    wait(3.2)
    return tid


def open_english_dialog() -> bool:
    opened = js("""(() => {
        for (const r of document.querySelectorAll('ytgn-video-translation-row')) {
            if (/^english\\b/i.test((r.innerText||'').trim())) {
                (r.querySelector('button.language-display-name') || r).click();
                return true;
            }
        }
        return false;
    })()""")
    wait(2.0)
    return bool(opened)


def set_field_in_dialog(aria_label: str, text: str) -> bool:
    focused = js(f"""(() => {{
        const dlg = [...document.querySelectorAll('tp-yt-paper-dialog')].find(d => d.getBoundingClientRect().width > 0 && /title and description/i.test(d.innerText||''));
        if (!dlg) return false;
        const el = [...dlg.querySelectorAll('div[contenteditable="true"], textarea, input[type="text"]')].find(e => (e.getAttribute('aria-label')||'').toLowerCase() === {json.dumps(aria_label.lower())});
        if (!el) return false;
        el.scrollIntoView({{block:'center'}});
        el.click();
        el.focus();
        if (el.tagName === 'TEXTAREA' || el.tagName === 'INPUT') {{
            el.select();
            document.execCommand('delete', false, null);
        }} else {{
            const sel = window.getSelection();
            const range = document.createRange();
            range.selectNodeContents(el);
            sel.removeAllRanges();
            sel.addRange(range);
            document.execCommand('delete', false, null);
        }}
        return true;
    }})()""")
    if not focused:
        return False
    wait(0.25)
    cdp("Input.insertText", text=text)
    wait(0.35)
    js(f"""(() => {{
        const dlg = [...document.querySelectorAll('tp-yt-paper-dialog')].find(d => d.getBoundingClientRect().width > 0 && /title and description/i.test(d.innerText||''));
        if (!dlg) return;
        const el = [...dlg.querySelectorAll('div[contenteditable="true"], textarea, input[type="text"]')].find(e => (e.getAttribute('aria-label')||'').toLowerCase() === {json.dumps(aria_label.lower())});
        if (el) {{
            el.dispatchEvent(new Event('input', {{bubbles:true, composed:true}}));
            el.dispatchEvent(new Event('change', {{bubbles:true, composed:true}}));
        }}
    }})()""")
    return True


def apply_day(day: int, meta: dict, state: dict) -> bool:
    vid = state["days"][str(day)]["video_id"]
    print(f"\n=== DAY {day} ENGLISH META ({vid}) ===", flush=True)
    open_fresh_studio_tab(f"https://studio.youtube.com/video/{vid}/translations")
    if not open_english_dialog():
        print("  ERROR: English row not found", flush=True)
        return False
    t_ok = set_field_in_dialog("Title", meta["title"])
    d_ok = set_field_in_dialog("Description", meta["description"])
    print(f"  Title={t_ok} Desc={d_ok}", flush=True)
    wait(0.8)
    clicked = js("""(() => {
        const dlg = [...document.querySelectorAll('tp-yt-paper-dialog')].find(d => d.getBoundingClientRect().width > 0 && /title and description/i.test(d.innerText||''));
        if (!dlg) return 'no_dlg';
        const b = [...dlg.querySelectorAll('ytcp-button')].find(x => /^update$/i.test((x.innerText||'').trim()));
        if (!b) return 'no_btn';
        if (b.hasAttribute('disabled') || b.getAttribute('aria-disabled') === 'true') return 'disabled';
        b.click();
        return 'clicked_update';
    })()""")
    print(f"  Update -> {clicked}", flush=True)
    if clicked == "clicked_update":
        for _ in range(20):
            wait(0.5)
            dis = js("""(() => {
                const dlg = [...document.querySelectorAll('tp-yt-paper-dialog')].find(d => d.getBoundingClientRect().width > 0 && /title and description/i.test(d.innerText||''));
                if (!dlg) return true;
                const b = [...dlg.querySelectorAll('ytcp-button')].find(x => /^update$/i.test((x.innerText||'').trim()));
                return b && (b.hasAttribute('disabled') || b.getAttribute('aria-disabled') === 'true');
            })()""")
            if dis:
                break
    wait(1.5)
    # Reload and verify English row shows Title & Description published!
    open_fresh_studio_tab(f"https://studio.youtube.com/video/{vid}/translations")
    row = js("""(() => {
        for (const r of document.querySelectorAll('ytgn-video-translation-row')) {
            if (/^english\\b/i.test((r.innerText||'').trim())) return (r.innerText||'').replace(/\\s+/g,' ').trim();
        }
        return '';
    })()""")
    print(f"  Verified row: {row}", flush=True)
    ok = ("published" in row.lower()) and bool(t_ok and d_ok)
    if ok:
        state["days"][str(day)]["english_metadata"] = True
        save_state(state)
    return ok


meta_all = json.loads(META_PATH.read_text(encoding="utf-8"))["days"]
state = load_state()
res = {d: apply_day(d, meta_all[str(d)], state) for d in DAYS}
print("\nENGLISH META SUMMARY:", res, flush=True)
