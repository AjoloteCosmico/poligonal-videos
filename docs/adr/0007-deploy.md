# ADR-0007: Deploy desde el mismo repo

- **Estado:** propuesta
- **Fecha:** 2026-12-25

## Decisión
Editores en `viewer/`, rama `main`, publicados con GitHub Actions en GitHub Pages. Sin repo
aparte ni rama permanente: visor, editores y esquemas cambian juntos.

## Consecuencias
Sitio estático y público: nada de llaves ni datos personales. Se reconsidera un repo aparte si
aparece un backend con su propio ciclo.
