#!/usr/bin/env python3
"""Reading plan: who narrates each part on each of the 9 days (4 family voices).

Goals (producer request, D-069):
  * every day (chapter) gives the 4 voices a similar amount of reading;
  * every day assigns the parts differently;
  * never pay twice for the same (voice, text) pair: pairs already present in
    assets/generation_log.json are free and identical texts are shared.

Usage:
  .venv/bin/python scripts/reading_plan.py --plan [--budget 12500] [--seed 7]
  .venv/bin/python scripts/reading_plan.py --report     # print stats of the saved plan
  .venv/bin/python scripts/reading_plan.py --verify     # check audio files against the plan
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN_PATH = ROOT / "days" / "reading_plan.json"
REPORT_PATH = ROOT / "docs" / "archive" / "READING_PLAN.md"
LOG_PATH = ROOT / "assets" / "generation_log.json"
AUDIO_CFG_PATH = ROOT / "pipeline.audio.json"
SB = ROOT / "assets" / "storyboard"

VOICES = ["alexander", "luz_mery", "kevin_andrey", "paula_vanessa"]
INITIAL = {"alexander": "A", "luz_mery": "L", "kevin_andrey": "K", "paula_vanessa": "P"}
DAYS = list(range(1, 10))
MIN_GAP_S = 0.3
RATE_SAFETY = 1.0  # estimated pace = observed average pace of the voice * this factor
WINDOW_TOLERANCE = 1.15  # pace varies about +-20% between takes; real durations are checked after recording

# Stems that must be read by the same voice on a given day (a prayer or one scene).
GROUPS: list[list[str]] = [
    ["S1-01", "S1-06"],
    ["S1-10", "S1-11"],
    ["S2.01"],
    ["S3.00a"],
    ["S3.00b_1", "S3.00b_2"],
    ["S3.00c"],
    ["S3.01", "S3.02"],
    # Whoever reads a prayer also leads what follows it (D-082): Glorias, Avemarías, Padre Nuestro.
    ["S3.03_1", "S3.03_2", "S3.05", "S3.08_1", "S3.08_2", "S3.08_3"],
    ["S4.01"],
    ["S4.07_1", "S4.07_2"],
    ["S4.09"],
    ["S5.01"],
    ["S5.03_1", "S5.03_2", "S5.06", "S5.07", "S5.08"],
    ["S5.10_1", "S5.10_2", "S5.12", "S5.13", "S5.14"],
    ["S6.01"],
    ["S7.01", "S7.02_1", "S7.02_2", "S7.02_3", "S7.06_1", "S7.06_2", "S7.06_3", "S7.09_1", "S7.09_2"],
    ["S8.01", "S8.02"],
    ["S8.03"],
    ["S8.04", "S8.05"],
    ["S9.01", "S9.02"],
    ["S9.03"],
    ["S9.05"],
]


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def tts_text(text: str) -> str:
    """Text sent to the voice: keep natural «O» without «H» and soften exclamations.

    «¡Oh…!» with «H» comes out exaggerated in eleven_v4; «O» without «H» reads calmly.
    The page keeps the traditional spelling; only the audio prompt changes.
    """
    t = text.strip()
    t = re.sub(r"¡\s*", "", t)
    t = re.sub(r"\bOh\b", "O", t)
    t = re.sub(r"\boh\b", "o", t)
    t = t.replace("!,", ",").replace("!", ".")
    t = re.sub(r"\s+([,.;:])", r"\1", t)
    t = re.sub(r"\.\.+", ".", t)
    return re.sub(r"\s{2,}", " ", t).strip()


def pair_hash(voice_id: str, model: str, text: str) -> str:
    return hashlib.sha256(f"{voice_id}|{model}|{text}".encode("utf-8")).hexdigest()


def load_day_clips(day: int) -> list[dict]:
    """All narrated clips of one day, with variants applied and fit windows."""
    day_data = read_json(ROOT / "days" / f"day_{day:02d}.json")
    placeholders = {
        "day": str(day),
        "day_title": day_data.get("title", ""),
        "enunciado": day_data.get("enunciado", ""),
        "resumen": day_data.get("resumen_una_frase", ""),
        "enunciado_narracion": day_data.get("enunciado_narration_es", ""),
        "cierre_narracion": day_data.get("cierre_narration_es", ""),
    }
    clips: list[dict] = []
    for n in range(1, 10):
        story = read_json(SB / f"s{n}" / "story.json")
        replace = story.get("day_variants", {}).get(str(day), {}).get("replace", {})
        block: list[dict] = []
        for shot in story["shots"]:
            if shot["id"] in replace:
                shot.update(replace[shot["id"]])
            if not shot.get("speaker"):
                continue
            narr = [
                c for c in shot.get("captions", [])
                if c.get("kind") == "narracion" and c.get("text", "").strip()
            ]
            for idx, cap in enumerate(narr, start=1):
                stem = f"{shot['id']}_{idx}" if len(narr) > 1 else shot["id"]
                raw = cap["text"].format(**placeholders).strip()
                block.append(
                    {
                        "stem": stem,
                        "shot_id": shot["id"],
                        "section": f"s{n}",
                        "base_speaker": shot["speaker"],
                        "raw": raw,
                        "text": tts_text(raw),
                        "at_abs": float(shot["start_s"]) + float(cap.get("at", 0.0)),
                        "block_end_s": float(story["total_s"]),
                    }
                )
        block.sort(key=lambda c: c["at_abs"])
        for i, c in enumerate(block):
            limit = block[i + 1]["at_abs"] if i + 1 < len(block) else c["block_end_s"]
            c["window_s"] = limit - MIN_GAP_S - c["at_abs"]
        clips.extend(block)
    return clips


def voice_rates() -> dict[str, float]:
    """Average chars/second per voice from the clips already generated."""
    chars: dict[str, float] = defaultdict(float)
    secs: dict[str, float] = defaultdict(float)
    if LOG_PATH.is_file():
        for entry in read_json(LOG_PATH).get("entries", {}).values():
            if entry.get("type") == "narration_tts" and entry.get("status") == "done" and entry.get("duration_s"):
                chars[entry["speaker"]] += len(entry["text"])
                secs[entry["speaker"]] += float(entry["duration_s"])
    rates = {v: chars[v] / secs[v] for v in VOICES if secs.get(v)}
    slowest = min(rates.values())
    return {v: rates.get(v, slowest) * RATE_SAFETY for v in VOICES}


def existing_pairs() -> dict[str, float]:
    """prompt_sha256 -> duration for clips already generated (file still on disk)."""
    out: dict[str, float] = {}
    if not LOG_PATH.is_file():
        return out
    for entry in read_json(LOG_PATH).get("entries", {}).values():
        if entry.get("type") != "narration_tts" or entry.get("status") != "done":
            continue
        rel = entry.get("file")
        if rel and (ROOT / rel).is_file() and entry.get("prompt_sha256"):
            out[entry["prompt_sha256"]] = float(entry.get("duration_s") or 0.0)
    return out


def resolve_env_value(val: str) -> str:
    m = re.fullmatch(r"\$\{([A-Z0-9_]+)\}", (val or "").strip())
    if not m:
        return val
    key = m.group(1)
    if key in os.environ and os.environ[key].strip():
        return os.environ[key].strip()
    env_path = ROOT / ".env"
    if env_path.is_file():
        hit = re.search(rf"^{re.escape(key)}=(.*)$", env_path.read_text(encoding="utf-8"), re.M)
        if hit:
            return hit.group(1).strip()
    return ""


class Problem:
    def __init__(self) -> None:
        cfg = read_json(AUDIO_CFG_PATH)
        self.model = cfg["providers"]["narration"]["model"]
        self.voice_ids = {v: resolve_env_value(cfg["voices"][v]["voice_id"]) for v in VOICES}
        for v, vid in self.voice_ids.items():
            if not vid:
                raise SystemExit(f"voice {v} has no voice_id")
        self.existing = existing_pairs()
        self.rates = voice_rates()
        self.clips = {d: load_day_clips(d) for d in DAYS}
        by_stem = {d: {c["stem"]: c for c in self.clips[d]} for d in DAYS}
        stems = {s for d in DAYS for s in by_stem[d]}
        grouped = {s for g in GROUPS for s in g}
        missing = stems - grouped
        if missing:
            raise SystemExit(f"stems without group: {sorted(missing)}")
        self.groups = GROUPS
        self.by_stem = by_stem
        # per (day, group): chars, texts, feasible voices
        self.chars: dict[tuple[int, int], int] = {}
        self.texts: dict[tuple[int, int], list[str]] = {}
        self.domain: dict[tuple[int, int], list[int]] = {}
        self.base: dict[tuple[int, int], int] = {}
        for d in DAYS:
            for gi, g in enumerate(self.groups):
                cs = [by_stem[d][s] for s in g]
                self.chars[(d, gi)] = sum(len(c["text"]) for c in cs)
                self.texts[(d, gi)] = [c["text"] for c in cs]
                dom = []
                for vi, v in enumerate(VOICES):
                    if self.feasible(v, cs):
                        dom.append(vi)
                self.domain[(d, gi)] = dom
                bs = cs[0]["base_speaker"]
                if not dom:
                    raise SystemExit(f"no voice fits the window for day {d} group {g}")
                self.base[(d, gi)] = VOICES.index(bs) if VOICES.index(bs) in dom else dom[0]

    def is_existing(self, voice: str, text: str) -> bool:
        return pair_hash(self.voice_ids[voice], self.model, text) in self.existing

    def feasible(self, voice: str, clips: list[dict]) -> bool:
        for c in clips:
            h = pair_hash(self.voice_ids[voice], self.model, c["text"])
            if h in self.existing:
                dur = self.existing[h]
            else:
                dur = len(c["text"]) / self.rates[voice] + 0.3
            limit = c["window_s"] if h in self.existing else c["window_s"] * WINDOW_TOLERANCE
            if dur > limit:
                return False
        return True


def energy_parts(problem: Problem, A: dict[tuple[int, int], int]) -> dict[str, float]:
    ng = len(problem.groups)
    # balance
    bal = 0.0
    day_total = {}
    for d in DAYS:
        per = [0.0] * 4
        for gi in range(ng):
            per[A[(d, gi)]] += problem.chars[(d, gi)]
        total = sum(per)
        day_total[d] = total
        mean = total / 4
        bal += sum((p / mean - 1.0) ** 2 for p in per)
    # cost
    used: set[tuple[int, str]] = set()
    for (d, gi), vi in A.items():
        for t in problem.texts[(d, gi)]:
            used.add((vi, t))
    cost = sum(len(t) for vi, t in used if not problem.is_existing(VOICES[vi], t))
    # similarity between days
    sim_pen = 0.0
    sims = []
    for i in DAYS:
        for j in DAYS:
            if j <= i:
                continue
            same = 0.0
            for gi in range(ng):
                if A[(i, gi)] == A[(j, gi)]:
                    same += (problem.chars[(i, gi)] + problem.chars[(j, gi)]) / 2
            ratio = same / ((day_total[i] + day_total[j]) / 2)
            sims.append(ratio)
            sim_pen += max(0.0, ratio - 0.40) ** 2
    return {"bal": bal, "cost": cost, "sim": sim_pen, "max_sim": max(sims), "mean_sim": sum(sims) / len(sims)}


def solve(problem: Problem, budget: int, seed: int, iters: int) -> dict[tuple[int, int], int]:
    rng = random.Random(seed)
    ng = len(problem.groups)
    A = {(d, gi): problem.base[(d, gi)] for d in DAYS for gi in range(ng)}

    W_BAL, W_SIM, W_COST, W_OVER = 900.0, 260.0, 0.0012, 0.0004

    def total(parts: dict[str, float]) -> float:
        over = max(0.0, parts["cost"] - budget)
        return W_BAL * parts["bal"] + W_SIM * parts["sim"] * 100 + W_COST * parts["cost"] + W_OVER * over * over

    cur_parts = energy_parts(problem, A)
    cur = total(cur_parts)
    best, best_e = dict(A), cur
    temp0 = 6.0
    keys = list(A)
    for it in range(iters):
        temp = temp0 * (1 - it / iters) + 0.02
        key = rng.choice(keys)
        dom = problem.domain[key]
        if len(dom) < 2:
            continue
        old = A[key]
        new = rng.choice([v for v in dom if v != old])
        A[key] = new
        parts = energy_parts(problem, A)
        e = total(parts)
        if e < cur or rng.random() < math.exp((cur - e) / temp):
            cur, cur_parts = e, parts
            if e < best_e:
                best, best_e = dict(A), e
        else:
            A[key] = old
    return best


def build_plan(problem: Problem, A: dict[tuple[int, int], int]) -> dict:
    days: dict[str, dict[str, str]] = {}
    for d in DAYS:
        days[str(d)] = {}
        for gi, g in enumerate(problem.groups):
            for stem in g:
                days[str(d)][stem] = VOICES[A[(d, gi)]]
    return days


def stats(problem: Problem, days: dict[str, dict[str, str]]) -> dict:
    out = {"per_day": {}, "new_pairs": [], "new_chars": 0, "reused_pairs": 0}
    used: dict[tuple[str, str], int] = {}
    for d in DAYS:
        per = defaultdict(int)
        for c in problem.clips[d]:
            v = days[str(d)][c["stem"]]
            per[v] += len(c["text"])
            used[(v, c["text"])] = used.get((v, c["text"]), 0) + 1
        total = sum(per.values())
        out["per_day"][d] = {v: round(100 * per[v] / total, 1) for v in VOICES}
    for (v, t), _n in used.items():
        if problem.is_existing(v, t):
            out["reused_pairs"] += 1
        else:
            out["new_pairs"].append((v, t))
            out["new_chars"] += len(t)
    sims = []
    for i in DAYS:
        for j in DAYS:
            if j <= i:
                continue
            same = sum(
                len(c["text"])
                for c in problem.clips[i]
                if days[str(i)][c["stem"]] == days[str(j)][c["stem"]]
            )
            sims.append(same / sum(len(c["text"]) for c in problem.clips[i]))
    out["max_same_between_days"] = round(max(sims) * 100, 1)
    out["mean_same_between_days"] = round(sum(sims) / len(sims) * 100, 1)
    return out


def write_report(problem: Problem, days: dict[str, dict[str, str]], st: dict) -> None:
    lines = [
        "# Plan de lectura de las 4 voces (9 días)",
        "",
        "Generado por `scripts/reading_plan.py` (D-069). Fuente: `days/reading_plan.json`.",
        "",
        "Regla: cada día (capítulo) reparte la narración de forma casi igual entre las 4 voces y cada día",
        "cambia quién lee qué. Un par (voz, texto) ya grabado se reutiliza: no se vuelve a pagar.",
        "",
        "**Voces:** A = Alexander · L = Luz Mery · K = Kevin Andrey · P = Paula Vanessa",
        "",
        "## Reparto por día (% de caracteres narrados)",
        "",
        "| Día | Alexander | Luz Mery | Kevin Andrey | Paula Vanessa |",
        "|----:|----------:|---------:|-------------:|--------------:|",
    ]
    for d in DAYS:
        p = st["per_day"][d]
        lines.append(f"| {d} | {p['alexander']}% | {p['luz_mery']}% | {p['kevin_andrey']}% | {p['paula_vanessa']}% |")
    lines += [
        "",
        f"Coincidencia máxima entre dos días: **{st['max_same_between_days']}%** del texto con la misma voz "
        f"(media {st['mean_same_between_days']}%).",
        "",
        "## Quién lee cada parte",
        "",
        "| Parte | " + " | ".join(f"D{d}" for d in DAYS) + " |",
        "|---|" + "|".join(":-:" for _ in DAYS) + "|",
    ]
    ref = problem.by_stem[5]
    for g in problem.groups:
        first = ref[g[0]]
        varies = len({problem.by_stem[d][g[0]]["raw"] for d in DAYS}) > 1
        snippet = "(texto propio de cada día)" if varies else f"{first['raw'][:32].strip()}…"
        label = f"`{g[0]}`" + (f"–`{g[-1]}`" if len(g) > 1 else "") + f" {snippet}"
        label = label.replace("|", "/")
        cells = " | ".join(INITIAL[days[str(d)][g[0]]] for d in DAYS)
        lines.append(f"| {label} | {cells} |")
    lines += [
        "",
        "## Coste de grabación",
        "",
        f"- Pares (voz, texto) ya grabados y reutilizados: **{st['reused_pairs']}**",
        f"- Pares nuevos a grabar: **{len(st['new_pairs'])}** (≈ **{st['new_chars']} créditos**, 1 crédito por carácter)",
        "- Los textos idénticos (Gloria, Avemaría) se graban una sola vez por voz y se copian entre días.",
        "- Las exclamaciones («¡Oh…!») se quitan del audio, no de la pantalla (`tts_text`).",
        "",
    ]
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def cmd_plan(args: argparse.Namespace) -> None:
    problem = Problem()
    best = None
    for k in range(args.restarts):
        A = solve(problem, args.budget, args.seed + k, args.iters)
        parts = energy_parts(problem, A)
        print(
            f"restart {k}: bal={parts['bal']:.3f} cost={parts['cost']} "
            f"sim(max)={parts['max_sim']:.2f} sim(mean)={parts['mean_sim']:.2f}",
            flush=True,
        )
        key = (parts["cost"] > args.budget, round(parts["bal"] * 900 + parts["sim"] * 26000 + parts["cost"] * 0.0012, 3))
        if best is None or key < best[0]:
            best = (key, A)
    days = build_plan(problem, best[1])
    st = stats(problem, days)
    plan = {
        "version": 1,
        "model": problem.model,
        "voices": VOICES,
        "note": "stem -> speaker per day; generated by scripts/reading_plan.py --plan",
        "days": days,
        "stats": {
            "new_chars": st["new_chars"],
            "new_pairs": len(st["new_pairs"]),
            "reused_pairs": st["reused_pairs"],
            "max_same_between_days_pct": st["max_same_between_days"],
            "mean_same_between_days_pct": st["mean_same_between_days"],
            "per_day_pct": {str(d): st["per_day"][d] for d in DAYS},
        },
    }
    PLAN_PATH.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_report(problem, days, st)
    print(json.dumps(plan["stats"], ensure_ascii=False, indent=2))


def cmd_report() -> None:
    problem = Problem()
    plan = read_json(PLAN_PATH)
    st = stats(problem, plan["days"])
    write_report(problem, plan["days"], st)
    print(json.dumps({k: v for k, v in st.items() if k != "new_pairs"}, ensure_ascii=False, indent=2))


def cmd_verify() -> int:
    """Every planned clip must exist in assets/dia_N/narration with the planned voice and text."""
    problem = Problem()
    plan = read_json(PLAN_PATH)["days"]
    log = read_json(LOG_PATH)["entries"]
    by_file = {e["file"]: e for e in log.values() if e.get("type") == "narration_tts" and e.get("status") == "done"}
    bad = 0
    for d in DAYS:
        for c in problem.clips[d]:
            speaker = plan[str(d)][c["stem"]]
            rel = f"assets/dia_{d}/narration/{c['stem']}.mp3"
            entry = by_file.get(rel)
            want = pair_hash(problem.voice_ids[speaker], problem.model, c["text"])
            if not (ROOT / rel).is_file() or entry is None:
                print(f"MISSING d{d} {c['stem']} ({speaker})")
                bad += 1
            elif entry.get("prompt_sha256") != want:
                print(f"STALE   d{d} {c['stem']} planned={speaker} logged={entry.get('speaker')}")
                bad += 1
            elif entry["duration_s"] > c["window_s"] + 1e-6:
                print(f"OVERFLOW d{d} {c['stem']} {entry['duration_s']:.2f}s > {c['window_s']:.2f}s")
                bad += 1
    print("verify:", "OK" if bad == 0 else f"{bad} problem(s)")
    return 1 if bad else 0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--budget", type=int, default=12500)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--iters", type=int, default=6000)
    ap.add_argument("--restarts", type=int, default=4)
    args = ap.parse_args()
    if args.plan:
        cmd_plan(args)
    elif args.report:
        cmd_report()
    elif args.verify:
        sys.exit(cmd_verify())
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
