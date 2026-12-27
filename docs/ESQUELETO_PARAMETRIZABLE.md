# Cuerpo y esqueleto parametrizables (MakeHuman / MPFB)

Guía de ejecución para el agente que implemente F1. Sustituye al cuerpo de tubos y esferas de
`generator.py`. Decisión: `adr/0009-cuerpo-makehuman.md`.

**Cómo leerla:** los pasos van en orden y cada uno termina en una verificación. Si falla, detente,
anótalo en "Bloqueos" del ROADMAP y pregunta. Lo marcado **(verificar)** no se ha ejecutado:
confírmalo contra la versión instalada antes de depender de ello.

## 0. Resultado esperado

Un GLB con: cuerpo humano de malla continua, esqueleto `game_engine`, deslizadores (morfos) de
cuerpo y cara, puntos de enganche para atavíos y contacto, y un archivo de articulaciones por
morfo. El visor web lo edita en vivo y los movimientos de MediaPipe Pose lo animan.

## 1. Qué descargar

Equipo conocido: Windows 11, Blender 5.3.1, Python 3.12, AMD RX 9060. Nada de esta fase
necesita CUDA.

| Qué | Fuente oficial | Licencia |
| --- | --- | --- |
| MPFB (extensión de Blender, 2.0.16 o posterior) | https://extensions.blender.org/add-ons/mpfb/ | código GPL |
| Paquete "MakeHuman system assets" (pieles, ojos, dientes, proxies) | https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html | CC0 |
| Más paquetes de morfos (solo si faltan) | https://static.makehumancommunity.org/assets/assetpacks.html | revisar cada uno |
| `GLTFLoader.js` y `utils/BufferGeometryUtils.js` de three.js **r170** | repositorio oficial de three.js, etiqueta `r170` | MIT |
| MediaPipe y modelo Pose Landmarker *full* y *heavy* (F3) | https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker | Apache-2.0 (confirmar modelo) |

Reglas:
- Pide permiso a la persona antes de instalar algo en su equipo.
- Descarga solo de la fuente oficial. Guarda en `.cache/` (agregar a `.gitignore`), no en Git.
- Registra en `LICENCIAS.md` versión, URL, licencia y SHA-256 (`Get-FileHash archivo`).
- No uses assets de terceros del repositorio comunitario sin revisar su licencia uno por uno.

### 1.1 Instalar MPFB (PowerShell) (verificar)
```powershell
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
& $blender --command extension --help
& $blender --online-mode --command extension install --sync --enable mpfb
& $blender --command extension list
```
Alternativa: descargar el zip y usar Edit → Preferences → Get Extensions → Install from Disk.

Verificación: `list` muestra `mpfb`. La extensión declara Blender 4.2 LTS o posterior, pero
**Blender 5.3 no está comprobado**. Si falla, instalar en paralelo una LTS compatible (sin
desinstalar 5.3) y fijarla con la variable `PV_BLENDER`.

### 1.2 Instalar los assets
El enlace del zip se toma de la página oficial (no lo adivines). En Blender: panel MPFB →
*Apply assets* → *Library settings* → *Install asset pack* → elegir el zip → reiniciar Blender.
Verificación: aparecen pieles, ojos y proxies en la biblioteca de MPFB.

## 2. Primer humano por script

Crear `blender/smoke_mpfb.py`:
```python
import bpy
from bl_ext.blender_org.mpfb.services.humanservice import HumanService

body = HumanService.create_human()
rig = HumanService.add_builtin_rig(body, "game_engine")
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
print("VERTS", len(body.data.vertices))
for b in arm.data.bones:
    print("BONE", b.name, b.parent.name if b.parent else "-")
```
```powershell
& $blender -b --python blender\smoke_mpfb.py
```
- **Sin** `--factory-startup`: desactivaría la extensión.
- El nombre del módulo cambia según cómo se instaló. Si el import falla, usa el truco
  `dynamic_import` de `script_samples/` en https://github.com/makehumancommunity/mpfb2
- Documentación de la API (HumanService, TargetService):
  https://github.com/makehumancommunity/mpfb2/blob/master/docs/index.md

Verificación: se imprime la jerarquía completa. **Guardarla** en
`assets/base/rig_game_engine.json`; esos son los nombres reales.

## 3. Nodos del esqueleto

Usar el rig `game_engine` sin renombrar ni reconstruir huesos. Nombres esperados **(verificar
contra el paso 2)**:

| Zona | Huesos | ¿Lo mueve MediaPipe? |
| --- | --- | --- |
| Raíz | `Root`, `pelvis` | Sí (posición y giro) |
| Columna | `spine_01`, `spine_02`, `spine_03`, `neck_01`, `head` | Sí, repartido |
| Brazos | `clavicle_l/r`, `upperarm_l/r`, `lowerarm_l/r`, `hand_l/r` | Sí (clavícula amortiguada) |
| Piernas | `thigh_l/r`, `calf_l/r`, `foot_l/r`, `ball_l/r` | Sí |
| Dedos | `thumb_`, `index_`, `middle_`, `ring_`, `pinky_` `01–03_l/r` | No: poses fijas (puño, abierta) |

