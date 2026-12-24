# Contribuir a poligonal-videos

Gracias por el interes. Este proyecto es pequeno y directo: issues para ideas/bugs, PRs pequenos y enfocados.

## Entorno

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest
ruff check .
```

Para render headless (fase 2):

```powershell
pip install -e ".[render]"
python -m playwright install chromium
```

## Reglas

- Un PR = un cambio coherente. Describe el que y el por que.
- Codigo en `src/poligonal_videos/`, pruebas en `tests/`.
- Sin datos binarios pesados en el repo: usa `examples/` para fixtures pequenos (< 200 KB).
- Respeta el esquema canonico (`poligonal-videos/pose-clip@1` y `skeleton-clip@1`); si lo cambias, actualiza `docs/DATA_FORMAT.md` y sube la version.
- Estilo visual: low-poly, flat-shaded, paleta de codices/relieves (ver `docs/ARCHITECTURE.md`).

## Commits

Convencion tipo Conventional Commits: `feat:`, `fix:`, `docs:`, `chore:`, `test:`.
