# Roadmap futuro (`ROADMAP.md`)

La **v1.0.0** (los 9 videos en 4K UHD con 4 voces, 12 estribillos únicos, 0 reclamos Content ID y publicación completa en YouTube) está **en vivo**. Estas son las evoluciones naturales para una futura **v2.0** sin duplicar esfuerzos ni afectar la monetización (YPP):

---

## Prioridad alta (alto impacto, bajo riesgo)
1. **Pista de audio alternativa «Solo música / Lee la familia» en la misma URL:** aprovechar el soporte multi-audio de YouTube (`Languages → Audio`) para adjuntar una mezcla sin voz narrada sobre las **mismas 9 URLs existentes** (conserva horas de reproducción y evita *Repetitious Content*).
2. **Subtítulos multilingües (inglés / bilingüe):** traducir `assets/youtube/subtitles/dia_1..9.srt` para llegar a diáspora hispana y familias bilingües.
3. **Commit y tag `v1.0.0` + respaldo en la nube:** respaldar los masters `output/youtube_4k/` y `assets/` fuera del disco local y liberar `18.38 GB` locales.

## Prioridad media (reutilización del activo)
4. **Libro infantil ilustrado imprimible (PDF):** compilar las páginas ya tipografiadas (`1920×1080`) con márgenes de imprenta para descargar o imprimir en familia.
5. **Clips cortos (YouTube Shorts / Reels / TikTok):** extraer momentos de 30–60 s (p. ej. la iglesia ancla + la pregunta de reflexión diaria) que dirijan tráfico a la playlist `PLdapk0_TyBXw`.
6. **Automatización anual pre-temporada:** script de verificación previa al 16 de diciembre (chequeo de `0` reclamos Content ID, estado de la playlist y post comunitario).

## Deuda técnica menor heredada
7. Revisar el aviso preexistente de `scripts/reading_plan.py --verify` (`no voice fits the window for day 5 group S7.*`).
8. Unificar las utilidades de carga de `.env` en un pequeño módulo compartido (`scripts/_env.py`) si se añaden nuevos proveedores.
