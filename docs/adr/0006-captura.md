# ADR-0006: Captura asistida y biblioteca de movimientos

- **Estado:** propuesta (se cierra en F2.3)
- **Fecha:** 2026-12-25

## Decisión
Extraer clips cortos hacia `motion@1` con revisión humana. Probar primero SAM 3D Body, con
MediaPipe de respaldo. No usar en producción modelos de licencia no comercial (GVHMR, SMPL).

## Consecuencias
Requiere GPU para la opción preferida y suavizado temporal propio.
