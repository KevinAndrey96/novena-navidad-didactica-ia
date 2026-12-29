#!/usr/bin/env python3
"""Gallery of every book page image in use, for manual review (output/ is gitignored).

Labels come from the real mapping in build_storyboard_view.py and from the libro titles in story.json.
Usage: .venv/bin/python scripts/build_book_gallery.py, then rebuild preview with build_preview.py.
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_storyboard_view as bsv  # noqa: E402

OUT = ROOT / "output" / "galeria_paginas.html"
HD = "storyboard_text_hd"

DAY_TITLES = {
    1: "El Verbo eterno decide hacerse hombre", 2: "El sí de María", 3: "El Niño Jesús: alma y cuerpo",
    4: "El Niño Jesús ora en el seno de María", 5: "La espera de María", 6: "El censo: por qué Belén",
    7: "El viaje a Belén", 8: "Sin posada en Belén", 9: "La noche de Navidad",
}
DAY_SHOTS = [("S1-06", "Título del día"), ("S4.02", "Consideración · página 1"), ("S4.04", "Consideración · página 2"),
             ("S4.05", "Consideración · página 3"), ("S4.07", "Para reflexionar"), ("S8.03", "Misiones del día")]
# Day 2 has no dia_2 folder: it uses the common pages.
DAY2 = {"S1-06": f"{HD}/s1/S1-06.png", "S4.02": f"{HD}/s4/S4-02_p1.png", "S4.04": f"{HD}/s4/S4-04_p1.png",
        "S4.05": f"{HD}/s4/S4-03_p1.png", "S4.07": "dia_2/book_pages_hd/D2-S4-07.png", "S8.03": f"{HD}/s8/S8-02.png"}
EXTRA_COMMON = ["s3/S3-03_gloria.png", "s7/S7-02_p1.png", "s7/S7-02_p2.png", "s7/S3-05_gloria.png"]


def libro_title(sec: str, shot_id: str) -> str:
    story = json.loads((ROOT / "assets" / "storyboard" / sec / "story.json").read_text(encoding="utf-8"))
    shot = next((s for s in story["shots"] if s["id"] == shot_id), None)
    if not shot:
        return ""
    for cap in shot["captions"]:
        if cap["kind"] == "libro" and cap.get("title"):
            return cap["title"].replace("{day}", "N")
    return ""


def fig(src: str, label: str) -> str:
    path = ROOT / "assets" / src
    if not path.is_file():
        return f'<figure class="missing"><div>Falta: {html.escape(src)}</div><figcaption>{html.escape(label)}</figcaption></figure>'
    return (
        f'<figure data-src="{html.escape(src)}">'
        f'<a href="../assets/{src}" target="_blank"><img loading="lazy" src="../assets/{src}" alt="{html.escape(label)}"></a>'
        f'<figcaption><b>{html.escape(label)}</b><br><code>{html.escape(src)}</code></figcaption>'
        f'<button type="button" data-approve>Aprobar</button>'
        f'<button type="button" data-redo>Rehacer</button>'
        f'<input type="text" data-note placeholder="Qué hay que corregir (opcional)">'
        f"</figure>"
    )


REVIEW_BAR = """
<div class="toolbar">
  <strong id="contador">0 marcadas para rehacer</strong>
  <strong id="aprobadas">0 aprobadas (ocultas)</strong>
  <label><input type="checkbox" id="ver-aprobadas"> Mostrar aprobadas</label>
  <button type="button" id="exportar">Exportar marcadas</button>
  <button type="button" id="limpiar">Borrar marcas</button>
