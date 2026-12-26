# Plan del proyecto poligonal-videos

> **Plan 4.0 — producción narrativa, estudio de personajes y activos 3D.**
> El estado real de implementación se consulta en [ROADMAP.md](ROADMAP.md).
> La planeación ampliada está desarrollada en [PRODUCCION_NARRATIVA.md](PRODUCCION_NARRATIVA.md).

## 1. Visión

Construir un estudio pequeño para producir series de videos cortos, explicativos, promocionales y narrativos, con personajes 3D recurrentes, escenarios reutilizables, actuaciones, cámaras, diálogos, voces y subtítulos. Los formatos principales serán 9:16 y 16:9.

Una persona debe poder proporcionar fotografías de referencia, obtener con ayuda de IA una propuesta estructurada de personaje, revisar y corregir el resultado en un visor/editor 3D, aprobarlo y reutilizarlo en episodios. El mismo principio aplica a escenarios y utilería. Después, una historia estructurada debe convertirse en MP4 mediante un único comando.

El proyecto conserva su capacidad original de procesar video real y extraer movimiento. Esa capacidad alimentará una biblioteca de animaciones; no será requisito para producir cada episodio.

## 2. Principios de producto

1. **Primero los cimientos, después el primer episodio.** No se produce el video de prueba hasta tener una base sólida de personajes, escenarios, animaciones, contratos y render.
2. **Blender es fundamental.** Es el entorno de autoría 3D, modelado, rigging, materiales, texturas, animación, corrección y exportación de activos.
3. **Three.js es el visor y motor de ejecución.** Permite inspeccionar activos, editar parámetros, componer escenas, reproducir animaciones y renderizar de forma automatizada.
4. **Python orquesta.** Gestiona contratos, validaciones, proyectos, bibliotecas, tareas Blender, historias, audio y pipeline.
5. **JSON es el contrato.** La IA y los editores producen datos estructurados y versionados; no código arbitrario ni mallas opacas.
6. **Constructores y activos interoperables.** Los parámetros se traducen a geometría mediante generadores controlados; los activos 3D editables se conservan en Blender y se exportan a GLB/glTF.
7. **Revisión humana antes de aprobar.** Los personajes y escenarios deben verse, inspeccionarse y aprobarse visualmente.
8. **Determinismo y trazabilidad.** El mismo conjunto de entradas, activos y configuración debe producir un resultado reproducible; cada render conserva manifiesto y versiones.
9. **Local primero.** El trabajo pesado corre en las computadoras de producción; los editores web facilitan el diseño y la revisión.
10. **IA como asistente, no caja negra.** La IA propone personajes, escenarios e historias; el sistema valida y una persona puede corregirlos.

## 3. Arquitectura tecnológica

| Componente | Responsabilidad principal |
| --- | --- |
| Blender + Python API | Autoría 3D, modelado, rigging, materiales, texturas, animación, corrección y exportación GLB |
| Three.js | Visor/editor web, composición de escenas, cámaras, reproducción y render de ejecución |
| Python | CLI, contratos, validación, orquestación, gestión de activos e integración de etapas |
| Playwright/Chromium | Render headless reproducible del visor Three.js |
| FFmpeg | Montaje, mezcla, subtítulos, codificación y verificación del MP4 |
| TTS intercambiable | Voces persistentes por personaje y generación de diálogos |
| MediaPipe | Fuente opcional de captura de movimiento para ampliar la biblioteca |

Blender no se excluye ni se reemplaza por Three.js. Three.js no sustituye el entorno profesional de creación y corrección de activos. El render principal de episodios se hará con Three.js mientras cumpla los requisitos; solo se evaluará render en Blender para necesidades demostrables mediante una prueba comparativa.

## 4. Flujo de producción objetivo

~~~text
fotografías + descripción
        -> IA asistente -> character@2
        -> validación -> Blender (generación, modelado, rig, materiales)
        -> GLB -> visor/editor -> revisión y aprobación
        -> biblioteca de personajes

brief + referencias de escenario
        -> scene/court JSON -> Blender/constructores -> GLB
        -> visor/editor -> revisión y aprobación -> biblioteca de escenarios

captura opcional -> pose-clip@1 -> skeleton-clip@1 -> motion@1
biblioteca de personajes + escenarios + animaciones
        -> story@1 -> dirección de planos/cámaras/acciones/diálogos
        -> TTS + música + SFX + subtítulos
        -> Three.js/Playwright -> FFmpeg -> MP4 + manifiesto
~~~

## 5. Fases y dependencias