Agregar **enganches** (nodos vacíos hijos de un hueso, sin peso):

| Enganche | Hueso padre | Uso |
| --- | --- | --- |
| `socket_head` | `head` | tocado, máscara, cabello |
| `socket_neck` | `spine_03` | collar, pectoral |
| `socket_yoke` | `pelvis` | yugo, protector de cadera, fajado |
| `socket_forearm_l/r` | `lowerarm_*` | protector, brazalete |
| `socket_knee_l/r` | `calf_*` | rodillera |
| `socket_hand_l/r` | `hand_*` | manopla, hacha |
| `contact_hip_l/r` | `pelvis` | golpe de cadera |
| `contact_forearm_l/r` | `lowerarm_*` | golpe de antebrazo |
| `contact_knee_l/r` | `calf_*` | golpe de rodilla |

## 4. Parámetros (morfos)

### 4.1 Cuerpo
Los macros de MPFB (edad, género, músculo, peso, estatura, proporciones) se aplican con
`macro_detail_dict` en `create_human` o con `TargetService.reapply_macro_details`. Obtener las
claves exactas del código instalado **(verificar)**, no escribirlas de memoria.

Los macros combinan muchos archivos y no siempre se suman linealmente. Crear estos morfos
"horneados", cada uno como la diferencia contra el cuerpo base:
`body_muscle_up/down`, `body_weight_up/down`, `body_height_up/down`, `body_hips_up`,
`body_thighs_up`, `body_shoulders_up`, `body_belly_up`, `body_age_up`, `body_female`.

### 4.2 Cara
Listar los targets disponibles con `script_samples/09_listing_bundled_targets.py` y cargar con
`TargetService.load_target(obj, ruta, weight=...)`. Primera tanda (20 como máximo):
ancho y alto de cara, separación, tamaño y altura de ojos, ancho, largo y puente de nariz,
ancho de boca, grosor de labios, mandíbula, mentón, pómulos, frente, cejas, orejas.

El mapeo "nombre nuestro → archivo target" va en `assets/base/morph_map.json`. Nombres estables:
`face_width`, `eye_distance`, `nose_width`, `jaw_width`, etc. Rango del usuario: −1 a 1.
Si hay targets opuestos (incr/decr), exportar dos morfos y que el visor elija según el signo.

Verificación: hoja de imágenes con cada morfo en −1, 0 y 1. Ninguno rompe la malla.

## 5. Malla de pocos polígonos

La malla base de MakeHuman es mucho más densa que nuestro presupuesto e incluye geometría
auxiliar (cubos de articulación y ayudas de ropa) que **no se exporta**.

Presupuesto: **cuerpo ≤ 5,000 triángulos; total con atavíos ≤ 8,000.**

1. Probar los proxies de baja densidad de "system assets". Contar triángulos de cada uno.
2. Transferir los morfos: por cada morfo, poner el base en 1, reajustar el proxy con MPFB,
   copiar las posiciones y guardarlas como *shape key* del proxy **(verificar la función de
   reajuste en la documentación de la API)**.
3. Si ningún proxy queda bien, hacer **una sola vez** una retopología propia ajustada a la malla
   base (requiere una persona en Blender) y transferir morfos igual.
4. No usar el modificador *Decimate*: no conserva bien los morfos ni las deformaciones.

Cuidar densidad en cara, hombros, codos, cadera y rodillas.

## 6. Articulaciones que siguen a los morfos

Un morfo mueve la malla, **no los huesos**. Si no se corrige, al cambiar estatura el codo queda
fuera del brazo.

Por cada morfo: aplicarlo al 100 %, recalcular las posiciones de cabeza de cada hueso con los
datos de ajuste del rig de MPFB, y guardar la diferencia en `base_body.joints.json`:
```json
{ "rest": { "upperarm_l": [0.18, 1.42, 0.0] },
  "morphs": { "body_height_up": { "upperarm_l": [0.0, 0.07, 0.0] } } }
```
El visor suma `peso × diferencia` y recalcula las matrices inversas de unión del `Skeleton`.

Verificación: con estatura y complexión en extremos, al doblar codo y rodilla no hay desfases.

## 7. Exportación

```python
bpy.ops.export_scene.gltf(
    filepath=ruta, export_format="GLB",
    export_skins=True, export_morph=True,
    export_yup=True, export_apply=False,  # apply=True elimina los morfos
)
```
- Modelar y exportar en el sistema de Blender (Z arriba); el exportador convierte a Y arriba.
  No meter coordenadas Y-arriba dentro de Blender.
