# F2: Capturar un golpe desde video

**Objetivo:** de un video con cámara en movimiento y varias personas, obtener el movimiento de
quien golpea y el instante del impacto. Leer: `../CAPTURA_MOVIMIENTO.md`.

## Tareas
- [ ] **F2.1** Registrar hardware (GPU, VRAM, sistema) y permisos de los videos.
- [ ] **F2.2** Elegir 5 clips de 2–6 s, de fácil a difícil. Fuera del repo, con ficha en
  `data/clips.json`.
- [ ] **F2.3** Comparar estimadores de pose en los 5 clips (ver documento) y anotar error
  visual, tiempo y licencia. Cerrar ADR-0006.
- [ ] **F2.4** Seguimiento de personas: elegir al golpeador con un clic y mantenerlo.
- [ ] **F2.5** Pelota: detección asistida + corrección manual por cuadro.
- [ ] **F2.6** Detectar/marcar contacto (cuadro y parte del cuerpo).
- [ ] **F2.7** Compensar el giro de cámara y suavizar sin aplastar el impacto.
- [ ] **F2.8** Exportar `motion@1`.
- [ ] **F2.9** Herramienta de revisión: recortar, elegir persona, corregir pelota y contacto.
- [ ] **F2.10** Video lado a lado: original con overlay y muñeco 3D.

## Terminada cuando
- [ ] Al menos 3 de 5 clips dan un movimiento aceptable.
- [ ] El contacto queda a ±2 cuadros del real.
- [ ] El golpeador no se confunde con otra persona en los clips aceptados.
- [ ] Sin pies que atraviesen el piso ni resbalen visiblemente en apoyo.
- [ ] El proceso de un clip toma menos de 15 minutos de trabajo humano.
- [ ] El lado a lado publicado no muestra rostros sin permiso.
- [ ] **(humano)** Un conocedor del juego reconoce el golpe.
- [ ] Se cumple la definición común (PLAN §5).
