#!/usr/bin/env python3
"""Review gallery of the animated pages: output/galeria_animaciones.html (embedded in output/preview.html).

Every clip that exists in assets/storyboard_video/pages/ gets a looping player with Aprobar / Rehacer, a note and a loop
selector (ping-pong or crossfade). Marks live in the browser (localStorage). "Exportar revisión" prints text to paste in
the chat; `animation_manifest.py apply` turns it into manifest changes (approved, loop, notes).

Usage: .venv/bin/python scripts/build_animation_gallery.py, then scripts/build_preview.py.
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "assets" / "animation_manifest.json"
PAGES = ROOT / "assets" / "storyboard_video" / "pages"
OUT = ROOT / "output" / "galeria_animaciones.html"
GOZO_DIR = ROOT / "assets" / "storyboard_video" / "s6"
GOZO_REVIEW = ROOT / "assets" / "gozo_review.json"
GROUPS = {"A": "Comunes a los 9 días", "B": "Consideración del día", "C": "Misión y cierre"}
ENGINES = {"gemini": "Gemini gratis (720p, 10 s)", "flow720": "Flow 720p", "flow360": "Flow 360p"}

STYLE = """
body{font-family:system-ui,sans-serif;margin:24px;background:#f4efe6;color:#2a1d12}
h1{margin:0 0 4px} h2{border-bottom:2px solid #9b3822;padding-bottom:4px;margin-top:36px}
.note{color:#6b5443;margin:4px 0 12px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(520px,1fr));gap:18px}
figure{margin:0;background:#fff;padding:10px;border-radius:8px;box-shadow:0 1px 4px #0002}
figure.marcada{outline:3px solid #9b3822} figure.aprobada{outline:3px solid #1f6b2f}
body:not(.ver-aprobadas) figure.aprobada{display:none}
section.vacia,nav a.vacia{display:none}
video{width:100%;height:auto;display:block;border-radius:4px;background:#000}
figcaption{font-size:14px;margin-top:6px} code{font-size:12px;color:#6b5443}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:8px}
button{padding:6px 12px;border:0;border-radius:6px;background:#5a381d;color:#fff8ec;font-weight:600;cursor:pointer}
button[data-approve]{background:#1f6b2f}
select,input[type=text]{padding:6px 8px;border:1px solid #eadcc0;border-radius:6px;box-sizing:border-box}
input[type=text]{width:100%;margin-top:6px}
.toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:8px 0 16px}
.toolbar button{background:#eadcc0;color:#3b2412}
nav{position:sticky;top:0;background:#f4efe6;padding:8px 0;z-index:2} nav a{margin-right:12px}
#export-out{width:100%;min-height:150px;font-family:monospace;font-size:12px;display:none}
.tag{display:inline-block;padding:1px 8px;border-radius:10px;background:#eadcc0;font-size:12px;margin-right:4px}
"""

SCRIPT = """
<script>
(function () {
  var KEY = "novena_anim_review_v1", OK = "novena_anim_ok_v1";
  var state = JSON.parse(localStorage.getItem(KEY) || "{}");
  var approved = JSON.parse(localStorage.getItem(OK) || "{}");
  var figs = Array.prototype.slice.call(document.querySelectorAll("figure[data-id]"));
  figs.forEach(function (f) {
    if (f.dataset.serverApproved === "1" && !(f.dataset.id in approved)) { approved[f.dataset.id] = true; }
  });
  function entry(id) { var c = state[id]; if (!c || typeof c !== "object") { c = {redo: false, note: "", loop: ""}; } return c; }
  function save() { localStorage.setItem(KEY, JSON.stringify(state)); localStorage.setItem(OK, JSON.stringify(approved)); }
  function refresh() {
    var redo = 0, ok = 0;
    figs.forEach(function (f) {
      var c = entry(f.dataset.id), isOk = !!approved[f.dataset.id];
      f.classList.toggle("aprobada", isOk); f.classList.toggle("marcada", c.redo);
      if (isOk) { ok++; } if (c.redo) { redo++; }
      f.querySelector("[data-approve]").textContent = isOk ? "Quitar aprobación" : "Aprobar";
      f.querySelector("[data-redo]").textContent = c.redo ? "Quitar marca" : "Rehacer";
      var note = f.querySelector("[data-note]"); if (note.value !== c.note) { note.value = c.note; }
      f.querySelector("[data-loop]").value = c.loop || f.dataset.loop;
    });
    document.getElementById("contador").textContent = ok + " aprobadas (ocultas) · " + redo + " para rehacer";
    var ver = document.getElementById("ver").checked;
    Array.prototype.forEach.call(document.querySelectorAll("section"), function (sec) {
      var visible = sec.querySelectorAll("figure:not(.aprobada)").length > 0 || ver;
      sec.classList.toggle("vacia", !visible);
      var link = document.querySelector('nav a[href="#' + sec.id + '"]');
      if (link) { link.classList.toggle("vacia", !visible); }
    });
  }
  document.addEventListener("click", function (e) {
    var f = e.target.closest("figure[data-id]"); if (!f) { return; }
    var id = f.dataset.id, c = entry(id);
    if (e.target.closest("[data-approve]")) {
      if (approved[id]) { delete approved[id]; } else { approved[id] = true; c.redo = false; }
    } else if (e.target.closest("[data-redo]")) {
      c.redo = !c.redo; if (c.redo) { delete approved[id]; }
    } else { return; }
    state[id] = c; save(); refresh();
  });
  document.addEventListener("input", function (e) {
    var f = e.target.closest("figure[data-id]"); if (!f) { return; }
    var c = entry(f.dataset.id);
    if (e.target.matches("[data-note]")) { c.note = e.target.value; }
    if (e.target.matches("[data-loop]")) { c.loop = e.target.value; }
    state[f.dataset.id] = c; save();
  });
  var ver = document.getElementById("ver");
  ver.checked = localStorage.getItem(OK + "_ver") === "1";
  document.body.classList.toggle("ver-aprobadas", ver.checked);
  ver.addEventListener("change", function () {
    localStorage.setItem(OK + "_ver", ver.checked ? "1" : "0");
    document.body.classList.toggle("ver-aprobadas", ver.checked);
    refresh();
  });
  document.getElementById("exportar").addEventListener("click", function () {
    var ap = [], rd = [], lp = [];
    figs.forEach(function (f) {
      var id = f.dataset.id, c = entry(id);
      if (approved[id]) { ap.push(id); }
      if (c.redo) { rd.push(id + (c.note ? " | " + c.note : "")); }
      if (c.loop && c.loop !== f.dataset.loop) { lp.push(id + " = " + c.loop); }
    });
    var out = document.getElementById("export-out"); out.style.display = "block";
    out.value = "APROBAR: " + (ap.join(", ") || "(ninguna)") + "\\nREHACER:\\n" + (rd.join("\\n") || "(ninguna)") +
      "\\nBUCLE:\\n" + (lp.join("\\n") || "(sin cambios)");
    out.select();
  });
  document.getElementById("limpiar").addEventListener("click", function () {
    if (!confirm("¿Borrar las marcas guardadas en este navegador?")) { return; }
    state = {}; approved = {}; save(); location.reload();
  });
  // play only what is on screen (the gallery will hold ~100 clips)
  var io = new IntersectionObserver(function (items) {
    items.forEach(function (i) { if (i.isIntersecting) { i.target.play().catch(function () {}); } else { i.target.pause(); } });
  }, {threshold: 0.4});
  Array.prototype.forEach.call(document.querySelectorAll("video"), function (v) { io.observe(v); });
  refresh();
})();
</script>
"""


def card(pid: str, clip: Path, image: str, tags: str, raw: Path | None, loop: str, approved: bool) -> str:
    raw_link = f' · <a href="../{raw.relative_to(ROOT).as_posix()}" target="_blank">clip crudo</a>' if raw else ""
    return (
        f'<figure data-id="{html.escape(pid)}" data-loop="{loop}" data-server-approved="{"1" if approved else "0"}">'
        f'<video muted loop playsinline controls preload="metadata" src="../{clip.relative_to(ROOT).as_posix()}"></video>'
        f"<figcaption><b>{html.escape(pid)}</b> {tags}<br><code>{html.escape(image)}</code>{raw_link}</figcaption>"
        f'<div class="row"><button type="button" data-approve>Aprobar</button><button type="button" data-redo>Rehacer</button>'
        f'<label title="Solo registra tu petición: el video cambia cuando se vuelve a componer">Pedir bucle <select data-loop><option value="pingpong">ping-pong</option><option value="crossfade">crossfade</option></select></label></div>'
        f'<input type="text" data-note placeholder="Qué hay que corregir (opcional)"></figure>'
    )


def page_card(entry: dict) -> str:
    pid = entry["id"]
    raw = next((p for p in (PAGES / "gemini_raw" / f"{pid}.mp4", PAGES / "flow_raw" / f"{pid}.mp4") if p.is_file()), None)
    tags = (
        f'<span class="tag">{html.escape(ENGINES.get(entry["engine"], entry["engine"]))}</span>'
        f'<span class="tag">días {html.escape(", ".join(str(d) for d in entry["days"]))}</span>'
        f'<span class="tag">{entry["seconds_per_day"]} s por día</span>'
    )
    return card(pid, PAGES / f"{pid}.mp4", entry["image"], tags, raw, entry.get("loop", "pingpong"), bool(entry.get("approved")))


def gozo_cards() -> list[str]:
    """Gozo clips (assets/storyboard_video/s6/S6-NN.mp4); approvals live in assets/gozo_review.json."""
    review = json.loads(GOZO_REVIEW.read_text(encoding="utf-8")) if GOZO_REVIEW.is_file() else {}
    sys.path.insert(0, str(ROOT / "scripts"))
    from composite_gozo_videos import LOOP_MODE  # noqa: PLC0415

    cards = []
    for n in range(1, 13):
        name = f"S6-{n:02d}"
        clip = GOZO_DIR / f"{name}.mp4"
        if not clip.is_file():
            continue
        raw = GOZO_DIR / "flow_raw" / f"{name}.mp4"
        pid = f"gozo_{name}"
        tags = f'<span class="tag">Flow 720p</span><span class="tag">Gozo {n}</span><span class="tag">día 1 a 9 (bloque 6)</span>'
        cards.append(card(pid, clip, f"assets/storyboard_text_hd/s6/{name}.png", tags, raw if raw.is_file() else None,
                          LOOP_MODE.get(n, "pingpong"), bool(review.get(name, {}).get("approved"))))
    return cards


def main() -> None:
    pages = json.loads(MANIFEST.read_text(encoding="utf-8"))["pages"]
    done = [e for e in pages if (PAGES / f"{e['id']}.mp4").is_file()]
    pending = [e for e in pages if not e["animated_before"] and e not in done]
    sections, nav = [], []
    for g, name in GROUPS.items():
        rows = sorted((e for e in done if e["group"] == g), key=lambda e: e["id"])
        if not rows:
            continue
        nav.append(f'<a href="#g{g}">{name} ({len(rows)})</a>')
        sections.append(f'<section id="g{g}"><h2>{html.escape(name)}</h2><div class="grid">{"".join(page_card(e) for e in rows)}</div></section>')
    gozos = gozo_cards()
    if gozos:
        nav.append(f'<a href="#gozos">Gozos ({len(gozos)})</a>')
        sections.append(f'<section id="gozos"><h2>Gozos</h2><div class="grid">{"".join(gozos)}</div></section>')
    doc = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Galería de animaciones</title>
<style>{STYLE}</style></head><body>
<h1>Animaciones de páginas</h1>
<p>Cada clip se ve en bucle, como quedará en el video. Pulsa <b>Aprobar</b> si está bien (desaparece de la lista; se ve de nuevo con «Mostrar aprobadas») o <b>Rehacer</b> (con una nota) si no.
Si el bucle se ve raro (por ejemplo la lluvia o las chispas van hacia atrás), elige <b>Pedir bucle</b> = crossfade. <b>Ojo:</b> el selector no cambia el video que ves; solo anota la petición. El clip cambia cuando se exporta la revisión y se vuelve a componer.
Al final pulsa <b>Exportar revisión</b> y pega el texto en el chat. Hay <b>{len(done)}</b> clips de páginas y <b>{len(gozos)}</b> de gozos y <b>{len(pending)}</b> páginas pendientes
(ver <code>docs/ANIMATION_STATUS.md</code>).</p>
<nav>{"".join(nav)}</nav>
<div class="toolbar"><strong id="contador"></strong>
<label><input type="checkbox" id="ver"> Mostrar aprobadas</label>
<button type="button" id="exportar">Exportar revisión</button><button type="button" id="limpiar">Borrar marcas</button></div>
<textarea id="export-out" readonly></textarea>
{"".join(sections)}
{SCRIPT}
</body></html>"""
    OUT.write_text(doc, encoding="utf-8")
    print(OUT, "| clips:", len(done), "| pending pages:", len(pending))


if __name__ == "__main__":
    main()
