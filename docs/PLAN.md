# Plan del proyecto poligonal-videos

## 1. Vision

Tomar datos de pose producidos por **landmarkpose** (MediaPipe Pose en JSON o `.pose`) y convertirlos en **videos low-poly estilizados del juego de pelota prehispanico**, con la cancha en forma de I, jugadores construidos con primitivas facetadas y una direccion de arte inspirada en codices y relieves de Mesoamerica.

El proyecto tiene dos mitades bien separadas:

1. **Datos** (Python): ingerir, limpiar y retargetear landmarks a un esqueleto 3D reproducible.
2. **Imagen** (three.js): una escena low-poly determinista que se reproduce en el navegador y se captura frame a frame para producir un MP4.

## 2. Principios

- **Contrato primero.** Dos esquemas versionados (`pose-clip@1`, `skeleton-clip@1`) separan la ingesta del render. Cualquier fuente de pose nueva se resuelve con un adaptador.
- **Reproducibilidad.** Sin aleatoriedad no sembrada, sin reloj de pared: el visor puede avanzar a un frame exacto (`?frame=N`) para que la captura headless sea determinista.
- **Sin dependencias pesadas por defecto.** El nucleo Python solo usa `numpy`. El render es opcional via extra `[render]`.
- **Respeto cultural.** Es interpretacion artistica; se documentan las inspiraciones y no se presentan como reconstruccion arqueologica.

## 3. No-objetivos (por ahora)

- Fisica realista del juego, simulacion de la pelota o scoring.
- Captura en vivo desde camara (el pipeline es offline sobre archivos).
- Multi-persona con interaccion entre jugadores (se disena el esquema para N personas, la interaccion llega en Fase 3).
- Audio o musica generada.

## 4. Fases

### Fase 0 — Andamiaje y contrato de datos (actual)

Entregables:

- Repo publico creado, con README, plan, arquitectura, formato de datos, roadmap y ADRs.
- Esquemas `pose-clip@1` y `skeleton-clip@1` definidos en `docs/DATA_FORMAT.md` e implementados como dataclasses.
- Adaptador MediaPipe Pose (Tasks API y Solutions API) con deteccion de formato.
- Retargeting a un rig de 15 articulaciones en espacio de mundo (metros, Y arriba).
- CLI: `ingest`, `retarget`, `pipeline`, `render` (esqueleto), `demo`.
- Visor three.js con cancha en I, personaje de primitivas, reproduccion por frames y modo captura.
- Fixtures de ejemplo y pruebas unitarias en CI.

Criterio de aceptacion: `pip install -e ".[dev]"`, `pytest` y `ruff check .` pasan en CI; `ingest` + `retarget` producen un `skeleton-clip@1` valido desde los dos formatos de MediaPipe Pose incluidos en `examples/`.

### Fase 1 — Ingesta y limpieza solidas

- **Multi-formato**: carpetas con secuencias numeradas, `.pose` (landmarkpose), CSV simple (x,y,z,visibility por fila) y salida de videos con FPS distinto al de captura.
- **Calidad**: umbrales de `visibility`/`presence`, relleno de huecos por interpolacion (lineal, hasta N frames) y suavizado opcional (ventana o Savitzky-Golay).
- **Coordenadas**: usar `pose_world_landmarks` cuando existan; si no, heuristica de profundidad a partir de MediaPipe `z` y escala por caderas.
- **Diagnostico**: `poligonal-videos inspect clip.json` con resumen (frames, FPS, % de landmarks validos, articulaciones faltantes).
- **Pruebas de regresion** con un clip real anonimizado.

Criterio de aceptacion: un clip real de 10-30 s atraviesa `pipeline` sin errores, con menos de 5% de frames marcados como invalidos.

### Fase 2 — Render reproducible a video

- `render` con Playwright (Chromium) sobre `viewer/index.html?clip=...&frame=N`.
- Captura PNG por frame a timestep fijo (`1/fps`), sin depender del tiempo real.
- `imageio-ffmpeg` para H.264 (`yuv420p`, CRF configurable) a 30 fps y 1280x720.
- `demo` genera un clip sintetico propio y lo renderiza de punta a punta.
- CI: job opcional de render que sube `demo.mp4` como artefacto.

Criterio de aceptacion: `poligonal-videos demo -o demo.mp4` produce un video reproducible (mismos frames -> mismo hash de fotogramas clave) de al menos 3 s.

### Fase 3 — Direccion de escena

- Cancha en I con muros inclinados, banquetas, anillos de piedra en los muros laterales, escalinatas y un templo bajo de fondo.
- Dos jugadores (equipos con paletas de color distintas), arbitro opcional.
- Vestuario prehispanico estilizado: penacho de plumas, maxtlatl (taparrabos), sandalias, proteccion de cadera tipo yugo.
- Pelota de hule como esfera low-poly con trayectoria parametrica (rebotes contra muros) o guiada por el gesto de cadera/rodilla detectado en la pose.
- Camaras: preset de cancha, seguimiento del jugador principal, detalle de cadera, corte automatico por segmentos de actividad.
- Iluminacion: hemisferica + direccional plana, sin sombras suaves; niebla corta; fondo de selva volumetrica simple.

Criterio de aceptacion: video de 30 s con 2 jugadores y pelota, producido solo con la CLI.

### Fase 4 — Estilo y publicacion

- Paletas por cultura (mexica, maya, totonaca) y variantes de escene.
- Rotulos y glifos estilizados como overlay 2D (SVG), titulo y creditos.
- Export por lotes (carpeta de clips -> carpeta de videos) con manifiesto JSON.
- Guias de uso: "de un video de MediaPipe Pose a MP4" y "como conectar landmarkpose".
- Publicacion de ejemplos (2-3 videos cortos) en Releases, sin datos personales.

Criterio de aceptacion: guia reproducible por una persona externa sin ayuda.

## 5. Riesgos y mitigaciones

| Riesgo | Impacto | Mitigacion |
| --- | --- | --- |
| Ambiguedad 2D->3D con una sola camara | Pose "plana" o giros irreales | Usar `pose_world_landmarks` si existe; limitar rotacion de cadera; poseer camaras que disimulen profundidad. |
| Oclusiones y baja `visibility` | Saltos de huesos | Interpolacion de huecos y filtro de visibilidad (Fase 1). |
| Profundidad `z` ruidosa de MediaPipe | Temblor en brazos/piernas | Suavizado temporal; escala acotada de z en retarget. |
| Privacidad de personas grabadas | Riesgo legal/etico | Solo fixtures anonimizados; no versionar videos; documentar consentimiento. |
| Apropiacion cultural | Riesgo reputacional | Marco de interpretacion artistica, creditos e inspiraciones documentadas (ADR-0003). |
| Rendimiento de render en CPU | Videos lentos de generar | Escena sin texturas, flat-shading, sombras simples, captura directa de canvas. |
