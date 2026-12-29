# Run inside the browser-use harness (helpers are pre-imported):
#   SECTION=s1 DAY=1 /Users/kevinandrey/.local/bin/browser-use < scripts/elevenlabs_generate.py
# Optional env vars:
#   ONLY=S1-02,S1-06   only generate these shot IDs
#   FORCE=1            regenerate even if file + hash match in generation_log.json
#   GRAB_ONLY=1        grab the currently loaded <audio> src for the first selected item
#   TAB_ID=<id>        reuse a specific already-open ElevenLabs tab
#
# Uses ONE ElevenLabs tab (ELEVENLABS_URL in .env) and aborts if the controlled tab is not elevenlabs.io.
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "scripts"))
import reading_plan  # noqa: E402  (shared text cleaning and per-day reading plan)

ENV_PATH = ROOT / ".env"
AUDIO_CFG_PATH = ROOT / "pipeline.audio.json"
LOG_PATH = ROOT / "assets" / "generation_log.json"
EL_HOST = "elevenlabs.io"
DEFAULT_EL_URL = "https://elevenlabs.io/app/speech-synthesis/text-to-speech"


def env_get(key, default=""):
    if not ENV_PATH.is_file():
        return default
    m = re.search(rf"^{re.escape(key)}=(.*)$", ENV_PATH.read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else default


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def probe_duration(path):
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return round(float(out), 3)


def verify_mp3(path):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )


def load_reading_plan():
    path = ROOT / "days" / "reading_plan.json"
    return read_json(path)["days"] if path.is_file() else {}


def load_gozo_voices():
    """Fixed reader for each Gozo line (same on all 9 days; random but balanced, seeded)."""
    path = ROOT / "days" / "reading_plan.json"
    return read_json(path).get("gozos", {}) if path.is_file() else {}


def build_items(section, day):
    audio_cfg = read_json(AUDIO_CFG_PATH)
    voices = audio_cfg["voices"]
    model = audio_cfg["providers"]["narration"]["model"]
    plan_day = load_reading_plan().get(str(day), {})

    story_path = ROOT / "assets" / "storyboard" / section / "story.json"
    story = read_json(story_path)
    variant_replace = story.get("day_variants", {}).get(str(day), {}).get("replace", {})
    if variant_replace:
        for shot in story.get("shots", []):
            patch = variant_replace.get(shot["id"])
            if patch:
                shot.update(patch)
    day_data = read_json(ROOT / "days" / f"day_{day:02d}.json")
    placeholders = {
        "day": str(day),
        "day_title": day_data.get("title", ""),
        "enunciado": day_data.get("enunciado", ""),
        "resumen": day_data.get("resumen_una_frase", ""),
        "enunciado_narracion": day_data.get("enunciado_narration_es", ""),
        "cierre_narracion": day_data.get("cierre_narration_es", ""),
    }

    only_raw = os.environ.get("ONLY", "").strip()
    only = {s.strip() for s in only_raw.split(",") if s.strip()} if only_raw else None
    speakers_raw = os.environ.get("SPEAKERS", "").strip()
    speakers_filter = {s.strip().lower() for s in speakers_raw.split(",") if s.strip()} if speakers_raw else None
    skip_missing_voices = bool(os.environ.get("SKIP_MISSING_VOICES"))

    gozo_voices = load_gozo_voices()
    items = []
    for shot in story.get("shots", []):
        sid = shot["id"]
        if only is not None and sid not in only:
            continue
        base_speaker = shot.get("speaker")
        if not base_speaker:
            continue
        is_gozo = sid in gozo_voices
        is_reading = is_gozo or sid in CONSIDERACION_IDS
        narr_caps = [
            cap for cap in shot.get("captions", [])
            if cap.get("kind") == ("lector" if is_reading else "narracion") and cap.get("text", "").strip()
        ]
        if not narr_caps:
            continue
        multi = len(narr_caps) > 1
        for idx, cap in enumerate(narr_caps[:1] if is_gozo else narr_caps, start=1):
            raw_text = cap.get("text", "").strip()
            stem = f"{sid}_{idx}" if multi else sid
            speaker = gozo_voices[sid] if is_gozo else plan_day.get(stem, base_speaker)
            if speakers_filter is not None and speaker.lower() not in speakers_filter:
                continue
            if speaker not in voices:
                raise SystemExit(f"Unknown speaker '{speaker}' on {sid}")
            voice_info = voices[speaker]
            voice_id = voice_info.get("voice_id") or ""
            m_env = re.fullmatch(r"\$\{([A-Z0-9_]+)\}", voice_id)
            if m_env:
                voice_id = os.environ.get(m_env.group(1), "").strip() or env_get(m_env.group(1))
            if not voice_id:
                if skip_missing_voices:
                    print(f"SKIP {sid} (speaker '{speaker}' has no voice_id yet)")
                    continue
                raise SystemExit(f"Speaker '{speaker}' ({sid}) has no voice_id yet (status={voice_info.get('status')})")

            # Every day owns its narration folder (copies are free: reused by hash).
            text = reading_plan.tts_text(raw_text.format(**placeholders))
            rel_file = f"assets/dia_{day}/narration/{stem}.mp3"
            log_key = f"narration/dia_{day}/{stem}"

            items.append(
                {
                    "id": stem,
                    "day": day,
                    "section": section,
                    "shot_id": sid,
                    "speaker": speaker,
                    "voice_name": voice_info["name"],
                    "voice_id": voice_id,
                    "model": model,
                    "text": text,
                    "is_per_day": True,
                    "rel_file": rel_file,
                    "log_key": log_key,
                    "prompt_sha256": sha256_text(f"{voice_id}|{model}|{text}"),
                    "at_abs": float(shot["start_s"]) + float(cap.get("at", 0.0)),
                    "shot_end_s": float(shot["end_s"]),
                    "block_end_s": float(story["total_s"]),
                }
            )
    # Fit rule: each narration must end >= 0.3s before the next narration starts (or block end).
    items.sort(key=lambda x: x["at_abs"])
    for i, item in enumerate(items):
        item["next_limit_s"] = items[i + 1]["at_abs"] if i + 1 < len(items) else item["block_end_s"]
    return items


