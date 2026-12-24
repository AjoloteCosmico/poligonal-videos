# Roadmap

> Vista de alto nivel del progreso y las próximas fases. El detalle por fase está en
> [`PLAN.md`](PLAN.md). Los esquemas de datos están en [`DATA_FORMAT.md`](DATA_FORMAT.md);
> los parámetros de diseño para otras IAs, en [`../instructivo_diseno.md`](../instructivo_diseno.md).

## Estado por fase

| Fase | Nombre | Estado | Entregable clave |
| --- | --- | --- | --- |
| 0 | Andamiaje real y sincronización | ✅ completada | repo git + CI + CLI + retarget + viewer + tests + docs |
| 1 | Video → pose dentro del pipeline | ⬜ pendiente | MediaPipe interno + `inspect` |
| 2 | Diseño de personajes (`character@1` + editor) | ⬜ pendiente | editor web + 3 presets |
| 3 | Render reproducible a reel (9:16 / 16:9) | ⬜ pendiente | `reel` end-to-end + CI render |
| 4 | Dirección de escena y estilo códex | ⬜ pendiente | cancha completa + overlays + pelota + cámaras |
| 5 | Publicación, lotes y guías | ⬜ pendiente | lotes + plantillas + guías |

## Hitos (corto plazo)

1. **Fase 0** — repo git + CI + CLI + retarget + viewer esqueleto + tests + docs. *(completada)*
2. **Fase 1** — `ingest` extrae pose de un MP4 con MediaPipe y produce `pose-clip@1`; `inspect`.
3. **Fase 2** — `character@1` + editor web + presets (guerrero mexica, jugador maya, atleta totonaca).
4. **Fase 3** — `reel` encadena `ingest → retarget → diseño → render → encode` en 9:16 y 16:9.
5. **Fase 4** — dirección de escena, cancha completa, overlays códex, pelota, cámaras verticales.
6. **Fase 5** — lotes, plantillas, guías, publicación de ejemplos.

## Criterio de aceptación de Fase 0 (verificado)

- `pip install -e ".[dev]"` instala sin errores.
- `pytest` pasa (19 tests).
- `ruff check .` sale limpio.
- `python -m poligonal_videos --help` responde.
- El visor (`viewer/index.html`) carga el clip de ejemplo y renderiza la cancha + títere.
- El repo es un repositorio git en la rama `main` con remoto `AjoloteCosmico/poligonal-videos`.

## Cómo contribuir

1. Leer [`CONTRIBUTING.md`](../CONTRIBUTING.md) y [`instructivo_diseno.md`](../instructivo_diseno.md).
2. Elegir un ítem de la siguiente fase y crear un ADR si introduce un esquema o decisión nueva.
3. `pip install -e ".[dev]"` y correr `pytest` + `ruff check .` antes de commitear.
4. Commit con estilo Conventional Commits y push a `main`.
