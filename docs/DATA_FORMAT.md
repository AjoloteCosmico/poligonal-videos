# Formatos de datos (esquemas versionados)

> Documenta los cuatro esquemas del pipeline: `pose-clip@1`, `skeleton-clip@1`,
> `character@1` y `scene@1`. Los dos primeros viven en `src/poligonal_videos/schema.py`;
> los dos últimos son JSON puro (editables a mano y desde el editor web). La referencia de
> diseño de alto nivel (paleta, presupuesto de polígonos, rig, geometría) está en
> [`IDENTIDAD_VISUAL.md`](IDENTIDAD_VISUAL.md) y [`ESQUEMAS_V2.md`](ESQUEMAS_V2.md).

## 1. Convenciones comunes

- Todos los esquemas son **JSON**, con un campo `"schema"` que identifica la versión.
- Los identificadores técnicos van en `snake_case` (inglés); el resto en español.
- Los colores se expresan como hex de 6 dígitos (`#rrggbb`).
- Los frames llevan `index` (0-based) y `time_s` (segundos, con precisión de microsegundos).

---

## 2. `pose-clip@1` — pose normalizada (entrada intermedia)

33 landmarks de MediaPipe Pose por persona y frame, en coordenadas normalizadas de imagen.

```json
{
  "schema": "poligonal-videos/pose-clip@1",
  "source": "mediapipe-pose",
  "fps": 30.0,
  "width": 1280, "height": 720,
  "people": [
    { "id": "person-0", "frames": [
      { "index": 0, "time_s": 0.0, "landmarks": [
        { "name": "nose", "x": 0.5, "y": 0.5, "z": 0.0, "visibility": 1.0 }
      ] }
    ] }
  ]
}
```

| Campo | Tipo | Descripción |
| --- | --- | --- |
| `schema` | string | `"poligonal-videos/pose-clip@1"` |
| `source` | string | origen (ej. `"mediapipe-pose"`) |
| `fps` | number | frames por segundo (> 0) |
| `width` / `height` | number | resolución de origen (opcional) |
| `people[]` | array | una entrada por persona detectada |
| `people[].frames[]` | array | frames ordenados |
| `frame.landmarks[]` | array | 33 landmarks, cada uno `{name,x,y,z,visibility[,presence]}` |

- `x`, `y` en `[0,1]` (derecha y abajo); `z` es la profundidad de MediaPipe (negativo = cerca).
- `visibility` en `[0,1]`; `presence` opcional.
- Los nombres de los 33 landmarks están en `LANDMARK_NAMES` de `schema.py`.

---

## 3. `skeleton-clip@1` — esqueleto en mundo (salida de retarget)

18 articulaciones / 17 huesos en metros, eje Y hacia arriba, suelo en `y = 0`.

```json
{
  "schema": "poligonal-videos/skeleton-clip@1",
  "source": "retarget",
  "fps": 30.0,
  "world_height": 2.0,
  "rig": { "joints": ["pelvis", "chest", "neck", "head", "..."], "bones": [["pelvis","chest"], "..."] },
  "people": [
    { "id": "person-0", "frames": [
      { "index": 0, "time_s": 0.0, "joints": {
        "pelvis": [0.0, 1.0, 0.0],
        "chest":  [0.0, 1.35, 0.0],
        "head":   [0.0, 1.7, 0.0]
      } }
    ] }
  ]
}
```

| Campo | Tipo | Descripción |
| --- | --- | --- |
| `schema` | string | `"poligonal-videos/skeleton-clip@1"` |
| `fps` | number | frames por segundo |
| `world_height` | number | altura de referencia del mundo (m) |
| `rig.joints` | array | 18 nombres de articulación (orden canónico) |
| `rig.bones` | array | 17 pares `[origen, destino]` |
| `frame.joints` | object | `{nombre: [x, y, z]}` por articulación |

**Rig canónico (18 articulaciones):**

```text
pelvis, chest, neck, head,
left_shoulder, left_elbow, left_wrist,
right_shoulder, right_elbow, right_wrist,
left_hip, left_knee, left_ankle, left_foot,
right_hip, right_knee, right_ankle, right_foot
```

**Huesos (17 pares):**