# Consideración del día (Bloque 4): the day's reading, spoken by the day's reader (kind "lector" captions).
CONSIDERACION_IDS = {"S4.02", "S4.04", "S4.05"}


MY_TAB = {"id": ""}


def assert_on_elevenlabs():
    if MY_TAB["id"]:
        switch_tab(MY_TAB["id"])
    url = page_info().get("url", "")
    if EL_HOST not in url:
        raise SystemExit(f"Controlled tab is not {EL_HOST} ({url}); aborting without acting")
    if "/sign-in" in url or "/login" in url:
        raise SystemExit("ElevenLabs requires sign-in; stopping.")


def check_blockers():
    info = js(
        """(() => {
          const t = (document.body?.innerText || '').toLowerCase();
          const hasCaptcha = !!document.querySelector('iframe[src*="captcha"], iframe[src*="turnstile"], iframe[src*="recaptcha"], iframe[src*="hcaptcha"]');
          const needsLogin = /iniciar sesión|sign in to continue|log in/.test(t) && !document.querySelector('[data-testid="tts-generate"]');
          const needsUpgrade = /has agotado tus créditos|out of credits|insufficient credits/.test(t);
          return {hasCaptcha, needsLogin, needsUpgrade};
        })()"""
    )
    if info["hasCaptcha"]:
        raise SystemExit("CAPTCHA/anti-bot gate detected on ElevenLabs; stopping.")
    if info["needsLogin"]:
        raise SystemExit("ElevenLabs session is not signed in; stopping.")
    if info["needsUpgrade"]:
        raise SystemExit("ElevenLabs reports insufficient credits; stopping.")


def open_or_reuse_tab():
    forced_tid = os.environ.get("TAB_ID", "").strip()
    if forced_tid:
        MY_TAB["id"] = forced_tid
        assert_on_elevenlabs()
        return

    existing = next((t for t in list_tabs() if EL_HOST in (t.get("url") or "")), None)
    if existing:
        MY_TAB["id"] = existing["targetId"]
        assert_on_elevenlabs()
        if "/speech-synthesis" not in page_info().get("url", ""):
            cdp("Page.navigate", url=env_get("ELEVENLABS_URL", DEFAULT_EL_URL))
            wait_for_load()
            wait(4)
        return

    url = env_get("ELEVENLABS_URL", DEFAULT_EL_URL)
    MY_TAB["id"] = new_tab(url)
    wait_for_load()
    wait(5)
    assert_on_elevenlabs()


def read_credits():
    t = js("document.body?.innerText || ''")
    m = re.search(r"([\d.,]+)\s*cr[eé]ditos restantes", t, re.I)
    if not m:
        m = re.search(r"([\d.,]+)\s*credits remaining", t, re.I)
    return m.group(1) if m else None


