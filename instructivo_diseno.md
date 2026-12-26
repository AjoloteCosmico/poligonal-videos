# Instructivo de diseño — poligonal-videos

> **Aviso (plan 3.0):** este archivo describe el visor actual. Para estética manda
> [`docs/IDENTIDAD_VISUAL.md`](docs/IDENTIDAD_VISUAL.md); para el trabajo nuevo, empieza en
> [`AGENTS.md`](AGENTS.md).

> **Propósito:** este es el **único archivo** que una IA (LLM) necesita leer para generar,
> sin ambigüedad, **escenarios**, **personajes** o **escenas** del proyecto
> *poligonal-videos*. Contiene todos los parámetros de diseño, coordenadas, paleta,
> presupuesto de polígonos y esquemas JSON. Al final hay plantillas listas para copiar.
>
> **Idioma del proyecto:** español. Los identificadores técnicos (nombres de campos,
> `schema`, IDs de articulaciones) van en inglés (snake_case); el resto en español.

---

## 1. Qué es este proyecto

Pipeline **offline** que convierte el movimiento de personas (extraído con MediaPipe Pose) en
videos **low-poly estilizados del juego de pelota prehispánico** (*ullamaliztli* /
*pok-ta-pok* / *tlachtli*).

```text
video.mp4 ─▶ pose (MediaPipe) ─▶ retarget a esqueleto 3D ─▶ personaje low-poly
         ─▶ escena (cancha + cámara + luz) ─▶ render headless ─▶ reel.mp4 (9:16 / 16:9)
```

La ambición **no es el realismo**, sino el **impacto visual**: personajes que se lean bien en
pantalla pequeña, siluetas claras, colores de códex/relieve y el suficiente ornamento
(penachos, glifos, vestuario) para que parezca "hecho a mano" y no "un esqueleto con cajas".

---

## 2. Estética y presupuesto de polígonos

### 2.1 Estética objetivo

- **Estilo:** low-poly facetado (flat-shaded), inspirado en **códices** y **relieves**
  mesoamericanos.
- **Referencia de calidad:** gráficos de un videojuego de **PlayStation 2** — geometría simple
  y legible, siluetas reconocibles, textura plana (sin mapas), color sólido por cara.
- **Reglas de oro:**
  1. Silueta clara antes que detalle. Un personaje debe reconocerse por su forma, no por textura.
  2. Color plano por cara (`flatShading: true`). Nada de mapas de textura ni normales.
  3. Anatomía legible (cuello, hombros, caderas articulados) pero geométrica.
  4. "Solo los polígonos suficientes": cada polígono debe aportar a la silueta o al color.

### 2.2 Presupuesto de polígonos (tier **Medio**)

> El proyecto usa el tier **Medio**. Los otros dos se documentan por si se cambia de objetivo.

| Tier | Personaje (tris) | Cancha (tris) | Escena total (tris) | Caso de uso |
| --- | --- | --- | --- | --- |
| Conservador | < 2 000 | < 10 000 | < 30 000 | móviles, lotes grandes |
| **Medio (activo)** | **< 3 000** | **< 15 000** | **< 50 000** | **PS2, objetivo del proyecto** |
| Alto | < 5 000 | < 25 000 | < 80 000 | detalle ornamental máximo |

**Desglose de referencia (por pieza, en tris):**

| Pieza del personaje | Tris aprox. | Pieza de la cancha | Tris aprox. |
| --- | --- | --- | --- |
| Cabeza (icosaedro `detail=0`) | 20 | Losa central (alley) | ~400 |
| Torso (prisma/caja) | 12 | Talud lateral (×2) | ~800 |
| Extremidad (prisma 6 caras, ×4) | 12 c/u | Bancas / plaza | ~600 |
| Mano / pie (caja) | 12 c/u | Cabeceras (×2) | ~400 |
| Penacho (5–7 plumas cónicas) | ~200 | Anillo de piedra (×2) | ~150 c/u |
| Maxtlatl / taparrabos | ~80 | Escalinatas | ~500 |
| Yugo de cadera | ~100 | Templo bajo (fondo) | ~1 500 |
| Pectoral / brazaletes / tocado | ~150 | Pelota | ~40 |
| **Subtotal personaje** | **~1 200 – 2 500** | **Subtotal cancha** | **~6 000 – 12 000** |

