#!/usr/bin/env python3
"""Build output/preview.html: scene progress for the 9 days plus embedded players for finished days.

Local only (output/ is gitignored). Re-run any time; open the file in a browser.
"""
import html
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "preview.html"

COMMON_SCENES = [
    ("01a", "Montaje de lugares y tradiciones", "assets/common/escena_01a_intro_montage.mp4"),
    ("01b", "Del cielo a la casa y al libro", "assets/common/escena_01b_casa_libro.mp4"),
    ("01d", "Libro: intención y vela", "assets/common/escena_01d_libro_intencion.mp4"),
    ("02", "Lector al azar", "assets/common/escena_02_lector_azar.mp4"),
    ("02-mp4", "Contador Lector al azar MP4", "assets/common/lector_azar_counter.mp4"),
    ("03", "Oración para todos los días", "assets/common/escena_03_oracion.mp4"),
    ("05", "Virgen y San José", "assets/common/escena_05_virgen_jose.mp4"),
    ("06", "Gozos", "assets/common/escena_06_gozos.mp4"),
    ("07", "Niño Jesús", "assets/common/escena_07_nino.mp4"),
    ("08", "Misión del día", "assets/common/escena_08_mision.mp4"),
    ("09", "Compartir y cierre", "assets/common/escena_09_villancico.mp4"),
]
COMMON_AUDIO = [
    ("Narración bienvenida", "assets/common/narration_01_bienvenida.mp3"),
    ("Narración intención", "assets/common/narration_01_intencion.mp3"),
    ("Narración lector", "assets/common/narration_02_lector_azar.mp3"),
    ("Narración oración", "assets/common/narration_03_oracion.mp3"),
    ("Narración Virgen y San José", "assets/common/narration_05_virgen_jose.mp3"),
    ("Narración gozos", "assets/common/narration_06_gozos.mp3"),
    ("Estribillo gozos (Suno)", "assets/common/gozos_estribillo.mp3"),
    ("Narración Niño Jesús", "assets/common/narration_07_nino.mp3"),
    ("Narración misión", "assets/common/narration_08_mision.mp3"),
    ("Narración compartir", "assets/common/narration_09_compartir.mp3"),
    ("Villancico final (Suno)", "assets/common/villancico_finale.mp3"),
    ("Pista de fondo", "assets/common/music_bed.mp3"),
    ("Cama musical de recogimiento", "assets/common/bed_recogimiento.mp3"),
]
BOOK_LAYOUT = "assets/common/book/layout.json"

APPROVE_TOOLBAR = """
<style>
  .approve-btn { margin-top: 8px; padding: 6px 12px; border: 0; border-radius: 6px; background: #5a381d; color: #fff8ec; font-weight: 600; cursor: pointer; }
  figure.aprobada { border: 2px solid #1f6b2f; }
  body:not(.ver-aprobadas) figure.aprobada { display: none; }
  .toolbar { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; margin: 12px 0; }
  .toolbar button { padding: 8px 14px; border: 0; border-radius: 8px; background: #eadcc0; color: #3b2412; font-weight: 600; cursor: pointer; }
  #export-out { width: 100%; min-height: 120px; font-family: monospace; font-size: 12px; margin-top: 8px; display: none; }
</style>
<div class="toolbar">
  <strong id="contador">0 / 0 aprobadas</strong>
  <label><input type="checkbox" id="ver-aprobadas"> Mostrar aprobadas</label>
  <button type="button" id="exportar">Exportar lista de aprobadas</button>
  <button type="button" id="limpiar">Borrar todas las aprobaciones</button>
</div>
<textarea id="export-out" readonly></textarea>
"""

