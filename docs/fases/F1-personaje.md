# F1: Estudio de personajes

**Objetivo:** convertir referencias (fotos + descripción) en un personaje 3D recurrente:
especificación estructurada, activo Blender riggeado, GLB, visor 360° y aprobación humana.
Leer: `../PLAN.md` §6, `../PRODUCCION_NARRATIVA.md` §4, `../IDENTIDAD_VISUAL.md`.

## Tareas

- [ ] **F1.1** Contrato `character@2` en `src/poligonal_videos/character.py`: identidad estable,
  apariencia paramétrica, referencias autorizadas, rasgos observados/inferidos, decisión de
  generación y activos asociados. Con validación, ejemplos y pruebas.
- [ ] **F1.2** Recopilar referencias autorizadas (vistas frontal, lateral, tres cuartos) fuera del
  repo y registrar procedencia/licencia en `docs/LICENCIAS.md`.
- [ ] **F1.3** IA produce la especificación `character@2` separando rasgos **observados**,
  **inferidos** (con confianza), **decisiones** artísticas y **dudas** a confirmar.
- [x] **F1.4** Generador versionado (plantilla/script Blender) convierte la especificación en un
  cuerpo riggeado: malla continua, pesos, 1 500–3 000 triángulos. Fuente `.blend` versionada.
- [x] **F1.5** Materiales y textura atlas de 256×256 según la identidad visual; piezas
  intercambiables (yugo, maxtlatl, rodillera, tocado…). Atlas determinista `texture.py`
  (celda por material), UVs empaquetadas en `character-mesh@2` (ADR-0008).
- [x] **F1.6** Exportación GLB con nombres y convenciones estables (fuente `.blend` editable).
- [x] **F1.7** Visor/editor 360°: órbita, zoom, vistas frontal/lateral/trasera/tres cuartos,
  pose neutral, animaciones de prueba y comparación de versiones. Implementado en
  `viewer/character.html` + `viewer/src/character-viewer.js` (API `window.__pvCharacter`,
  pose neutral en `neutral-pose.js`, comparación `?a=..&b=..`). Evidencia: `showcase/F1/*.png`.
- [ ] **F1.8** Comando `preview character.json` → hoja con frente, lado, espalda y giro 360°,
  e impresión de presupuesto (triángulos y tamaño de textura).
- [ ] **F1.9** Guardar JSON, GLB, referencias autorizadas y manifiesto con versiones/hashes.

## Terminada cuando

- [ ] Un `character@2` válido produce un GLB riggeado inspeccionable en el visor 360°.
- [ ] Cambiar solo `character.json` produce dos jugadores de equipos distinguibles en pantalla
  de celular.
- [ ] La especificación distingue rasgos observados de inferidos y lista las dudas.
- [ ] Triángulos y tamaño de textura medidos e impresos por `preview`.
- [ ] **(humano)** Aprobado el aspecto frente a las referencias.
- [ ] Se cumple la definición común (PLAN §10).
