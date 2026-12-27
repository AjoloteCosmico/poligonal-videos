# F3: Biblioteca de animaciones

**Objetivo:** un catálogo reutilizable de animaciones (idle, talking, walking, sitting y
reacciones) que una persona o IA pueda combinar. La captura MediaPipe es una fuente opcional
de nuevos movimientos, no un requisito.

## Lista inicial (ajustar con un jugador)
Espera · respirar · caminar · trotar · sentarse · hablar · escuchar · asentir · señalar · reír ·
sorprenderse · molesto · discutir · golpe de cadera alto · golpe de cadera a ras · barrida al
piso · levantarse · saque · celebrar · reclamar · saludo ritual.

## Tareas
- [ ] **F3.1** Contrato `motion@1` (ID, versión, clip, rig compatible, duración, FPS, etiquetas,
  origen, licencia, metadatos de retarget). Con validación, ejemplos y pruebas.
- [ ] **F3.2** Estructura `library/motions/<id>/` con `motion.json` y `preview.gif`.
- [ ] **F3.3** Etiquetas: categoría, parte de contacto, altura, lado, ¿ciclable?, origen, permiso.
- [ ] **F3.4** Entradas y salidas: transición (mezcla) entre movimientos.
- [ ] **F3.5** Espejo izquierda/derecha, cambio de velocidad y recorte.
- [ ] **F3.6** Editor de cuadros clave para movimientos sin video (celebrar, gestos).
- [ ] **F3.7** `motions list --json` y `motions show <id>`.
- [ ] **F3.8** Galería web del catálogo.
- [ ] **F3.9** `capture video.mp4` con MediaPipe Pose Landmarker → `pose-clip@2` (incluye
  coordenadas de mundo). Ver `../ESQUELETO_PARAMETRIZABLE.md` §11.
- [ ] **F3.10** Retargeting a rotaciones del rig `game_engine` → `motion@1`, con torsión,
  relleno de huecos, apoyo de pies y saltos. Pruebas con poses conocidas.
- [ ] **F3.11** Elegir a la persona que golpea cuando hay varias; marcar el contacto.

La captura sigue siendo opcional para producir un video, pero es la vía para los golpes reales.
Un primer clip (F3.9–F3.10) se prueba durante F1 para validar el esqueleto (compuerta E).

## Terminada cuando
- [ ] Hay al menos 12 movimientos que cubren idle, talking, walking, sitting y reacciones.
- [ ] Todos tienen vista previa, etiquetas, origen, permiso y rig compatible declarado.
- [ ] Una secuencia de 5 movimientos se ve continua, sin brincos.
- [ ] Funcionan en 2 personajes de proporciones distintas.
- [ ] **(humano)** Un jugador revisó los nombres y los golpes.
- [ ] Se cumple la definición común (PLAN §10).
