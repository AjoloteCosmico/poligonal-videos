import bpy
import bmesh
import os
from mathutils import Vector

# ============================================================
#  PARÁMETROS
# ============================================================
W, L        = 13.0, 20.0
RES         = 4               # celdas por unidad (4 => 0.25). Los quiebres deben caer en múltiplos de 1/RES

BARDA       = 0.5
H_BARDA     = 0.5             # 0 = barda al ras de la plaza
MARGEN_X    = 1.5
MARGEN_Y    = 2.5
Y_BLOQUE0   = 4.5
Y_BLOQUE1   = L - 4.5

X_TAL0      = 2.5
X_TAL1      = 5.5

Z_PISO      = 1.5             # losa base = carril central y cabeceras
Z_PLAZA     = 2.0
Z_TOP       = 4.0
N_ESC       = 2

ESCALA      = 1.0
EXPORTAR_STL = True

RES_X, RES_Y = 1600, 1200
VISTA_EXTRA  = True
NOMBRE_PNG   = "preview_cancha.png"

# ============================================================
#  LIMPIEZA
# ============================================================
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.meshes):
    bpy.data.meshes.remove(m)

# ============================================================
#  PERFIL DE ALTURA POR CELDA
# ============================================================
PEND = (Z_TOP - Z_PISO) / (X_TAL1 - X_TAL0)
ANCHO_ESC = (X_TAL0 - MARGEN_X) / N_ESC

def perfil(cx, cy):
    if cx < BARDA or cx > W - BARDA or cy < BARDA or cy > L - BARDA:
        return lambda x, y: Z_PLAZA + H_BARDA
    if cx < MARGEN_X or cx > W - MARGEN_X or cy < MARGEN_Y or cy > L - MARGEN_Y:
        return lambda x, y: Z_PLAZA
    if cy < Y_BLOQUE0 or cy > Y_BLOQUE1:
        return lambda x, y: Z_PISO
    espejo = cx > W / 2
    um = (W - cx) if espejo else cx
    if um < X_TAL0:
        k = int((um - MARGEN_X) / ANCHO_ESC)
        z = Z_PLAZA + (k + 1) * (Z_TOP - Z_PLAZA) / N_ESC
        return lambda x, y: z
    if um < X_TAL1:
        def f(x, y):
            u = (W - x) if espejo else x
            return Z_TOP - (u - X_TAL0) * PEND
        return f
    return lambda x, y: Z_PISO

# ============================================================
#  CONSTRUCCIÓN DEL SÓLIDO CERRADO
# ============================================================
nx, ny = int(W * RES), int(L * RES)
bm = bmesh.new()
cache = {}
omitidas = 0

def V(i, j, z):
    z = round(z, 6)
    key = (i, j, z)
    v = cache.get(key)
    if v is None:
        v = bm.verts.new(((i / RES - W / 2) * ESCALA,
                          (j / RES - L / 2) * ESCALA,
                          z * ESCALA))
        cache[key] = v
    return v

def cara(vs):
    global omitidas
    out = []
    for v in vs:
        if not out or out[-1] is not v:
            out.append(v)
    while len(out) > 1 and out[0] is out[-1]:
        out.pop()
    if len(out) < 3:
        return
    try:
        bm.faces.new(out)
    except ValueError:
        omitidas += 1

# Alturas de las 4 esquinas de cada celda: [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
H = {}
for cj in range(ny):
    for ci in range(nx):
        cx, cy = (ci + 0.5) / RES, (cj + 0.5) / RES
        f = perfil(cx, cy)
        xs = (ci / RES, (ci + 1) / RES)
        ys = (cj / RES, (cj + 1) / RES)
        H[(ci, cj)] = [f(xs[0], ys[0]), f(xs[1], ys[0]), f(xs[1], ys[1]), f(xs[0], ys[1])]

# Niveles presentes en cada vértice (para subdividir los lados verticales de los muros)
niveles = {}
for (ci, cj), h in H.items():
    for (di, dj), z in zip(((0, 0), (1, 0), (1, 1), (0, 1)), h):
        niveles.setdefault((ci + di, cj + dj), {0.0}).add(round(z, 6))

def tramo(i, j, za, zb):
    """Vértices en (i,j) de za a zb, pasando por todos los niveles intermedios."""
    za, zb = round(za, 6), round(zb, 6)
    inter = sorted((z for z in niveles[(i, j)] if min(za, zb) < z < max(za, zb)),
                   reverse=(za > zb))
    return [V(i, j, z) for z in [za] + inter + [zb]]

def altura_borde(c, lado):
    if c not in H:
        return (0.0, 0.0)
    h = H[c]
    return {'S': (h[0], h[1]), 'E': (h[1], h[2]), 'N': (h[3], h[2]), 'W': (h[0], h[3])}[lado]