def read_char_count():
    t = js("document.body?.innerText || ''")
    m = re.search(r"([\d.,]+)\s*/\s*[\d.,]+\s*\n?\s*(?:caracteres|characters)", t, re.I)
    return int(re.sub(r"[^\d]", "", m.group(1))) if m else None


def ensure_voice(voice_name):
    for attempt in range(2):
        current = js("document.querySelector('[data-testid=\"tts-voice-selector\"]')?.getAttribute('aria-label') || ''")
        if voice_name.lower() in current.lower():
            return
        print(f"  Switching voice from '{current}' to '{voice_name}' (attempt {attempt + 1})...", flush=True)
        opened = js(
            """(() => {
              const btn = document.querySelector('[data-testid="tts-voice-selector"]');
              if (!btn) return false;
              btn.click();
              return true;
            })()"""
        )
        if not opened:
            raise SystemExit("Voice selector button [data-testid='tts-voice-selector'] not found.")
        wait(1.5)
        mv = js("""(() => {
          const b = [...document.querySelectorAll('button, [role="tab"]')].find(e => /^mis voces$|^my voices$/i.test((e.innerText||'').trim()));
          if (!b) return null;
          const r = b.getBoundingClientRect();
          return [r.x + r.width/2, r.y + r.height/2];
        })()""")
        if mv:
            click_at_xy(mv[0], mv[1])
            wait(1.5)
        # Type voice name into search input inside popover/dialog if present
        typed = js(
            """((name) => {
              const inputs = Array.from(document.querySelectorAll('input[placeholder*="Buscar"], input[placeholder*="Search"], input[type="search"], [role="dialog"] input, [data-radix-popper-content-wrapper] input'));
              const inp = inputs.find(e => e.offsetParent !== null);
              if (!inp) return false;
              inp.focus();
              const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
              setter.call(inp, name);
              inp.dispatchEvent(new Event('input', {bubbles: true}));
              inp.dispatchEvent(new Event('change', {bubbles: true}));
              return true;
            })("""
            + json.dumps(voice_name)
            + ")"
        )
        wait(2.5 if typed else 0.8)
        clicked = js(
            """((name) => {
              const low = name.toLowerCase();
              const scope = document.querySelector('[role="dialog"], [data-radix-popper-content-wrapper], [role="listbox"]') || document;
              const walker = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT);
              let node;
              while ((node = walker.nextNode())) {
                const txt = (node.nodeValue || '').trim().toLowerCase();
                if (txt === low) {
                  const el = node.parentElement;
                  if (!el || !el.offsetParent) continue;
                  const row = el.closest('li, [role="option"], [role="menuitem"]') || el;
                  const usar = Array.from(row.querySelectorAll('button')).find(b => /^(usar|use|select|seleccionar)$/i.test((b.innerText || '').trim()));
                  if (usar) {
                    usar.click();
                    return 'USAR:' + txt;
                  }
                  row.click();
                  return (row.innerText || txt).trim().slice(0, 60);
                }
              }
              return null;
            })("""
            + json.dumps(voice_name)
            + ")"
        )
        print(f"  Voice option clicked: {clicked!r} (search_used={typed})", flush=True)
        wait(1.5)
        current = js("document.querySelector('[data-testid=\"tts-voice-selector\"]')?.getAttribute('aria-label') || ''")
        if voice_name.lower() in current.lower():
            return
        # Close popover before retry
        js("document.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true}))")
        wait(0.8)
    raise SystemExit(
        f"Failed to switch voice to '{voice_name}'. Selector still shows '{current}'."
    )


def ensure_model(model_id):
    current = js("document.querySelector('[data-testid=\"tts-model-selector\"]')?.getAttribute('aria-label') || ''")
    expected_label = "eleven v4" if model_id == "eleven_v4" else model_id.replace("_", " ").lower()
    if expected_label not in current.lower():
        raise SystemExit(f"Model selector shows '{current}', expected '{expected_label}'.")


def clear_editor():
    js(
        """(() => {
          const b = document.querySelector('button[aria-label="Borrar texto"], button[aria-label="Clear text"]');
          if (b) b.click();
        })()"""
    )
    wait(0.8)