---

## 3. Sistemas de coordenadas

### 3.1 Dos espacios

```text
Imagen  (pose-clip@1):    x derecha [0..1]  ·  y abajo [0..1]  ·  z profundidad MediaPipe (negativo = cerca)
Mundo   (skeleton-clip@1): x derecha (m)    ·  y ARRIBA (m, suelo=0)  ·  z hacia la cámara (m)
```

- El eje **Y es vertical hacia arriba** en el mundo 3D (convención de three.js).
- El personaje mira hacia **+Z** (hacia la cámara) por defecto.
- La cancha se centra en el **origen (0,0,0)**; el suelo está en `y = 0`.

### 3.2 Orientación de la cancha

- El **eje largo** de la cancha (la dirección de juego) corre a lo largo del eje **Z**.
- El **eje corto** (ancho del pasillo central) corre a lo largo del eje **X**.
- Los dos equipos/oponentes se sitúan uno a cada lado del pasillo (uno en +X, otro en −X),
  mirándose a lo largo de ±X, desplazándose a lo largo de ±Z.

---

## 4. Paleta de colores (códices / relieves)

> Colores planos, sin degradados. Usar **hex** en los JSON.

| Nombre | Hex | Uso |
| --- | --- | --- |
| Arena | `#d9b36c` | suelo de la losa central |
| Piedra caliza | `#b9a88a` | muros, taludes, bancas |
| Estuco rojo | `#9e3b2f` | acentos de muros, templo |
| Verde jade | `#2f7a5b` | plumas, pectoral, jade |
| Azul turquesa | `#2c7a8c` | vestuario, tocados |
| Obsidiana | `#2a2630` | detalles oscuros, pelota (opcional) |
| Oro | `#e0a83a` | glifos, brazaletes, anillos |
| Hueso | `#f0e6d2` | tela, maxtlatl claro |
| Piel (base) | `#c98a5b` | piel de personaje por defecto |

**Paletas por cultura** (para presets de personaje y escena):

| Cultura | Colores dominantes |
| --- | --- |
| Mexica | estuco rojo, turquesa, obsidiana, oro |
| Maya | jade, arena, piedra caliza, hueso |
| Totonaca | turquesa, arena, jade, oro |

---

## 5. El rig del personaje (esqueleto)

### 5.1 Articulaciones (18) y huesos (17)

Orden canónico (`RIG_JOINTS`), usado en `skeleton-clip@1`:

```text
pelvis, chest, neck, head,
left_shoulder, left_elbow, left_wrist,
right_shoulder, right_elbow, right_wrist,
left_hip, left_knee, left_ankle, left_foot,
right_hip, right_knee, right_ankle, right_foot
```

Huesos (`BONES`), pares (origen, destino):

```text
pelvis→chest →neck →head
chest→left_shoulder→left_elbow→left_wrist
chest→right_shoulder→right_elbow→right_wrist
pelvis→left_hip→left_knee→left_ankle→left_foot
pelvis→right_hip→right_knee→right_ankle→right_foot
```

> Nota: el torso no tiene "hombro" independiente de `chest`; los hombros cuelgan de `chest`.

### 5.2 Mapeo MediaPipe (33 → rig)

Solo se usan estos landmarks de los 33 de MediaPipe Pose:

| Rig joint | Landmarks MediaPipe usados |
| --- | --- |
| `pelvis` | punto medio de `left_hip`(23) y `right_hip`(24) |
| `chest` | punto medio de `left_shoulder`(11) y `right_shoulder`(12) |
| `neck` | punto medio de `chest` y `head` |
| `head` | `nose`(0) (o punto medio de orejas 7,8) |
| `*_shoulder` | `left_shoulder`(11) / `right_shoulder`(12) |
| `*_elbow` | `left_elbow`(13) / `right_elbow`(14) |
| `*_wrist` | `left_wrist`(15) / `right_wrist`(16) |
| `*_hip` | `left_hip`(23) / `right_hip`(24) |
| `*_knee` | `left_knee`(25) / `right_knee`(26) |
| `*_ankle` | `left_ankle`(27) / `right_ankle`(28) |
| `*_foot` | `left_foot_index`(31) / `right_foot_index`(32) |

