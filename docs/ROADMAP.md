# Roadmap: tablero de estado

Actualizado: 2026-12-26. La visión está en [PLAN.md](PLAN.md) y el diseño de producción en [PRODUCCION_NARRATIVA.md](PRODUCCION_NARRATIVA.md).

**Fase activa: F0 — base técnica.** No se inicia el primer episodio hasta completar los cimientos de personajes, escenarios, animación, narrativa y audio.

| Fase | Estado | Entregable verificable | Bloquea |
| --- | --- | --- | --- |
| F0 Base técnica | ⬜ pendiente | Instalación reproducible, CLI base, validadores, visor y render técnico de prueba | Todas |
| F1 Estudio de personajes | ⬜ pendiente | Especificación desde fotos, generación Blender, rig, GLB, visor 360° y aprobación | F2, F3, F4 |
| F2 Estudio de escenarios | ⬜ pendiente | Escenario editable, utilería, GLB, cámaras de referencia y aprobación | F4 |
| F3 Biblioteca de animaciones | ⬜ pendiente | Clips reutilizables y catálogo por rig; captura MediaPipe opcional | F4 |
| F4 Motor narrativo | ⬜ pendiente | story@1, validación, timeline, planos, acciones y cámaras | F5 |
| F5 Audio y render de episodio | ⬜ pendiente | Voces persistentes, música/SFX, subtítulos y pipeline MP4 | F6 |
| F6 Primer episodio | ⬜ bloqueado por F1–F5 | Dos personajes aprobados, escenario aprobado, historia y un comando reproducible | F7 |
| F7 Producción por lotes | ⬜ pendiente | Cola de render, manifiestos, recuperación y continuidad de serie | F8 |
| F8 IA asistida | ⬜ pendiente | Propuestas de personajes/escenarios/historias con validación y aprobación humana | — |

Estados: ⬜ pendiente · 🟨 en curso · 🟦 esperando aprobación humana · ✅ aprobada · ⛔ bloqueada.

## Reglas de avance

- No marcar una fase como terminada por tener solo documentación o un prototipo aislado.
- Cada fase debe producir evidencia funcional y visual en showcase/FN/.
- Las aprobaciones de apariencia, identidad y calidad corresponden a una persona.
- F6 no se adelanta: el primer video es consecuencia de una base aprobada, no un atajo para construirla.
- No crear ramas adicionales: el desarrollo continúa sobre main.

## Bloqueos y decisiones pendientes

- [ ] Inventario de sistema operativo, GPU y VRAM de las computadoras de producción.
- [ ] Elegir estrategia técnica de generación 3D asistida por IA y validar licencias antes de adoptarla.
- [ ] Determinar si se usará TTS local, remoto o ambos; comparar calidad, costo y derechos de uso.
- [ ] Definir ubicación privada de fotografías y referencias personales.
- [ ] Elegir escenario y personajes iniciales para la primera producción.
- [ ] Confirmar licencias de modelos, texturas, animaciones, música y tipografías.
- [ ] Identificar quién aprueba referencias históricas/culturales cuando el contenido lo requiera.

## Bitácora

| Fecha | Quién | Qué |
| --- | --- | --- |
| 2026-12-25 | Claude | Plan 3.0, identidad visual y diseño de captura y escenarios. Sin cambios de código. |
| 2026-12-26 | ChatGPT | Reestructuración documental hacia estudio de personajes, Blender como autoría 3D, escenarios, motor narrativo y producción por comando. Sin cambios de código. |