```text
pelvis→chest →neck →head
chest→left_shoulder→left_elbow→left_wrist
chest→right_shoulder→right_elbow→right_wrist
pelvis→left_hip→left_knee→left_ankle→left_foot
pelvis→right_hip→right_knee→right_ankle→right_foot
```

### 3.1 Mapeo MediaPipe (33 → rig)

Solo se usan estos landmarks (el resto se ignora):

| Articulación del rig | Landmark(s) MediaPipe |
| --- | --- |
| `pelvis` | punto medio de `left_hip`(23) y `right_hip`(24) |
| `chest` | punto medio de `left_shoulder`(11) y `right_shoulder`(12) |
| `neck` | punto medio de `chest` y `head` |
| `head` | `nose`(0) |
| `*_shoulder` | `left_shoulder`(11) / `right_shoulder`(12) |
| `*_elbow` | `left_elbow`(13) / `right_elbow`(14) |
| `*_wrist` | `left_wrist`(15) / `right_wrist`(16) |
| `*_hip` | `left_hip`(23) / `right_hip`(24) |
| `*_knee` | `left_knee`(25) / `right_knee`(26) |
| `*_ankle` | `left_ankle`(27) / `right_ankle`(28) |
| `*_foot` | `left_foot_index`(31) / `right_foot_index`(32) |

---

## 4. Conversión a mundo (retarget)

De imagen (normalizada) a mundo (metros):

```text
x_world = (x_image - 0.5) * escala_ancho
y_world = (0.5 - y_image) * escala_alto      # invertir (y crece hacia arriba)
z_world = z_image * escala_profundidad       # acotada
```

- `escala_ancho`/`escala_alto` derivan del aspecto y de `world_height`.
- El resultado se **ancla al suelo**: se desplaza el esqueleto para que la altura media de los
  tobillos (`left_ankle`, `right_ankle`) quede en `y = 0`.
- Articulaciones con baja `visibility` se interpolan o heredan del frame anterior (ver
  `skeleton.py`).

---

## 5. `character@1` — diseño del personaje (nuevo)

JSON puro, editable a mano y desde el editor web. Define la apariencia de un títere.

```json
{
  "schema": "poligonal-videos/character@1",
  "name": "guerrero-mexica",
  "palette": { "culture": "mexica" },
  "proportions": {
    "height": 1.0,
    "head_scale": 1.0,
    "torso_length": 1.0,
    "limb_thickness": 1.0
  },
  "colors": {
    "skin": "#c98a5b",
    "fabric": "#2c7a8c",
    "feathers": "#2f7a5b",
    "accent": "#e0a83a",
    "yoke": "#9e3b2f"
  },
  "wardrobe": {
    "maxtlatl": true,
    "yoke": true,
    "sandalias": true,
    "pectoral": true,
    "headpiece": true,
    "armbands": true
  },
  "headdress": {
    "feathers": 6,
    "feather_color": "#2f7a5b",
    "glyph": "ollin"
  },
  "glyph": "ollin"
}
```

| Campo | Tipo | Descripción / valores válidos |
| --- | --- | --- |
| `name` | string | identificador legible (kebab-case) |
| `palette.culture` | string | `"mexica"`, `"maya"` o `"totonaca"` |
| `proportions.*` | number | escala (1.0 = referencia) |
| `colors.*` | string | hex `#rrggbb`; sobrescriben a la paleta por cultura |
| `wardrobe.*` | bool | piezas de vestuario/ornamento |
| `headdress.feathers` | int | `5..7` plumas cónicas |
| `headdress.feather_color` | string | hex |
| `headdress.glyph` / `glyph` | string | ver lista de glifos abajo |

**Glifos válidos:** `ollin`, `calli`, `atl`, `coatl`, `quetzal`, `cuauhtli`, `ocelotl`,
`xitlali`, `tonalli`.

**Resolución de color:** si `palette.culture` está presente, los `colors` omitidos se resuelven
desde la paleta por cultura (ver `instructivo_diseno.md` §4). Los `colors` explícitos siempre
ganan.

**Presupuesto:** el personaje completo debe quedar **< 3 000 tris** (tier Medio).

---

## 6. `scene@1` — dirección de escena (nuevo)