APPROVE_UI = """
<script>
(function () {
  var KEY = "novena_aprobadas_v1";
  var state = JSON.parse(localStorage.getItem(KEY) || "{}");
  var figs = Array.prototype.slice.call(document.querySelectorAll("figure[data-shot]"));

  function idOf(fig) { return fig.dataset.section + "/" + fig.dataset.shot; }
  function isOn(fig) {
    var id = idOf(fig);
    return id in state ? state[id] : fig.dataset.serverApproved === "1";
  }
  function refresh() {
    var ok = 0;
    figs.forEach(function (fig) {
      var on = isOn(fig);
      if (on) { ok += 1; }
      var label = fig.querySelector(".estado");
      if (label) {
        label.textContent = on ? "aprobada" : "por revisar";
        label.className = "estado " + (on ? "ok" : "pending");
      }
      var btn = fig.querySelector("button[data-approve]");
      if (btn) { btn.textContent = on ? "Quitar aprobación" : "Aprobar"; }
      fig.classList.toggle("aprobada", on);
    });
    document.getElementById("contador").textContent = ok + " / " + figs.length + " aprobadas";
  }
  function save() {
    localStorage.setItem(KEY, JSON.stringify(state));
    refresh();
  }

  document.addEventListener("click", function (e) {
    var btn = e.target.closest("button[data-approve]");
    if (!btn) { return; }
    var fig = btn.closest("figure");
    state[idOf(fig)] = !isOn(fig);
    save();
  });

  var verAprobadas = document.getElementById("ver-aprobadas");
  verAprobadas.checked = localStorage.getItem(KEY + "_ver") === "1";
  document.body.classList.toggle("ver-aprobadas", verAprobadas.checked);
  verAprobadas.addEventListener("change", function () {
    localStorage.setItem(KEY + "_ver", verAprobadas.checked ? "1" : "0");
    document.body.classList.toggle("ver-aprobadas", verAprobadas.checked);
  });

  document.getElementById("exportar").addEventListener("click", function () {
    var lista = figs.filter(isOn).map(idOf);
    var out = document.getElementById("export-out");
    out.style.display = "block";
    out.value = lista.length ? lista.join("\\n") : "(ninguna aprobada todavía)";
    out.select();
  });
  document.getElementById("limpiar").addEventListener("click", function () {
    if (!confirm("¿Borrar todas las aprobaciones guardadas en este navegador?")) { return; }
    state = {};
    save();
  });

  refresh();
})();
</script>
"""


def exists(rel: str) -> bool:
    return (ROOT / rel).is_file()


def cover_poster(day: int) -> str:
    rel = f"assets/covers/dia_{day}/cover_1280.jpg"
    if (ROOT / rel).is_file():
        return f' poster="../{rel}"'
    return ""


def badge(ok: bool) -> str:
    return '<span class="ok">listo</span>' if ok else '<span class="pending">pendiente</span>'


def scene_row(code: str, label: str, rel: str) -> str:
    return f"<tr><td>{html.escape(code)}</td><td>{html.escape(label)}</td><td><code>{html.escape(rel)}</code></td><td>{badge(exists(rel))}</td></tr>"


def book_pages_section() -> str:
    """Top section: all book pages in use, embedded from output/galeria_paginas.html (run build_book_gallery.py)."""
    if not exists("output/galeria_paginas.html"):
        return ""
    return (
        "<section><h2>Revisión de páginas con letras</h2>"
        '<p class="muted">Aquí están todas las imágenes del libro que llevan texto. '
        'Pulsa <strong>Rehacer</strong> en las que no se vean bien y luego <strong>Exportar marcadas</strong>. '
        '<a href="galeria_paginas.html" target="_blank">Abrir en pantalla completa</a>.</p>'
        '<iframe src="galeria_paginas.html" style="width:100%;height:82vh;border:1px solid #eadcc0;border-radius:8px;background:#f4efe6"></iframe>'
        "</section>"
    )


def animation_review_section() -> str:
    """Approve / redo gallery for the animated pages, embedded from output/galeria_animaciones.html."""
    if not exists("output/galeria_animaciones.html"):
        return ""
    return (
        "<section><h2>Revisión de animaciones</h2>"
        '<p class="muted">Los clips animados de las páginas, en bucle como quedarán en el video. '
        'Pulsa <strong>Aprobar</strong> o <strong>Rehacer</strong> y luego <strong>Exportar revisión</strong>. '
        '<a href="galeria_animaciones.html" target="_blank">Abrir en pantalla completa</a>.</p>'
        '<iframe src="galeria_animaciones.html" style="width:100%;height:82vh;border:1px solid #eadcc0;border-radius:8px;background:#f4efe6"></iframe>'
        "</section>"
    )


