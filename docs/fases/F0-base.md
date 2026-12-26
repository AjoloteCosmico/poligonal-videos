# F0: Base técnica y pipeline verificable

**Objetivo:** instalación reproducible, CLI base, validaciones, visor y prueba de render
técnico. Que lo que existe funcione bien y produzca un video.

## Tareas
- [ ] **F0.1** `skeleton.py`: `_fix_low_visibility` mezcla coordenadas de mundo (frame anterior)
  con coordenadas de imagen y luego vuelve a convertir. Heredar después de `_to_world`.
  Prueba: misma pose con una muñeca poco visible → la muñeca no se mueve.
- [ ] **F0.2** `_anchor_to_ground` pega cada cuadro al piso y borra los saltos. Usar un solo
  nivel de piso por clip. Prueba: subir todo el cuerpo → sube la pelvis.
- [ ] **F0.3** `_interpolate` casi nunca actúa. Reescribir el relleno de huecos (pasado y
  futuro) o eliminarlo. Prueba con hueco de 3 cuadros.
- [ ] **F0.4** `test_cli_render_missing_deps` falla si Playwright está instalado. Simular la
  ausencia en la prueba.
- [x] **F0.5** Implementar `render.py` (Playwright + ffmpeg, cuadro por cuadro) para 16:9 y 9:16.
  El visor debe usar el tamaño y el encuadre pedidos.
- [x] **F0.6** `demo` genera `showcase/F0/demo.mp4`.
- [ ] **F0.7** `.gitignore`: permitir `showcase/**` y `assets/**` (hoy excluye mp4, png, jpg,
  glb). Decidir Git LFS para archivos de más de 5 MB.
- [ ] **F0.8** Visor: mostrar a todas las personas del clip; `ingest`/`pipeline` aceptan más de una.
- [x] **F0.9** Corregir documentos: README dice 15 articulaciones (son 18) y enlaza un ADR que
  no existe; el ancho del pasillo no coincide entre instructivo y `court.js`.
- [x] **F0.10** Crear `docs/LICENCIAS.md` (dependencias y assets).
- [ ] **F0.11** Workflow de GitHub Pages con el visor y `showcase/index.html`.

## Terminada cuando
- [ ] `demo` produce en una máquina limpia un MP4 1080×1920 de al menos 5 s.
- [ ] Dos ejecuciones dan cuadros idénticos en la misma máquina.
- [ ] Las pruebas de F0.1–F0.3 existen y pasan.
- [ ] La galería abre desde un celular con su URL pública.
- [ ] Se cumple la definición común (PLAN §10).
