# Plan del proyecto poligonal-videos

> **Versión del plan: 2.0** — reescrito tras la auditoría de diciembre 2026.
> Objetivo ampliado: *subir un video y obtener un reel viral low-poly del juego de pelota
> mesoamericano*, con herramientas de diseño de personajes y sincronización entre equipos.

---

## 1. Visión

**De un video (MP4) con una o más personas en movimiento, a un reel vertical (9:16) o
horizontal (16:9) estilizado del *juego de pelota prehispánico* (*ullamaliztli* /
*pok-ta-pok* / *tlachtli*), con personajes low-poly de estética códex/relieve,
diseñables en el navegador, y listos para publicar.**

El flujo completo es *offline y de un solo comando*:

```text
video.mp4 ─▶ extraer pose (MediaPipe) ─▶ retarget a esqueleto 3D ─▶ aplicar diseño de personaje
         ─▶ escena low-poly (cancha en I + títeres ornamentados) ─▶ render headless ─▶ reel.mp4
```

La ambición no es el *realismo*, sino el **impacto visual**: personajes que se lean bien en
pantalla pequeña, con siluetas claras, colores de códex, y el suficiente detalle ornamental
(penachos, glifos, vestuario) para que parezca *hecho a mano* y no "un esqueleto con cajas".

### 1.1 Decisiones de diseño (confirmadas con el autor)

| Decisión | Elección |
| --- | --- |
| Entrada | **Video crudo (MP4)** — MediaPipe extrae la pose *dentro* del pipeline. También se acepta JSON de pose (compatibilidad). |
| Formato objetivo | **9:16 (1080×1920) y 16:9 (1280×720)**, configurables por clip. Prioridad: 9:16 para Reels/Shorts/TikTok. |
| Herramienta de diseño | **Editor visual en el navegador** (GUI sobre three.js) que edita y exporta un JSON de personaje. |
| Estética | **Estilizada códex/relieve** — mantener el facetado low-poly, pero más ornamentado y anatómicamente coherente. |
| Motor de pose | **MediaPipe Pose** (Python, offline, gratis). |
| Sincronización | **Git + GitHub** (el repo aún no es un repositorio git; se inicializa en Fase 0). |

---

## 2. Principios

1. **Contrato primero.** Esquemas versionados separan cada etapa. Además de `pose-clip@1` y
   `skeleton-clip@1`, se añade **`character@1`** (diseño del personaje) y **`scene@1`**
   (dirección de escena: cámara, iluminación, cancha, overlays).
2. **Video primero, pose después.** La entrada canónica es un video; la extracción de pose es
   un paso interno, no un prerrequisito externo. El JSON de pose sigue siendo un *input*
   alternativo para quienes ya lo tienen.
3. **Reproducibilidad.** Sin aleatoriedad sin semilla, sin reloj de pared. El visor avanza a
   un frame exacto (`?frame=N`) y el render captura frame a frame de forma determinista.
4. **Separación diseño / render.** El *diseño del personaje* es un archivo `character@1`
   editable desde el navegador; el *render* lo consume sin saber de dónde vino. Así el editor
   y el pipeline evolucionan por separado.
5. **Assets predeterminados decentes.** Sin configurar nada, `demo` produce un video que ya se
   ve bien: 2-3 personajes preset, cancha completa, paleta por cultura y overlays de título.
   La personalización es opcional, no obligatoria.
6. **Sin dependencias pesadas por defecto.** El núcleo Python usa solo `numpy` + `mediapipe`
   (extractor). `three.js` se **vendea dentro del repo** (no CDN) para que el render sea
   offline y reproducible en otro equipo. El extra `[render]` trae `playwright` +
   `imageio-ffmpeg`.
7. **Respeto cultural.** Interpretación artística documentada, créditos e inspiraciones
   citadas; nunca se presenta como reconstrucción arqueológica (ADR-0003).

---

## 3. Objetivos y no-objetivos

### Objetivos

- Subir un MP4 y obtener un reel estilizado con un solo comando (`poligonal-videos reel video.mp4 -o reel.mp4`).
- Editar personajes (colores, proporciones, vestuario, accesorios) desde un editor web sin tocar código.
- Producir videos **verticales 9:16** (Reels/Shorts/TikTok) y **horizontales 16:9** (YouTube).
- Tener **presets y fixtures** que se vean bien desde el primer render.
- Sincronizar el trabajo entre esta máquina y otro Windows mediante Git + GitHub.

