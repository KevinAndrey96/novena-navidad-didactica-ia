#!/usr/bin/env python3
"""Driver for scripts/flow_animate.py: prep -> submit (Enter) -> finish, each in its own browser-use session.

Usage: scripts/flow_animate_run.py REF OUT LOG_KEY PROMPT
Flow ignores Enter/click sent from the long-lived upload session, so the submit runs in a fresh session.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BU = os.path.expanduser("~/.local/bin/browser-use")
SUBMIT = """
tab = next(t for t in list_tabs() if "flow.google.com" in t.get("url", ""))
switch_tab(tab["targetId"])
wait(1)
capture_screenshot("/tmp/flowshots/before_enter.png")
wait(1)
js("(() => { const e = document.querySelector('[contenteditable=true], textarea'); if (e) e.focus(); })()")
press_key("Enter")
wait(6)
print("URL", page_info().get("url", ""))
"""


def run_harness(code, name, extra_env):
    env = {**os.environ, "BU_NAME": name, **extra_env}
    return subprocess.run([BU], input=code, text=True, env=env, cwd=ROOT, capture_output=True)


def main():
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    ref, out, key, prompt = sys.argv[1:]
    env = {"REF": ref, "OUT": out, "LOG_KEY": key, "PROMPT": prompt}
    script = (ROOT / "scripts" / "flow_animate.py").read_text(encoding="utf-8")
    if (ROOT / out).is_file() and (ROOT / out).stat().st_size > 10000 and not os.environ.get("FORCE"):
        print("SKIP (already exists):", out)
        return 0
    # prep (upload + prompt) spends nothing, so a browser timeout there is retried
    for attempt in range(3):
        prep = run_harness(script, "flow", {**env, "STAGE": "prep"})
        print(prep.stdout.strip()[-600:], prep.stderr.strip()[-300:], flush=True)
        if "PREP_DONE" in prep.stdout:
            break
        if "RIGHTS_NOTICE_REQUIRED" in prep.stdout or "RIGHTS_NOTICE_REQUIRED" in prep.stderr:
            print("STOP: user must accept the image-rights dialog in Chrome", flush=True)
            return 2
        print(f"PREP retry {attempt + 1}", flush=True)
        time.sleep(15)
    else:
        return 1
    for attempt in range(10):  # the upload finishes in the background; Enter is ignored until then
        time.sleep(8)
        res = run_harness(SUBMIT, "flowsubmit", {})
        print("SUBMIT", attempt, res.stdout.strip()[-120:], flush=True)
        if "/project/" in res.stdout:
            break
    else:
        return 1
    # finish only waits for and downloads the clip (no new generation, no credits), so a timed-out download is retried
    for attempt in range(3):
        fin = subprocess.run([BU], input=script, text=True, env={**os.environ, "BU_NAME": "flow", **env, "STAGE": "finish"}, cwd=ROOT)
        if fin.returncode == 0 or (ROOT / out).is_file():
            return 0
        print(f"FINISH retry {attempt + 1}", flush=True)
        time.sleep(15)
    return fin.returncode


if __name__ == "__main__":
    sys.exit(main())