def finals_section(days: list[dict]) -> str:
    """Prominent top section linking storyboard viewers, pilot clips, and finished day MP4s."""
    links = []
    for d in days:
        sb_file = "storyboard.html" if d["day"] == 2 else f"storyboard_dia{d['day']}.html"
        if exists(f"output/{sb_file}"):
            links.append(f'<a class="btn" href="{sb_file}">▶ Storyboard Día {d["day"]}</a>')
    if exists("output/piloto_bloque1_dia2.mp4"):
        links.append('<a class="btn alt" href="piloto_bloque1_dia2.mp4">🎬 Piloto Bloque 1 · Día 2 (MP4)</a>')
    if exists("assets/common/lector_azar_counter.mp4"):
        links.append('<a class="btn alt" href="../assets/common/lector_azar_counter.mp4">🎲 Contador Lector al azar (MP4)</a>')

    players = []
    for d in days:
        mp4 = f"dia_{d['day']}_final.mp4"
        if exists(f"output/{mp4}"):
            players.append(
                f'<div class="final-card">'
                f'<h3>Día {d["day"]}: {html.escape(d["title"])} '
                f'<a class="btn" href="{mp4}">⬇ Abrir / descargar MP4</a></h3>'
                f'<video controls preload="metadata"{cover_poster(d["day"])} src="{mp4}"></video>'
                f'</div>'
            )
    if not players:
        players.append('<p class="muted">Todavía no hay videos finales generados.</p>')
    return (
        "<section><h2>Videos finales y accesos rápidos</h2>"
        f'<div class="links">{"".join(links)}</div>'
        f'{"".join(players)}'
        "</section>"
    )


def day_section(day: int, title: str) -> str:
    rel_day = f"assets/dia_{day}"
    final_name = f"dia_{day}_final.mp4"
    final = f"output/{final_name}"
    sb_file = "storyboard.html" if day == 2 else f"storyboard_dia{day}.html"
    sb_link = f' · <a href="{sb_file}">▶ Ver storyboard Día {day}</a>' if exists(f"output/{sb_file}") else ""
    day_scenes = [
        ("01c", "Libro del día", f"{rel_day}/escena_01c_libro_dia.mp4"),
        ("04", "Consideración", f"{rel_day}/escena_04_consideracion.mp4"),
        ("cierre", "Narración del cierre", f"{rel_day}/narration_09_cierre.mp3"),
        ("enunciado", "Narración del enunciado", f"{rel_day}/narration_01_enunciado.mp3"),
    ]
    rows = "".join(scene_row(*s) for s in day_scenes)
    if exists(final):
        player = (
            f'<p><a class="btn" href="{final_name}">Abrir / descargar MP4</a>{sb_link}</p>'
            f'<video controls preload="metadata"{cover_poster(day)} src="{final_name}"></video>'
        )
    else:
        player = f'<p class="muted">Video final todavía no generado.{sb_link}</p>'
    return f"""
<section>
  <h2>Día {day}: {html.escape(title)}</h2>
  {player}
  <table>
    <thead><tr><th>Escena</th><th>Qué es</th><th>Archivo</th><th>Estado</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</section>"""


PRAYERS = [
    ("La Salve", "s3/S3-00b_salve.png"),
    ("Gracias por el mejor regalo", "s3/S3-04.png"),
    ("Oración para todos los días · Benignísimo Dios", "s3/S3-03.png"),
    ("Oración para todos los días · continuación", "s3/S3-05.png"),
    ("Gloria (bloque 3)", "s3/S3-03_gloria.png"),
    ("Oración a la Virgen · Soberana María", "s5/S5-01.png"),
    ("Avemaría", "s5/S5-04_avemaria.png"),
    ("Oración a San José", "s5/S5-02_sanjose.png"),
    ("Padre Nuestro", "s5/S5-02_padrenuestro.png"),
    ("Gloria (bloque 5)", "s5/S5-02_gloria.png"),
    ("Oración al Niño Jesús · página 1", "s7/S7-02_p1.png"),
    ("Oración al Niño Jesús · página 2", "s7/S7-02_p2.png"),
    ("Gloria (bloque 7)", "s7/S3-05_gloria.png"),
]
PRAYERS_DIR = "assets/storyboard_text_hd"