JSON puro que describe cámara, iluminación, cancha, overlays y formato de un render.

```json
{
  "schema": "poligonal-videos/scene@1",
  "name": "cancha-mediodia",
  "format": "9x16",
  "resolution": [1080, 1920],
  "fps": 30,
  "court": { "preset": "tlachtli", "palette": { "culture": "mexica" }, "ring": true, "temple": true },
  "camera": { "preset": "court", "position": [0, 6, 18], "look_at": [0, 1.2, 0], "fov": 50 },
  "lighting": {
    "hemisphere": { "sky": "#ffffff", "ground": "#d9b36c", "intensity": 0.7 },
    "directional": { "color": "#fff8e0", "intensity": 1.0, "position": [5, 10, 5] },
    "fog": { "color": "#2a2630", "near": 30, "far": 80 }
  },
  "overlays": [
    { "kind": "title", "text": "TLACHTLI", "glyph": "ollin", "position": "top" },
    { "kind": "credits", "text": "poligonal-videos", "position": "bottom" }
  ],
  "ball": { "enabled": true, "radius": 0.18, "color": "#2a2630" }
}
```

| Campo | Tipo | Descripción / valores válidos |
| --- | --- | --- |
| `name` | string | kebab-case |
| `format` | string | `"9x16"` o `"16x9"` |
| `resolution` | array | `[ancho, alto]`; si se omite, se infiere del `format` (9:16 → 1080×1920, 16:9 → 1280×720) |
| `fps` | number | frames por segundo |
| `court.preset` | string | variante de cancha (por defecto `"tlachtli"`) |
| `court.palette` | object | paleta por cultura (misma forma que `character.palette`) |
| `court.ring` / `court.temple` | bool | anillos de piedra / templo bajo |
| `camera.preset` | string | `"court"`, `"follow"` o `"ring"` |
| `camera.position` | array | `[x, y, z]` mundo |
| `camera.look_at` | array | `[x, y, z]` objetivo |
| `camera.fov` | number | campo visual vertical (grados) |
| `lighting.*` | object | luces hemisférica/direccional y niebla |
| `overlays[]` | array | capas 2D (`title`, `credits`, …) |
| `ball` | object | pelota (radio, color) |

**Presets de cámara:** `court` (elevada a tres cuartos, encuadra toda la cancha), `follow`
(sigue la cadera del personaje principal), `ring` (detalle del anillo).

---

## 7. Reglas de aceptación de un activo generado

Un `character@1` o `scene@1` es válido si:

1. Respeta el `schema` correcto.
2. Todos los colores son hex de 6 dígitos.
3. `headdress.feathers` ∈ `[5,7]` (si se especifica).
4. `palette.culture` ∈ {`mexica`, `maya`, `totonaca`}.
5. `camera.preset` ∈ {`court`, `follow`, `ring`}.
6. `format` ∈ {`9x16`, `16x9`}.
7. No excede el presupuesto de polígonos del tier Medio.
8. Usa solo glifos de la lista (§5).

La validación programática está en `tests/test_schema.py` (para `pose-clip@1` y
`skeleton-clip@1`); la de los esquemas nuevos se añade en la Fase 2.


---

## 8. Contratos para producción narrativa

Los contratos siguientes son objetivos de diseño. `character@2` **ya está implementado** (ver
abajo); el resto no tiene aún JSON Schemas ni validadores en el código. Antes de implementarlos se
deben crear ejemplos, esquemas, pruebas y migraciones.

### character@2 — identidad y especificación de personaje (implementado)

Evoluciona character@1 sin romper su lectura. Debe describir ID estable y versión; nombre visible independiente del ID; referencias de imágenes autorizadas y procedencia; rasgos observados, inferidos y nivel de confianza; decisiones artísticas; proporciones, silueta, rostro estilizado, cabello, vestuario, accesorios y materiales; parámetros/plantilla de generación y versión del generador Blender; rig, escala, activo GLB y archivo fuente .blend; animaciones compatibles, voz asociada y metadatos de continuidad.

La especificación no almacena vértices ni código ejecutable. Un generador versionado convierte los parámetros y referencias en geometría. Las fotografías no determinan por sí solas las partes no visibles; las inferencias deben poder corregirse.

