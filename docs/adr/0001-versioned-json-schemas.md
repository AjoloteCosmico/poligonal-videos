# ADR-0001 — Esquemas JSON versionados como contrato

- **Estado:** aceptada
- **Fecha:** 2026-12-24

## Contexto

El pipeline tiene varias etapas (ingesta, retarget, diseño, render) que deben poder
desarrollarse y ejecutarse por separado, incluso por equipos o IAs distintas. Sin un contrato
explícito, cada etapa acopla a la representación interna de la anterior.

## Decisión

Cada frontera del pipeline se define como un **esquema JSON versionado** con un campo
`"schema"` que identifica nombre y versión (ej. `"poligonal-videos/pose-clip@1"`). Los esquemas
son:

- `pose-clip@1` — pose normalizada (33 landmarks MediaPipe).
- `skeleton-clip@1` — esqueleto 3D en mundo (18 articulaciones / 17 huesos).
- `character@1` — diseño del personaje (ADR-0004).
- `scene@1` — dirección de escena (ADR-0004).

La versión se incrementa (no se edita) ante cambios incompatibles.

## Consecuencias

- Positivas: las etapas se desacoplan; las IAs pueden generar activos leyendo un solo
  instructivo; la validación es centralizable.
- Negativas: mantener varias versiones de esquema tiene coste si no se migra a tiempo.
- Alternativas descartadas: pasar objetos Python serializados (pickle) entre etapas (frágil,
  no portable); usar un único esquema monolítico (mezcla responsabilidades).
