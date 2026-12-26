"""Driver Blender: convierte `character-mesh@2` en malla + armature y exporta.

Se ejecuta dentro de Blender (headless o con GUI). Lee un JSON `character-mesh@2`
(producido por `poligonal_videos.generator`), construye la malla con UVs y el
atlas de textura 256×256 (PNG), crea un armature con los 17 huesos del rig,
asigna vertex groups (pesos de piel) y guarda el `.blend` editable; opcionalmente
exporta GLB.

Uso (headless):
    blender --background --python blender/generate_character.py -- \
        --mesh out/mesh.json --atlas out/atlas.png --out out/ --id jugador1 [--glb]

No importa `bpy` a nivel de módulo: solo existe dentro de Blender.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# bpy solo existe dentro de Blender; se importa tras parsear argumentos.
import bpy  # type: ignore  # noqa: E402
import mathutils  # type: ignore  # noqa: E402


def _hex_to_rgb(hex_color: str) -> tuple[float, float, float, float]:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (r, g, b, 1.0)


def _new_material(name: str, hex_color: str, atlas_image=None):
    mat = bpy.data.materials.new(name=name)
    # En Blender 5.x los materiales nuevos ya usan nodos por defecto (no tocar
    # `use_nodes`, deprecado). Se colorea el Principled BSDF base.
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = next(
            (n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"),
            None,
        )
    if bsdf is not None:
        if atlas_image is not None:
            # Conectar el atlas: Base Color = textura (las UVs ya caen en la celda).
            tex = mat.node_tree.nodes.new(type="ShaderNodeTexImage")
            tex.image = atlas_image
            tex.interpolation = "Closest"
            mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        else:
            bsdf.inputs["Base Color"].default_value = _hex_to_rgb(hex_color)
        bsdf.inputs["Roughness"].default_value = 1.0
    mat.diffuse_color = _hex_to_rgb(hex_color)
    return mat


def _build_mesh(data: dict, atlas_image=None):
    """Crea la malla y devuelve (objeto, dict de vertex groups)."""
    mesh = bpy.data.meshes.new(name="character_mesh")
    obj = bpy.data.objects.new("character", mesh)
    bpy.context.collection.objects.link(obj)

    verts = [tuple(v) for v in data["vertices"]]
    faces = [tuple(f) for f in data["faces"]]
    mesh.from_pydata(verts, [], faces)
    mesh.update()

    # Materiales.
    material_map: dict[str, object] = {}
    for name, hex_color in data["materials"].items():
        material_map[name] = _new_material(f"mat_{name}", hex_color, atlas_image)
    for mat in material_map.values():
        mesh.materials.append(mat)

    # Asignar material por cara.
    face_material = data["face_material"]
    for poly in mesh.polygons:
        poly.material_index = next(
            i
            for i, m in enumerate(mesh.materials)
            if m.name == f"mat_{face_material[poly.index]}"
        )

    # UVs (una coordenada por vértice; sin costuras ni splits).
    uvs = data.get("uvs")
    if uvs:
        uv_layer = mesh.uv_layers.new(name="UVMap")
        uv_data = uv_layer.data
        for poly in mesh.polygons:
            for loop_idx in poly.loop_indices:
                vert_idx = mesh.loops[loop_idx].vertex_index
                u, v = uvs[vert_idx]
                uv_data[loop_idx].uv = (u, v)

    # Vertex groups por articulación.
    group_map: dict[str, object] = {}
    for joint in data["joints"]:
        group_map[joint] = obj.vertex_groups.new(name=joint)
    for joint, vert_idx, weight in data["weights"]:
        group_map[joint].add([vert_idx], weight, "REPLACE")

    return obj


def _build_armature(data: dict, obj):
    """Crea el armature con los huesos del rig y parentiza la malla."""
    joints = data["joints"]
    bones = data["bones"]

    arm_data = bpy.data.armatures.new(name="character_rig")
    arm_obj = bpy.data.objects.new("character_rig", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    arm_obj.show_in_front = True

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    edit_bones = arm_data.edit_bones

    bone_objs = {}
    for child, parent in bones:
        if child not in joints or parent not in joints:
            continue
        if child not in bone_objs:
            bone_objs[child] = edit_bones.new(name=child)
        bone_objs[child].head = joints[child]
        bone_objs[child].tail = joints[parent]
        if parent in bone_objs:
            bone_objs[child].parent = bone_objs[parent]

    bpy.ops.object.mode_set(mode="OBJECT")

    # Parentizar malla al armature con deformación por armature (preserva pesos).
    obj.parent = arm_obj
    mod = obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm_obj


def _export_glb(out_dir: Path, glb_name: str) -> Path:
    path = out_dir / f"{glb_name}.glb"
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB")
    return path


def _save_blend(out_dir: Path, blend_name: str) -> Path:
    path = out_dir / f"{blend_name}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    return path


def _render_preview(out_dir: Path, render_name: str, views: tuple[str, ...]) -> list[Path]:
    """Renderiza vistas front/side/back + primer plano de cabeza como evidencia PNG."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.film_transparent = True
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.image_settings.file_format = "PNG"

    # Luz y cámara.
    light_data = bpy.data.lights.new(name="PreviewLight", type="SUN")
    light_data.energy = 3.0
    light_obj = bpy.data.objects.new("PreviewLight", light_data)
    bpy.context.collection.objects.link(light_obj)
    light_obj.rotation_euler = (0.9, 0.0, 0.6)

    cam_data = bpy.data.cameras.new(name="PreviewCam")
    cam_data.lens = 50
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # El personaje mira hacia +Z (la máscara de cráneo es frontal hacia +Z).
    # Cada vista ubica la cámara y apunta al centro del cuerpo (o a la cabeza en
    # el primer plano).
    body_center = mathutils.Vector((0.0, 0.9, 0.0))
    head_center = mathutils.Vector((0.0, 1.7, 0.0))
    # vista -> (offset respecto al objetivo, objetivo)
    offsets = {
        "front": (mathutils.Vector((0.0, 0.2, 3.0)), body_center),
        "side": (mathutils.Vector((3.0, 0.2, 0.0)), body_center),
        "back": (mathutils.Vector((0.0, 0.2, -3.0)), body_center),
        "head": (mathutils.Vector((0.0, 0.1, 1.2)), head_center),
    }
    out_paths: list[Path] = []
    for view in views:
        offset, target = offsets.get(view, offsets["front"])
        cam_obj.location = target + offset
        direction = target - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        path = out_dir / f"{render_name}_{view}.png"
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        out_paths.append(path)
    return out_paths


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Genera .blend/GLB desde character-mesh@2")
    parser.add_argument("--mesh", required=True, help="JSON character-mesh@2")
    parser.add_argument("--atlas", help="PNG atlas 256×256 opcional")
    parser.add_argument("--out", required=True, help="Directorio de salida")
    parser.add_argument("--id", default="character", help="Nombre base de los archivos")
    parser.add_argument("--glb", action="store_true", help="Exportar también GLB")
    parser.add_argument("--render", action="store_true", help="Renderizar vistas de evidencia")
    args = parser.parse_args(argv)

    mesh_path = Path(args.mesh).resolve()
    data = json.loads(mesh_path.read_text(encoding="utf-8"))
    if data.get("schema") != "poligonal-videos/character-mesh@2":
        print(f"error: schema no soportado {data.get('schema')!r}", file=sys.stderr)
        return 1

    atlas_image = None
    atlas_path = None
    if args.atlas:
        atlas_path = Path(args.atlas).resolve()
        if not atlas_path.is_file():
            print(f"error: atlas no encontrado {atlas_path}", file=sys.stderr)
            return 1

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    # Limpiar escena por defecto.
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Cargar el atlas después de limpiar (read_factory_settings borra las imágenes).
    if atlas_path is not None:
        atlas_image = bpy.data.images.load(str(atlas_path))

    obj = _build_mesh(data, atlas_image)
    _build_armature(data, obj)

    blend_path = _save_blend(out_dir, args.id)
    print(f"[blender] -> {blend_path}")
    if args.glb:
        glb_path = _export_glb(out_dir, args.id)
        print(f"[blender] -> {glb_path}")
    if args.render:
        for p in _render_preview(out_dir, args.id, ("front", "side", "back", "head")):
            print(f"[blender] -> {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(
        main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:])
    )
