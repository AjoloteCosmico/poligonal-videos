# Licencias y procedencia

Registro de dependencias, herramientas y assets externos. Regla del proyecto: **nada entra al
repositorio o al pipeline sin registrar aquí su procedencia y licencia** (ver AGENTS.md §10).

## Dependencias de Python

| Paquete | Versión (mín.) | Uso | Licencia |
| --- | --- | --- | --- |
| numpy | >=1.24 | Cálculo numérico del retarget | BSD-3-Clause |
| playwright | >=1.45 | Render headless del visor (extra `render`) | Apache-2.0 |
| imageio-ffmpeg | >=0.5 | Codificación de video (extra `render`) | BSD-2-Clause |
| pytest | >=8.0 | Pruebas (extra `dev`) | MIT |
| ruff | >=0.6 | Linter/formato (extra `dev`) | MIT |

## Herramientas externas

| Herramienta | Versión | Uso | Licencia |
| --- | --- | --- | --- |
| Blender | 5.3.1 | Autoría 3D, rigging, materiales y exportación GLB | GPL-3.0 (aplicación; los `.blend`/GLB generados son del autor) |
| FFmpeg | (gyan.dev essentials) | Postproducción y codificación | GPL/LGPL según build |
| Git LFS | 3.7.1 | Gestión de archivos binarios grandes | MIT |
| MediaPipe | (opcional) | Captura de movimiento | Apache-2.0 |

## Assets y contenido

| Asset | Origen | Licencia | Notas |
| --- | --- | --- | --- |
| three.js | vendorizado en `viewer/` | MIT | Ver ADR-0002 (sin CDN) |
| Fixtures de `examples/` | generados por el proyecto | CC0 / MIT | Sintéticos, sin datos personales |
| `showcase/F0/demo.mp4` | generado por `demo` | CC BY 4.0 | Clip sintético de prueba |

> **Ningún video, fotografía o audio personal se versiona.** Los archivos de `inputs/` son
> espacio de trabajo local y están excluidos de Git (`.gitignore`). Antes de usar una referencia
> personal en un personaje publicado se requiere autorización explícita.

## Aprobados para F1, pendientes de instalar

Completar versión y SHA-256 al descargar.

| Componente | Origen | Licencia |
| --- | --- | --- |
| MPFB | extensions.blender.org | GPL (código; solo herramienta de autoría) |
| MakeHuman system assets | static.makehumancommunity.org | CC0 |
| GLTFLoader r170 | three.js | MIT |
| Modelo Pose Landmarker (F3) | Google AI Edge | confirmar en su ficha |

## Por registrar (cuando se adopten)

- Modelos/texturas externos para la generación de personajes (F1).
- Clips de animación de la biblioteca (F3) y su origen/licencia.
- Voces TTS, música y efectos (F5) con su proveedor y derechos de uso.
- Tipografías usadas en rótulos y subtítulos.