- Máximo 4 influencias por vértice.
- Salidas: `assets/base/base_body.blend`, `base_body.glb`, `base_body.joints.json`.
- `check_glb` (prueba sin Blender) lee el GLB y falla si: la altura no está en Y (1.4–2.1 m),
  faltan huesos o morfos, hay más triángulos de los permitidos o algún vértice sin peso.

## 8. Visor web

1. Vendorizar `GLTFLoader` y sus dependencias r170 (ADR-0002: sin CDN).
2. `character.html` carga **el GLB**, no el muñeco de `puppet.js`.
3. Deslizadores que escriben `morphTargetInfluences` y corrigen articulaciones (paso 6).
4. Botones de poses de prueba: T, brazo arriba, sentadilla, golpe de cadera, torsión.
5. Guardar y abrir `character@3`.
6. Mostrar triángulos, huesos y textura **medidos**, no texto fijo.

## 9. Apariencia según la identidad visual

- Base realista y atlética: cadera y muslos fuertes, abdomen natural, sin héroe inflado.
- Textura 512×512 con UVs del propio cuerpo (no celdas de color por material). Partir de una
  piel CC0, bajar saturación de detalle y pintar sombras; la cara puede proyectarse desde una
  foto autorizada.
- Atavíos como mallas separadas: rígidos (tocado, máscara, yugo) cuelgan de un enganche;
  flexibles (fajado, maxtlatl, rastas) llevan pesos transferidos del cuerpo.
- Cada atavío declara su referencia en `ref/` o se marca como ficción.

## 10. Del parecido con la foto a los parámetros

1. Medir en la foto frontal con MediaPipe Face Landmarker proporciones **relativas** (distancia
   entre ojos / ancho de cara, etc.). Una foto no da estatura ni perfil fiables.
2. Calibrar una vez: medir esas mismas proporciones en renders del base con cada morfo en
   −1, 0 y 1, y ajustar los pesos por mínimos cuadrados.
3. El LLM elige peinado, tono de piel, complexión y atavíos; no inventa medidas.
4. La persona corrige con los deslizadores y aprueba.

## 11. Movimientos desde MediaPipe Pose

**Hoy falta:** el repo solo lee JSON y descarta las coordenadas de mundo. Crear `pose-clip@2`
con `landmarks` (imagen) y `world_landmarks` (metros, origen en la cadera), y un comando
`capture video.mp4` que use Pose Landmarker en modo VIDEO.

Convención inicial: `(x, y, z) → (x, −y, −z)` para quedar con Y arriba **(verificar con un clip
donde se levante la mano derecha y se dé un paso al frente)**.

| Objetivo | Se calcula con los puntos (índices) |
| --- | --- |
| pelvis | centro de 23–24; eje lateral 23→24 |
| tórax | centro de 11–12; eje lateral 11→12; repartir 1/3 en cada `spine_*` |
| cuello y cabeza | centro de 11–12 → centro de 7–8; frente con nariz 0 |
| brazo | 11→13 (izq.), 12→14 (der.) |
| antebrazo | 13→15, 14→16 |
| mano | muñeca → promedio de 17 y 19 (izq.), 18 y 20 (der.) |
| muslo | 23→25, 24→26 |
| pierna | 25→27, 26→28 |
| pie | 29→31, 30→32 |

Algoritmo, por cuadro y de padre a hijo:
1. Dirección observada del segmento en el espacio local del padre.
2. Cuaternión de giro mínimo desde la dirección de reposo del hueso.
3. Torsión con un segundo vector (plano del codo, plano de la rodilla, palma, pie).
4. Si el miembro está recto, conservar la torsión anterior.
5. Visibilidad baja: interpolar desde cuadros buenos; marcar el tramo para revisión.
6. Suavizar cuaterniones sin suavizar a través del golpe.
7. Fijar pies en apoyo (IK de dos huesos) y usar **un** nivel de piso por clip para no borrar saltos.

Se guardan rotaciones, así el mismo movimiento sirve para cuerpos de distinta talla. La
trayectoria en la cancha sale de la imagen o del guion, no de `world_landmarks`.

Límites: MediaPipe no da dedos completos, curvatura de columna ni torsión fiable del antebrazo,
y falla más con oclusiones y cuerpos en el piso.

## 12. Orden de trabajo y compuertas

| Paso | Compuerta: no seguir sin esto |
| --- | --- |
| A. Pasos 1–2 | Humano con esqueleto creado por script |
| B. Pasos 5 y 7 | GLB desnudo ≤ 5,000 triángulos, de pie, que pasa `check_glb` |
| C. Paso 8 con 5 morfos | **(humano)** se ve realista y levanta el brazo sin deformarse |
| D. Pasos 4 y 6 completos | Extremos sin desfases |
| E. Paso 11 | Un clip real mueve el cuerpo y un jugador reconoce el movimiento |
| F. Pasos 9 y 10 | **(humano)** se parece a la persona y cumple la identidad |