PRAYERS_UI = """
<style>
  .prayer-card { background: #fffaf0; border: 1px solid #eadcc0; border-radius: 10px; padding: 12px; margin: 16px 0; }
  .prayer-card.marcada { border: 2px solid #9b3822; }
  .prayer-card img { width: 100%; max-width: 1100px; display: block; border-radius: 6px; }
  .prayer-card h3 { margin: 0 0 8px; }
  .prayer-card button { margin-top: 8px; padding: 6px 12px; border: 0; border-radius: 6px; background: #5a381d; color: #fff8ec; font-weight: 600; cursor: pointer; }
  .prayer-card input[type=text] { display: block; width: 100%; max-width: 1100px; box-sizing: border-box; margin-top: 8px; padding: 6px 8px; border: 1px solid #eadcc0; border-radius: 6px; }
  .prayer-card details { margin-top: 10px; }
  .prayer-card summary { cursor: pointer; font-weight: 600; }
  .versions { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 12px; margin-top: 10px; }
  .versions figure { margin: 0; padding: 6px; }
  .versions figure.actual { outline: 2px solid #1f6b2f; }
  .prayers-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; margin: 12px 0; }
  .prayers-bar button { padding: 8px 14px; border: 0; border-radius: 8px; background: #eadcc0; color: #3b2412; font-weight: 600; cursor: pointer; }
  #prayers-out { display: none; width: 100%; min-height: 120px; font-family: monospace; font-size: 12px; }
</style>
<div class="prayers-bar">
  <strong id="prayers-count">0 marcadas para corregir</strong>
  <button type="button" id="prayers-export">Exportar marcadas</button>
  <button type="button" id="prayers-clear">Borrar marcas</button>
</div>
<textarea id="prayers-out" readonly></textarea>
"""

PRAYERS_SCRIPT = """
<script>
(function () {
  var KEY = "novena_oraciones_v1";
  var state = JSON.parse(localStorage.getItem(KEY) || "{}");
  var cards = Array.prototype.slice.call(document.querySelectorAll(".prayer-card[data-src]"));

  function entry(src) {
    var cur = state[src];
    if (!cur || typeof cur !== "object") { cur = { on: false, note: "" }; }
    return cur;
  }
  function save() { localStorage.setItem(KEY, JSON.stringify(state)); }
  function refresh() {
    var n = 0;
    cards.forEach(function (card) {
      var cur = entry(card.dataset.src);
      if (cur.on) { n += 1; }
      card.classList.toggle("marcada", cur.on);
      card.querySelector("button[data-mark]").textContent = cur.on ? "Quitar marca" : "Marcar para corregir";
      var note = card.querySelector("input[data-note]");
      if (note.value !== cur.note) { note.value = cur.note; }
    });
    document.getElementById("prayers-count").textContent = n + " marcadas para corregir";
  }
  document.addEventListener("click", function (e) {
    var btn = e.target.closest("button[data-mark]");
    if (!btn) { return; }
    var src = btn.closest(".prayer-card").dataset.src;
    var cur = entry(src);
    cur.on = !cur.on;
    state[src] = cur;
    save();
    refresh();
  });
  document.addEventListener("input", function (e) {
    var note = e.target.closest("input[data-note]");
    if (!note) { return; }
    var src = note.closest(".prayer-card").dataset.src;
    var cur = entry(src);
    cur.note = note.value;
    state[src] = cur;
    save();
  });
  document.getElementById("prayers-export").addEventListener("click", function () {
    var lines = cards.filter(function (c) { return entry(c.dataset.src).on; }).map(function (c) {
      var cur = entry(c.dataset.src);
      return cur.note ? c.dataset.src + " | " + cur.note : c.dataset.src;
    });
    var out = document.getElementById("prayers-out");
    out.style.display = "block";
    out.value = lines.length ? lines.join("\\n") : "(ninguna marcada)";
    out.select();
  });
  document.getElementById("prayers-clear").addEventListener("click", function () {
    if (!confirm("¿Borrar todas las marcas de oraciones guardadas en este navegador?")) { return; }
    state = {};
    save();
    refresh();
  });
  refresh();
})();
</script>
"""