def set_editor_text(text):
    clear_editor()
    ok = js(
        """(() => {
          const ed = document.querySelector('.tiptap.ProseMirror[role="textbox"], .tiptap.ProseMirror');
          if (!ed) return false;
          ed.click();
          ed.focus();
          const sel = window.getSelection();
          const range = document.createRange();
          range.selectNodeContents(ed);
          range.collapse(false);
          sel.removeAllRanges();
          sel.addRange(range);
          return true;
        })()"""
    )
    if not ok:
        raise SystemExit("Could not find ElevenLabs TipTap editor")
    cdp("Input.insertText", text=text)
    wait(0.9)
    ed_text = js("document.querySelector('.tiptap.ProseMirror')?.innerText || ''")
    if text not in ed_text:
        raise SystemExit(f"Inserted text mismatch! Expected substring {text!r}, got {ed_text!r}")


def get_audio_srcs():
    return js("Array.from(document.querySelectorAll('audio')).map(a => a.src || a.currentSrc || '')")


def fetch_audio_bytes(src):
    if src.startswith("data:audio/") and ";base64," in src:
        return base64.b64decode(src.split(",", 1)[1])
    b64 = js(
        """(async (u) => {
          const res = await fetch(u, {credentials: 'include'});
          const blob = await res.blob();
          return await new Promise((resolve, reject) => {
            const f = new FileReader();
            f.onload = () => resolve(f.result.split(',')[1]);
            f.onerror = reject;
            f.readAsDataURL(blob);
          });
        })("""
        + json.dumps(src)
        + ")"
    )
    return base64.b64decode(b64)


def generate_and_save(item, before_write=None):
    assert_on_elevenlabs()
    check_blockers()
    ensure_voice(item["voice_name"])
    ensure_model(item["model"])

    before_srcs = set(s for s in get_audio_srcs() if s)
    before_sig = before_srcs
    for attempt in range(4):
        set_editor_text(item["text"])
        chars = read_char_count()
        if chars is None or chars == len(item["text"]):
            break
        print(f"  editor has leftover text (counter={chars}, expected={len(item['text'])}); clearing (attempt {attempt + 1})", flush=True)
        js("(() => { const ed = document.querySelector('.tiptap.ProseMirror'); if (ed) { ed.focus(); document.execCommand('selectAll'); document.execCommand('delete'); } })()")
        wait(1.0)
    else:
        raise SystemExit(f"Editor text does not match the planned text for {item['id']}; stopping before spending credits")
    print(f"  [{item['id']}] chars={chars} (len={len(item['text'])}) voice={item['voice_name']}", flush=True)

    clicked = False
    for _ in range(10):
        clicked = js(
            """(() => {
              const b = document.querySelector('[data-testid="tts-generate"]');
              if (!b || b.disabled) return false;
              b.click();
              return true;
            })()"""
        )
        if clicked:
            break
        wait(0.8)
    if not clicked:
        raise SystemExit(f"Generate button missing or disabled for {item['id']}")

    # Prefer stable data:audio/ srcs; if a transient URL appeared, wait briefly for data:audio/ to settle.
    t0 = time.time()
    new_src = None
    while time.time() - t0 < 90:
        wait(1.5)
        check_blockers()
        srcs = [s for s in get_audio_srcs() if s]
        diff = [s for s in srcs if s not in before_sig]
        if diff:
            data_diff = [s for s in diff if s.startswith("data:audio/") and ";base64," in s]
            if data_diff:
                new_src = data_diff[-1]
                break
            # Give ElevenLabs a moment to finalize/replace any blob URL with data:audio/
            wait(2.0)
            srcs2 = [s for s in get_audio_srcs() if s]
            diff2 = [s for s in srcs2 if s not in before_sig]
            data_diff2 = [s for s in diff2 if s.startswith("data:audio/") and ";base64," in s]
            new_src = data_diff2[-1] if data_diff2 else (diff2[-1] if diff2 else diff[-1])
            break
    if not new_src:
        raise SystemExit(f"Timed out waiting for generated audio on {item['id']}")

    # Let UI settle briefly, then re-read src in case it upgraded to data:audio/
    wait(1.0)
    raw = None
    last_err = None
    for try_idx in range(3):
        try:
            raw = fetch_audio_bytes(new_src)
            break
        except Exception as exc:
            last_err = exc
            wait(1.5)
            srcs_r = [s for s in get_audio_srcs() if s]
            diff_r = [s for s in srcs_r if s not in before_sig]
            if diff_r:
                data_r = [s for s in diff_r if s.startswith("data:audio/") and ";base64," in s]
                new_src = data_r[-1] if data_r else diff_r[-1]
    if raw is None:
        raise SystemExit(f"Failed to fetch audio bytes for {item['id']}: {last_err}")
    out = ROOT / item["rel_file"]
    out.parent.mkdir(parents=True, exist_ok=True)
    if before_write:
        before_write(item)
    out.write_bytes(raw)
    verify_mp3(out)
    dur = probe_duration(out)
    print(f"  [{item['id']}] SAVED {item['rel_file']} ({len(raw)} bytes, {dur:.3f}s, elapsed={time.time()-t0:.1f}s)", flush=True)
    return dur