for (ci, cj), h in H.items():
    cara([V(ci, cj, h[0]), V(ci + 1, cj, h[1]), V(ci + 1, cj + 1, h[2]), V(ci, cj + 1, h[3])])
    cara([V(ci, cj, 0), V(ci, cj + 1, 0), V(ci + 1, cj + 1, 0), V(ci + 1, cj, 0)])

    casos = [((ci + 1, cj), 'E', 'W', (ci + 1, cj), (ci + 1, cj + 1)),
             ((ci, cj + 1), 'N', 'S', (ci, cj + 1), (ci + 1, cj + 1))]
    if ci == 0:
        casos.append(((ci - 1, cj), 'W', 'E', (ci, cj), (ci, cj + 1)))
    if cj == 0:
        casos.append(((ci, cj - 1), 'S', 'N', (ci, cj), (ci + 1, cj)))
    for vec, la, lb, p, q in casos:
        ha = altura_borde((ci, cj), la)
        hb = altura_borde(vec, lb)
        if abs(ha[0] - hb[0]) < 1e-9 and abs(ha[1] - hb[1]) < 1e-9:
            continue
        cara(tramo(*q, ha[1], hb[1]) + tramo(*p, hb[0], ha[0]))

bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

malas = [e for e in bm.edges if not e.is_manifold]
volumen = bm.calc_volume(signed=True)
print(f"[Cancha] verts={len(bm.verts)} caras={len(bm.faces)} "
      f"aristas no-manifold={len(malas)} caras omitidas={omitidas} volumen={volumen:.3f}")
if malas:
    print("[Cancha] ADVERTENCIA: malla no cerrada. Primeras aristas problemáticas:")
    for e in malas[:8]:
        c = (e.verts[0].co + e.verts[1].co) / 2
        print(f"   centro=({c.x:.3f}, {c.y:.3f}, {c.z:.3f})")

mesh = bpy.data.meshes.new("Cancha_Mesoamericana")
bm.to_mesh(mesh)
bm.free()
obj = bpy.data.objects.new("Cancha_Mesoamericana", mesh)
bpy.context.scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
mesh.update()
for p in mesh.polygons:
    p.use_smooth = False

# ============================================================
#  SALIDAS (junto al script si es posible)
# ============================================================
try:
    base_dir = os.path.dirname(os.path.abspath(_file_))
except NameError:
    base_dir = os.path.dirname(bpy.data.filepath) or os.path.expanduser("~")

if EXPORTAR_STL:
    stl = os.path.join(base_dir, "cancha_mesoamericana.stl")
    try:
        bpy.ops.wm.stl_export(filepath=stl, export_selected_objects=True)
    except Exception:
        try:
            bpy.ops.export_mesh.stl(filepath=stl, use_selection=True)
        except Exception as e:
            print("[Cancha] No se pudo exportar STL:", e)
    print("[Cancha] STL:", stl)

# ============================================================
#  PREVIEW PNG (Workbench)
# ============================================================
def ajusta(objeto, nombre, valor):
    """Asigna un atributo solo si existe en esta versión de Blender."""
    try:
        setattr(objeto, nombre, valor)
    except (AttributeError, TypeError) as e:
        print(f"[Cancha] (omitido {nombre}: {e})")

scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x, scene.render.resolution_y = RES_X, RES_Y
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'

sh = scene.display.shading
ajusta(sh, 'light', 'STUDIO')
ajusta(sh, 'color_type', 'SINGLE')
ajusta(sh, 'single_color', (0.80, 0.76, 0.68))
ajusta(sh, 'show_shadows', True)
ajusta(sh, 'shadow_intensity', 0.6)
ajusta(sh, 'show_cavity', True)
ajusta(sh, 'show_object_outline', True)

if scene.world is None:
    scene.world = bpy.data.worlds.new("World")
ajusta(scene.world, 'color', (0.93, 0.93, 0.95))

centro = Vector((0, 0, (Z_TOP * 0.45) * ESCALA))
dim = max(W, L) * ESCALA

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 50
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

objetivo = bpy.data.objects.new("Objetivo", None)
objetivo.location = centro
scene.collection.objects.link(objetivo)
tc = cam.constraints.new('TRACK_TO')
tc.target = objetivo
tc.track_axis = 'TRACK_NEGATIVE_Z'
tc.up_axis = 'UP_Y'

def render(direccion, ruta):
    cam.location = centro + Vector(direccion).normalized() * dim * 1.9
    scene.render.filepath = ruta
    bpy.ops.render.render(write_still=True)
    print("[Cancha] Preview:", ruta)

ruta1 = os.path.join(base_dir, NOMBRE_PNG)
render((-0.75, -1.0, 0.9), ruta1)
if VISTA_EXTRA:
    ruta2 = os.path.join(base_dir, NOMBRE_PNG.replace(".png", "_opuesta.png"))
    render((0.75, 1.0, 0.9), ruta2)