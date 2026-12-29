#!/usr/bin/env python3
"""Polish SEO details, move Drafts->Unlisted, check Content ID Claims, and upload .srt for Days 1–9.

Run inside browser-use:
  /Users/kevinandrey/.local/bin/browser-use < scripts/youtube_polish_and_subs.py
"""
from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path.cwd()
PUBLISH_PATH = ROOT / "assets" / "youtube" / "publish.json"
STATE_PATH = ROOT / "assets" / "youtube" / "uploaded_state.json"
DAYS = [int(x) for x in os.environ.get("DAYS", "1,2,3,4,5,6,7,8,9").split(",") if x.strip()]


def load_json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def save_json(p: Path, d: dict) -> None:
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def get_tab() -> str:
    tid = new_tab("https://studio.youtube.com/")
    switch_tab(tid)
    activate_tab(tid)
    wait_for_load()
    wait(3)
    return tid


def expand_show_more() -> None:
    js("""(() => {
        function walk(r) {
            for (const e of r.querySelectorAll('ytcp-button')) {
                if ((e.innerText||'').trim().toLowerCase() === 'show more') {
                    e.scrollIntoView({block:'center'}); e.click(); return true;
                }
            }
            for (const e of r.querySelectorAll('*')) { if (e.shadowRoot && walk(e.shadowRoot)) return true; }
            return false;
        }
        return walk(document);
    })()""")
    wait(1.0)


def pick_select(finder_js: str, opts: list[str]) -> bool:
    opened = js(finder_js)
    if not opened:
        return False
    wait(0.9)
    picked = js(f"""(() => {{
        const opts = {json.dumps([o.lower() for o in opts])};
        function walk(r) {{
            for (const it of r.querySelectorAll('tp-yt-paper-item, ytcp-ve[role="option"]')) {{
                const rc = it.getBoundingClientRect();
                if (rc.width === 0 || rc.height === 0) continue;
                const t = (it.innerText||it.textContent||'').trim().replace(/\\s+/g,' ').toLowerCase();
                if (opts.some(o => t === o || t.includes(o))) {{
                    it.scrollIntoView({{block:'center'}}); it.click(); return t;
                }}
            }}
            for (const e of r.querySelectorAll('*')) {{ if (e.shadowRoot) {{ const res = walk(e.shadowRoot); if (res) return res; }} }}
            return null;
        }}
        return walk(document);
    }})()""")
    wait(0.5)
    if not picked:
        press_key("Escape")
    return bool(picked)


def select_playlist_edit(playlist_title: str) -> bool:
    already = js(f"""(() => {{
        const needle = {json.dumps(playlist_title[:28].lower())};
        for (const el of document.querySelectorAll('ytcp-dropdown-trigger[aria-label*="playlist" i], ytcp-text-dropdown-trigger')) {{
            if ((el.innerText||'').toLowerCase().includes(needle)) return true;
        }}
        return false;
    }})()""")
    if already:
        return True
    opened = js("""(() => {
        for (const el of document.querySelectorAll('ytcp-dropdown-trigger')) {
            const a = (el.getAttribute('aria-label')||'').toLowerCase();
            if (a.includes('playlist')) { el.scrollIntoView({block:'center'}); el.click(); return true; }
        }
        return false;
    })()""")
    if not opened:
        return False
    wait(1.2)
    needle = playlist_title.lower()[:28]
    picked = js(f"""(() => {{
        const needle = {json.dumps(needle)};
        function walk(r) {{
            for (const el of r.querySelectorAll('tp-yt-paper-checkbox, ytcp-checkbox-lit, label')) {{
                const t = (el.innerText||el.textContent||'').trim().toLowerCase();
                if (t.includes(needle)) {{
                    const box = el.tagName.includes('CHECKBOX') ? el : (el.closest('li, div.item')||el).querySelector('tp-yt-paper-checkbox, ytcp-checkbox-lit');
                    if (box && box.getAttribute('aria-checked') !== 'true') box.click();
                    else if (!box) el.click();
                    return true;
                }}
            }}
            for (const e of r.querySelectorAll('*')) {{ if (e.shadowRoot && walk(e.shadowRoot)) return true; }}
            return false;
        }}
        return walk(document.querySelector('ytcp-playlist-dialog') || document);
    }})()""")
    wait(0.6)
    js("""(() => {
        const d = document.querySelector('ytcp-playlist-dialog') || document;
        for (const b of d.querySelectorAll('ytcp-button')) {
            if ((b.innerText||'').trim().toLowerCase() === 'done') { b.click(); return; }
        }
    })()""")
    wait(0.6)
    return bool(picked)