def grab_only_save(item):
    assert_on_elevenlabs()
    srcs = [s for s in get_audio_srcs() if s]
    if not srcs:
        raise SystemExit("GRAB_ONLY: no <audio> src loaded")
    raw = fetch_audio_bytes(srcs[-1])
    out = ROOT / item["rel_file"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(raw)
    verify_mp3(out)
    dur = probe_duration(out)
    print(f"  [{item['id']}] GRABBED {item['rel_file']} ({len(raw)} bytes, {dur:.3f}s)", flush=True)
    return dur


def parse_credits(text):
    if not text:
        return None
    digits = re.sub(r"[^\d]", "", text)
    return int(digits) if digits else None


def main():
    section_env = os.environ.get("SECTION", "s1").strip().lower()
    day_env = os.environ.get("DAY", "1").strip().lower()
    force = bool(os.environ.get("FORCE"))
    grab_only = bool(os.environ.get("GRAB_ONLY"))
    dry_run = bool(os.environ.get("DRY_RUN"))
    credit_floor = int(os.environ.get("CREDIT_FLOOR", "2500"))
    limit_new = int(os.environ.get("MAX_NEW", "0") or 0)  # stop after this many generations (0 = no limit)

    sections = [f"s{n}" for n in range(1, 10)] if section_env == "all" else [section_env]
    days = list(range(1, 10)) if day_env == "all" else [int(day_env)]

    items = []
    for d in days:
        for sec in sections:
            items.extend(build_items(sec, d))
    if not items:
        raise SystemExit(f"No narration items found for SECTION={section_env} DAY={day_env}")

    log = read_json(LOG_PATH)
    entries = log.setdefault("entries", {})

    def find_reusable_by_hash(target_hash):
        for entry in entries.values():
            if (
                entry.get("type") == "narration_tts"
                and entry.get("status") == "done"
                and entry.get("prompt_sha256") == target_hash
                and entry.get("file")
            ):
                p = ROOT / entry["file"]
                if p.is_file():
                    return p, entry
        return None, None

    def archive_previous(item):
        """Keep the clip being replaced as *_vN_bak.mp3 and keep its log entry for dedup."""
        out = ROOT / item["rel_file"]
        old = entries.get(item["log_key"])
        if not out.is_file():
            return
        if old is not None and old.get("prompt_sha256") == item["prompt_sha256"]:
            return
        n = 1
        while out.with_name(f"{out.stem}_v{n}_bak{out.suffix}").exists():
            n += 1
        bak = out.with_name(f"{out.stem}_v{n}_bak{out.suffix}")
        shutil.move(str(out), str(bak))
        if old is not None:
            kept = dict(old)
            kept["file"] = str(bak.relative_to(ROOT))
            entries[f"{item['log_key']}#v{n}_bak"] = kept
            write_json(LOG_PATH, log)
        print(f"  BACKUP {item['rel_file']} -> {bak.name}")

    def record_entry(item, dur, reused_from=None):
        entry = {
            "type": "narration_tts",
            "status": "done",
            "file": item["rel_file"],
            "speaker": item["speaker"],
            "voice_id": item["voice_id"],
            "model": item["model"],
            "text": item["text"],
            "prompt_sha256": item["prompt_sha256"],
            "duration_s": dur,
            "tool": "elevenlabs-web",
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        if reused_from:
            entry["reused_from"] = reused_from
        entries[item["log_key"]] = entry
        write_json(LOG_PATH, log)

    def window_report(item, dur):
        window_end = item["next_limit_s"] - 0.3
        end_s = item["at_abs"] + dur
        margin = window_end - end_s
        flag = "OK" if margin >= 0 else "WARN OVERFLOW"
        print(f"    window ({flag}): d{item['day']} start={item['at_abs']:.2f}s end={end_s:.2f}s max={window_end:.2f}s margin={margin:+.2f}s")
        if margin < 0:
            overflow.append((item["day"], item["id"], item["speaker"], round(margin, 2)))

    def reuse_copy(item, src_p, src_entry):
        out = ROOT / item["rel_file"]
        if out.resolve() == src_p.resolve():
            return None
        out.parent.mkdir(parents=True, exist_ok=True)
        archive_previous(item)
        shutil.copy2(src_p, out)
        dur = probe_duration(out)
        record_entry(item, dur, reused_from=src_entry["file"])
        if src_entry.get("post_process"):
            entries[item["log_key"]]["post_process"] = src_entry["post_process"]
            write_json(LOG_PATH, log)
        return dur

    overflow = []
    pending = []
    seen_new = {}
    n_skip = n_reuse = 0
    for item in items:
        out = ROOT / item["rel_file"]
        entry = entries.get(item["log_key"])
        if (
            not force
            and not grab_only
            and entry
            and entry.get("status") == "done"
            and entry.get("prompt_sha256") == item["prompt_sha256"]
            and out.is_file()
        ):
            n_skip += 1
            continue
        if not force and not grab_only:
            src_p, src_entry = find_reusable_by_hash(item["prompt_sha256"])
            if src_p is not None:
                if dry_run:
                    n_reuse += 1
                    continue
                dur = reuse_copy(item, src_p, src_entry)
                n_reuse += 1
                print(f"REUSE d{item['day']} {item['id']} <- {src_entry['file']} ({item['speaker']}, {dur:.3f}s)")
                continue
            if item["prompt_sha256"] in seen_new:
                seen_new[item["prompt_sha256"]].append(item)
                continue
            seen_new[item["prompt_sha256"]] = [item]
        pending.append(item)

    unique_chars = sum(len(i["text"]) for i in pending)
    print(
        f"SUMMARY items={len(items)} up_to_date={n_skip} reused_free={n_reuse} "
        f"to_generate={len(pending)} chars={unique_chars} "
        f"(copies after generation: {sum(len(v) - 1 for v in seen_new.values())})"
    )
    if dry_run:
        by_voice = {}
        for i in pending:
            by_voice.setdefault(i["voice_name"], []).append(i)
        for voice, lst in sorted(by_voice.items()):
            print(f"  {voice}: {len(lst)} clips, {sum(len(i['text']) for i in lst)} chars")
            if os.environ.get("VERBOSE"):
                for i in lst:
                    print(f"     d{i['day']} {i['id']:10} {len(i['text']):4}c  {i['text'][:70]}")
        return

    if not pending:
        print("All narration items already up to date.")
        return

    pending.sort(key=lambda i: (i["voice_name"], i["day"], i["at_abs"]))

    open_or_reuse_tab()
    assert_on_elevenlabs()
    check_blockers()
    credits_before = read_credits()
    print(f"CREDITS_BEFORE: {credits_before}")

    if grab_only:
        item = pending[0]
        dur = grab_only_save(item)
        record_entry(item, dur)
        return

    generated = 0
    for item in pending:
        if not force:
            src_p, src_entry = find_reusable_by_hash(item["prompt_sha256"])
            if src_p is not None:
                dur = reuse_copy(item, src_p, src_entry)
                if dur is not None:
                    print(f"  [{item['id']}] REUSED d{item['day']} from {src_entry['file']} ({dur:.3f}s)")
                    window_report(item, dur)
                continue
        credits_now = parse_credits(read_credits())
        if credits_now is not None and credits_now - len(item["text"]) < credit_floor:
            print(f"STOP credits {credits_now} would drop below floor {credit_floor}; remaining items not generated")
            break
        if limit_new and generated >= limit_new:
            print(f"STOP MAX_NEW={limit_new} reached")
            break
        dur = generate_and_save(item, before_write=archive_previous)
        generated += 1
        window_report(item, dur)
        record_entry(item, dur)

    # Copies for items sharing a generated hash
    for hsh, group in seen_new.items():
        src_p, src_entry = find_reusable_by_hash(hsh)
        if src_p is None:
            continue
        for item in group[1:]:
            out = ROOT / item["rel_file"]
            entry = entries.get(item["log_key"])
            if entry and entry.get("prompt_sha256") == hsh and out.is_file():
                continue
            dur = reuse_copy(item, src_p, src_entry)
            if dur is not None:
                print(f"REUSE d{item['day']} {item['id']} <- {src_entry['file']} ({item['speaker']}, {dur:.3f}s)")
                window_report(item, dur)

    wait(2)
    credits_after = read_credits()
    print(f"CREDITS_AFTER: {credits_after}  generated={generated}")
    if overflow:
        print("OVERFLOW clips (need replan or regeneration):")
        for row in overflow:
            print("  ", row)


main()