**Implementación:** `src/poligonal_videos/character.py` (dataclasses `Character`, `Reference`,
`InferredTrait`, `Appearance`, `Generation`, `Assets`, con `from_dict`/`to_dict` y validación).
**Ejemplos válidos:** `examples/character_sample.json`, `examples/character_mexica.json`,
`examples/character_maya.json`. **Pruebas:** `tests/test_character.py`.

Campos principales de `appearance`:

| Campo | Tipo | Valores válidos |
| --- | --- | --- |
| `culture` | string | `mexica`, `maya`, `totonaca` |
| `colors.*` | string | hex `#rrggbb` |
| `wardrobe.*` | bool | `maxtlatl`, `yoke`, `sandalias`, `pectoral`, `headpiece`, `armbands` |
| `headdress.feathers` | int | `5..7` |
| `headdress.glyph` / `glyph` | string | `ollin`, `calli`, `atl`, `coatl`, `quetzal`, `cuauhtli`, `ocelotl`, `xitlali`, `tonalli` |

`references[].view` ∈ {`front`, `side`, `back`, `three_quarter`}; `inferred[].confidence` ∈ `[0,1]`.

### asset@1 — activo 3D o multimedia

Registra ID, tipo, ruta relativa, formato, hash, versión, origen, licencia, atribución, herramienta/versión de generación y compatibilidades. Para activos Blender registra el archivo fuente editable y su exportación GLB correspondiente cuando existan.

### motion@1 — biblioteca de animaciones

Registra ID, versión, archivo/clip, rig compatible, duración, FPS, etiquetas (idle, talking, walking, reaction, etc.), origen (Blender, captura, proveedor), licencia y metadatos de retarget. pose-clip@1 y skeleton-clip@1 siguen siendo formatos de captura/retarget, no sustitutos del contrato de biblioteca.

### scene@2 o court@2 — escenario

La evolución debe mantener compatibilidad con scene@1 y describir ID, versión, plantilla, activos GLB, objetos/props, transformaciones, materiales, iluminación, cámaras de referencia, estilo y dependencias. Elegir el nombre/versionado definitivo mediante ADR antes de codificar.

### voice@1 y dialogue@1

voice@1 describe identidad de voz, proveedor, modelo, configuración no secreta, idioma, parámetros expresivos y reglas de caché. Las credenciales nunca se guardan en JSON. dialogue@1 describe líneas, personaje, voz, texto, tiempos, pronunciación y referencia al audio generado.

### camera@1, story@1 y series@1

- camera@1: preset, transformaciones, objetivo, lente/FOV, movimiento y parámetros.
- story@1: proyecto, formato, elenco, escenario, secuencia de planos, duración, cámaras, acciones, animaciones, diálogos, audio, subtítulos y salida.
- series@1: continuidad de personajes, voces, estilo, escenarios, intro/outro y convenciones de episodios.

### style@1

Parámetros visuales independientes de la identidad del personaje: geometría, sombreado, texturas, paleta, iluminación, niebla, resolución interna, postproceso y cámara. Debe respetar la dirección de IDENTIDAD_VISUAL.md y permitir variantes deliberadas.

## 9. Ejemplo conceptual de historia

Este ejemplo ilustra la intención del contrato; no es todavía un esquema normativo ni una entrada aceptada por el CLI:

~~~json
{
  "schema": "poligonal-videos/story@1",
  "title": "La felicidad de no trabajar",
  "format": "9x16",
  "scene": "oficina_principal",
  "characters": ["protagonista", "companero"],
  "shots": [
    {
      "camera": "medium_two_shot",
      "duration_s": 8,
      "actions": [
        {
          "character": "protagonista",
          "animation": "sitting_talking",
          "dialogue": "¿Sabes qué es lo mejor de no trabajar?",
          "voice": "voz_protagonista"
        },
        {
          "character": "companero",
          "animation": "idle",
          "dialogue": "¿Qué cosa?",
          "voice": "voz_companero"
        }
      ]
    }
  ],
  "subtitles": {"enabled": true, "burn_in": true}
}
~~~

Los IDs del ejemplo son ilustrativos. Los contratos definitivos deben usar IDs estables y referencias resolubles a activos versionados.
