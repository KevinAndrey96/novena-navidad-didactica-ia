#!/usr/bin/env python3
"""Upload 4K Novena videos to YouTube Studio via browser-use (idempotent & resumable).

Run inside browser-use:
  DAYS=1 /Users/kevinandrey/.local/bin/browser-use < scripts/youtube_upload_studio.py
  DAYS=2,3,4,5,6,7,8,9 /Users/kevinandrey/.local/bin/browser-use < scripts/youtube_upload_studio.py

Optional env:
  TAB_ID=<id>            YouTube Studio tab ID to reuse
  VISIBILITY=unlisted    unlisted (default, recommended for Content ID checks) or public
  WAIT_UPLOAD_S=1800     max seconds to wait for 100% file upload per day
"""
from __future__ import annotations

import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.cwd()
CHANNEL_ID = "UCavsJedBRQqgQjvY7HWUQ3g"
UPLOAD_URL = f"https://studio.youtube.com/channel/{CHANNEL_ID}/videos/upload"
PUBLISH_PATH = ROOT / "assets" / "youtube" / "publish.json"
STATE_PATH = ROOT / "assets" / "youtube" / "uploaded_state.json"

VISIBILITY = os.environ.get("VISIBILITY", "unlisted").strip().lower()
WAIT_UPLOAD_S = int(os.environ.get("WAIT_UPLOAD_S", "1800"))
DAYS = [int(x.strip()) for x in os.environ.get("DAYS", "1").split(",") if x.strip()]


def load_state() -> dict:
    if STATE_PATH.is_file():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {"channel_id": CHANNEL_ID, "playlist": {}, "days": {}}


def save_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def ensure_studio_tab() -> str:
    tid = os.environ.get("TAB_ID", "").strip()
    tabs = list_tabs()
    if tid and any(t["targetId"] == tid for t in tabs):
        switch_tab(tid)
        activate_tab(tid)
        return tid
    tab = next((t for t in tabs if "studio.youtube.com" in t.get("url", "")), None)
    if tab:
        tid = tab["targetId"]
        switch_tab(tid)
        activate_tab(tid)
        return tid
    tid = new_tab(UPLOAD_URL)
    switch_tab(tid)
    activate_tab(tid)
    wait_for_load()
    wait(3)
    return tid


def shadow_click_text(texts: list[str], exact: bool = False, tag_filter: str | None = None, root_sel: str = "body") -> str | None:
    js_texts = json.dumps([t.lower() for t in texts])
    js_exact = "true" if exact else "false"
    js_tag = json.dumps(tag_filter.lower()) if tag_filter else "null"
    js_root = json.dumps(root_sel)
    return js(f"""(() => {{
        const targets = {js_texts};
        const exact = {js_exact};
        const tagF = {js_tag};
        const rootEl = document.querySelector({js_root}) || document.body;
        function visible(el) {{
            if (!el || el.nodeType !== 1) return false;
            const r = el.getBoundingClientRect();
            if (r.width === 0 || r.height === 0) return false;
            const st = getComputedStyle(el);
            return st.display !== 'none' && st.visibility !== 'hidden';
        }}
        function walk(root) {{
            for (const el of root.querySelectorAll('*')) {{
                if (el.shadowRoot) {{
                    const found = walk(el.shadowRoot);
                    if (found) return found;
                }}
                if (!visible(el)) continue;
                if (tagF && el.tagName.toLowerCase() !== tagF) continue;
                const txt = (el.innerText || el.textContent || '').trim().replace(/\\s+/g, ' ').toLowerCase();
                if (!txt || txt.length > 120) continue;
                const match = exact ? targets.includes(txt) : targets.some(t => txt === t || txt.includes(t));
                if (match) {{
                    // prefer interactive elements or innermost match
                    if (['button','ytcp-button','tp-yt-paper-item','tp-yt-paper-radio-button','tp-yt-paper-checkbox','a','li','div','span'].includes(el.tagName.toLowerCase())) {{
                        el.scrollIntoView({{block:'center'}});
                        el.click();
                        return el.tagName + ':' + txt.slice(0, 60);
                    }}
                }}
            }}
            return null;
        }}
        return walk(rootEl);
    }})()""")


