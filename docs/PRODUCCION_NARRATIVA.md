# Producción narrativa y estudio de personajes

Documento rector para evolucionar poligonal-videos hacia un estudio de producción audiovisual asistido por IA. Complementa PLAN.md, ROADMAP.md, ARCHITECTURE.md, DATA_FORMAT.md e IDENTIDAD_VISUAL.md. Esta planeación no implica que las fases estén implementadas: el estado real se registra en ROADMAP.md.

## 1. Objetivo del producto

Crear series de videos cortos con personajes 3D recurrentes, escenarios reutilizables, diálogos, actuaciones, cámaras, voces y subtítulos. El proceso debe ser declarativo, reproducible y ejecutable desde un único comando de CLI.

El primer objetivo no es producir un video aislado a cualquier costo. Es construir una base que permita crear personajes desde fotografías, inspeccionarlos y aprobarlos en un visor/editor 3D, diseñar escenarios, y después producir episodios reutilizando esos activos.

## 2. Blender es fundamental: arquitectura híbrida

Blender será el entorno profesional de autoría 3D y control de calidad. No se excluye ni se limita a una herramienta incidental.

### Blender: creación y preparación de activos
- Modelado de personajes, anatomía estilizada, ropa, cabello, accesorios, utilería y escenarios.
- Retopología y control de presupuesto geométrico cuando proceda.
- UVs, materiales y texturas pequeñas coherentes con el estilo visual.
- Armatures, pesos, rigging, pruebas de deformación y corrección.
- Creación, limpieza y exportación de animaciones.
- Inspección y corrección manual de modelos generados o asistidos por IA.
- Exportación interoperable mediante glTF/GLB, con nombres y convenciones estables.
- Automatización mediante Python y ejecución headless para tareas repetibles.

Los archivos .blend son fuentes editables; los .glb son entregables para el visor y el render en tiempo de ejecución.

### Three.js: visor y motor de ejecución
- Cargar GLB/glTF y sus animaciones.
- Presentar personajes, escenarios y utilería en tiempo real.
- Inspección visual con órbita, zoom, vistas y comparación.
- Reproducir acciones, poses y diálogos.
- Componer planos, cámaras, transiciones y overlays.
- Exponer una API determinista para render headless con Playwright.

### Python: orquestación
Validar JSON Schema, administrar proyectos y bibliotecas, invocar Blender, preparar historias, timelines, audio y subtítulos, ejecutar render/postproducción y verificar resultados.

### FFmpeg y voz
FFmpeg mezcla, normaliza, incorpora música, efectos y subtítulos, y codifica el MP4. El TTS debe ser intercambiable entre proveedores locales y remotos. El audio generado debe poder cachearse por texto, voz, configuración y versión del proveedor.

No migrar todo el render a Blender por anticipado. Three.js será el renderizador principal mientras cumpla los requisitos. Blender seguirá siendo fundamental para crear, riggear, corregir y validar activos. Evaluar render en Blender solo mediante una prueba comparativa si aparecen necesidades que Three.js no cubra.

## 3. Flujo de producción

1. Fotografías y descripción -> IA asistente -> propuesta character@2.
2. Validación -> generador/plantillas Blender -> rig, materiales y animaciones -> GLB.
3. Visor/editor 3D -> revisión humana -> biblioteca de personajes aprobados.
4. Brief y referencias de escenario -> JSON de escenario -> constructores/Blender -> GLB.
5. Visor/editor de escenarios -> revisión humana -> biblioteca aprobada.
6. Guion humano o IA -> story@1 -> validación semántica.
7. Director de escena -> timeline, acciones, cámaras, diálogos y recursos.
8. Three.js + Playwright -> secuencia audiovisual.
9. TTS, música, SFX, subtítulos y FFmpeg -> MP4 + manifiesto reproducible.

Los personajes y escenarios se crean una vez y se reutilizan en múltiples episodios.

## 4. Estudio de personajes: requisito previo al primer episodio

No basta con aceptar un JSON válido. El sistema debe convertirlo en un activo visible, inspeccionable y editable.

### 4.1 Entrada de referencia
- Una o más fotografías proporcionadas por el usuario.
- Descripción opcional de rasgos, vestuario, estilo y elementos que deben conservarse.
- Vistas frontal, lateral y tres cuartos cuando existan.
- Confirmación de que se cuenta con autorización para utilizar la imagen y publicar el personaje cuando aplique.

### 4.2 Asistencia de IA
La IA produce una especificación estructurada, no una malla opaca ni código arbitrario. Debe separar rasgos observables, rasgos inferidos con nivel de confianza, decisiones artísticas y datos que requieren confirmación. Debe poder actualizarse mediante instrucciones en lenguaje natural y conservar historial reversible.

Una fotografía no contiene toda la información de un cuerpo 3D. El proceso debe admitir varias vistas, estimaciones y corrección manual; no prometer reconstrucción perfecta desde una sola imagen.

### 4.3 Generación del activo
La especificación describe intención, parámetros, referencias y decisiones; un generador versionado la traduce a geometría. Se pueden combinar constructores paramétricos, plantillas de Blender, modelos externos o generados por IA y corrección manual. Cualquier malla externa debe ser inspeccionable, riggeable, exportable y registrar procedencia y licencia.

