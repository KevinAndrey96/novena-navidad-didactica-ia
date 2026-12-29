#!/usr/bin/env python3
"""Upload, link Related Video, check claims, and publish YouTube Shorts via browser-use.

IMPORTANT: browser-use executes scripts via exec(), so do NOT use
`if __name__ == "__main__":` here.

Usage:
  DAYS=1 /Users/kevinandrey/.local/bin/browser-use < scripts/youtube_upload_shorts.py
  DAYS=2,3,4,5 /Users/kevinandrey/.local/bin/browser-use < scripts/youtube_upload_shorts.py
  MODE=inspect_related SHORT_ID=<id> /Users/kevinandrey/.local/bin/browser-use < scripts/youtube_upload_shorts.py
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
SHORTS_LIST_URL = f"https://studio.youtube.com/channel/{CHANNEL_ID}/videos/short"
MANIFEST_PATH = ROOT / "assets" / "youtube" / "shorts_publish.json"
STATE_PATH = ROOT / "assets" / "youtube" / "uploaded_state.json"

MODE = os.environ.get("MODE", "upload").strip().lower()
DAYS = [int(x.strip()) for x in os.environ.get("DAYS", "1").split(",") if x.strip()]
WAIT_UPLOAD_S = int(os.environ.get("WAIT_UPLOAD_S", "300"))
AUTO_PUBLISH = os.environ.get("AUTO_PUBLISH", "1").strip() == "1"


def load_state() -> dict:
    st = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    st.setdefault("shorts", {})
    return st


def save_state(st: dict) -> None:
    STATE_PATH.write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def open_fresh_studio_tab(url: str) -> str:
    old_studio = [t["targetId"] for t in list_tabs() if "studio.youtube.com" in t.get("url", "")]
    tid = new_tab(url)
    switch_tab(tid)
    activate_tab(tid)
    for old_id in old_studio:
        if old_id != tid:
            try:
                close_tab(old_id)
            except Exception:
                pass
    wait_for_load()
    wait(3.5)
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
                if (!txt || txt.length > 100) continue;
                const match = exact ? targets.includes(txt) : targets.some(t => txt === t || txt.includes(t));
                if (match && ['button','ytcp-button','tp-yt-paper-item','tp-yt-paper-radio-button','tp-yt-paper-checkbox','a','li','div','span'].includes(el.tagName.toLowerCase())) {{
                    el.scrollIntoView({{block:'center'}});
                    el.click();
                    return el.tagName + ':' + txt.slice(0, 60);
                }}
            }}
            return null;
        }}
        return walk(rootEl);
    }})()""")


def set_upload_file(file_path: str) -> bool:
    """Open Create -> Upload videos if needed, then inject file into Filedata inside upload modal."""
    def find_filedata_oid():
        remote_obj = cdp(
            "Runtime.evaluate",
            expression="""(() => {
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
            })()""",
        )
        return remote_obj.get("result", {}).get("objectId")

    oid = find_filedata_oid()
    if not oid:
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
            oid = find_filedata_oid()
            if oid:
                break
    if not oid:
        print("  ERROR: No file input found inside upload dialog", flush=True)
        return False
    cdp("DOM.setFileInputFiles", objectId=oid, files=[str(file_path)])
    return True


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


def extract_video_id() -> str | None:
    return js("""(() => {
        const dlg = document.querySelector('ytcp-uploads-dialog') || document.body;
        let out = null;
        function walk(root) {
            for (const el of root.querySelectorAll('a[href*="youtu.be/"], a[href*="/shorts/"], a[href*="/video/"]')) {
                const h = el.href || '';
                let m = h.match(/(?:youtu\\.be\\/|\\/shorts\\/|\\/video\\/)([A-Za-z0-9_-]{11})/);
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
        return '';
    })()""") or ""


def upload_is_still_sending(pt: str) -> bool:
    l = pt.lower()
    if any(k in l for k in ("upload complete", "subida completada", "checks complete", "processing", "procesando")):
        if "uploading " not in l and "subiendo " not in l:
            return False
    return bool(re.search(r"(uploading|subiendo)\s*\d+%", l))


