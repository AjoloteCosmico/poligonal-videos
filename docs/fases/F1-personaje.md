# F1: Estudio de personajes

**Objetivo:** convertir referencias (fotos + descripción) en un personaje 3D recurrente:
especificación estructurada, activo Blender riggeado, GLB, visor 360° y aprobación humana.
Leer primero: `../ESQUELETO_PARAMETRIZABLE.md`. Además: `../PLAN.md` §6, `../PRODUCCION_NARRATIVA.md` §4, `../IDENTIDAD_VISUAL.md`.

## Estado al 2026-12-27
Se conservan el contrato `character@2`, la especificación con observado/inferido y las vistas del
visor. **Se rehacen** la malla, el armature, el atlas y la carga en el visor (ADR-0009). Las
casillas antes marcadas en F1.4–F1.6 se reabren.

## Tareas (en orden; las compuertas están en la guía §12)

- [x] **F1.1** Contrato `character@2` con validación, ejemplos y pruebas.
- [ ] **F1.2** Referencias autorizadas (frontal, lateral, tres cuartos) y su permiso registrado.
- [ ] **F1.3** Especificación separando observado, inferido, decisiones y dudas.
- [ ] **F1.4a** Descargar e instalar MPFB y assets; registrar licencias y SHA-256. (guía §1)
- [ ] **F1.4b** Humano con rig `game_engine` por script; guardar jerarquía real. (§2–3)
- [ ] **F1.4c** Malla ≤ 5,000 triángulos sin geometría auxiliar. (§5)
- [ ] **F1.4d** Morfos de cuerpo y cara con `morph_map.json`. (§4)
- [ ] **F1.4e** Articulaciones por morfo (`base_body.joints.json`). (§6)
- [ ] **F1.4f** Enganches y puntos de contacto. (§3)
- [ ] **F1.5** Textura 512×512 con UVs del cuerpo y atavíos separados. (§9)
- [ ] **F1.6** Exportar GLB y prueba `check_glb`. (§7)
- [ ] **F1.7** Visor que carga el GLB, con deslizadores y poses de prueba. (§8)
- [ ] **F1.8** `character@3` y migración desde `@2`.
- [ ] **F1.9** Comando `preview` → hoja de vistas y giro 360° con cifras medidas.
- [ ] **F1.10** Parámetros iniciales desde foto. (§10)
- [ ] **F1.11** Guardar JSON, GLB y manifiesto con versiones y hashes.

## Terminada cuando

- [ ] El GLB está de pie (Y arriba), con jerarquía completa y ningún vértice sin peso.
- [ ] Cuerpo ≤ 5,000 y total ≤ 8,000 triángulos, medidos por `preview`.
- [ ] Al menos 10 morfos de cuerpo y 15 de cara editables en el navegador sin instalar nada.
- [ ] Con morfos en extremos, codos, rodillas, hombros y cadera doblan sin desfases.
- [ ] Las 5 poses de prueba se ven bien.
- [ ] Dos `character.json` dan dos jugadores claramente distintos en un celular.
- [ ] **(humano)** Aprobados el realismo, la identidad visual y el parecido.
- [ ] Se cumple la definición común (PLAN §10).
