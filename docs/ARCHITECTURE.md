# Arquitectura

## 1. Panorama

```mermaid
flowchart TB
    subgraph Entrada
        MP[MediaPipe Pose JSON<br/>Tasks / Solutions / .pose]
        SYN[Clip sintetico<br/>demo]
    end
    subgraph Python["Paquete poligonal_videos"]
        ING[ingest<br/>adaptador -> PoseClip]
        RET[retarget<br/>PoseClip -> SkeletonClip]
        CLI[cli]
    end
    subgraph Visor["viewer/ (three.js)"]
        SCENE[scena low-poly<br/>cancha + titeres]
        PLAY[reproductor por frames]
    end
    subgraph Render
        PW[Playwright<br/>Chromium headless]
        FF[ffmpeg<br/>H.264]
    end
    MP --> ING --> RET --> PLAY --> SCENE
    SYN -.-> PLAY
    SCENE --> PW --> FF --> OUT[MP4]
    CLI --- ING
    CLI --- RET
    CLI --- PW
    CLI --- FF
```

## 2. Modulos Python

| Modulo | Responsabilidad | Claves |
| --- | --- | --- |
| `poligonal_videos/ingest/` | Leer formatos externos y producir `PoseClip`. | `base.Loader`, `mediapipe.MediaPipePoseLoader`, `registry.load_pose_clip` |
| `poligonal_videos/skeleton.py` | Rig de 15 articulaciones, nombres de huesos, conversion MediaPipe -> esqueleto. | `LANDMARK_NAMES`, `RIG_JOINTS`, `BONES`, `retarget_pose_clip` |
| `poligonal_videos/cli.py` | Interfaz de linea de comandos y orquestacion. | `ingest`, `retarget`, `pipeline`, `render`, `demo` |

El nucleo solo depende de `numpy` y la biblioteca estandar (`dataclasses`, `json`, `argparse`). `playwright` e `imageio-ffmpeg` se importan de forma perezosa dentro de `render`/`demo`.

## 3. Flujo de datos

1. **Ingesta (`ingest`)** — el archivo de entrada se detecta (`mediapipe-tasks`, `mediapipe-solutions`, `.pose`) y se convierte a `pose-clip@1`: frames con 33 landmarks por persona en coordenadas normalizadas de imagen.
2. **Retargeting (`retarget`)** — cada frame se pasa a espacio de mundo: `x` centrado y escalado por aspecto, `y` invertido y escalado por altura, `z` desde la profundidad de MediaPipe acotada. Se derivan 15 articulaciones del rig (cadera media, pecho, cuello, cabeza, hombros, codos, munecas, caderas, rodillas, tobillos, pies). Las articulaciones con baja visibilidad se interpolan o se heredan del frame anterior. Salida: `skeleton-clip@1`.
3. **Reproduccion (`viewer`)** — el visor carga `skeleton-clip@1` y dibuja la cancha y un titere por persona. Cada articulacion se coloca en el mundo; cada hueso se representa como un prisma de 6 caras orientado entre sus dos articulaciones.
4. **Render (`render`)** — se abre el visor en Chromium headless con `?clip=...&frame=N&w=1280&h=720`, se avanza frame a frame con `window.__pv.setFrame(N)` y se toma una captura PNG por frame. Los PNG se codifican a H.264 con ffmpeg.
5. **Publicacion** — MP4 + JSON de manifiesto (fps, frames, duracion, tamaño, camara).

## 4. Sistemas de coordenadas

```text
Imagen (pose-clip):  x derecha [0..1], y abajo [0..1], z profundidad MediaPipe (negativo = cerca)
Mundo (skeleton-clip): x derecha (metros), y arriba (metros, suelo = 0), z hacia la camara (metros)
```