### No-objetivos (por ahora)

- Física realista de la pelota, scoring o simulación del juego completo.
- Captura de pose en tiempo real (el pipeline es offline sobre archivos).
- Audio o música generada automáticamente (se deja la pista libre para edición externa).
- Modelado en Blender como flujo principal (el editor web es la herramienta de diseño).
- Fotogrametría o reconstrucción arqueológica.

---

## 4. Arquitectura de datos

### 4.1 Esquemas versionados

| Esquema | Qué representa | Producido por | Consumido por |
| --- | --- | --- | --- |
| `pose-clip@1` | 33 landmarks MediaPipe por persona y frame (coordenadas normalizadas). | `ingest` (video → MediaPipe) o `ingest` (JSON). | `retarget` |
| `skeleton-clip@1` | 18 articulaciones / 17 huesos en mundo (metros, Y arriba). | `retarget` | `viewer` / `render` |
| **`character@1`** | Diseño de un personaje: colores, proporciones, vestuario, accesorios, glifos. | **Editor web** o un preset. | `viewer` / `render` |
| **`scene@1`** | Dirección: cámara, iluminación, cancha, paleta, overlays (título/glifos), formato. | `scene` (presets + CLI). | `viewer` / `render` |

Los dos esquemas nuevos (`character@1`, `scene@1`) son JSON puro, editables a mano y desde el
editor, versionados igual que los existentes. Se documentan en `docs/DATA_FORMAT.md`.

### 4.2 Pipeline

```mermaid
flowchart LR
    V[Video MP4] --> ING[ingest<br/>MediaPipe Pose] --> PC[pose-clip@1]
    J[JSON pose] --> ING
    PC --> RET[retarget] --> SK[skeleton-clip@1]
    CH[character@1<br/>editor web / preset] --> VWR
    SC[scene@1] --> VWR
    SK --> VWR[viewer three.js<br/>cancha + títeres ornamentados]
    VWR --> RENDER[render headless<br/>Playwright + ffmpeg] --> OUT[reel.mp4<br/>9:16 / 16:9]
```

---

## 5. Fases

### Fase 0 — Andamiaje real y sincronización (actual)

**Contexto de la auditoría:** hoy existen `schema.py` (pose-clip@1, skeleton-clip@1) y
`ingest/` (adaptador MediaPipe JSON), pero **faltan** `cli.py`, `skeleton.py`, el `viewer`
(three.js), `examples/`, `tests/`, y los docs `DATA_FORMAT.md`, `ROADMAP.md` y `adr/`.
El `pyproject.toml` apunta a un `cli:main` inexistente (el paquete no instala). El repo **no es
un repositorio git**.

Entregables de esta fase:

- **Git**: `git init`, primer commit, remoto `AjoloteCosmico/poligonal-videos`, rama `main`.
- **CI mínima** en `.github/workflows/ci.yml`: `pip install -e ".[dev]"`, `pytest`, `ruff`.
- **CLI** (`cli.py`) con subcomandos: `ingest`, `retarget`, `reel`, `render`, `demo`, `edit`.
- **`skeleton.py`**: retarget pose-clip → skeleton-clip (18 articulaciones, ya definidas en schema).
- **`viewer/`**: esqueleto three.js con import map **local** (three.js vendeado), cancha en I,
  títere de primitivas, reproducción por frames y `window.__pv`.
- **`examples/`**: fixture de pose (JSON) y un clip sintético de `demo`.
- **`tests/`**: esquema, adaptador, retarget y CLI.
- **Docs**: `DATA_FORMAT.md`, `ROADMAP.md`, `adr/` (incluido el ADR de los nuevos esquemas).

Criterio de aceptación: `pip install -e ".[dev]"`, `pytest` y `ruff check .` pasan en CI; el
repo se clona en otra máquina Windows y `python -m poligonal_videos --help` responde.

### Fase 1 — Video → pose dentro del pipeline

- **Extracción**: MediaPipe Pose (Tasks `PoseLandmarker`, `model=full`, video por lotes) dentro
  de `ingest`. Entrada: MP4/MOV/WebM. Salida: `pose-clip@1`.