</div>
<textarea id="export-out" readonly></textarea>
"""

REVIEW_SCRIPT = """
<script>
(function () {
  var KEY = "novena_rehacer_letras_v1";
  var state = JSON.parse(localStorage.getItem(KEY) || "{}");
  var OK_KEY = "novena_galeria_aprobadas_v1";
  var approved = JSON.parse(localStorage.getItem(OK_KEY) || "{}");
  var figs = Array.prototype.slice.call(document.querySelectorAll("figure[data-src]"));

  function entry(src) {
    var cur = state[src];
    if (!cur || typeof cur !== "object") { cur = { on: false, note: "" }; }
    return cur;
  }
  function save() { localStorage.setItem(KEY, JSON.stringify(state)); }
  function saveApproved() { localStorage.setItem(OK_KEY, JSON.stringify(approved)); }
  function refresh() {
    var n = 0;
    var ok = 0;
    figs.forEach(function (fig) {
      var cur = entry(fig.dataset.src);
      var isOk = !!approved[fig.dataset.src];
      if (isOk) { ok += 1; }
      fig.classList.toggle("aprobada", isOk);
      var okBtn = fig.querySelector("button[data-approve]");
      if (okBtn) { okBtn.textContent = isOk ? "Quitar aprobación" : "Aprobar"; }
      if (cur.on) { n += 1; }
      fig.classList.toggle("marcada", cur.on);
      var btn = fig.querySelector("button[data-redo]");
      if (btn) { btn.textContent = cur.on ? "Quitar marca" : "Rehacer"; }
      var note = fig.querySelector("input[data-note]");
      if (note && note.value !== cur.note) { note.value = cur.note; }
    });
    document.getElementById("contador").textContent = n + " marcadas para rehacer";
    document.getElementById("aprobadas").textContent = ok + " aprobadas (ocultas)";
    Array.prototype.forEach.call(document.querySelectorAll("section"), function (sec) {
      var visible = sec.querySelectorAll("figure:not(.aprobada)").length > 0 || verAprobadas.checked;
      sec.classList.toggle("vacia", !visible);
      var link = document.querySelector('nav a[href="#' + sec.id + '"]');
      if (link) { link.classList.toggle("vacia", !visible); }
    });
  }

  var verAprobadas = document.getElementById("ver-aprobadas");
  verAprobadas.checked = localStorage.getItem(OK_KEY + "_ver") === "1";
  document.body.classList.toggle("ver-aprobadas", verAprobadas.checked);
  verAprobadas.addEventListener("change", function () {
    localStorage.setItem(OK_KEY + "_ver", verAprobadas.checked ? "1" : "0");
    document.body.classList.toggle("ver-aprobadas", verAprobadas.checked);
    refresh();
  });

  document.addEventListener("click", function (e) {
    var okBtn = e.target.closest("button[data-approve]");
    if (okBtn) {
      var okSrc = okBtn.closest("figure").dataset.src;
      if (approved[okSrc]) { delete approved[okSrc]; } else {
        approved[okSrc] = true;
        var mark = entry(okSrc);
        mark.on = false;
        state[okSrc] = mark;
        save();
      }
      saveApproved();
      refresh();
      return;
    }
    var btn = e.target.closest("button[data-redo]");
    if (!btn) { return; }
    var src = btn.closest("figure").dataset.src;
    var cur = entry(src);
    cur.on = !cur.on;
    state[src] = cur;
    save();
    refresh();
  });
  document.addEventListener("input", function (e) {
    var note = e.target.closest("input[data-note]");
    if (!note) { return; }
    var src = note.closest("figure").dataset.src;
    var cur = entry(src);
    cur.note = note.value;
    state[src] = cur;
    save();
  });
  document.getElementById("exportar").addEventListener("click", function () {
    var lines = figs.filter(function (fig) { return entry(fig.dataset.src).on; }).map(function (fig) {
      var cur = entry(fig.dataset.src);
      return cur.note ? fig.dataset.src + " | " + cur.note : fig.dataset.src;
    });
    var out = document.getElementById("export-out");
    out.style.display = "block";
    out.value = lines.length ? lines.join("\\n") : "(ninguna marcada)";
    out.select();
  });
  document.getElementById("limpiar").addEventListener("click", function () {
    if (!confirm("¿Borrar todas las marcas de rehacer guardadas en este navegador?")) { return; }
    state = {};
    save();
    refresh();
  });
  refresh();
})();
</script>
"""


def section(title: str, note: str, items: list[str], sid: str) -> str:
    return (f'<section id="{sid}"><h2>{html.escape(title)}</h2><p class="note">{html.escape(note)}</p>'
            f'<div class="grid">{"".join(items)}</div></section>')


def main() -> None:
    parts, used = [], set()
    for d in range(1, 10):
        items = []
        for shot, label in DAY_SHOTS:
            src = DAY2[shot] if d == 2 else f"dia_{d}/book_pages_hd/D{d}-{shot.replace('.', '-').replace('S8-03', 'S8-02')}.png"
            used.add(src)
            items.append(fig(src, label))
        where = "Páginas comunes (assets/storyboard_text_hd)" if d == 2 else "Páginas propias del día (assets/dia_N/book_pages_hd)"
        parts.append(section(f"Día {d} · {DAY_TITLES[d]}", where, items, f"d{d}"))

    common = []
    for shot_id, rel in sorted(bsv.NATIVE_TEXT_BY_SHOT.items()):
        if shot_id.startswith(("S6.", "S4.")) or shot_id == "S1-06":
            continue
        src = f"{HD}/{rel}"
        if src in used:
            continue
        used.add(src)
        common.append(fig(src, f"{shot_id} · {libro_title(rel.split('/')[0], shot_id) or 'página'}"))
    for extra in EXTRA_COMMON:
        src = f"{HD}/{extra}"
        if src not in used:
            used.add(src)
            common.append(fig(src, f"Página · {extra}"))
    parts.append(section("Páginas comunes en uso", "Oraciones, Gloria, Avemaría, Padre Nuestro, Salve y oración del Niño Jesús.", common, "comunes"))

    gozos = []
    for n in range(1, 13):
        src = f"{HD}/s6/S6-{n:02d}.png"
        used.add(src)
        gozos.append(fig(src, f"Gozo {n}"))
    parts.append(section("Gozos (12)", "Uno por lectura, bloque 6.", gozos, "gozos"))

    unused = []
    for path in sorted((ROOT / "assets" / HD).rglob("*.png")):
        rel = path.relative_to(ROOT / "assets").as_posix()
        if "_bak" in path.name or "_old" in path.name or rel in used:
            continue
        unused.append(fig(rel, "No usado por el visor: revisar si se borra"))
    parts.append(section("Sin uso en el video", "Archivos de texto del libro que el visor no usa (no están en el mapa de páginas ni en los días). Revisar antes de borrar.", unused, "sin-uso"))

    nav = "".join(f'<a href="#d{d}">Día {d}</a>' for d in range(1, 10))
    nav += '<a href="#comunes">Comunes</a><a href="#gozos">Gozos</a><a href="#sin-uso">Sin uso</a>'
    doc = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>Galería de páginas del libro</title>
<style>
body{{font-family:system-ui,sans-serif;margin:24px;background:#f4efe6;color:#2a1d12}}
h1{{margin:0 0 4px}} h2{{border-bottom:2px solid #9b3822;padding-bottom:4px;margin-top:40px}}
.note{{color:#6b5443;margin:4px 0 12px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(480px,1fr));gap:18px}}
figure{{margin:0;background:#fff;padding:10px;border-radius:8px;box-shadow:0 1px 4px #0002}}
figure.marcada{{outline:3px solid #9b3822}}
figure img{{width:100%;height:auto;display:block;border-radius:4px}}
figcaption{{font-size:14px;margin-top:6px}} code{{font-size:12px;color:#6b5443}}
figure button{{margin-top:8px;padding:6px 12px;border:0;border-radius:6px;background:#5a381d;color:#fff8ec;font-weight:600;cursor:pointer}}
figure input{{display:block;width:100%;margin-top:6px;box-sizing:border-box;padding:6px 8px;border:1px solid #eadcc0;border-radius:6px}}
.missing{{color:#a00;min-height:120px}}
figure.aprobada{{outline:3px solid #1f6b2f}}
body:not(.ver-aprobadas) figure.aprobada{{display:none}}
section.vacia,nav a.vacia{{display:none}}
figure button[data-approve]{{background:#1f6b2f;margin-right:8px}}
.toolbar label{{font-weight:600}}
nav{{position:sticky;top:0;background:#f4efe6;padding:8px 0;z-index:2}} nav a{{margin-right:12px}}
.toolbar{{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:8px 0 16px}}
.toolbar button{{padding:8px 14px;border:0;border-radius:8px;background:#eadcc0;color:#3b2412;font-weight:600;cursor:pointer}}
#export-out{{width:100%;min-height:140px;font-family:monospace;font-size:12px;display:none}}
</style></head><body>
<h1>Páginas con letras</h1>
<p>Estas son las imágenes del libro que llevan texto. Si una no se ve bien o no te sirve, pulsa <b>Rehacer</b>; si está bien, pulsa <b>Aprobar</b> y desaparece de la lista (se pueden ver de nuevo con «Mostrar aprobadas»). Al final pulsa <b>Exportar marcadas</b> y pega la lista en el chat.</p>
<nav>{nav}</nav>
""" + REVIEW_BAR + f"""
{"".join(parts)}
""" + REVIEW_SCRIPT + """
</body></html>"""
    OUT.write_text(doc, encoding="utf-8")
    print(OUT, "| images:", doc.count("<img "), "| missing:", doc.count("Falta:"))


if __name__ == "__main__":
    main()
