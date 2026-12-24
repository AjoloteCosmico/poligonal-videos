# ADR-0004 — Nuevos esquemas `character@1` y `scene@1`

- **Estado:** aceptada
- **Fecha:** 2026-12-24

## Contexto

El diseño del personaje (colores, proporciones, vestuario, glifos) y la dirección de escena
(cámara, iluminación, cancha, overlays, formato) son datos que el usuario debe poder editar y
reutilizar, independientes del clip de pose. Meterlos en el código o en el `skeleton-clip@1`
mezcla responsabilidades e impide que una IA genere escenas o personajes de forma autónoma.

## Decisión

Se añaden dos esquemas JSON puros y versionados:

- **`character@1`** — diseño de un personaje (paleta por cultura, proporciones, colores,
  vestuario, tocado/penacho, glifo).
- **`scene@1`** — dirección de escena (formato/resolución, cancha, cámara, iluminación,
  overlays, pelota).

Ambos son editables a mano y desde el editor web, y están documentados en
[`DATA_FORMAT.md`](../DATA_FORMAT.md) y en
[`instructivo_diseno.md`](../../instructivo_diseno.md), de modo que una IA pueda generarlos
leyendo un solo archivo.

## Consecuencias

- Positivas: separación diseño/render; activos reutilizables entre clips; generación
  automatizable por IAs.
- Negativas: dos esquemas más que mantener y validar (la validación programática llega en
  Fase 2).
- Alternativas descartadas: incrustar el diseño en el `skeleton-clip@1` (acopla render y
  diseño); parámetros sueltos en la CLI (no versionables ni reutilizables).
