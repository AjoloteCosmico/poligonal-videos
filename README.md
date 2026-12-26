# poligonal-videos

[![CI](https://github.com/AjoloteCosmico/poligonal-videos/actions/workflows/ci.yml/badge.svg)](https://github.com/AjoloteCosmico/poligonal-videos/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![three.js](https://img.shields.io/badge/three.js-low--poly-orange)
![Licencia](https://img.shields.io/badge/licencia-MIT-green)

Pipeline para convertir datos de **landmarks de pose generados por MediaPipe Pose** en **videos low-poly estilizados del juego de pelota prehispanico** (*ullamaliztli* / *pok-ta-pok* / *tlachtli*).

> **Estado: F0 (base técnica) verificada, F1 (estudio de personajes) en curso.** El contrato de datos, la ingesta, el retargeting, el visor 3D y el render headless a MP4 ya funcionan. El contrato `character@2` está implementado; la generación de personajes en Blender está por construirse. Ver [docs/ROADMAP.md](docs/ROADMAP.md).

```mermaid
flowchart LR
    A[landmarkpose / MediaPipe Pose<br/>JSON o .pose] --> B[ingest<br/>adaptador -> PoseClip]
    B --> C[retarget<br/>PoseClip -> SkeletonClip]
    C --> D[viewer three.js<br/>court low-poly + titeres]
    D --> E[render headless<br/>Playwright frames]
    E --> F[encode ffmpeg<br/>MP4 H.264]
```

## Que hay dentro

| Ruta | Contenido |
| --- | --- |
| `docs/PLAN.md` | Plan de proyecto por fases, con criterios de aceptacion. |
| `docs/ARCHITECTURE.md` | Arquitectura del pipeline, estetica y modulos. |
| `docs/DATA_FORMAT.md` | Esquema canonico `pose-clip@1` y `skeleton-clip@1`, y como se mapea MediaPipe Pose. |
| `docs/ROADMAP.md` | Hoja de ruta a corto/medio plazo. |
| `docs/adr/` | Decisiones de arquitectura (pipeline, esquema de datos, respeto cultural, estilo). |
| `src/poligonal_videos/` | Paquete Python: `ingest/` (MediaPipe), `skeleton.py` (rig de 18 articulaciones), `character.py` (`character@2`) y `cli.py`. |
| `viewer/` | Visor three.js: cancha en I low-poly, personaje hecho de primitivas, reproduccion de `skeleton-clip@1`. |
| `examples/` | Fixtures: clip canonico, esqueleto y dos formatos de MediaPipe Pose. |
| `tests/` | Pruebas de esquema, adaptador, retargeting y CLI. |

## Inicio rapido

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"

# 1) Ingesta: MediaPipe Pose (Tasks o Solutions) -> clip canonico
poligonal-videos ingest examples\mediapipe_tasks_sample.json -o clip.json

# 2) Retargeting: clip canonico -> esqueleto 3D (mundo, Y arriba)
poligonal-videos retarget clip.json -o skeleton.json

# 3) Ver el resultado en el visor 3D
#    Servir la raiz del repo y abrir viewer/index.html?v=...&clip=examples/skeleton_sample.json
python -m http.server 8000
```

Para probar el visor con el fixture incluido:

```powershell
python -m http.server 8000
# -> http://localhost:8000/viewer/index.html?clip=/examples/skeleton_sample.json
```

## CLI

```text
poligonal-videos ingest <archivo-o-carpeta> -o clip.json [--format auto|mediapipe-tasks|mediapipe-solutions]
poligonal-videos retarget clip.json -o skeleton.json [--fps 30] [--world-height 2.0]
poligonal-videos pipeline <archivo-o-carpeta> -o skeleton.json [--format auto]
poligonal-videos render skeleton.json -o video.mp4 [--fps 30] [--size 1280x720] [--duration 0]
poligonal-videos demo -o demo.mp4
```

`render` y `demo` requieren el extra `[render]` (`playwright` + `imageio-ffmpeg`) y un Chromium de Playwright; avisan con un mensaje claro si falta algo.

## Datos de entrada

El adaptador reconoce dos salidas de MediaPipe Pose:

- **Tasks API** (`PoseLandmarker`): lista de frames con `landmarks` (33 puntos `x, y, z, visibility, presence`) o `pose_landmarks` por frame, con `fps` opcional.
- **Solutions** (`mp.solutions.pose`): `{"fps": 30, "frames": [{"pose_landmarks": [{"x":..,"y":..,"z":..,"visibility":..}]}]}` o `pose_landmarks`/`pose_world_landmarks` por frame.

Todas las coordenadas se asumen normalizadas como las entrega MediaPipe (`x,y` en `[0,1]` con `y` hacia abajo; `z` en escala de caderas). El detalle y las formulas de conversion estan en [`docs/DATA_FORMAT.md`](docs/DATA_FORMAT.md).

Los videos con poses de personas reales deben tratar la grabacion original como dato sensible: el repo no versiona videos, solo clips pequenos y anonimizados para pruebas.

## Licencia

Codigo: [MIT](LICENSE). El arte generado por el pipeline se puede publicar bajo CC BY 4.0 indicando autoria; ver `docs/adr/0003-cultural-respect.md` y `docs/adr/0005-estilo-2004.md`. Este proyecto es una interpretacion artistica, no una reconstruccion historica ni arqueologica. La procedencia y licencia de dependencias y assets se registra en [docs/LICENCIAS.md](docs/LICENCIAS.md).