- **ffmpeg previo**: normalizar el video de entrada (FPS, resolución, decodificación) con
  `imageio-ffmpeg`/ffmpeg antes de MediaPipe.
- **Calidad**: umbrales de `visibility`/`presence`, relleno de huecos por interpolación,
  suavizado (Savitzky-Golay opcional), detección de la persona principal.
- **Compatibilidad**: `ingest` sigue aceptando JSON de pose (Tasks/Solutions) como alternativa.
- **Diagnóstico**: `poligonal-videos inspect clip.json` (frames, FPS, % landmarks válidos).

Criterio de aceptación: un MP4 real de 10-30 s atraviesa `reel` completo y produce un
`skeleton-clip@1` con < 5 % de frames inválidos.

### Fase 2 — Diseño de personajes (editor web + `character@1`)

- **Esquema `character@1`**: colores (piel, plumas, tela, accesorios), proporciones
  (longitud/grosor de huesos, tamaño de cabeza/penacho), vestuario (maxtlatl, yugo, sandalias,
  pectoral), accesorios (penacho, brazaletes, tocado), glifo/emblema de pecho.
- **Editor web** (`viewer/editor/`): GUI sobre three.js que carga un `character@1`, permite
  ajustar todo con controles (sliders de proporción, picker de color, listas de accesorios),
  previsualiza el personaje en la cancha, y **exporta/importa el JSON**.
- **Presets**: 3 personajes por defecto (guerrero mexica, jugador maya, atleta totonaca) con
  proporciones y paletas coherentes.
- **Escala multi-persona**: el editor asigna un `character@1` a cada persona del clip (o un
  equipo si hay dos equipos).
- **Sin Blender**: el editor web es la vía principal; Blender queda fuera del flujo estándar.

Criterio de aceptación: una persona abre el editor, cambia el penacho y el color de la piel,
exporta el JSON, y `reel` lo aplica al video sin tocar código.

### Fase 3 — Render reproducible a reel (9:16 y 16:9)

- **Render headless**: Playwright (Chromium) sobre `viewer/index.html?clip=...&character=...&scene=...&frame=N`.
- **Captura determinista**: PNG por frame a `1/fps`, sin depender del tiempo real.
- **Formatos**: 1080×1920 (9:16) y 1280×720 (16:9), elegibles por `scene@1` o por flag.
- **Duración**: recorte a 15-60 s (límite de Reels), loop-friendly; segmentación opcional de
  videos largos en clips de reel.
- **Encode**: `imageio-ffmpeg` a H.264 (`yuv420p`, CRF configurable), 30 fps.
- **`reel`**: subcomando que encadena todo: `ingest → retarget → aplicar diseño → render → encode`.
- **CI**: job opcional que renderiza `demo.mp4` y lo sube como artefacto.

Criterio de aceptación: `poligonal-videos reel video.mp4 -o reel.mp4 --format 9x16` produce un
reel reproducible (mismos frames → mismos fotogramas clave) de al menos 15 s.

### Fase 4 — Dirección de escena y estilo códex

- **Cancha en I** completa: muros inclinados, banquetas, anillos de piedra, escalinatas, templo
  bajo al fondo.
- **Personajes ornamentados**: penacho de 5-7 plumas cónicas, maxtlatl, yugo de cadera,
  sandalias, pectoral, brazaletes, tocado con glifo. Facetado low-poly pero con anatomía
  legible (cuello, hombros, caderas correctamente articulados).
- **Pelota** low-poly con trayectoria paramétrica (rebotes) o guiada por cadera/rodilla.
- **Cámaras**: presets `court`, `follow`, `ring` + encuadre vertical dedicado para 9:16
  (encuadre de retrato, sujeto centrado, espacio para overlays arriba/abajo).
- **Overlays 2D** (SVG): título, glifos, créditos, marco tipo códex; paletas por cultura
  (mexica, maya, totonaca).
- **Iluminación**: hemisférica + direccional plana, niebla corta, fondo de selva volumétrica simple.

Criterio de aceptación: un reel de 30 s con 2 jugadores, pelota y overlays, producido solo con la CLI.

### Fase 5 — Publicación, lotes y guías