def add_tags(tags: list[str]) -> bool:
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
        return walk(document.querySelector('ytcp-uploads-dialog') || document);
    })()"""))


def apply_show_more_fields(entry: dict) -> tuple[bool, bool, bool, bool, bool]:
    """Expand Show more and fill Altered=No, Tags, Video lang, Title lang, Category."""
    shadow_click_text(["show more", "mostrar más"], exact=True, root_sel="ytcp-uploads-dialog")
    wait(1.2)
    ac = click_radio_by_name("VIDEO_HAS_ALTERED_CONTENT_NO")
    tags_ok = add_tags(entry["tags"])
    vlang_ok = pick_studio_select("""(() => {
        const dlg = document.querySelector('ytcp-uploads-dialog') || document;
        const el = dlg.querySelector('#language-input');
        if (!el) return null;
        const trig = el.querySelector('ytcp-dropdown-trigger') || el.shadowRoot?.querySelector('ytcp-dropdown-trigger') || el;
        trig.scrollIntoView({block:'center'}); trig.click(); return 'language-input';
    })()""", ["spanish (latin america)", "español (latinoamérica)"])
    tlang_ok = pick_studio_select("""(() => {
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
    cat_ok = pick_studio_select("""(() => {
        const dlg = document.querySelector('ytcp-uploads-dialog') || document;
        const el = dlg.querySelector('#category');
        if (!el) return null;
        const trig = el.querySelector('ytcp-dropdown-trigger') || el.shadowRoot?.querySelector('ytcp-dropdown-trigger') || el;
        trig.scrollIntoView({block:'center'}); trig.click(); return 'category';
    })()""", ["education", "educación"])
    return ac, tags_ok, vlang_ok, tlang_ok, cat_ok


def finish_upload_wizard(visibility: str = "UNLISTED") -> tuple[bool, str]:
    """Advance Details -> Video elements -> Checks -> Visibility, check claims, click Done."""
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

    # Read Checks text from dialog before flipping Public
    dlg_text = (js("document.querySelector('ytcp-uploads-dialog')?.innerText || ''") or "").lower()
    claims_status = "none"
    if any(bad in dlg_text for bad in ("copyright claim", "reclamo por derechos", "partially blocked", "video is blocked")):
        claims_status = "claim_detected"
        visibility = "UNLISTED"
        print("  HOLD: Claim detected in wizard -> forcing UNLISTED!", flush=True)

    vis_ok = click_radio_by_name(visibility)
    print(f"  Visibility {visibility}={vis_ok}", flush=True)
    wait(1.2)

    saved = False
    for _ in range(10):
        saved = bool(js("""(() => {
            const b = document.querySelector('#done-button');
            if (b && !b.hasAttribute('disabled') && b.getBoundingClientRect().width > 0) { b.click(); return true; }
            return false;
        })()"""))
        if saved:
            break
        wait(1.0)
    print(f"  #done-button clicked={saved}", flush=True)
    wait(4.5)
    shadow_click_text(["close", "cerrar"], exact=True, tag_filter="ytcp-button")
    wait(1.5)
    return saved, claims_status


def inspect_related_dom(short_id: str) -> None:
    open_fresh_studio_tab(f"https://studio.youtube.com/video/{short_id}/edit")
    wait(2.5)
    info = js("""(() => {
        const hits = [];
        function walk(root) {
            for (const el of root.querySelectorAll('*')) {
                const tag = el.tagName.toLowerCase();
                if (tag.includes('related') || tag.includes('shorts-linking') || tag.includes('linking')) {
                    hits.push({tag, id: el.id, txt: (el.innerText || '').trim().slice(0, 120)});
                }
                const txt = (el.textContent || '').trim();
                if (el.children.length === 0 && /^(related video|video relacionado)$/i.test(txt)) {
                    const p = el.closest('ytcp-video-metadata-editor-sidepanel, div.row, ytcp-dropdown-trigger, button') || el.parentElement;
                    hits.push({label: txt, parentTag: p ? p.tagName : '', parentTxt: p ? (p.innerText || '').trim().slice(0, 160) : ''});
                }
                if (el.shadowRoot) walk(el.shadowRoot);
            }
        }
        walk(document);
        return hits;
    })()""")
    print("RELATED DOM:", json.dumps(info, ensure_ascii=False, indent=2), flush=True)


def link_related_video(short_id: str, full_title_fragment: str, full_video_id: str) -> bool:
    """Open /video/{short_id}/edit and link Related Video -> Day N full 4K video."""
    open_fresh_studio_tab(f"https://studio.youtube.com/video/{short_id}/edit")
    wait(2.5)
    opened = js("""(() => {
        let target = null;
        function walk(root) {
            for (const el of root.querySelectorAll('ytcp-video-metadata-editor-sidepanel *')) {
                const tag = el.tagName.toLowerCase();
                if (tag.includes('related-video') || tag.includes('video-linking') || tag === 'ytcp-dropdown-trigger') {
                    const txt = (el.innerText || el.getAttribute('aria-label') || '').toLowerCase();
                    if (txt.includes('related video') || txt.includes('video relacionado') || tag.includes('related-video')) {
                        target = el;
                        return;
                    }
                }
                if (el.shadowRoot) walk(el.shadowRoot);
                if (target) return;
            }
            if (!target) {
                for (const el of root.querySelectorAll('*')) {
                    if (el.tagName.toLowerCase().includes('related-video')) {
                        target = el;
                        return;
                    }
                    if (el.shadowRoot) walk(el.shadowRoot);
                    if (target) return;
                }
            }
        }
        walk(document);
        if (!target) return null;
        target.scrollIntoView({block:'center'});
        const trigger = target.querySelector('ytcp-dropdown-trigger, button, #select-button, .container') || target;
        trigger.click();
        return target.tagName + ':' + (target.innerText || '').trim().slice(0, 60);
    })()""")
    if not opened:
        print(f"  WARN: Related video picker not found for {short_id}", flush=True)
        return False
    print(f"  Opened related picker via {opened}", flush=True)
    wait(1.8)

    # Type search query inside the picker dialog if there's a search box
    searched = js(f"""(() => {{
        const q = {json.dumps(full_title_fragment)};
        function walk(root) {{
            for (const el of root.querySelectorAll('ytcp-video-pick-dialog input, tp-yt-paper-dialog input')) {{
                const r = el.getBoundingClientRect();
                if (r.width > 0 && r.height > 0) {{
                    el.focus();
                    el.click();
                    el.value = '';
                    el.dispatchEvent(new Event('input', {{bubbles:true}}));
                    return true;
                }}
            }}
            for (const el of root.querySelectorAll('*')) {{
                if (el.shadowRoot && walk(el.shadowRoot)) return true;
            }}
            return false;
        }}
        return walk(document);
    }})()""")
    if searched:
        cdp("Input.insertText", text=full_title_fragment)
        wait(2.2)

    # Pick the matching video card (avoid picking Shorts)
    picked = js(f"""(() => {{
        const frag = {json.dumps(full_title_fragment.lower())};
        const vid = {json.dumps(full_video_id)};
        let hit = null;
        function walk(root) {{
            for (const card of root.querySelectorAll('ytcp-video-pick-dialog-video-tile, ytcp-entity-card, div.card, ytcp-video-list-cell-video')) {{
                const r = card.getBoundingClientRect();
                if (r.width === 0 || r.height === 0) continue;
                const t = (card.innerText || '').toLowerCase();
                if (t.includes('#shorts')) continue;
                if (t.includes(frag) || (card.innerHTML || '').includes(vid)) {{
                    card.scrollIntoView({{block:'center'}});
                    card.click();
                    hit = t.replace(/\\s+/g, ' ').slice(0, 80);
                    return;
                }}
            }}
            for (const el of root.querySelectorAll('*')) {{
                if (el.shadowRoot) walk(el.shadowRoot);
                if (hit) return;
            }}
        }}
        walk(document);
        return hit;
    }})()""")
    if not picked:
        print(f"  WARN: Could not pick related video matching {full_title_fragment!r}", flush=True)
        return False
    print(f"  Picked related video: {picked}", flush=True)
    wait(1.0)

    # Click Save button
    saved = js("""(() => {
        const btn = document.querySelector('ytcp-button#save');
        if (!btn) return 'missing';
        if (btn.hasAttribute('disabled') || btn.getAttribute('aria-disabled') === 'true') return 'disabled';
        btn.click();
        return 'clicked';
    })()""")
    print(f"  Save related video -> {saved}", flush=True)
    if saved == "clicked":
        for _ in range(20):
            wait(0.5)
            dis = js("""(() => {
                const b = document.querySelector('ytcp-button#save');
                return b && (b.hasAttribute('disabled') || b.getAttribute('aria-disabled') === 'true');
            })()""")
            if dis:
                break
    wait(1.0)
    return saved in ("clicked", "disabled")


def set_public_if_no_claims(short_id: str) -> str:
    """Check restrictions on Shorts list or edit page; flip Unlisted -> Public only if 0 claims."""
    open_fresh_studio_tab(SHORTS_LIST_URL)
    wait(2.5)
    row_info = js(f"""(() => {{
        const vid = {json.dumps(short_id)};
        for (const row of document.querySelectorAll('ytcp-video-row')) {{
            if ((row.innerHTML || '').includes(vid)) {{
                return (row.innerText || '').replace(/\\s+/g, ' ').slice(0, 300);
            }}
        }}
        return '';
    }})()""") or ""
    print(f"  Shorts list row ({short_id}): {row_info[:220]}", flush=True)
    low = row_info.lower()
    if any(bad in low for bad in ("copyright", "reclamo", "claim", "blocked", "bloqueado", "partially blocked")):
        print(f"  HOLD: Restriction detected on {short_id}, keeping Unlisted!", flush=True)
        return "held_claim"
    if "checking" in low or "comprobando" in low:
        print(f"  WAIT: Still checking {short_id}; re-checking in 20s...", flush=True)
        wait(20)
        return "checking"

    # Flip to Public via edit page
    open_fresh_studio_tab(f"https://studio.youtube.com/video/{short_id}/edit")
    wait(2.0)
    vis_clicked = js("""(() => {
        const el = document.querySelector('ytcp-video-metadata-visibility #visibility-text') ||
                   document.querySelector('ytcp-video-metadata-visibility #container');
        if (!el) return false;
        el.scrollIntoView({block:'center'});
        el.click();
        return true;
    })()""")
    if not vis_clicked:
        print("  WARN: visibility control not found", flush=True)
        return "vis_missing"
    wait(1.2)
    pub_ok = js("""(() => {
        const pop = document.querySelector('ytcp-video-visibility-edit-popup') || document;
        const r = pop.querySelector('tp-yt-paper-radio-button[name="PUBLIC"]');
        if (!r) return false;
        r.scrollIntoView({block:'center'});
        r.click();
        return true;
    })()""")
    if not pub_ok:
        print("  WARN: PUBLIC radio not found", flush=True)
        return "pub_radio_missing"
    wait(0.8)
    shadow_click_text(["Done", "Listo"], exact=True, root_sel="ytcp-video-visibility-edit-popup")
    wait(1.0)
    js("""(() => {
        const b = document.querySelector('ytcp-button#save');
        if (b && !b.hasAttribute('disabled') && b.getAttribute('aria-disabled') !== 'true') b.click();
    })()""")
    for _ in range(20):
        wait(0.5)
        if js("""(() => {
            const b = document.querySelector('ytcp-button#save');
            return b && (b.hasAttribute('disabled') || b.getAttribute('aria-disabled') === 'true');
        })()"""):
            break
    return "public"


def upload_one_short(day: int, entry: dict, state: dict) -> str | None:
    video_file = str((ROOT / entry["video_path"]).resolve())
    assert Path(video_file).is_file(), f"Missing video file: {video_file}"

    print(f"\n=== DAY {day} SHORT: {entry['title']} ===", flush=True)
    open_fresh_studio_tab(UPLOAD_URL)
    wait(2.0)

    if not set_upload_file(video_file):
        raise RuntimeError(f"Failed to set upload file for Day {day}")
    print("  File attached, waiting for upload dialog & video ID...", flush=True)

    video_id = None
    for _ in range(30):
        wait(1.5)
        video_id = extract_video_id()
        if video_id:
            break
    if not video_id:
        raise RuntimeError(f"FAIL-FAST: Could not extract Short video_id for Day {day}")
    print(f"  Assigned video_id: {video_id}", flush=True)

    # Set Title & Description
    wait(1.5)
    t_ok = set_contenteditable_text("title", entry["title"]) or set_contenteditable_text("título", entry["title"])
    d_ok = set_contenteditable_text("tell viewers", entry["description"]) or set_contenteditable_text("description", entry["description"]) or set_contenteditable_text("descripción", entry["description"])
    print(f"  Title set={t_ok}, Desc set={d_ok}", flush=True)

    # Not made for kids
    mfk = click_radio_by_name("VIDEO_MADE_FOR_KIDS_NOT_MFK")
    print(f"  Not made for kids={mfk}", flush=True)
    wait(0.5)

    # Show more -> Altered content: No, Tags, Language, Category
    ac, tags_ok, vlang_ok, tlang_ok, cat_ok = apply_show_more_fields(entry)
    print(f"  Altered=No:{ac} | Tags:{tags_ok} | VLang:{vlang_ok} | TLang:{tlang_ok} | Cat:{cat_ok}", flush=True)

    # Wait until file upload completes
    t0 = time.time()
    while time.time() - t0 < WAIT_UPLOAD_S:
        prog = read_dialog_progress()
        if not upload_is_still_sending(prog):
            print(f"  Upload progress settled: {prog[:120]}", flush=True)
            break
        print(f"  Uploading... {prog[:100]}", flush=True)
        wait(3.0)

    # Advance wizard -> Unlisted first (safe for Content ID)
    saved_ok, claims_status = finish_upload_wizard("UNLISTED")
    if not saved_ok:
        print(f"  WARN: #done-button failed for Day {day}; saved as draft", flush=True)

    # Save state immediately
    rec = {
        "day": day,
        "video_id": video_id,
        "url": f"https://youtu.be/{video_id}",
        "shorts_url": f"https://youtube.com/shorts/{video_id}",
        "title": entry["title"],
        "related_video_id": entry["full_video_id"],
        "related_linked": False,
        "visibility": "unlisted" if saved_ok else "draft",
        "claims": claims_status,
        "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    state["shorts"][str(day)] = rec
    save_state(state)

    # Link Related Video -> full 4K video
    rel_ok = link_related_video(video_id, f"Día {day} Completa", entry["full_video_id"])
    rec["related_linked"] = rel_ok
    save_state(state)

    if AUTO_PUBLISH and saved_ok and claims_status == "none":
        res = set_public_if_no_claims(video_id)
        if res == "checking":
            res = set_public_if_no_claims(video_id)
        print(f"  Publish result for Day {day} ({video_id}): {res}", flush=True)
        if res == "public":
            rec["visibility"] = "public"
            rec["claims"] = "none"
        else:
            rec["claims"] = res
        save_state(state)

    return video_id


def finish_draft_short(day: int, entry: dict, state: dict) -> None:
    rec = state["shorts"][str(day)]
    vid = rec["video_id"]
    print(f"\n=== FINISH DRAFT DAY {day} ({vid}) ===", flush=True)
    open_fresh_studio_tab(SHORTS_LIST_URL)
    wait(3.0)
    title_needle = f"Día {day} |"
    clicked = js(f"""(() => {{
        const vid = {json.dumps(vid)};
        const needle = {json.dumps(title_needle)};
        for (const row of document.querySelectorAll('ytcp-video-row')) {{
            const t = (row.querySelector('#video-title')?.innerText || '').trim();
            if ((row.innerHTML || '').includes(vid) || t.includes(needle)) {{
                const btn = [...row.querySelectorAll('ytcp-button, button, a')].find(b => /edit draft|editar borrador/i.test(b.innerText || ''));
                if (btn) {{ btn.scrollIntoView({{block:'center'}}); btn.click(); return 'clicked_edit_draft:' + t.slice(0,40); }}
                return 'row_found_no_draft_btn:' + t.slice(0,40);
            }}
        }}
        return null;
    }})()""")
    print(f"  Edit draft button: {clicked}", flush=True)
    if not clicked or not clicked.startswith("clicked_edit_draft"):
        print("  Draft button not found; skipping.", flush=True)
        return
    wait(3.0)
    ac, tags_ok, vlang_ok, tlang_ok, cat_ok = apply_show_more_fields(entry)
    print(f"  Altered=No:{ac} | Tags:{tags_ok} | VLang:{vlang_ok} | TLang:{tlang_ok} | Cat:{cat_ok}", flush=True)
    saved_ok, claims_status = finish_upload_wizard("PUBLIC" if AUTO_PUBLISH else "UNLISTED")
    wait(2.0)
    print(f"  Finished draft D{day} ({vid}): saved={saved_ok} claims={claims_status}", flush=True)
    if saved_ok:
        rec["visibility"] = "public" if (AUTO_PUBLISH and claims_status == "none") else "unlisted"
        rec["claims"] = claims_status
        save_state(state)


# Main execution (no __main__ guard for browser-use exec())
if MODE == "inspect_related":
    sid = os.environ.get("SHORT_ID", "").strip()
    inspect_related_dom(sid)
elif MODE == "link_only":
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    state = load_state()
    for d in DAYS:
        rec = state["shorts"][str(d)]
        ok = link_related_video(rec["video_id"], f"Día {d} Completa", rec["related_video_id"])
        rec["related_linked"] = ok
        save_state(state)
elif MODE == "finish_draft":
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    state = load_state()
    for d in DAYS:
        finish_draft_short(d, manifest["shorts"][str(d)], state)
elif MODE == "publish_only":
    state = load_state()
    for d in DAYS:
        rec = state["shorts"][str(d)]
        res = set_public_if_no_claims(rec["video_id"])
        if res == "public":
            rec["visibility"] = "public"
            rec["claims"] = "none"
            save_state(state)
        print(f"D{d}: {res}", flush=True)
else:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    state = load_state()
    for d in DAYS:
        entry = manifest["shorts"][str(d)]
        existing = state["shorts"].get(str(d), {})
        if existing.get("video_id") and os.environ.get("FORCE", "0") != "1":
            print(f"SKIP D{d}: already uploaded as {existing['video_id']}", flush=True)
            continue
        upload_one_short(d, entry, state)
    print("\nALL REQUESTED SHORTS PROCESSED.", flush=True)
