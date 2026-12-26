# ADR-0008 — UVs y atlas de textura en `character-mesh@2`

- **Estado:** propuesta
- **Fecha:** 2026-12-25

## Contexto

`character-mesh@1` (F1.4) emitía malla + armature con materiales planos por cara, sin
coordenadas UV. F1.5 exige "materiales y textura atlas de 256×256 con piezas
intercambiables" (IDENTIDAD_VISUAL §4): cada material ocupa una celda propia del atlas, de
modo que recolorar una pieza equivale a repintar su celda sin tocar la geometría.

## Decisión

1. Se añade `uvs` (una coordenada por vértice, empaquetada en la celda del material) a la
   malla. El esquema pasa de `character-mesh@1` a `character-mesh@2` (regla 7 del flujo:
   un cambio de esquema sube versión y se documenta).
2. El atlas es un PNG 256×256 RGBA generado de forma determinista (semilla = `generation.params.seed`)
   con sombreado "pintado a mano": degradado de oclusión hacia la base de la celda, grano leve
   y contorno oscuro de 2 px. Se escribe con la librería estándar (zlib + struct), sin PIL.
3. El empaquetado de celdas (`material_cells` + `pack_uv`) es código compartido entre
   `generator.py` (UVs) y `texture.py` (pintado), para que malla y textura coincidan por
   construcción.
4. El driver de Blender carga el PNG, lo conecta al Principled BSDF (Base Color, interpolación
   `Closest`) y aplica la capa UV `UVMap`.

## Consecuencias

- Positivas: piezas recolorables sin regenerar geometría; atlas reproducible y verificable
  (mismo seed -> mismos bytes); sin dependencias de imagen nuevas.
- Negativas: una sola capa UV por vértice (sin costuras ni splits), suficiente para el estilo
  low-poly pero limitante si una pieza necesita más resolución; el contorno oscuro de 2 px por
  celda invade levemente el borde de la celda contigua.
- Alternativas descartadas: un material plano por pieza sin atlas (no cumple F1.5); texturas
  por pieza separadas (más archivos y sin "atlas" único); usar PIL (dependencia innecesaria).