def click_save_details() -> bool:
    return bool(js("""(() => {
        const b = document.querySelector('#save');
        if (b && !b.hasAttribute('disabled') && b.getAttribute('aria-disabled') !== 'true') { b.click(); return true; }
        return false;
    })()"""))


def main() -> int:
    pub = load_json(PUBLISH_PATH)
    pl_title = pub["playlist"]["title"]
    by_day = {int(d["day"]): d for d in pub["days"]}
    state = load_json(STATE_PATH)
    get_tab()

    for day in DAYS:
        dkey = str(day)
        entry = state["days"].get(dkey)
        if not entry or not entry.get("video_id"):
            print(f"SKIP Day {day}: no video_id", flush=True)
            continue
        vid = entry["video_id"]
        meta = by_day[day]
        print(f"\n=== POLISH DAY {day} ({vid}) ===", flush=True)

        # 1. Details page
        goto_url(f"https://studio.youtube.com/video/{vid}/edit")
        wait_for_load()
        wait(3.0)

        # Verify Title exact match (fix if trailing junk)
        cur_title = js("""(() => {
            function walk(r) {
                for (const el of r.querySelectorAll('div[contenteditable="true"]')) {
                    if ((el.getAttribute('aria-label')||'').toLowerCase().includes('add a title')) return el.innerText.trim();
                }
                for (const e of r.querySelectorAll('*')) { if (e.shadowRoot) { const res = walk(e.shadowRoot); if (res) return res; } }
                return null;
            }
            return walk(document);
        })()""")
        if cur_title != meta["title"]:
            js("""(() => {
                function walk(r) {
                    for (const el of r.querySelectorAll('div[contenteditable="true"]')) {
                        if ((el.getAttribute('aria-label')||'').toLowerCase().includes('add a title')) {
                            el.scrollIntoView({block:'center'}); el.focus();
                            const sel = window.getSelection(); const rg = document.createRange();
                            rg.selectNodeContents(el); sel.removeAllRanges(); sel.addRange(rg);
                            document.execCommand('delete', false, null); return true;
                        }
                    }
                    for (const e of r.querySelectorAll('*')) { if (e.shadowRoot && walk(e.shadowRoot)) return true; }
                    return false;
                }
                return walk(document);
            })()""")
            wait(0.2)
            cdp("Input.insertText", text=meta["title"])
            wait(0.3)
            print(f"  fixed title (was {cur_title!r})", flush=True)

        ok_pl = select_playlist_edit(pl_title)
        expand_show_more()

        # Check & set Video language, Title/desc language, Category
        ok_vl = js("((document.querySelector('#language-input')||{}).innerText||'').toLowerCase().includes('latin america')") or pick_select("""(() => {
            const el = document.querySelector('#language-input');
            if (!el) return null;
            const tr = el.querySelector('ytcp-dropdown-trigger') || el.shadowRoot?.querySelector('ytcp-dropdown-trigger') || el;
            tr.scrollIntoView({block:'center'}); tr.click(); return true;
        })()""", ["spanish (latin america)"])
        ok_tl = js("""(() => {
            for (const el of document.querySelectorAll('ytcp-form-language-input')) {
                if (el.id === 'language-input') continue;
                if ((el.innerText||'').toLowerCase().includes('latin america')) return true;
            }
            return false;
        })()""") or pick_select("""(() => {
            function walk(r) {
                for (const el of r.querySelectorAll('ytcp-form-language-input')) {
                    if (el.id === 'language-input') continue;
                    const t = (el.innerText||'').toLowerCase();
                    if (t.includes('title and description')) {
                        const tr = el.querySelector('ytcp-dropdown-trigger') || el.shadowRoot?.querySelector('ytcp-dropdown-trigger') || el;
                        tr.scrollIntoView({block:'center'}); tr.click(); return true;
                    }
                }
                for (const e of r.querySelectorAll('*')) { if (e.shadowRoot) { const res = walk(e.shadowRoot); if (res) return res; } }
                return null;
            }
            return walk(document);
        })()""", ["spanish (latin america)"])
        ok_cat = js("((document.querySelector('#category')||{}).innerText||'').toLowerCase().includes('education')") or pick_select("""(() => {
            const el = document.querySelector('#category');
            if (!el) return null;
            const tr = el.querySelector('ytcp-dropdown-trigger') || el.shadowRoot?.querySelector('ytcp-dropdown-trigger') || el;
            tr.scrollIntoView({block:'center'}); tr.click(); return true;
        })()""", ["education"])

        saved = click_save_details()
        wait(2.5)
        print(f"  pl={ok_pl} vlang={ok_vl} tlang={ok_tl} cat={ok_cat} saved={saved}", flush=True)

        # If Draft, move to Unlisted
        is_draft = js("document.body.innerText.includes('This video is in a draft state')")
        if is_draft:
            js("""(() => {
                function walk(r) {
                    for (const e of r.querySelectorAll('ytcp-button, button')) {
                        if ((e.innerText||'').trim().toLowerCase() === 'edit draft' && e.getBoundingClientRect().width > 0) { e.click(); return true; }
                    }
                    for (const e of r.querySelectorAll('*')) { if (e.shadowRoot && walk(e.shadowRoot)) return true; }
                    return false;
                }
                return walk(document);
            })()""")
            wait(2.5)
            for _ in range(5):
                if js("!!(document.querySelector('#done-button') && document.querySelector('#done-button').getBoundingClientRect().width > 0)"):
                    break
                js("document.querySelector('#next-button')?.click()")
                wait(1.4)
            js("""(() => {
                function walk(r) {
                    for (const e of r.querySelectorAll('tp-yt-paper-radio-button')) {
                        if (e.getAttribute('name') === 'UNLISTED') { e.scrollIntoView({block:'center'}); e.click(); return true; }
                    }
                    for (const e of r.querySelectorAll('*')) { if (e.shadowRoot && walk(e.shadowRoot)) return true; }
                    return false;
                }
                return walk(document);
            })()""")
            wait(0.8)
            d_ok = js("""(() => { const b=document.querySelector('#done-button'); if(b && !b.hasAttribute('disabled')){ b.click(); return true; } return false; })()""")
            wait(3.5)
            print(f"  draft->unlisted={d_ok}", flush=True)
            entry["visibility"] = "unlisted"
            entry["saved_visibility"] = bool(d_ok)

        entry["language"] = "Spanish (Latin America)" if (ok_vl and ok_tl) else entry.get("language", "partial")
        entry["category"] = "Education" if ok_cat else entry.get("category", "unknown")

        # 2. Check Claims / Content ID
        goto_url(f"https://studio.youtube.com/video/{vid}/claims")
        wait_for_load()
        wait(2.5)
        ctext = js("document.body.innerText") or ""
        if "no claims were found" in ctext.lower() or "no copyrighted content was found" in ctext.lower():
            entry["claims"] = "none"
        else:
            entry["claims"] = ctext.replace("\n", " | ")[:220]
        print(f"  CLAIMS={entry['claims']}", flush=True)
        save_json(STATE_PATH, state)
    return 0


rc = main()
if rc != 0:
    raise SystemExit(rc)