def stamp(path: Path) -> str:
    return datetime.fromtimestamp(path.stat().st_mtime).strftime("%d/%m %H:%M")


def prayers_section() -> str:
    """Every prayer page (Salve, Avemaría, San José, Gloria...) with its older versions, for corrections."""
    cards = []
    for label, rel in PRAYERS:
        current = ROOT / PRAYERS_DIR / rel
        if not current.is_file():
            continue
        folder = current.parent
        versions = sorted(folder.glob(f"{current.stem}_v*_bak.png"), key=lambda p: p.stat().st_mtime, reverse=True)
        src = f"{PRAYERS_DIR}/{rel}"
        thumbs = "".join(
            f'<figure><a href="../{PRAYERS_DIR}/{rel.rsplit("/", 1)[0]}/{v.name}" target="_blank">'
            f'<img loading="lazy" src="../{PRAYERS_DIR}/{rel.rsplit("/", 1)[0]}/{v.name}" alt="{html.escape(v.name)}"></a>'
            f'<figcaption><code>{html.escape(v.name)}</code><br>{stamp(v)}</figcaption></figure>'
            for v in versions
        )
        older = (
            f'<details><summary>Versiones anteriores ({len(versions)})</summary><div class="versions">{thumbs}</div></details>'
            if versions else '<p class="muted">Sin versiones anteriores.</p>'
        )
        cards.append(
            f'<div class="prayer-card" data-src="{html.escape(src)}">'
            f'<h3>{html.escape(label)}</h3>'
            f'<a href="../{src}" target="_blank"><img loading="lazy" src="../{src}" alt="{html.escape(label)}"></a>'
            f'<p class="muted"><code>{html.escape(rel)}</code> · actual: {stamp(current)}</p>'
            f'<button type="button" data-mark>Marcar para corregir</button>'
            f'<input type="text" data-note placeholder="Qué hay que corregir, o qué versión prefieres (opcional)">'
            f"{older}</div>"
        )
    if not cards:
        return ""
    return (
        '<section id="oraciones"><h2>Oraciones (Salve, Virgen, San José, Gloria…)</h2>'
        '<p class="muted">Todas las páginas de oraciones con su versión actual. Abre «Versiones anteriores» para ver las anteriores; '
        'si prefieres una, dime el nombre del archivo (por ejemplo <code>S3-00b_salve_v1_bak.png</code>). '
        'También puedes marcar las que haya que corregir y exportar la lista.</p>'
        + PRAYERS_UI
        + "".join(cards)
        + PRAYERS_SCRIPT
        + "</section>"
    )


ANIMATION_DIRS = [
    ("assets/storyboard_video/covers", "Portadas de los 9 días (libro que se abre)"),
    ("assets/storyboard_video/s6", "Gozos (12)"),
    ("assets/common/churches", "Iglesias ancla (9)"),
    ("assets/storyboard_video/s1", "Bloque 1 · planos animados"),
    ("assets/storyboard_video/s7", "Bloque 7 · planos animados"),
]


