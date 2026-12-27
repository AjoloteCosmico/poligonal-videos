# ADR-0009: Cuerpo base de MakeHuman/MPFB

- **Estado:** propuesta (se acepta al pasar la compuerta C)
- **Fecha:** 2026-12-27

## Contexto
El generador propio une tubos y esferas: no se ve humano y la textura no lo corrige. Su
armadura queda sin jerarquía y sin huesos para cabeza, manos y pies, y usa Y como altura
dentro de Blender. El visor web no carga el GLB.

## Decisión
Cuerpo, pesos, rig `game_engine` y morfos de MPFB (datos CC0), horneados a una malla de pocos
polígonos. Contrato nuevo `character@3` (bloques `body` y `face` de morfos) y `pose-clip@2`
(coordenadas de mundo). Presupuesto: cuerpo ≤ 5,000, total ≤ 8,000 triángulos; textura 512×512.

## Consecuencias
Se retira la construcción de malla y armadura de `generator.py` y del driver actual. Se conserva
`character@2` como lectura heredada, con migración a `@3`. MPFB (GPL) se usa como herramienta de
autoría; no se distribuye su código. Ver `../ESQUELETO_PARAMETRIZABLE.md`.