def set_file_input(match_accept: str, file_path: str) -> bool:
    """Set file on a (possibly shadow-DOM) input[type=file] using CDP DOM.setFileInputFiles."""
    res = js(f"""(() => {{
        const match = {json.dumps(match_accept.lower())};
        const found = [];
        function walk(root) {{
            for (const el of root.querySelectorAll('*')) {{
                if (el.tagName === 'INPUT' && el.type === 'file') {{
                    found.push(el);
                }}
                if (el.shadowRoot) walk(el.shadowRoot);
            }}
        }}
        walk(document);
        let idx = found.findIndex(i => ((i.accept || '').toLowerCase().includes(match)));
        if (idx < 0 && !match) idx = 0;
        return {{count: found.length, idx, accepts: found.map(i => i.accept || '')}};
    }})()""")
    if not res or res.get("idx", -1) < 0:
        print(f"  WARN set_file_input no match for accept={match_accept!r}: {res}", flush=True)
        return False
    # Use browser-use upload_file if light DOM, else CDP objectId -> DOM.setFileInputFiles
    target_idx = res["idx"]
    remote_obj = cdp(
        "Runtime.evaluate",
        expression=f"""(() => {{
            const found = [];
            function walk(root) {{
                for (const el of root.querySelectorAll('*')) {{
                    if (el.tagName === 'INPUT' && el.type === 'file') found.push(el);
                    if (el.shadowRoot) walk(el.shadowRoot);
                }}
            }}
            walk(document);
            return found[{target_idx}];
        }})()""",
    )
    oid = remote_obj.get("result", {}).get("objectId")
    if not oid:
        print(f"  WARN no objectId for file input idx={target_idx}", flush=True)
        return False
    cdp("DOM.setFileInputFiles", objectId=oid, files=[str(file_path)])
    return True


def focus_textbox_by_aria(label_substr: str) -> bool:
    return bool(js(f"""(() => {{
        const needle = {json.dumps(label_substr.lower())};
        function walk(root) {{
            for (const el of root.querySelectorAll('*')) {{
                if (el.getAttribute && el.getAttribute('contenteditable') === 'true') {{
                    const aria = (el.getAttribute('aria-label') || '').toLowerCase();
                    if (aria.includes(needle)) {{
                        el.scrollIntoView({{block:'center'}});
                        el.click();
                        el.focus();
                        return true;
                    }}
                }}
                if (el.shadowRoot && walk(el.shadowRoot)) return true;
            }}
            return false;
        }}
        return walk(document);
    }})()"""))


def set_contenteditable_text(label_substr: str, text: str) -> bool:
    cleared = js(f"""(() => {{
        const needle = {json.dumps(label_substr.lower())};
        function walk(root) {{
            for (const el of root.querySelectorAll('div[contenteditable="true"]')) {{
                const aria = (el.getAttribute('aria-label') || '').toLowerCase();
                if (aria.includes(needle)) {{
                    el.scrollIntoView({{block:'center'}});
                    el.focus();
                    const sel = window.getSelection();
                    const range = document.createRange();
                    range.selectNodeContents(el);
                    sel.removeAllRanges();
                    sel.addRange(range);
                    document.execCommand('delete', false, null);
                    return true;
                }}
            }}
            for (const el of root.querySelectorAll('*')) {{
                if (el.shadowRoot && walk(el.shadowRoot)) return true;
            }}
            return false;
        }}
        return walk(document.querySelector('ytcp-uploads-dialog') || document);
    }})()""")
    if not cleared:
        return False
    wait(0.25)
    cdp("Input.insertText", text=text)
    wait(0.35)
    js(f"""(() => {{
        const needle = {json.dumps(label_substr.lower())};
        function walk(root) {{
            for (const el of root.querySelectorAll('div[contenteditable="true"]')) {{
                if ((el.getAttribute('aria-label') || '').toLowerCase().includes(needle)) {{
                    el.dispatchEvent(new Event('input', {{bubbles:true, composed:true}}));
                    el.dispatchEvent(new Event('change', {{bubbles:true, composed:true}}));
                    return el.innerText.length;
                }}
            }}
            for (const el of root.querySelectorAll('*')) {{
                if (el.shadowRoot) {{
                    const r = walk(el.shadowRoot);
                    if (r) return r;
                }}
            }}
            return 0;
        }}
        return walk(document.querySelector('ytcp-uploads-dialog') || document);
    }})()""")
    return True