def animations_section() -> str:
    """Every animated clip (Flow / Gemini), so they can be reviewed without opening each day's viewer."""
    blocks = []
    for rel_dir, label in ANIMATION_DIRS:
        folder = ROOT / rel_dir
        clips = sorted(p for p in folder.glob("*.mp4") if "bak" not in p.name) if folder.is_dir() else []
        if not clips:
            continue
        cards = "".join(
            f'<figure><video controls preload="none" src="../{html.escape(p.relative_to(ROOT).as_posix())}"></video>'
            f'<figcaption><code>{html.escape(p.name)}</code></figcaption></figure>'
            for p in clips
        )
        blocks.append(f"<h3>{html.escape(label)} · {len(clips)}</h3><div class=\"grid\">{cards}</div>")
    if not blocks:
        return ""
    return (
        "<section><h2>Animaciones (clips)</h2>"
        '<p class="muted">Clips animados en Flow y Gemini. Los videos finales de cada día ya los incluyen; aquí se revisan por separado.</p>'
        + "".join(blocks)
        + "</section>"
    )


def storyboard_section(days: list[dict]) -> str:
    """Grid of storyboard stills for every section that has a prompts.json."""
    sb_links = []
    for d in days:
        sb_file = "storyboard.html" if d["day"] == 2 else f"storyboard_dia{d['day']}.html"
        if exists(f"output/{sb_file}"):
            sb_links.append(f'<a href="{sb_file}">▶ Día {d["day"]}</a>')
    sb_links_html = " · ".join(sb_links) if sb_links else "ninguno todavía"
    blocks = []
    for prompts in sorted((ROOT / "assets" / "storyboard").glob("*/prompts.json")):
        data = json.loads(prompts.read_text(encoding="utf-8"))
        folder = prompts.parent
        status_file = folder / "status.json"
        status = json.loads(status_file.read_text(encoding="utf-8")) if status_file.is_file() else {}
        cards = []
        done = 0
        for shot in data["shots"]:
            rel = f"assets/storyboard/{folder.name}/{shot['id']}.png"
            state = status.get(shot["id"], "")
            server_ok = "1" if state == "approved" else "0"
            if exists(rel):
                done += 1
                label, cls = "por revisar", "pending"
                img = f'<img src="../{html.escape(rel)}" alt="{html.escape(shot["id"])}">'
                button = '<button type="button" class="approve-btn" data-approve>Aprobar</button>'
            else:
                label, cls = "pendiente", "muted"
                img = '<div class="ph">sin generar</div>'
                button = ""
            cards.append(
                f'<figure data-section="{html.escape(data["section"])}" data-shot="{html.escape(shot["id"])}" data-server-approved="{server_ok}">'
                f'{img}<figcaption><strong>{html.escape(shot["id"])}</strong> · {html.escape(shot.get("time", ""))}'
                f' · <span class="estado {cls}">{label}</span><br>{html.escape(shot["title"])}</figcaption>{button}</figure>'
            )
        blocks.append(
            f'<h3>Sección {html.escape(data["section"])} · {done}/{len(data["shots"])} imágenes</h3>'
            f'<div class="grid">{"".join(cards)}</div>'
        )
    if not blocks:
        return ""
    return (
        "<section><h2>Storyboard visual (imágenes sin animar)</h2>"
        f'<p class="muted">Accesos interactivos completos: {sb_links_html} (9 bloques, con subtítulos y pantalla completa).</p>'
        + APPROVE_TOOLBAR
        + "".join(blocks)
        + APPROVE_UI
        + "</section>"
    )


def main() -> int:
    sb = json.loads((ROOT / "storyboard.json").read_text(encoding="utf-8"))
    style = sb["project"]["visual_style"]
    days = json.loads((ROOT / "storyboard.json").read_text(encoding="utf-8"))["days_index"]

    common_rows = "".join(scene_row(*s) for s in COMMON_SCENES)
    audio_rows = "".join(
        f"<tr><td>{html.escape(label)}</td><td><code>{html.escape(rel)}</code></td><td>{badge(exists(rel))}</td></tr>"
        for label, rel in COMMON_AUDIO
    )
    day_html = "".join(day_section(d["day"], d["title"]) for d in days)
    finals_html = finals_section(days)
    book_pages_html = book_pages_section()
    animation_review_html = animation_review_section()
    done_days = sum(1 for d in days if exists(f"output/dia_{d['day']}_final.mp4"))
    common_done = sum(1 for _, _, rel in COMMON_SCENES if exists(rel))

    page = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Novena de Aguinaldos · progreso</title>