Formulas de conversion en [`DATA_FORMAT.md`](DATA_FORMAT.md#4-conversion-a-mundo).

## 5. Escena low-poly

- **Cancha en I**: losa de juego de ~30 x 8 m, calzadas en los extremos y muros laterales inclinados (perfil trapezoidal); anillos de piedra en los muros; escalinatas y templo bajo al fondo.
- **Titeres**: torso como prisma, cabeza icosaedrica, extremidades como prismas de 6 caras; penacho con 5-7 plumas conicas; maxtlatl y yugo de cadera en colores planos.
- **Paleta**: arena `#d9b36c`, piedra caliza `#b9a88a`, estuco rojo `#9e3b2f`, verde jade `#2f7a5b`, azul turquesa `#2c7a8c`, obsidiana `#2a2630`, oro `#e0a83a`, hueso `#f0e6d2`.
- **Render**: `MeshLambertMaterial`/`MeshStandardMaterial` con `flatShading: true`, sin mapas de textura; entorno en `three.js` r170 fijado por import map.
- **Camaras**: preset `court` (elevada tres cuartos), `follow` (sigue la cadera de la persona principal), `ring` (detalle del anillo).

## 6. Determinismo

- Nada de `Math.random()` sin semilla; la pelota y la camara usan funciones del tiempo del clip.
- El visor expone:

```js
window.__pv = {
  ready: Promise,        // resuelve cuando el clip y la escena estan montados
  setFrame(n),           // salta al frame n y renderiza
  frameCount, fps,       // metadatos cargados
  captureDataURL(),      // PNG data URL del canvas
};
```

- `?frame=N` congela el visor en un frame.
- El render headless usa `deviceScaleFactor=1`, `preserveDrawingBuffer` no es necesario si se captura justo despues de `render()` (se usa `page.screenshot` sobre el canvas o `canvas.toDataURL` tras forzar `render()`).

### 6.1. Visor de personajes 360°

`viewer/character.html` inspecciona un `character@2` en pose neutral con órbita, zoom y
vistas predefinidas. Expone su propia API determinista:

```js
window.__pvCharacter = {
  ready: Promise,        // resuelve cuando el/los personaje(s) estan montados
  setView(name),         // "front" | "side" | "back" | "three_quarter"
  setIdle(on),           // activa/desactiva la animacion de prueba (idle)
  captureDataURL(),      // PNG data URL del canvas
  triangles, name,       // presupuesto de triangulos y nombre del personaje
};
```

- `?character=url` carga un personaje; `?a=url&b=url` compara dos (version A vs B).
- La pose neutral vive en `viewer/src/neutral-pose.js` y coincide con `RIG_JOINTS`
  (verificado por `tests/test_viewer.py`).

## 7. Manejo de errores

- Errores de entrada -> `ValueError` con ruta y motivo (ej. "faltan landmarks 23/24 en frame 12").
- Dependencias de render ausentes -> mensaje con el comando exacto para instalarlas y codigo de salida 2.
- `ingest` acepta una carpeta y concatena archivos `*.json`/`*.pose` en orden lexicografico.

## 8. Puntos de extension

- **Nueva fuente de pose**: implementar `Loader` en `ingest/` y registrarlo; nada mas cambia.
- **Nuevo rig**: ampliar `RIG_JOINTS`/`BONES` y el mapeo en `skeleton.py`; el visor solo conoce nombres de articulacion.
- **Nuevo preset de escena**: un modulo en `viewer/src/scenes/` que devuelva un `THREE.Group` y metadatos de camara.


---

## 9. Arquitectura objetivo: estudio 3D y producción narrativa

Las secciones anteriores documentan el pipeline existente de captura/retarget y render. Esta sección describe la evolución objetivo; no afirma que estos componentes estén implementados.

### 9.1 Responsabilidades

| Componente | Responsabilidad |
| --- | --- |
| Blender | Fuente editable de personajes, rigs, materiales, texturas, utilería, escenarios y animaciones; automatización mediante Python; exportación GLB/glTF |
| Three.js | Visor/editor web, carga de GLB, inspección 360°, composición, cámaras, animación y render de ejecución |
| Python | CLI, JSON Schema, gestión de proyectos y activos, invocación de Blender, validación y orquestación |
| Playwright | Captura determinista del visor Three.js en Chromium headless |
| FFmpeg | Mezcla, música, efectos, subtítulos y codificación/verificación MP4 |
| TTS | Generación de voz por personaje, con proveedor intercambiable y caché |

Blender es fundamental para la autoría y control de calidad 3D. Three.js no lo sustituye: ofrece una experiencia ligera de inspección y ejecución. Los archivos .blend se conservan como fuentes editables y GLB como activos de intercambio/ejecución.

### 9.2 Flujo de activos y producción

~~~text
referencias fotográficas + descripción
  -> asistente IA -> character@2
  -> validación -> plantilla/generador Blender -> rig y materiales -> GLB
  -> visor Three.js -> revisión humana -> biblioteca aprobada

brief de escenario -> scene@1/court@1
  -> constructores y Blender -> GLB -> visor -> aprobación

biblioteca de activos + motion@1 + story@1
  -> director/timeline -> cámaras, acciones y diálogos
  -> audio/TTS + subtítulos -> Three.js/Playwright
  -> FFmpeg -> MP4 + manifiesto
~~~

### 9.3 Estudio de personajes

El editor debe mostrar un fondo/iluminación de estudio, órbita 360°, zoom, vistas ortogonales y tres cuartos, pose neutral y animaciones de prueba. Debe permitir inspeccionar silueta, proporciones, vestuario, materiales y accesorios, comparar versiones y aprobar/rechazar cambios.

La IA genera una especificación estructurada; un generador versionado la convierte en geometría mediante plantillas paramétricas, scripts Blender y/o activos externos autorizados. La fotografía no determina por sí sola toda la geometría oculta: las inferencias deben distinguirse de rasgos observados y quedar sujetas a corrección humana.

### 9.4 Escenarios y actuación

Los escenarios son documentos declarativos y activos editables en Blender, con previsualización y aprobación en Three.js. La biblioteca de animaciones incluye acciones cotidianas y reacciones; MediaPipe sigue disponible para capturar movimientos y alimentar motion@1, sin ser requisito por episodio.

### 9.5 Render de historias

story@1 se valida antes de ejecutar. El director convierte planos, cámaras, acciones, diálogos y tiempos en una timeline determinista. Playwright controla el visor mediante una API estable; FFmpeg integra audio y subtítulos. Cada render genera MP4 y manifiesto con versiones, hashes, configuración y entradas utilizadas.

### 9.6 Política de render

El render principal de episodios será Three.js/Playwright mientras satisfaga la calidad y los efectos requeridos. Blender permanece como herramienta de autoría, rigging, animación y validación. Renderizar episodios dentro de Blender solo se considerará si una prueba comparativa demuestra una necesidad concreta.
