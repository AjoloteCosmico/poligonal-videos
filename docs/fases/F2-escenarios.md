# F2: Estudio de escenarios y utilería

**Objetivo:** brief + referencias → `scene/court@2` → Blender/constructores → GLB → visor/editor
→ revisión y aprobación. Leer: `../ESCENARIOS.md` y `../DATA_FORMAT.md` §6/§8.

## Tareas
- [ ] **F2.1** Definir y versionar el contrato de escenario (`scene@2` o `court@2`, decidir por
  ADR antes de codificar), con unidades en metros, medidas `medida`/`estimada`/`inventada` y
  procedencia.
- [ ] **F2.2** Constructor paramétrico en Blender (sustituye las cotas fijas de `court.js`).
- [ ] **F2.3** Piezas: taludes, muros, banquetas, escalinatas, marcadores, templos, vegetación,
  gradas y objetos urbanos.
- [ ] **F2.4** Atlas de texturas compartido y cielos por hora del día.
- [ ] **F2.5** Prompt y guía para que una IA con visión llene el JSON desde fotos.
- [ ] **F2.6** `preview court.json` → render desde vistas fijas y desde la cámara de la foto.
- [ ] **F2.7** Visor/editor web: órbita, zoom, cámaras de referencia y comparación de versiones.
- [ ] **F2.8** Primera cancha real y una inventada en estilo urbano; utilería reutilizable.

## Terminada cuando
- [ ] Una IA genera un `court` válido desde 4–8 fotos sin editar código.
- [ ] Máximo 3 rondas de corrección hasta que coincida en lo principal.
- [ ] Cada medida indica si es `medida`, `estimada` o `inventada`.
- [ ] Menos de 15,000 triángulos.
- [ ] Ambas canchas salen del mismo constructor.
- [ ] **(humano)** Se reconoce la cancha real al compararla con la foto.
- [ ] Se cumple la definición común (PLAN §10).