- **Export por lotes**: carpeta de videos → carpeta de reels, con manifiesto JSON.
- **Plantillas de reel**: presets de `scene@1` (corte por actividad, título, glifo) listos para usar.
- **Guías**: "de un MP4 a un reel", "cómo editar un personaje", "cómo conectar MediaPipe manualmente".
- **Publicación de ejemplos** en Releases (2-3 reels cortos), sin datos personales.

Criterio de aceptación: una persona externa, en otro Windows, clona el repo y produce un reel
siguiendo la guía sin ayuda.

---

## 6. Consideraciones de formato y duración (reels)

| Plataforma | Orientación | Duración | Nota |
| --- | --- | --- | --- |
| Instagram Reels | 9:16 | hasta 90 s | óptimo 15-30 s, loop-friendly. |
| YouTube Shorts | 9:16 | hasta 3 min | óptimo < 60 s. |
| TikTok | 9:16 | hasta 10 min | reels virales 15-60 s. |
| YouTube (largo) | 16:9 | libre | 1280×720 o mayor. |

- **Resolución objetivo**: 1080×1920 (9:16) y 1280×720 (16:9). El render se puede escalar.
- **Zona segura**: overlays y títulos dentro de los márgenes de las plataformas (UI superpuesta).
- **Loop**: el pipeline recorta para que el inicio y el final encajen (opcional).

---

## 7. Sincronización entre equipos (Git + GitHub)

- **Repositorio**: `AjoloteCosmico/poligonal-videos` (ya referenciado en el badge del README).
- **Lo que se versiona**: código, docs, `viewer/` (con three.js vendeado), `examples/` (< 200 KB),
  presets de personajes y escenas, tests.
- **Lo que NO se versiona** (ya en `.gitignore`): videos, renders, `data/`, `frames/`, `node_modules/`.
- **Entorno reproducible** en el otro Windows:
  1. `git clone` + `python -m venv` + `pip install -e ".[dev,render]"`.
  2. `python -m playwright install chromium`.
  3. `imageio-ffmpeg` trae su propio binario ffmpeg (sin instalación de sistema).
  4. three.js vendeado → sin CDN, render offline.
- **Determinismo entre máquinas**: mismas versiones pineadas (`pyproject.toml`), semillas
  explícitas, y three.js fijado a una versión concreta en el import map.
- **Modelos de MediaPipe**: descargados una vez y cacheados en un directorio ignorado
  (`~/.cache` o `data/models/`), con instrucción clara en la guía.

---

## 8. Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
| --- | --- | --- |
| MediaPipe cambia la API/versión entre máquinas | Extracción distinta | Pinear `mediapipe` en `pyproject.toml`; fixture de pose con golden test. |
| Ambigüedad 2D→3D con una cámara | Pose "plana" o giros irreales | Usar `pose_world_landmarks` si existe; limitar rotación de cadera; cámaras que disimulen profundidad. |
| Oclusiones y baja `visibility` | Saltos de huesos | Interpolación de huecos y filtro de visibilidad (Fase 1). |
| Profundidad `z` ruidosa | Temblor en extremidades | Suavizado temporal; escala acotada de z en retarget. |
| Editor web muy complejo de mantener | Freno al desarrollo | Empezar por `character@1` plano + presets; el editor es una vista del JSON, no lógica nueva. |
| Render lento en CPU | Videos tardados | Escena flat-shaded sin texturas, sombras simples, captura directa de canvas. |
| Privacidad de personas grabadas | Riesgo legal/ético | No versionar videos; solo fixtures anonimizados; documentar consentimiento. |
| Apropiación cultural | Riesgo reputacional | Interpretación artística, créditos e inspiraciones documentadas (ADR-0003). |
| three.js por CDN rompe el render offline | No reproducible en otro equipo | Vender three.js dentro de `viewer/vendor/`. |

---

## 9. Hitos (roadmap corto)

1. **Fase 0** — repo git + CI + CLI + retarget + viewer esqueleto + tests (reparar lo roto).
2. **Fase 1** — video → pose (MediaPipe interno) + `inspect`.
3. **Fase 2** — `character@1` + editor web + presets.
4. **Fase 3** — `reel` end-to-end en 9:16 y 16:9 + CI render.
5. **Fase 4** — dirección de escena, cancha completa, overlays códex, pelota, cámaras verticales.
6. **Fase 5** — lotes, plantillas, guías, publicación de ejemplos.
