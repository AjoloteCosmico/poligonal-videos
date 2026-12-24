# ADR-0002 — Vender three.js en el repo (sin CDN)

- **Estado:** aceptada
- **Fecha:** 2026-12-24

## Contexto

El visor y el render headless dependen de three.js. Cargarlo desde un CDN rompe la
reproducibilidad: requiere red en el momento del render, puede cambiar la versión entre
ejecuciones y no garantiza el mismo resultado en otra máquina.

## Decisión

three.js se **vendea dentro del repo** (`viewer/vendor/`) a una versión fija (r170), y el
`index.html` usa un **import map** que apunta a los archivos locales. El render headless es
offline y determinista.

## Consecuencias

- Positivas: render reproducible sin red; versión fijada y versionable en git.
- Negativas: el repo crece (~1.3 MB); actualizar three.js requiere re-vender los archivos.
- Alternativas descartadas: CDN (no reproducible), empaquetador npm (dependencia de build
  innecesaria para un visor de un solo archivo).