def extract_video_id() -> str | None:
    return js("""(() => {
        const dlg = document.querySelector('ytcp-uploads-dialog') || document.body;
        let out = null;
        function walk(root) {
            for (const el of root.querySelectorAll('a[href*="youtu.be/"], a[href*="/video/"]')) {
                const h = el.href || '';
                let m = h.match(/youtu\\.be\\/([A-Za-z0-9_-]{11})/);
                if (m) { out = m[1]; return; }
                m = h.match(/\\/video\\/([A-Za-z0-9_-]{11})/);
                if (m) { out = m[1]; return; }
            }
            for (const el of root.querySelectorAll('*')) {
                if (el.shadowRoot) walk(el.shadowRoot);
                if (out) return;
            }
        }
        walk(dlg);
        return out;
    })()""")


def read_dialog_progress() -> str:
    return js("""(() => {
        const el = document.querySelector('ytcp-video-upload-progress, ytcp-uploads-dialog .progress-label');
        if (el) return (el.innerText || el.textContent || '').trim().replace(/\\s+/g, ' ');
        const dlg = document.querySelector('ytcp-uploads-dialog');
        if (!dlg) return '';
        let res = '';
        function walk(root) {
            for (const n of root.querySelectorAll('span, div')) {
                const t = (n.innerText || '').trim().replace(/\\s+/g, ' ');
                if (t && t.length < 140 && /(uploading|upload complete|processing|checks complete|checking|sd|hd|4k)/i.test(t) && n.children.length === 0) {
                    res += (res ? ' | ' : '') + t;
                }
            }
            for (const n of root.querySelectorAll('*')) {
                if (n.shadowRoot) walk(n.shadowRoot);
            }
        }
        walk(dlg);
        return res.slice(0, 260);
    })()""") or ""


def upload_is_still_sending(progress_text: str) -> bool:
    pt = progress_text.lower()
    if "upload complete" in pt or "subida completada" in pt or "checks complete" in pt or "processing" in pt or "procesando" in pt:
        if "uploading " not in pt and "subiendo " not in pt:
            return False
    if re.search(r"(uploading|subiendo)\s*\d+%", pt):
        return True
    if "left" in pt and "%" in pt:
        return True
    return False


def click_radio_by_name(name_val: str) -> bool:
    return bool(js(f"""(() => {{
        const target = {json.dumps(name_val)};
        function walk(root) {{
            for (const el of root.querySelectorAll('tp-yt-paper-radio-button')) {{
                if ((el.getAttribute('name') || '') === target) {{
                    el.scrollIntoView({{block:'center'}});
                    el.click();
                    return true;
                }}
            }}
            for (const el of root.querySelectorAll('*')) {{
                if (el.shadowRoot && walk(el.shadowRoot)) return true;
            }}
            return false;
        }}
        return walk(document);
    }})()"""))


