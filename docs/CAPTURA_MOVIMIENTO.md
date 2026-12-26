# Captura de movimiento: cámara móvil, varias personas y pelota

Diseño para F2 y F3. Lo marcado "probar" no se ha ejecutado.

## 1. Idea clave
No hay que reconstruir el partido. Para la biblioteca basta: **postura del golpeador en el tiempo**,
**desplazamiento aproximado**, **instante y parte de contacto**. La cámara móvil afecta sobre todo
al desplazamiento, mucho menos a la postura relativa. La trayectoria en la cancha la pone después
el guion.

## 2. Flujo
```text
clip corto ─▶ detectar y seguir personas ─▶ (clic) elegir golpeador ─▶ pose 3D de ese recorte
          ─▶ compensar cámara ─▶ pelota y contacto ─▶ limpiar ─▶ motion@1 ─▶ revisión humana
```

## 3. Opciones de pose
| Opción | A favor | En contra |
| --- | --- | --- |
| **SAM 3D Body** (primera a probar) | Licencia permite uso comercial con condiciones; su esqueleto MHR tiene licencia permisiva | Trabaja imagen por imagen: hay que suavizar; pide GPU, posiblemente Linux/WSL2 |
| **MediaPipe** (respaldo) | Ligero, corre en CPU | Menor calidad en giros, piso y oclusiones; necesita recortar por persona |
| **GVHMR / WHAM** (solo referencia) | Movimiento en coordenadas de mundo con cámara móvil | GVHMR y SMPL son de uso no comercial: **no** usar en videos promocionales sin permiso escrito |

Verificar las licencias en su texto original antes de adoptar, y anotarlas en `LICENCIAS.md`.

## 4. Seguimiento, pelota y contacto
- Personas: detector + rastreador (probar SAM 2; revisar licencia). Evitar dependencias AGPL sin decidirlo.
- Pelota: es pequeña, rápida y se tapa. Empezar **asistido**: marcar en 3–5 cuadros y propagar;
  después probar detectores tipo TrackNet entrenados con esas marcas.
- Contacto: cuadro donde la trayectoria cambia bruscamente y la pelota está junto a cadera,
  antebrazo o rodilla. La herramienta propone, la persona confirma.
- No se necesita la pelota en 3D: en el corto se vuelve a simular entre contactos.

## 5. Cámara y piso
- Giro de cámara: estimarlo con puntos del fondo (excluyendo personas) y restarlo.
- Si se ven líneas de la cancha, usar homografía para ubicar los pies; si no, movimiento en el sitio.
- Detectar apoyos y fijar el pie para que no resbale.
- Suavizar con filtro que respete picos; no suavizar a través del contacto.

## 6. Formato
`motion@1` en `ESQUEMAS_V2.md`: rotaciones sobre `pv-humanoid@1`, raíz, contactos, etiquetas,
calidad y permiso.

## 7. Qué videos sirven
Jugador completo, 1080p o más, 60 fps si hay, poco desenfoque, poca gente tapando. Mejor aún:
pedir a un jugador repetir golpes frente a una cámara fija (o dos celulares). Un día de grabación
así puede llenar la biblioteca con más calidad que muchos videos de partido.

## 8. Permisos
Consentimiento del jugador; los videos originales no entran al repo; cada movimiento guarda su
origen y el alcance del permiso.
