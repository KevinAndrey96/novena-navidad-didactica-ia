#!/usr/bin/env python3
"""Build complete YouTube / Smart TV publishing package for Days 1–9 ($0, zero renders).

Generates:
  - assets/youtube/thumbnails/dia_{1..9}.jpg   (verified 1280x720 covers copied from assets/covers/)
  - assets/youtube/subtitles/dia_{1..9}.srt    (exact synced CC from actual MP3 durations + chorus + responses)
  - assets/youtube/publish.json                (evergreen titles, descriptions with real 8 chapters, SEO tags, pinned comments)
  - assets/youtube/UPLOAD_GUIDE.md             (copy-paste upload checklist and per-day metadata)

Usage:
  .venv/bin/python scripts/build_youtube_package.py
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_full_day as rfd  # noqa: E402

OUT_DIR = ROOT / "assets" / "youtube"
THUMBS_DIR = OUT_DIR / "thumbnails"
SUBS_DIR = OUT_DIR / "subtitles"

PLAYLIST_TITLE = "Novena de Aguinaldos Completa (Días 1 al 9) | Con Voz y Gozos 4K"
PLAYLIST_DESC = (
    "Novena de Aguinaldos completa, del Día 1 al Día 9, narrada con voz familiar y gozos con letra "
    "en pantalla en 4K. Diseñada para rezar en familia cada Navidad desde Smart TV o celular: incluye "
    "Señal de la Santa Cruz, La Salve, Oración para todos los días, Consideración tradicional, "
    "Oración a la Virgen María, Oración a San José, los 12 Gozos «Ven, ven, ven», Oración al Niño Jesús, "
    "Misión del día, capítulos navegables y música original.\n\n"
    "🤖 Proyecto didáctico creado con Inteligencia Artificial (imágenes acuarela 2D, animación de video, "
    "4 voces familiares, música original y masterización 4K).\n"
    "Código, arquitectura y documentación completa (portafolio open-source): "
    "https://github.com/KevinAndrey96/novena-navidad-didactica-ia"
)

SEO_TITLES = {
    1: "Novena de Aguinaldos Día 1 Completa con Voz y Gozos | El Verbo Eterno",
    2: "Novena de Aguinaldos Día 2 Completa con Voz y Gozos | El Sí de María",
    3: "Novena de Aguinaldos Día 3 Completa con Voz y Gozos | El Niño Jesús",
    4: "Novena de Aguinaldos Día 4 Completa con Voz y Gozos | Oración en María",
    5: "Novena de Aguinaldos Día 5 Completa con Voz y Gozos | La Espera de María",
    6: "Novena de Aguinaldos Día 6 Completa con Voz y Gozos | Camino a Belén",
    7: "Novena de Aguinaldos Día 7 Completa con Voz y Gozos | El Viaje a Belén",
    8: "Novena de Aguinaldos Día 8 Completa con Voz y Gozos | Sin Posada en Belén",
    9: "Novena de Aguinaldos Día 9 Completa con Voz y Gozos | Noche de Navidad",
}

CHURCH_LABEL_BY_DAY = {
    1: "Catedral de Sal, Zipaquirá",
    2: "Iglesia Nuestra Señora del Rosario, Villa de Leyva",
    3: "Catedral Metropolitana, Medellín",
    4: "Catedral Basílica, Santa Marta",
    5: "La Ermita, Cali",
    6: "Santuario de Las Lajas, Ipiales",
    7: "Basílica del Voto Nacional, Quito",
    8: "Catedral Metropolitana, Caracas",
    9: "Santuario de Monserrate, Bogotá",
}

CHAPTER_DISPLAY = {
    1: "Bienvenida e intención del día",
    2: "Lector al azar",
    3: "Oración para todos los días",
    4: "Consideración del Día {day}",
    5: "Oración a la Virgen y a San José",
    6: "Gozos (todos cantamos)",
    7: "Oración al Niño Jesús",
    8: "Misión del día",
    9: "Compartir y cierre",
}

FAMILY_RESPONSES = {
    "Gloria": "Como era en un principio, ahora y siempre, por los siglos de los siglos. Amén.",
    "Avemaría": "Santa María, Madre de Dios, ruega por nosotros los pecadores, ahora y en la hora de nuestra muerte. Amén.",
    "Padre Nuestro": "Danos hoy nuestro pan de cada día; perdona nuestras ofensas, como también nosotros perdonamos a los que nos ofenden; no nos dejes caer en la tentación, y líbranos del mal. Amén.",
}

MAX_LINE_CHARS = 42
MAX_CUE_CHARS = 84
MIN_CUE_S = 1.2
GAP_S = 0.04


def fmt_mmss(sec: float) -> str:
    s = max(0, int(round(sec)))
    return f"{s // 60:02d}:{s % 60:02d}"


def fmt_srt_time(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    h = ms_total // 3_600_000
    ms_total %= 3_600_000
    m = ms_total // 60_000
    ms_total %= 60_000
    s = ms_total // 1000
    ms = ms_total % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def clean_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def wrap_two_lines(text: str, max_line: int = MAX_LINE_CHARS) -> str:
    text = clean_ws(text)
    if len(text) <= max_line:
        return text
    mid = len(text) // 2
    # Choose the space closest to the midpoint that keeps both lines balanced.
    spaces = [i for i, ch in enumerate(text) if ch == " "]
    if not spaces:
        return text
    best = min(spaces, key=lambda i: abs(i - mid))
    left, right = text[:best].strip(), text[best + 1 :].strip()
    return f"{left}\n{right}"


def split_into_chunks(text: str, max_chars: int = MAX_CUE_CHARS) -> list[str]:
    text = clean_ws(text)
    if not text:
        return []
    if len(text) <= max_chars:
        return [text]

    # First break on sentence endings, then clauses if still too long.
    parts = re.split(r"(?<=[.!?…])\s+", text)
    refined: list[str] = []
    for p in parts:
        p = p.strip()
        if len(p) <= max_chars:
            refined.append(p)
        else:
            clauses = re.split(r"(?<=[,;:])\s+", p)
            refined.extend(c.strip() for c in clauses if c.strip())

    # Merge short adjacent pieces up to max_chars.
    chunks: list[str] = []
    buf = ""
    for piece in refined:
        cand = f"{buf} {piece}".strip() if buf else piece
        if len(cand) <= max_chars:
            buf = cand
        else:
            if buf:
                chunks.append(buf)
            # Hard-wrap single huge clause on word boundaries.
            while len(piece) > max_chars:
                cut = piece.rfind(" ", 0, max_chars)
                if cut < max_chars // 3:
                    cut = piece.find(" ", max_chars)
                if cut == -1:
                    break
                chunks.append(piece[:cut].strip())
                piece = piece[cut + 1 :].strip()
            buf = piece
    if buf:
        chunks.append(buf)
    return [c for c in chunks if c]


def expand_cue(start_s: float, end_s: float, text: str) -> list[dict]:
    chunks = split_into_chunks(text, MAX_CUE_CHARS)
    if not chunks:
        return []
    total_dur = max(end_s - start_s, MIN_CUE_S)
    total_chars = sum(len(c) for c in chunks)
    out: list[dict] = []
    t = start_s
    for idx, ch in enumerate(chunks):
        frac = len(ch) / total_chars if total_chars else 1.0 / len(chunks)
        dur = total_dur * frac
        c_end = end_s if idx == len(chunks) - 1 else min(end_s, t + max(dur, 0.9))
        out.append({"start": t, "end": max(c_end, t + 0.5), "text": wrap_two_lines(ch)})
        t = c_end
    return out


def build_day_srt_cues(blocks: list[dict], day: int, total_s: float) -> list[dict]:
    clips = rfd.collect_narration_clips(blocks, day)
    clip_map: dict[tuple[str, float], dict] = {}
    for c in clips:
        clip_map[(c["id"], round(c["t_abs"], 2))] = c

    raw_cues: list[dict] = []

    for b in blocks:
        for s in b["shots"]:
            sid = s["id"]
            s_start = float(s["start_s"])
            s_end = float(s["end_s"])

            # 1) Spoken narration / lector clips (exact MP3 start & duration).
            if s.get("speaker"):
                kind = "lector" if (sid in rfd.GOZO_IDS or sid in rfd.CONSIDERACION_IDS) else "narracion"
                narr_caps = [
                    cap for cap in s.get("captions", [])
                    if cap.get("kind") == kind and cap.get("text", "").strip()
                ][: 1 if sid in rfd.GOZO_IDS else None]
                multi = len(narr_caps) > 1
                for idx, cap in enumerate(narr_caps, start=1):
                    stem = f"{sid}_{idx}" if multi else sid
                    t_abs = s_start + float(cap.get("at", 0.0))
                    c = clip_map.get((stem, round(t_abs, 2)))
                    if c is None:
                        continue
                    txt = clean_ws(cap["text"])
                    if "{" in txt:
                        raise ValueError(f"Unsubstituted placeholder in day {day} {stem}: {txt}")
                    raw_cues.extend(expand_cue(c["t_abs"], c["t_abs"] + c["dur"], txt))

            # 2) Chorus lines in Block 6 estribillos (S6.04..S6.26).
            if sid in rfd.ESTRIBILLO_IDS:
                lines = [
                    (s_start + float(cap.get("at", 0.0)), clean_ws(cap["text"]))
                    for cap in s.get("captions", [])
                    if cap.get("kind") == "pantalla" and cap.get("text", "").strip()
                ]
                lines.sort(key=lambda x: x[0])
                for i, (t0, txt) in enumerate(lines):
                    t1 = lines[i + 1][0] - GAP_S if i + 1 < len(lines) else s_end - 0.1
                    if t1 > t0 + 0.3:
                        raw_cues.append({"start": t0, "end": t1, "text": wrap_two_lines(txt)})

            # 3) Family spoken response windows (Gloria / Avemaría / Padre Nuestro).
            resp_caps = [
                (s_start + float(cap.get("at", 0.0)), clean_ws(cap["text"]))
                for cap in s.get("captions", [])
                if cap.get("kind") == "familia"
                and ("responde la familia" in cap.get("text", "").lower())
            ]
            # Sort all timed markers in this shot so each response ends before the next marker.
            marker_times = sorted(
                s_start + float(cap.get("at", 0.0))
                for cap in s.get("captions", [])
                if cap.get("kind") in ("pantalla", "narracion")
            )
            for t0, ftxt in resp_caps:
                lower = ftxt.lower()
                if "como era en un principio" in lower:
                    rtxt = FAMILY_RESPONSES["Gloria"]
                elif "santa maría" in lower:
                    rtxt = FAMILY_RESPONSES["Avemaría"]
                elif "danos hoy nuestro pan" in lower:
                    rtxt = FAMILY_RESPONSES["Padre Nuestro"]
                else:
                    continue
                next_ts = [mt for mt in marker_times if mt > t0 + 0.5]
                t1 = next_ts[0] - GAP_S if next_ts else s_end - 0.1
                if t1 > t0 + 0.8:
                    raw_cues.extend(expand_cue(t0, t1, f"[Familia] {rtxt}"))

    # Sort, clamp to [0, total_s], and enforce strictly non-overlapping timestamps.
    raw_cues.sort(key=lambda c: (c["start"], c["end"]))
    final: list[dict] = []
    for c in raw_cues:
        st = max(0.0, min(c["start"], total_s - 0.1))
        en = max(st + 0.4, min(c["end"], total_s))
        if final and st < final[-1]["end"] + GAP_S:
            # Trim previous cue to avoid overlap while keeping >= 0.35 s display time.
            new_prev_end = st - GAP_S
            if new_prev_end >= final[-1]["start"] + 0.35:
                final[-1]["end"] = new_prev_end
            else:
                st = final[-1]["end"] + GAP_S
                if en <= st + 0.25:
                    continue
        final.append({"start": st, "end": en, "text": c["text"]})
    return final


def write_srt(cues: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for idx, c in enumerate(cues, start=1):
        lines.append(f"{idx}\n{fmt_srt_time(c['start'])} --> {fmt_srt_time(c['end'])}\n{c['text']}\n")
    path.write_text("\n".join(lines), encoding="utf-8")


def build_tags(day: int, day_data: dict) -> list[str]:
    church = day_data.get("church_anchor", {})
    base = [
        "novena de aguinaldos",
        f"novena dia {day}",
        f"novena de aguinaldos dia {day}",
        "novena de aguinaldos completa",
        f"novena navideña dia {day}",
        f"novena de navidad dia {day}",
        "novena con voz",
        "novena rezada",
        "novena narrada",
        "novena para rezar en familia",
        "gozos navideños",
        "ven ven ven novena",
        "oracion para todos los dias",
        "oracion al niño jesus",
        "novena colombiana",
        "novena smart tv",
        "novena 4k",
        "navidad en familia",
    ]
    city = church.get("city", "").strip()
    cname = church.get("name", "").strip()
    if city:
        base.append(city.lower())
    if cname:
        base.append(cname.lower())

    # Trim strictly under YouTube's 500-char limit (including commas).
    kept: list[str] = []
    total_len = 0
    for tag in base:
        t = tag.strip()
        if not t or t in kept:
            continue
        add = len(t) + (1 if kept else 0)
        if total_len + add > 490:
            break
        kept.append(t)
        total_len += add
    return kept


def main() -> int:
    THUMBS_DIR.mkdir(parents=True, exist_ok=True)
    SUBS_DIR.mkdir(parents=True, exist_ok=True)

    days_meta = []
    for day in range(1, 10):
        day_data = json.loads((ROOT / "days" / f"day_{day:02d}.json").read_text(encoding="utf-8"))
        values = {
            "day": str(day),
            "day_title": day_data["title"],
            "enunciado": day_data["enunciado"],
            "resumen": day_data["resumen_una_frase"],
            "enunciado_narracion": day_data["enunciado_narration_es"],
        }
        blocks = rfd.load_blocks(values, day)
        total_s = float(blocks[-1]["end_s"])

        # Copy verified 1280x720 thumbnail.
        src_thumb = ROOT / "assets" / "covers" / f"dia_{day}" / "cover_1280.jpg"
        dst_thumb = THUMBS_DIR / f"dia_{day}.jpg"
        if not src_thumb.is_file():
            raise FileNotFoundError(f"Missing thumbnail: {src_thumb}")
        shutil.copy2(src_thumb, dst_thumb)

        # Build & write synced .srt subtitles.
        cues = build_day_srt_cues(blocks, day, total_s)
        srt_path = SUBS_DIR / f"dia_{day}.srt"
        write_srt(cues, srt_path)

        # Chapters (exact match to render_full_day.write_ffmetadata).
        chapters = []
        for idx, b in enumerate(blocks):
            t = 0.0 if idx == 0 else float(b["start_s"])
            label = CHAPTER_DISPLAY.get(b["n"], b["name"]).format(day=day)
            chapters.append({"time": fmt_mmss(t), "start_s": round(t, 2), "title": label})
        chapters_txt = "\n".join(f"{c['time']} {c['title']}" for c in chapters)

        title = SEO_TITLES[day]
        church_label = CHURCH_LABEL_BY_DAY.get(day, "")
        next_line = (
            f"Mañana continúa con el Día {day + 1} en la playlist oficial."
            if day < 9
            else "¡Feliz Navidad! Que la paz de Jesús acompañe tu hogar."
        )
        description = (
            f"Reza la Novena de Aguinaldos Día {day} completa, narrada con voz familiar y gozos con letra en pantalla en 4K. "
            "Ideal para ver en Smart TV y rezar en familia cada Navidad.\n\n"
            f"{day_data['resumen_una_frase']}\n"
            f"Incluye: Señal de la Santa Cruz, La Salve, Oración para todos los días, Consideración del Día {day}, "
            "Oración a la Virgen María, Oración a San José, los 12 Gozos «Ven, ven, ven», Oración al Niño Jesús y Misión del día.\n\n"
            f"Iglesia que nos acompaña hoy: {church_label}.\n"
            f"{next_line}\n\n"
            f"Capítulos:\n{chapters_txt}\n\n"
            f"Playlist completa: {PLAYLIST_TITLE}\n\n"
            "🤖 Proyecto didáctico creado con Inteligencia Artificial (imágenes acuarela 2D, animación de video, "
            "4 voces familiares, música original y masterización 4K).\n"
            "Código, arquitectura y documentación completa (portafolio open-source): "
            "https://github.com/KevinAndrey96/novena-navidad-didactica-ia\n\n"
            "#NovenaDeAguinaldos #NovenaNavideña #GozosNavideños #NavidadEnFamilia #Colombia #InteligenciaArtificial"
        )
        tags = build_tags(day, day_data)
        pinned = (
            f"¡Gracias por rezar el Día {day} en familia! "
            "Si quieres, deja en los comentarios una intención o un agradecimiento para "
            "acompañarnos en oración. "
            + (f"Nos vemos mañana en el Día {day + 1}." if day < 9 else "¡Feliz Navidad a todas las familias!")
        )

        days_meta.append({
            "day": day,
            "title": title,
            "duration_s": round(total_s, 2),
            "duration_mmss": fmt_mmss(total_s),
            "church": church_label,
            "description": description,
            "chapters": chapters,
            "tags": tags,
            "pinned_comment": pinned,
            "visibility": "public",
            "made_for_kids": False,
            "playlist": PLAYLIST_TITLE,
            "content_id": "Audio 100% original (voces de familia + música propia); verificar en YouTube Studio que no haya reclamos antes de publicar.",
            "thumbnail": f"assets/youtube/thumbnails/dia_{day}.jpg",
            "subtitles_srt": f"assets/youtube/subtitles/dia_{day}.srt",
            "srt_cues": len(cues),
        })
        print(f"Day {day}: {fmt_mmss(total_s)} | {len(chapters)} chapters | {len(cues)} SRT cues | tags={len(','.join(tags))} chars")

    publish = {
        "made_for_kids": False,
        "visibility": "public",
        "generated_from": "scripts/build_youtube_package.py",
        "note": "No marcar Made for Kids. Público. Sin año en el título. Capítulos exactos desde los storyboards vigentes (8 bloques activos: 1, 3, 4, 5, 6, 7, 8, 9).",
        "playlist": {
            "title": PLAYLIST_TITLE,
            "description": PLAYLIST_DESC,
            "visibility": "public",
            "order": "Día 1 → Día 9",
        },
        "days": days_meta,
    }
    (OUT_DIR / "publish.json").write_text(
        json.dumps(publish, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Copy-paste upload handbook (never named README.md per D-013).
    md = [
        "# Guía de subida a YouTube / Smart TV — Novena de Aguinaldos",
        "",
        "> Generada automáticamente por `scripts/build_youtube_package.py`. Sin año en los títulos para que sea evergreen cada diciembre.",
        "",
        "## Playlist oficial",
        f"- **Título:** {PLAYLIST_TITLE}",
        f"- **Descripción:** {PLAYLIST_DESC}",
        "- **Visibilidad:** Pública · **Orden:** Día 1 → Día 9",
        "",
        "## Checklist obligatorio por video",
        "- [ ] Archivo `16:9` (1080p `output/dia_N_final.mp4` o 4K `output/youtube_4k/dia_N_4k.mp4`).",
        "- [ ] Audiencia: **No, no es contenido creado para niños** (`made_for_kids: false`).",
        "- [ ] Visibilidad: **Público**.",
        "- [ ] Subir miniatura (`assets/youtube/thumbnails/dia_N.jpg`, `1280×720`).",
        "- [ ] Subir subtítulos en español (`assets/youtube/subtitles/dia_N.srt`).",
        "- [ ] Verificar que YouTube Studio muestre **0 reclamos de Content ID**.",
        "- [ ] Agregar a la playlist **Novena de Aguinaldos** en orden (1 → 9).",
        "- [ ] Fijar el comentario sugerido.",
        "",
    ]
    for d in days_meta:
        tags_csv = ", ".join(d["tags"])
        md.extend([
            "---",
            f"## Día {d['day']} ({d['duration_mmss']} · {d['church']})",
            f"- **Miniatura:** `{d['thumbnail']}`",
            f"- **Subtítulos (CC):** `{d['subtitles_srt']}` ({d['srt_cues']} cues)",
            "",
            "**Título:**",
            "```text",
            d["title"],
            "```",
            "",
            "**Descripción:**",
            "```text",
            d["description"],
            "```",
            "",
            f"**Tags ({len(tags_csv)}/500 caracteres):**",
            "```text",
            tags_csv,
            "```",
            "",
            "**Comentario fijado sugerido:**",
            "```text",
            d["pinned_comment"],
            "```",
            "",
        ])
    (OUT_DIR / "UPLOAD_GUIDE.md").write_text("\n".join(md), encoding="utf-8")
    print(f"WROTE: {OUT_DIR / 'publish.json'} and {OUT_DIR / 'UPLOAD_GUIDE.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
