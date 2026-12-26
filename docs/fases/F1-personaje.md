# F1: Personaje de prueba y estilo parametrizable

**Objetivo:** un jugador que se vea como se quiere, antes de construir nada más.
Leer: `../IDENTIDAD_VISUAL.md`, `../ESQUEMAS_V2.md`.

## Tareas
- [ ] **F1.1** Tres bocetos (imagen) del mismo jugador con distinta dosis urbana:
  `showcase/F1/bocetos/`. **(humano)** elige uno.
- [ ] **F1.2** Definir el esqueleto canónico con rotaciones (`rig: pv-humanoid@1`) y escribir ADR.
- [ ] **F1.3** Cuerpo base GLB: malla continua, con pesos, 1,500–3,000 triángulos. Hecho con un
  script reproducible (p. ej. Blender en modo consola) y fuente versionada.
- [ ] **F1.4** Textura atlas de 256×256 (cara, piel, ropa) pintada según la identidad visual.
- [ ] **F1.5** Piezas intercambiables: yugo, maxtlatl/fajado, rodillera, antebrazo, tocado.
- [ ] **F1.6** `style@1` en el visor: resolución de textura, filtrado, sombreado, niebla, color,
  contorno y resolución interna.
- [ ] **F1.7** `skeleton-clip@2` (rotaciones + posición de raíz) y conversión desde el `@1`.
- [ ] **F1.8** `character@2` con validación en `schemas/`.
- [ ] **F1.9** Comando `preview character.json` → hoja con frente, lado, espalda y giro 360°.

## Terminada cuando
- [ ] El personaje camina con un clip de prueba sin huecos ni articulaciones volteadas.
- [ ] Cambiar solo `style.json` produce 3 aspectos claramente distintos.
- [ ] Cambiar solo `character.json` produce 2 jugadores de equipos distinguibles.
- [ ] Se reconoce a cada equipo en una pantalla de celular.
- [ ] Triángulos y tamaño de textura medidos e impresos por `preview`.
- [ ] **(humano)** Aprobado el aspecto frente a los bocetos.
- [ ] Se cumple la definición común (PLAN §5).
