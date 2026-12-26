# Esquemas nuevos (borrador)

Borrador: cada fase los formaliza como JSON Schema en `schemas/` y los mueve a `DATA_FORMAT.md`.
Unidades: metros, segundos, Y arriba. Todos llevan `schema` e `id`.

## style@1 (F1)
```json
{ "schema": "poligonal-videos/style@1", "id": "barrio-atardecer",
  "textureSize": 256, "textureFilter": "linear", "shading": "smooth", "lod": "medium",
  "outline": 0.0, "internalHeight": 720, "grain": 0.05,
  "fog": { "color": "#e8a070", "near": 25, "far": 90 },
  "grade": { "saturation": 1.1, "contrast": 1.1, "warm": 0.15 } }
```

## character@2 (F1)
```json
{ "schema": "poligonal-videos/character@2", "id": "jugadora-grana-03",
  "rig": "pv-humanoid@1", "reference": "ulama-actual",
  "body": { "height": 1.68, "build": "media", "skin": "#9a6440" },
  "texture": "atlas/jugadora-grana-03.png",
  "gear": ["fajado", "rodillera-der"], "team": "grana", "number": 7 }
```

## motion@1 (F2)
```json
{ "schema": "poligonal-videos/motion@1", "id": "cadera-baja-01",
  "rig": "pv-humanoid@1", "fps": 30, "loop": false,
  "tags": ["golpe", "cadera", "bajo", "derecha"],
  "frames": [ { "root": [0, 0.9, 0], "rot": { "pelvis": [0, 0, 0, 1] } } ],
  "contacts": [ { "frame": 22, "part": "right_hip", "ballOut": [0.2, 0.7, 0.6] } ],
  "source": { "clip": "clip-03", "method": "sam3dbody", "consent": "difusion" },
  "quality": { "reviewedBy": null, "notes": "" } }
```

## court@1 (F4)
```json
{ "schema": "poligonal-videos/court@1", "id": "cancha-01", "shape": "I",
  "reference": "por-declarar",
  "alley": { "width": { "v": 7.0, "origin": "estimada" }, "length": { "v": 40, "origin": "estimada" } },
  "sides": { "benchHeight": 0.8, "slopeAngle": 35, "wallHeight": 3.0 },
  "markers": [ { "type": "anillo", "side": "este", "z": 0, "height": 3.2 } ],
  "props": [], "material": "piedra-estuco", "sky": "atardecer",
  "photos": [ { "file": "externo", "author": "", "permission": "" } ] }
```
Los valores son de ejemplo, no medidas de una cancha real.

## story@1 (F5)
```json
{ "schema": "poligonal-videos/story@1", "id": "punto-final", "format": "9x16", "fps": 30,
  "court": "cancha-01", "style": "barrio-atardecer",
  "actors": [ { "id": "a", "character": "jugadora-grana-03" } ],
  "shots": [ { "duration": 3, "camera": { "preset": "baja-heroica", "target": "a" },
    "actions": [ { "actor": "a", "motion": "cadera-baja-01", "at": 0.4, "pos": [0, -4], "yaw": 0 } ],
    "text": [ { "at": 1.2, "kind": "placa", "value": "¡Al ras!" } ] } ],
  "ball": { "mode": "contacts" }, "sources": [] }
```
