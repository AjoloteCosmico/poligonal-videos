# F5: Audio, subtítulos y render de episodio

**Objetivo:** voces persistentes por personaje, mezcla de música/SFX, subtítulos y un pipeline
que produce un MP4 reproducible con un solo comando. Leer: `../PRODUCCION_NARRATIVA.md` §7.

## Tareas
- [ ] **F5.1** Contrato `voice@1` (identidad, proveedor, modelo, configuración no secreta,
  idioma, parámetros expresivos, reglas de caché) y `dialogue@1` (líneas, personaje, voz, texto,
  tiempos, pronunciación y referencia al audio generado). Credenciales nunca en JSON.
- [ ] **F5.2** TTS intercambiable (local, remoto o ambos); voces persistentes por personaje.
- [ ] **F5.3** Pista de voz y sincronía de tomas con ella.
- [ ] **F5.4** Subtítulos quemados y archivo `.srt`.
- [ ] **F5.5** Música y efectos con licencia registrada.
- [ ] **F5.6** Mezcla de pistas (voz, música, SFX) y codificación FFmpeg.
- [ ] **F5.7** Pipeline `render story.json` → MP4 + manifiesto (activos, versiones, hashes).
- [ ] **F5.8** Verificación de salida (ffprobe: códec, resolución, duración, pistas).

## Terminada cuando
- [ ] Un `story@1` con diálogos produce un MP4 9:16 con voz, subtítulos y créditos.
- [ ] El mismo story produce un MP4 16:9 sin cortar contenido.
- [ ] Dos ejecuciones del mismo story dan el mismo resultado (determinismo).
- [ ] Las voces son persistentes entre episodios para el mismo personaje.
- [ ] **(humano)** El audio y los subtítulos son aceptables.
- [ ] Se cumple la definición común (PLAN §10).