---

## 6. Esquemas JSON

> Cuatro esquemas versionados. Los dos primeros ya existen (`pose-clip@1`, `skeleton-clip@1`);
> los dos nuevos (`character@1`, `scene@1`) son **JSON puro**, editables a mano y desde el
> editor web. Un LLM debe poder generarlos con este instructivo.

### 6.1 `pose-clip@1` (entrada intermedia, 33 landmarks)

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

### 6.2 `skeleton-clip@1` (salida de retarget, 18 joints en mundo)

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
        "chest": [0.0, 1.35, 0.0],
        "head": [0.0, 1.7, 0.0]
      } }
    ] }
  ]
}
```

### 6.3 `character@1` (diseño del personaje) — **nuevo**

```json
{
  "schema": "poligonal-videos/character@1",
  "name": "guerrero-mexica",
  "palette": { "culture": "mexica" },
  "proportions": {
    "height": 1.0,          // escala total
    "head_scale": 1.0,      // tamaño de cabeza relativo
    "torso_length": 1.0,    // largo del torso
    "limb_thickness": 1.0   // grosor de extremidades
  },
  "colors": {
    "skin": "#c98a5b",
    "fabric": "#2c7a8c",
    "feathers": "#2f7a5b",
    "accent": "#e0a83a",
    "yoke": "#9e3b2f"
  },
  "wardrobe": {
    "maxtlatl": true,       // taparrabos
    "yoke": true,           // yugo de cadera
    "sandalias": true,
    "pectoral": true,
    "headpiece": true,      // tocado
    "armbands": true        // brazaletes
  },
  "headdress": {
    "feathers": 6,          // 5-7 plumas cónicas
    "feather_color": "#2f7a5b",
    "glyph": "ollin"        // glifo del tocado (opcional)
  },
  "glyph": "ollin"          // glifo/emblema de pecho
}
```

**Campo `palette.culture`:** `"mexica"`, `"maya"` o `"totonaca"`. Si está presente, los
colores omitidos se resuelven con la paleta por cultura (sección 4). Los campos `colors`
sobrescriben a la paleta.

**Lista de glifos válidos** (emblemáticos, fáciles de dibujar como polígono): `ollin`
(movimiento), `calli` (casa), `atl` (agua), `coatl` (serpiente), `quetzal` (ave), `cuauhtli`
(águila), `ocelotl` (jaguar), `xitlali` (estrella), `tonalli` (sol/día).

### 6.4 `scene@1` (dirección de escena) — **nuevo**

```json
{
  "schema": "poligonal-videos/scene@1",
  "name": "cancha-mediodia",
  "format": "9x16",                 // "9x16" | "16x9"
  "resolution": [1080, 1920],       // ancho, alto
  "fps": 30,
  "court": {
    "preset": "tlachtli",           // variante de cancha
    "palette": { "culture": "mexica" },
    "ring": true,                   // anillos de piedra
    "temple": true                  // templo bajo al fondo
  },
  "camera": {
    "preset": "court",              // "court" | "follow" | "ring"
    "position": [0, 6, 18],         // x,y,z (mundo)
    "look_at": [0, 1.2, 0],
    "fov": 50
  },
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

**Presets de cámara:**

| Preset | Descripción |
| --- | --- |
| `court` | elevada a tres cuartos, encuadra toda la cancha (por defecto) |
| `follow` | sigue la cadera del personaje principal |
| `ring` | detalle del anillo de piedra |

**Formato 9:16 (vertical):** el sujeto va centrado, con espacio arriba/abajo para overlays.
**Formato 16:9 (horizontal):** encuadre completo de la cancha.

---

## 7. Geometría de la cancha (referencia)

> La cancha es el clásico **"juego de pelota en I"** mesoamericano: pasillo central bajo,
> muros laterales inclinados (talud), bancas/plaza elevadas tras los muros y cabeceras en los
> extremos.

### 7.1 Dimensiones canónicas (en metros, para el visor)

```text
Eje largo (juego):        Z,  total 20 m
Eje corto (pasillo):      X,  total 13 m
Pasillo central (alley):  ancho ~2 m (1 m a cada lado del centro), altura y = 1.5 m
Talud (muro inclinado):   desde x=±2.5 m hasta x=±5.5 m, sube de y=1.5 m a y=4.0 m
Escalones (banca):        desde x=±1.5 m hasta x=±2.5 m, sube de y=2.0 m a y=4.0 m (2 escalones)
Plaza / banca exterior:   desde x=±0.5 m hasta x=±1.5 m, a y = 2.0 m
Barda (muro exterior):    ancho 0.5 m, a y = 2.5 m
Cabeceras (extremos):     franjas en los extremos del eje Z a y = 1.5 m
```

**Perfil transversal (de centro a borde), resumido:**

```text
centro ── pasillo (y=1.5) ── talud ↑ (1.5→4.0) ── escalones ↓ (4.0→2.0) ── plaza (2.0) ── barda (2.5)
```

### 7.2 Referencia de Blender (NO es el flujo principal)

El archivo [`docs/tlaxco1.py`](docs/tlaxco1.py) genera una versión de la cancha en Blender con
el perfil exacto (talud, escalones, barda). Es una **referencia de inspiración**, no parte del
pipeline. El visor three.js usa una versión low-poly simplificada con estas mismas cotas.

**Parámetros de `tlaxco1.py`** (por si se quiere reproducir la geometría exacta):

```text
W=13, L=20        (plaza completa, unidades)
BARDA=0.5, H_BARDA=0.5
MARGEN_X=1.5, MARGEN_Y=2.5
Y_BLOQUE0=4.5, Y_BLOQUE1=15.5   (cabeceras)
X_TAL0=2.5, X_TAL1=5.5          (talud)
Z_PISO=1.5, Z_PLAZA=2.0, Z_TOP=4.0
N_ESC=2                         (escalones)
```

---

## 8. Convenciones para generar activos

### 8.1 Personaje (`character@1`)

1. Empezar con `palette.culture` y dejar que los colores se resuelvan desde la paleta.
2. Solo sobrescribir `colors` cuando se quiera un acento concreto.
3. `headdress.feathers` entre 5 y 7. El glifo del tocado y del pecho suelen ser el mismo.
4. Respetar el presupuesto: el personaje completo debe quedar **< 3 000 tris**.

### 8.2 Escena (`scene@1`)

1. Nombrar con `kebab-case`: `cancha-mediodia`, `cancha-atardecer`.
2. `format` determina `resolution`; si se omite `resolution`, se infiere (9:16 → 1080×1920,
   16:9 → 1280×720).
3. Los overlays van dentro de la "zona segura" (márgenes de la plataforma de publicación).
4. Si hay dos equipos, asignar un `character@1` distinto a cada uno.

### 8.3 Escenario (variante de cancha)

Un "escenario" = una `scene@1` con `court.preset` propio + paleta + overlays + cámara. No
requiere geometría nueva salvo que se defina un `court.preset` adicional en el visor.

---

## 9. Plantillas listas para copiar

### 9.1 Personaje genérico (mínimo válido)

```json
{ "schema": "poligonal-videos/character@1", "name": "jugador", "palette": { "culture": "mexica" } }
```

### 9.2 Escena mínima válida

```json
{ "schema": "poligonal-videos/scene@1", "name": "cancha", "format": "16x9", "camera": { "preset": "court" } }
```

---

## 10. Reglas de aceptación de un activo generado

Un activo generado por un LLM es **válido** si:

1. Respeta el `schema` correcto (`character@1` o `scene@1`).
2. Todos los colores son hex de 6 dígitos (`#rrggbb`).
3. `headdress.feathers` está en `[5,7]` (si se especifica).
4. `palette.culture` ∈ {`mexica`, `maya`, `totonaca`}.
5. `camera.preset` ∈ {`court`, `follow`, `ring`}.
6. `format` ∈ {`9x16`, `16x9`}.
7. No excede el presupuesto de polígonos del tier **Medio**.
8. Usa solo los glifos de la lista (sección 6.3).