def select_playlist(playlist_title: str) -> bool:
    clicked = js("""(() => {
        function walk(root) {
            for (const el of root.querySelectorAll('ytcp-text-dropdown-trigger, .playlists-container ytcp-dropdown-trigger')) {
                const t = (el.innerText || '').toLowerCase();
                if (t.includes('select') || t.includes('seleccionar') || t.includes('playlist')) {
                    el.scrollIntoView({block:'center'});
                    el.click();
                    return true;
                }
            }
            for (const el of root.querySelectorAll('*')) {
                if (el.shadowRoot && walk(el.shadowRoot)) return true;
            }
            return false;
        }
        return walk(document.querySelector('ytcp-uploads-dialog') || document.body);
    })()""")
    if not clicked:
        return False
    wait(1.5)
    needle = playlist_title.lower()[:32]
    picked = js(f"""(() => {{
        const needle = {json.dumps(needle)};
        let done = false;
        function walk(root) {{
            for (const el of root.querySelectorAll('tp-yt-paper-checkbox, ytcp-checkbox-lit, label')) {{
                const t = (el.innerText || el.textContent || '').trim().toLowerCase();
                if (t.includes(needle)) {{
                    const cb = el.closest('li, div.item, ytcp-ve') || el;
                    const box = el.tagName.includes('CHECKBOX') ? el : cb.querySelector('tp-yt-paper-checkbox, ytcp-checkbox-lit');
                    if (box && box.getAttribute('aria-checked') !== 'true') {{
                        box.scrollIntoView({{block:'center'}});
                        box.click();
                    }} else if (!box) {{
                        el.click();
                    }}
                    done = true;
                    return;
                }}
            }}
            for (const el of root.querySelectorAll('*')) {{
                if (el.shadowRoot) walk(el.shadowRoot);
                if (done) return;
            }}
        }}
        walk(document.querySelector('ytcp-playlist-dialog') || document);
        return done;
    }})()""")
    wait(0.8)
    shadow_click_text(["done", "hecho", "listo"], exact=True, tag_filter="ytcp-button", root_sel="ytcp-playlist-dialog")
    wait(0.8)
    return bool(picked)


def select_dropdown_by_label(trigger_label_substr: str, option_substrs: list[str]) -> bool:
    opened = js(f"""(() => {{
        const needle = {json.dumps(trigger_label_substr.lower())};
        function walk(root) {{
            for (const el of root.querySelectorAll('ytcp-form-select, ytcp-dropdown-trigger')) {{
                const label = (el.getAttribute('label') || el.getAttribute('aria-label') || el.innerText || '').toLowerCase();
                if (label.includes(needle)) {{
                    const trig = el.tagName === 'YTCP-DROPDOWN-TRIGGER' ? el : (el.shadowRoot?.querySelector('ytcp-dropdown-trigger') || el);
                    trig.scrollIntoView({{block:'center'}});
                    trig.click();
                    return true;
                }}
            }}
            for (const el of root.querySelectorAll('*')) {{
                if (el.shadowRoot && walk(el.shadowRoot)) return true;
            }}
            return false;
        }}
        return walk(document.querySelector('ytcp-uploads-dialog') || document.body);
    }})()""")
    if not opened:
        return False
    wait(1.0)
    opts_json = json.dumps([o.lower() for o in option_substrs])
    picked = js(f"""(() => {{
        const opts = {opts_json};
        const items = [...document.querySelectorAll('tp-yt-paper-item, ytcp-ve[role="option"], paper-item')];
        for (const it of items) {{
            const t = (it.innerText || it.textContent || '').trim().toLowerCase();
            if (opts.some(o => t === o || t.includes(o))) {{
                const r = it.getBoundingClientRect();
                if (r.width > 0 && r.height > 0) {{
                    it.scrollIntoView({{block:'center'}});
                    it.click();
                    return t;
                }}
            }}
        }}
        return null;
    }})()""")
    wait(0.6)
    if not picked:
        press_key("Escape")
    return bool(picked)


def set_tags(tags: list[str]) -> bool:
    tags_csv = ", ".join(tags)
    focused = js("""(() => {
        function walk(root) {
            for (const el of root.querySelectorAll('input[aria-label*="Tags" i], input[aria-label*="Etiquetas" i], input#text-input[placeholder*="tag" i], input#text-input[placeholder*="etiqueta" i]')) {
                const r = el.getBoundingClientRect();
                if (r.width > 0 && r.height > 0) {
                    el.scrollIntoView({block:'center'});
                    el.click();
                    el.focus();
                    return true;
                }
            }
            for (const el of root.querySelectorAll('*')) {
                if (el.shadowRoot && walk(el.shadowRoot)) return true;
            }
            return false;
        }
        return walk(document.querySelector('ytcp-uploads-dialog') || document.body);
    })()""")
    if not focused:
        return False
    wait(0.3)
    cdp("Input.insertText", text=tags_csv)
    press_key("Enter")
    wait(0.5)
    return True


