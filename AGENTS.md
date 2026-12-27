# AGENTS.md: cómo continuar este proyecto

Para cualquier modelo de IA o persona que tome una tarea. Léelo completo antes de tocar algo.

## Qué es

Un estudio de producción audiovisual asistido por IA para crear personajes 3D recurrentes, escenarios, animaciones, historias y videos cortos. El proyecto conserva la captura de movimiento del juego de pelota mesoamericano como una fuente de animación y mantiene la identidad visual e histórica documentada.

## Orden de lectura

1. docs/ROADMAP.md: fase activa, dependencias y estado real.
2. docs/PLAN.md: visión, principios y fases.
3. docs/PRODUCCION_NARRATIVA.md: flujo de personajes, escenarios, historias y producción.
4. docs/fases/FN-*.md: documentación de la fase en la que se trabaja; verificar que siga alineada con el roadmap vigente.
5. Para personajes, esqueleto o captura: docs/ESQUELETO_PARAMETRIZABLE.md.
6. Según la tarea: docs/IDENTIDAD_VISUAL.md, docs/CAPTURA_MOVIMIENTO.md, docs/ESCENARIOS.md, docs/ESQUEMAS_V2.md, docs/DATA_FORMAT.md y ADR pertinentes.

## Reglas de trabajo

1. Trabaja sobre la rama main. No crees ramas adicionales ni cambies a otra rama sin una instrucción explícita del responsable.
2. Toma una tarea sin marcar de la fase activa. Respeta dependencias y criterios de aceptación.
3. Una tarea = un cambio pequeño con su prueba.
4. No marques [x] ni una fase como terminada sin evidencia reproducible (comando, archivo, captura o video).
5. Toda fase deja algo visible en showcase/FN/; sin eso no está terminada.
6. Los hitos visuales de personajes, escenarios y estilo requieren aprobación humana. Una IA no se autoaprueba.
7. No cambies un esquema sin subir su versión y escribir un ADR/migración.
8. Si una decisión es cara de revertir o falta un dato, anótalo en la sección de bloqueos del ROADMAP y pregunta. No inventes.
9. No subas videos originales, fotografías de terceros, referencias personales, pesos de modelos ni llaves de API.
10. Antes de agregar un modelo o asset externo, registra su procedencia y licencia en docs/LICENCIAS.md.
11. Los datos históricos que aparezcan en un video llevan fuente y revisión humana.
12. No adelantes el primer episodio: debe esperar a que personajes, escenarios, animaciones, motor narrativo y audio tengan una base aprobada.

## Herramientas y responsabilidades

- Blender es fundamental para modelado, rigging, materiales, texturas, animación, corrección y exportación de activos.
- Three.js sirve como visor/editor web y motor de composición/ejecución.
- Python coordina contratos, validaciones, Blender y pipeline.
- Playwright permite render headless reproducible del visor.
- FFmpeg realiza postproducción y codificación.
- MediaPipe sigue disponible para captura opcional de movimiento.

No sustituir Blender por Three.js ni asumir que una fotografía produce automáticamente un modelo 3D perfecto. Los archivos .blend son fuentes editables; GLB/glTF son formatos de intercambio y ejecución.

## Comandos actualmente documentados

~~~bash
pip install -e ".[dev]"
pytest
ruff check .
python -m http.server 8000   # visor: /viewer/index.html
~~~

Estos comandos describen el estado documentado del repositorio. El comando futuro de producción narrativa se define en docs/PRODUCCION_NARRATIVA.md; no debe anunciarse como disponible hasta que esté implementado y probado.
