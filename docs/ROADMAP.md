# Roadmap futuro (`ROADMAP.md`)

La **v1.0.0** (los 9 videos en 4K UHD con 4 voces, 12 estribillos únicos, 0 reclamos Content ID y publicación completa en YouTube) está **en vivo**. Estas son las evoluciones naturales para una futura **v2.0** sin duplicar esfuerzos ni afectar la monetización (YPP):

---

## Prioridad alta (alto impacto, bajo riesgo)
1. ~~**Pista de audio alternativa «Solo música / Lee la familia» en la misma URL:**~~ ⏹️ **DESCARTADA EN YOUTUBE (`D-125`, 2026-12-29)** — Tras probar `.m4a`, `.mp3` y `.wav` PCM exacto en `Latin` y `Spanish (Spain)` (todos `Processing failed` en el validador de YouTube Studio), se retiraron limpiamente las pistas fallidas y la nota en descripciones; `scripts/build_music_only_audio.py` queda disponible si YouTube admite pistas instrumentales en el futuro.
2. ~~**Subtítulos multilingües (inglés / bilingüe):**~~ ✅ **COMPLETADA (2026-12-29)** — 9/9 `dia_1..9_en.srt` (450 frases únicas en inglés católico tradicional, `0` solapamientos) publicados y verificados como **`English – 1 published`** en los 9 videos 4K.
3. **Commit y tag `v1.0.0` + respaldo en la nube:** respaldar los masters `output/youtube_4k/` y `assets/` fuera del disco local y liberar `18.38 GB` locales.

## Prioridad media (reutilización del activo)
4. ~~**Libro infantil ilustrado imprimible (PDF):**~~ ✅ **COMPLETADA (2026-12-29)** — `scripts/build_storybook_pdf.py` genera `Novena_de_Aguinaldos_Libro_Ilustrado.pdf` (92 páginas, `26.2 MB`, publicado en GitHub Release `v1.1.0`).
5. ~~**Clips cortos (YouTube Shorts / Reels / TikTok):**~~ ✅ **COMPLETADA (2026-12-29)** — 9/9 YouTube Shorts verticales `1080×1920` (`23.7–30.0 s`, `0` reclamos Content ID) publicados en `@KevinAndrey96` con **`Related video`** apuntando directamente al episodio completo 4K correspondiente (fuera de `PLdapk0_TyBXw`).
6. ~~**Automatización anual pre-temporada:**~~ ✅ **COMPLETADA (2026-12-29)** — `scripts/preseason_check.py` valida `validate.py --sync`, los 18 SRT (`ES` + `EN`), ausencia de términos prohibidos/años en manifests YouTube y estado de `uploaded_state.json`.

## Deuda técnica menor heredada
7. Revisar el aviso preexistente de `scripts/reading_plan.py --verify` (`no voice fits the window for day 5 group S7.*`).
8. Unificar las utilidades de carga de `.env` en un pequeño módulo compartido (`scripts/_env.py`) si se añaden nuevos proveedores.