def pick_studio_select(finder_js: str, option_substrs: list[str]) -> bool:
    opened = js(finder_js)
    if not opened:
        return False
    wait(1.0)
    picked = js(f"""(() => {{
        const opts = {json.dumps([o.lower() for o in option_substrs])};
        function walk(root) {{
            for (const it of root.querySelectorAll('tp-yt-paper-item, ytcp-ve[role="option"]')) {{
                const r = it.getBoundingClientRect();
                if (r.width === 0 || r.height === 0) continue;
                const t = (it.innerText || it.textContent || '').trim().replace(/\\s+/g,' ').toLowerCase();
                if (opts.some(o => t === o || t.includes(o))) {{
                    it.scrollIntoView({{block:'center'}});
                    it.click();
                    return t;
                }}
            }}
            for (const el of root.querySelectorAll('*')) {{
                if (el.shadowRoot) {{ const res = walk(el.shadowRoot); if (res) return res; }}
            }}
            return null;
        }}
        return walk(document);
    }})()""")
    wait(0.6)
    if not picked:
        press_key("Escape")
    return bool(picked)


def click_next_button() -> bool:
    return bool(js("""(() => {
        function walk(root) {
            const b = root.querySelector ? root.querySelector('#next-button') : null;
            if (b && !b.hasAttribute('disabled') && b.getBoundingClientRect().width > 0) { b.click(); return true; }
            for (const el of (root.querySelectorAll ? root.querySelectorAll('*') : [])) {
                if (el.shadowRoot && walk(el.shadowRoot)) return true;
            }
            return false;
        }
        return walk(document);
    })()"""))