| Fase | Objetivo | Depende de | Criterio visible |
| --- | --- | --- | --- |
| F0 | Base técnica y pipeline verificable | — | Instalación reproducible, CLI base, validaciones, visor y prueba de render técnico |
| F1 | Estudio de personajes | F0 | Crear desde referencias, generar/editar especificación, activo Blender riggeado, GLB y visor 360° |
| F2 | Estudio de escenarios y utilería | F0, F1 | Diseñar, inspeccionar y aprobar escenario reutilizable |
| F3 | Biblioteca de animaciones | F0, F1 | Catálogo compatible de idle, talking, walking, sitting y reacciones; captura opcional |
| F4 | Motor narrativo y dirección | F1, F2, F3 | story@1, timeline, diálogos, acciones, planos y cámaras validados |
| F5 | Audio, subtítulos y render de episodio | F4 | Voces persistentes, mezcla, subtítulos y MP4 reproducible |
| F6 | Primer episodio de prueba | F5 | Dos personajes aprobados, escenario aprobado y un comando produce el episodio |
| F7 | Producción por lotes y series | F6 | Reutilización de activos, cola de render, manifiestos y continuidad |
| F8 | IA asistida de extremo a extremo | F7 | IA propone personajes, escenarios e historias; validación y aprobación humana |

**Regla de bloqueo:** F6 no puede comenzar hasta que F1, F2, F3, F4 y F5 tengan sus criterios de aceptación satisfechos. El primer video no debe usarse como sustituto de la base de personajes ni del editor.

## 6. Requisito central: creación de personajes desde fotografías

El usuario entrega una o más imágenes y una descripción. La IA genera un documento character@2 que distingue rasgos observados, inferencias, confianza, decisiones estilísticas y dudas que requieren confirmación. Un generador versionado convierte la especificación en un personaje 3D mediante plantillas y scripts de Blender, constructores paramétricos y, cuando convenga, modelos externos con licencia.

El resultado debe ser riggeable, editable y exportable. El visor/editor web permite órbita 360°, zoom, vistas, inspección de proporciones, materiales y ropa, pruebas de pose/animación, comparación de versiones y aprobación. Blender sigue disponible para corrección avanzada.

Una sola fotografía no contiene toda la información tridimensional: se admitirán varias vistas y corrección manual. No se prometerá reconstrucción perfecta automática.

## 7. Movimiento, historia y audio

La biblioteca de animaciones será la vía principal para actuación cotidiana: idle, breathing, standing, sitting, walking, talking, listening, nodding, pointing, laughing, surprised, annoyed y arguing. MediaPipe y el retargeting existentes se conservan como fuente opcional de nuevos movimientos.

story@1 describe elenco, activos, escenario, planos, cámaras, acciones, animaciones, diálogos, voces, música, efectos, subtítulos y formato. Las voces serán persistentes por personaje y el proveedor de TTS intercambiable. La primera prueba no dependerá de lip-sync avanzado.

## 8. Contratos de datos

Conservar pose-clip@1 y skeleton-clip@1. Mantener lectura de character@1 y scene@1 y documentar migraciones.

Formalizar gradualmente: character@2, asset@1, motion@1, voice@1, dialogue@1, story@1, camera@1, series@1 y style@1. Cada contrato tendrá JSON Schema, ejemplos, validación, versión explícita, pruebas y migración documentada. El detalle está en [DATA_FORMAT.md](DATA_FORMAT.md) y [PRODUCCION_NARRATIVA.md](PRODUCCION_NARRATIVA.md).

## 9. Identidad visual y responsabilidad

La dirección visual existente de [IDENTIDAD_VISUAL.md](IDENTIDAD_VISUAL.md) se conserva como referencia histórica y artística del proyecto. La estética de videojuego de principios de los 2000 debe expresarse como un conjunto de parámetros de geometría, texturas, materiales, iluminación, niebla, color, animación y cámara; no solo como bajo conteo de polígonos. style@1 separa estilo de identidad del personaje.

Registrar procedencia y licencia de modelos, texturas, animaciones, voces, música y fuentes. No subir fotografías, videos o audios personales sin autorización. Los contenidos históricos deben tener fuentes y revisión humana; distinguir claramente historia y ficción.

## 10. Definición de terminado

Cada fase requiere:
- pruebas automatizadas pertinentes (pytest, ruff check . y pruebas específicas);
- evidencia visible en showcase/FN/ y README de reproducción;
- documentación consistente con la implementación;
- manifiestos y versiones de activos cuando aplique;
- aprobación humana para hitos visuales.

## 11. Fuera de alcance inicial

Videojuego jugable, captura de movimiento en tiempo real, reconstrucción métrica perfecta desde una sola foto, generación autónoma sin revisión humana y render en la nube. Se podrán reconsiderar con evidencia y ADR.
