# Guía de contribución (`CONTRIBUTING.md`)

¡Gracias por tu interés en **Novena de Aguinaldos 4K**!

## Flujo recomendado

1. **Lee primero** [`AGENTS.md`](./AGENTS.md) y [`docs/SOURCE_OF_TRUTH.md`](./docs/SOURCE_OF_TRUTH.md) para respetar la fuente única de verdad.
2. **Edita únicamente fuentes canónicas** (`days/*.json`, `assets/storyboard/s*/story.json`, `scripts/`). Nunca edites a mano archivos auto-generados (`docs/STRUCTURE.md`, `assets/youtube/publish.json`, `output/*`).
3. **Configura variables locales en `.env`** (basado en `.env.example`). Nunca subas claves, correos personales, `voice_id` reales ni URLs privadas de sesión.
4. **No commitees binarios pesados** (renders `.mp4`, WAV/MP3 de audio o PNGs crudos fuera de `docs/media/` y `assets/youtube/thumbnails/`).
5. **Valida antes de abrir PR:**
   ```bash
   .venv/bin/python scripts/validate.py --sync
   .venv/bin/python -m py_compile scripts/*.py
   ```
   El resultado obligatorio es **`0 errors · 0 warnings`**.

## Convenciones

- **Evergreen:** no incluir años en textos, títulos ni miniaturas.
- **Documentación:** cualquier decisión arquitectónica o creativa relevante se añade como nueva entrada `D-NNN` en [`docs/DECISION_LOG.md`](./docs/DECISION_LOG.md).
- **Idioma:** código y nombres de variables en inglés/técnico consistente con el módulo; textos de la novena y documentación en español (con términos técnicos estándar).