def main() -> int:
    pub = json.loads(PUBLISH_PATH.read_text(encoding="utf-8"))
    playlist_title = pub["playlist"]["title"]
    by_day = {int(d["day"]): d for d in pub["days"]}
    state = load_state()

    ensure_studio_tab()

    for day in DAYS:
        dkey = str(day)
        if state["days"].get(dkey, {}).get("uploaded"):
            print(f"SKIP Day {day}: already uploaded -> {state['days'][dkey].get('url')}", flush=True)
            continue

        meta = by_day[day]
        video_file = ROOT / "output" / "youtube_4k" / f"dia_{day}_4k.mp4"
        thumb_file = ROOT / meta["thumbnail"]
        if not video_file.is_file():
            print(f"ERROR missing video: {video_file}", flush=True)
            return 1
        if not thumb_file.is_file():
            print(f"ERROR missing thumbnail: {thumb_file}", flush=True)
            return 1

        print(f"\n=== UPLOAD DAY {day}: {meta['title']} ({video_file.stat().st_size/1e9:.2f} GB) ===", flush=True)
        # Always open a fresh tab per day so no stale modal/dialog blocks the next upload.
        prev_tid = None
        tabs_now = [t["targetId"] for t in list_tabs() if "studio.youtube.com" in t.get("url", "")]
        day_tid = new_tab(UPLOAD_URL)
        switch_tab(day_tid)
        activate_tab(day_tid)
        wait_for_load()
        wait(3.5)
        if len(tabs_now) >= 1:
            prev_tid = tabs_now[-1]

        # Open Create -> Upload videos dialog and find Filedata STRICTLY inside the upload modal
        def find_filedata_oid():
            robj = cdp("Runtime.evaluate", expression="""(() => {
                const modal = document.querySelector('ytcp-uploads-file-picker, ytcp-uploads-dialog');
                if (!modal) return null;
                function walk(r) {
                    const el = r.querySelector ? r.querySelector('input[type="file"][name="Filedata"]') : null;
                    if (el) return el;
                    for (const c of (r.querySelectorAll ? r.querySelectorAll('*') : [])) {
                        if (c.shadowRoot) { const f = walk(c.shadowRoot); if (f) return f; }
                    }
                    return null;
                }
                return walk(modal);
            })()""")
            return robj.get("result", {}).get("objectId")

        fd_oid = find_filedata_oid()
        if not fd_oid:
            js("""(() => {
                for (const el of document.querySelectorAll('ytcp-button, button')) {
                    const r = el.getBoundingClientRect();
                    if (r.width === 0 || r.height === 0) continue;
                    const t = (el.innerText || '').trim().toLowerCase();
                    if (t === 'create' || t === 'crear') { el.click(); return; }
                }
            })()""")
            wait(1.2)
            js("""(() => {
                const it = [...document.querySelectorAll('tp-yt-paper-item, [role="menuitem"]')].find(e => {
                    const r = e.getBoundingClientRect();
                    const t = (e.innerText || '').toLowerCase();
                    return r.width > 0 && (t.includes('upload videos') || t.includes('subir videos'));
                });
                if (it) it.click();
            })()""")
            for _ in range(15):
                wait(0.8)
                fd_oid = find_filedata_oid()
                if fd_oid:
                    break

        if not fd_oid:
            print(f"ERROR could not find input[name=Filedata] for Day {day}", flush=True)
            return 2
        cdp("DOM.setFileInputFiles", objectId=fd_oid, files=[str(video_file)])

        # Wait for Details form & capture video_id — FAIL FAST if None!
        vid = None
        for _ in range(45):
            wait(2)
            if focus_textbox_by_aria("title") or focus_textbox_by_aria("título"):
                vid = extract_video_id()
                if vid:
                    break
        print(f"  assigned video_id={vid}", flush=True)
        if not vid:
            print(f"ERROR failed to obtain video_id for Day {day} — aborting cleanly!", flush=True)
            return 4
        state["days"][dkey] = {
            "day": day,
            "video_id": vid,
            "url": f"https://youtu.be/{vid}",
            "uploaded": False,
            "visibility": "uploading",
            "subtitles_uploaded": False,
            "end_screen_done": False,
            "pinned_comment_done": False,
            "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        save_state(state)

        # Fill Title & Description
        ok_title = set_contenteditable_text("add a title", meta["title"]) or set_contenteditable_text("title", meta["title"]) or set_contenteditable_text("título", meta["title"])
        ok_desc = set_contenteditable_text("tell viewers", meta["description"]) or set_contenteditable_text("description", meta["description"]) or set_contenteditable_text("descripción", meta["description"])
        print(f"  title={ok_title} desc={ok_desc}", flush=True)

        # Upload custom thumbnail
        ok_thumb = set_file_input("image", str(thumb_file))
        wait(1.5)
        print(f"  thumbnail={ok_thumb}", flush=True)

        # Playlist
        ok_pl = select_playlist(playlist_title)
        print(f"  playlist={ok_pl}", flush=True)

        # Audience: NOT made for kids
        ok_mfk = click_radio_by_name("VIDEO_MADE_FOR_KIDS_NOT_MFK")
        print(f"  not_made_for_kids={ok_mfk}", flush=True)

        # Expand Show more
        shadow_click_text(["show more", "mostrar más"], exact=True, root_sel="ytcp-uploads-dialog")
        wait(1.2)

        # Altered content -> No (if present)
        ok_alt = click_radio_by_name("VIDEO_HAS_ALTERED_CONTENT_NO")
        print(f"  altered_content_no={ok_alt}", flush=True)

        # Tags
        ok_tags = set_tags(meta["tags"])
        print(f"  tags={ok_tags} ({len(meta['tags'])} tags)", flush=True)

        # Video language, Title & description language, Category (exact shadow-DOM selectors)
        ok_vlang = pick_studio_select("""(() => {
            const dlg = document.querySelector('ytcp-uploads-dialog') || document;
            const el = dlg.querySelector('#language-input');
            if (!el) return null;
            const trig = el.querySelector('ytcp-dropdown-trigger') || el.shadowRoot?.querySelector('ytcp-dropdown-trigger') || el;
            trig.scrollIntoView({block:'center'}); trig.click(); return 'language-input';
        })()""", ["spanish (latin america)", "español (latinoamérica)"])
        ok_tlang = pick_studio_select("""(() => {
            const dlg = document.querySelector('ytcp-uploads-dialog') || document;
            function walk(root) {
                for (const el of root.querySelectorAll('ytcp-form-language-input')) {
                    if (el.id === 'language-input') continue;
                    const tx = (el.innerText||'').toLowerCase();
                    if (tx.includes('title and description') || tx.includes('título y descripción')) {
                        const trig = el.querySelector('ytcp-dropdown-trigger') || el.shadowRoot?.querySelector('ytcp-dropdown-trigger') || el;
                        trig.scrollIntoView({block:'center'}); trig.click(); return 'title-lang';
                    }
                }
                for (const el of root.querySelectorAll('*')) { if (el.shadowRoot) { const r = walk(el.shadowRoot); if (r) return r; } }
                return null;
            }
            return walk(dlg);
        })()""", ["spanish (latin america)", "español (latinoamérica)"])
        ok_cat = pick_studio_select("""(() => {
            const dlg = document.querySelector('ytcp-uploads-dialog') || document;
            const el = dlg.querySelector('#category');
            if (!el) return null;
            const trig = el.querySelector('ytcp-dropdown-trigger') || el.shadowRoot?.querySelector('ytcp-dropdown-trigger') || el;
            trig.scrollIntoView({block:'center'}); trig.click(); return 'category';
        })()""", ["education", "educación"])
        print(f"  video_lang={ok_vlang} title_lang={ok_tlang} category={ok_cat}", flush=True)

        # Advance to Visibility AFTER checking upload progress reaches 100%
        print("  waiting for 100% file upload...", flush=True)
        deadline = time.time() + WAIT_UPLOAD_S
        last_prog = ""
        while time.time() < deadline:
            prog = read_dialog_progress()
            if prog != last_prog:
                print(f"    PROGRESS: {prog}", flush=True)
                last_prog = prog
            if not upload_is_still_sending(prog) and any(
                k in prog.lower() for k in ("upload complete", "subida completada", "processing", "procesando", "checks", "comprobaciones", "sd", "hd", "4k")
            ):
                break
            wait(10)
        else:
            print(f"ERROR upload timed out for Day {day}: last={last_prog}", flush=True)
            return 3

        # Advance through Video elements -> Checks -> Visibility (poll until #done-button appears!)
        saved = False
        for step_i in range(6):
            has_done = js("""(() => {
                const b = document.querySelector('#done-button');
                return !!(b && b.getBoundingClientRect().width > 0);
            })()""")
            if has_done:
                break
            clicked_n = click_next_button()
            print(f"    NEXT({step_i})={clicked_n}", flush=True)
            wait(1.8)

        if VISIBILITY == "public":
            click_radio_by_name("PUBLIC")
        else:
            click_radio_by_name("UNLISTED")
        wait(1.2)

        vid = vid or extract_video_id()
        for _ in range(10):
            saved = js("""(() => {
                const b = document.querySelector('#done-button');
                if (b && !b.hasAttribute('disabled') && b.getBoundingClientRect().width > 0) { b.click(); return true; }
                return false;
            })()""")
            if saved:
                break
            wait(1.0)
        print(f"  SAVE clicked={saved} visibility={VISIBILITY}", flush=True)
        wait(5)

        # Close "Video published/saved" confirmation dialog
        shadow_click_text(["close", "cerrar"], exact=True, tag_filter="ytcp-button")
        wait(2)

        state["days"][dkey] = {
            "day": day,
            "video_id": vid,
            "url": f"https://youtu.be/{vid}" if vid else "",
            "uploaded": True,
            "saved_visibility": bool(saved),
            "visibility": VISIBILITY if saved else "draft",
            "title": meta["title"],
            "subtitles_uploaded": False,
            "end_screen_done": False,
            "pinned_comment_done": False,
            "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        save_state(state)
        print(f"<<< DONE Day {day}: https://youtu.be/{vid} ({state['days'][dkey]['visibility']})", flush=True)
        if prev_tid and prev_tid != day_tid:
            try:
                close_tab(prev_tid)
            except Exception:
                pass
    return 0


rc = main()
if rc != 0:
    raise SystemExit(rc)