### 4.4 Visor/editor obligatorio
Antes de aprobar un personaje se debe poder:
- Verlo con iluminación y fondo de estudio.
- Girarlo 360 grados y hacer zoom.
- Cambiar vistas frontal, lateral, trasera y tres cuartos.
- Revisar silueta, proporciones, materiales, colores, ropa y accesorios.
- Probar pose neutral y animaciones básicas.
- Comparar versiones y aprobar o rechazar cambios.
- Guardar JSON, GLB, referencias autorizadas y manifiesto.

La interfaz web será la herramienta cotidiana de inspección y edición paramétrica; Blender queda disponible para corrección artística y técnica avanzada.

### 4.5 Identidad persistente
Cada personaje tendrá ID estable, versión, activo GLB, rig, escala, materiales, animaciones compatibles, referencia de voz y metadatos de continuidad. No usar el nombre visible como identificador.

## 5. Escenarios y utilería

Los escenarios siguen el mismo principio: definición declarativa, constructores paramétricos y activos GLB preparados en Blender. El editor permite elegir plantillas, colocar y transformar objetos, cambiar materiales e iluminación, guardar cámaras, inspeccionar y aprobar versiones. Las fotos son referencias, no garantía de reconstrucción métrica exacta; registrar medidas inferidas e incertidumbre.

## 6. Animación y actuación

Crear primero una biblioteca reutilizable: idle, breathing, standing, sitting, walking, talking, listening, nodding, pointing, laughing, surprised, annoyed, arguing, gestos de manos, miradas y reacciones.

Cada clip tendrá ID, versión, rig compatible, duración, origen, licencia y etiquetas. Se puede crear en Blender, adquirir con licencia o capturar desde video mediante MediaPipe y retargeting. Se conservan pose-clip@1 y skeleton-clip@1: la captura deja de ser requisito de cada episodio y se convierte en fuente opcional para ampliar la biblioteca.

Para el primer diálogo se pueden usar clips talking/idle/reaction; el lip-sync avanzado no será bloqueo inicial.

## 7. Historia, dirección y audio

story@1 describe actores y activos, escenario, planos y duración, cámaras, acciones/animaciones, diálogos y tiempos, voz, música, efectos, subtítulos y formato de salida. No contiene código ejecutable: sus IDs apuntan a activos versionados.

El validador detecta personajes inexistentes, animaciones incompatibles, voces sin configurar, tiempos negativos, planos sin cámara y duraciones inconsistentes. Las voces mantienen identidad por personaje y proveedor intercambiable.

## 8. Contratos de datos

Conservar pose-clip@1 y skeleton-clip@1. Mantener lectura heredada de character@1 y scene@1 y documentar migraciones.

Formalizar contratos versionados:
- character@2: identidad, apariencia, parámetros de generación, rig, activo, materiales, animaciones, referencias y metadatos.
- asset@1: archivo, formato, licencia, procedencia, hash, versión y compatibilidad.
- motion@1: clips y metadatos de animación.
- voice@1: identidad/configuración de voz, sin secretos.
- dialogue@1: líneas, actor, voz, texto, tiempos y audio.
- story@1: guion y dirección audiovisual.
- camera@1: presets, transformaciones y movimientos.
- series@1: continuidad, elenco, voces, estilo y convenciones.
- style@1: reglas visuales separadas de personajes y escenarios.

Todos tendrán JSON Schema, ejemplos válidos e inválidos, versión explícita, migración y pruebas. No introducir cambios incompatibles en silencio.

## 9. Estética de videojuego de principios de los 2000

La referencia visual debe entenderse como un lenguaje completo, no solo como pocos polígonos: siluetas legibles, low-poly y flat shading controlado, texturas pequeñas, paletas limitadas, iluminación, niebla, sombras, materiales intencionales, timing estilizado y composición propia de machinima de videojuegos de principios de los 2000. style@1 se separa de la identidad del personaje. Se conserva la identidad visual histórica y cultural definida en IDENTIDAD_VISUAL.md; la nueva estética narrativa no debe borrar esa dirección.

## 10. Reproducibilidad, privacidad y licencias

Cada render produce manifiesto con versiones, hashes, configuración y comandos. No versionar fotografías, videos ni audios privados sin autorización. Registrar licencia y procedencia de modelos, texturas, voces, música y animaciones. Mantener secretos de proveedores fuera de JSON versionados.

## 11. Criterios previos al primer video

Antes del episodio deben estar aprobados:
1. Base de activos y contratos versionados.
2. Flujo de creación de personaje desde referencia.
3. Visor/editor de personajes y flujo de aprobación.
4. Biblioteca inicial de personajes exportados desde Blender.
5. Escenario reutilizable y su visor/editor.
6. Biblioteca mínima de animaciones.
7. Pipeline de historia, audio y render reproducible.

El episodio de prueba será breve: dos personajes propios, un escenario aprobado, tres planos, diálogo, voces persistentes, animaciones reutilizadas y subtítulos. Un solo comando debe generar MP4, audio intermedio y manifiesto.

## 12. Comando objetivo

La interfaz CLI final deberá ofrecer una operación equivalente a:

\`\`\`bash
poligonal-videos render-story \\
  projects/primera-produccion/stories/001.json \\
  --output projects/primera-produccion/output/001.mp4
\`\`\`

El comando solo se considerará listo cuando valide entradas y activos, reporte errores accionables, ejecute el render, verifique el MP4 y escriba el manifiesto. Este comando es una meta de diseño, no una funcionalidad ya implementada.