<style>
  body {{ font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; margin: 32px; color: #2b1d12; background: #fbf5e9; }}
  h1 {{ margin: 0 0 4px; }}
  h2 {{ margin-top: 40px; border-bottom: 2px solid #d9c49a; padding-bottom: 6px; }}
  .muted {{ color: #7a6a55; }}
  .summary {{ margin: 12px 0 24px; font-size: 18px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 14px; background: #fffaf0; }}
  th, td {{ text-align: left; padding: 6px 10px; border-bottom: 1px solid #eadcc0; }}
  th {{ background: #f2e6cc; }}
  code {{ font-size: 12px; color: #5a4632; }}
  .ok {{ color: #1f6b2f; font-weight: 600; }}
  .pending {{ color: #9a6a00; font-weight: 600; }}
  video {{ width: 100%; max-width: 1280px; background: #000; border-radius: 8px; margin: 8px 0; }}
  .style {{ background: #fffaf0; border: 1px solid #eadcc0; padding: 12px 16px; border-radius: 8px; font-size: 14px; }}
  .style code {{ white-space: pre-wrap; display: block; margin-top: 6px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 16px; }}
  figure {{ margin: 0; background: #fffaf0; border: 1px solid #eadcc0; border-radius: 8px; padding: 8px; font-size: 14px; }}
  figure img, .ph {{ width: 100%; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 4px; background: #e9dcc0; display: flex; align-items: center; justify-content: center; color: #7a6a55; }}
  figcaption {{ margin-top: 6px; }}
  .links {{ display: flex; flex-wrap: wrap; gap: 10px; margin: 12px 0 20px; }}
  .btn {{ display: inline-block; padding: 8px 14px; border-radius: 8px; background: #5a381d; color: #fff8ec; text-decoration: none; font-weight: 600; font-size: 14px; }}
  .btn.alt {{ background: #eadcc0; color: #3b2412; }}
  .btn:hover {{ opacity: 0.9; }}
  .final-card {{ background: #fffaf0; border: 1px solid #d9c49a; border-radius: 10px; padding: 14px 18px; margin: 14px 0; }}
  .final-card h3 {{ margin: 0 0 8px; display: flex; flex-wrap: wrap; align-items: center; gap: 12px; }}
</style>
</head>
<body>
<h1>Novena de Aguinaldos</h1>
<p class="muted">Página de progreso local. Se regenera con <code>scripts/build_preview.py</code>.</p>
<p class="summary">Escenas comunes listas: <strong>{common_done}/{len(COMMON_SCENES)}</strong> · Días con video final: <strong>{done_days}/9</strong></p>

{animation_review_html}

{book_pages_html}

{prayers_section()}

{finals_html}

{animations_section()}

{storyboard_section(days)}

<section>
  <h2>Estilo visual</h2>
  <div class="style">
    <strong>Imagen (Nano Banana)</strong>
    <code>{html.escape(style.get("prompt_imagen", ""))}</code>
    <strong>Video (Omni Flash)</strong>
    <code>{html.escape(style.get("prompt_video", ""))}</code>
    <p class="muted">Documentado en docs/design/VISUAL_STYLE.md</p>
  </div>
</section>

<section>
  <h2>Bloques comunes (se generan una vez)</h2>
  <table>
    <thead><tr><th>Escena</th><th>Qué es</th><th>Archivo</th><th>Estado</th></tr></thead>
    <tbody>{common_rows}</tbody>
  </table>
  <p class="muted">Bloque 4 (consideración) y 1c (libro del día) son por día.</p>
</section>

<section>
  <h2>Audio común</h2>
  <table>
    <thead><tr><th>Pista</th><th>Archivo</th><th>Estado</th></tr></thead>
    <tbody>{audio_rows}</tbody>
  </table>
</section>

{day_html}
</body>
</html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"preview: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
