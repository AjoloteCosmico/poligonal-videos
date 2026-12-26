"""Pruebas del generador de malla `character-mesh@2` (F1.4/F1.5).

Verifican que una especificación `character@2` produce una malla continua con
pesos de piel referidos al rig canónico, UVs empaquetadas en el atlas y dentro
del presupuesto de triángulos.
"""

from __future__ import annotations

import json
from pathlib import Path

from poligonal_videos.character import Character
from poligonal_videos.generator import (
    GENERATOR_VERSION,
    MESH_SCHEMA,
    NEUTRAL_JOINTS,
    build_character_mesh,
)
from poligonal_videos.schema import RIG_JOINTS

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = REPO_ROOT / "examples"


def _jugador1() -> Character:
    data = json.loads((EXAMPLES / "character_jugador1.json").read_text(encoding="utf-8"))
    return Character.from_dict(data)


def test_mesh_schema_and_version() -> None:
    mesh = build_character_mesh(_jugador1())
    assert mesh.schema == MESH_SCHEMA
    assert mesh.generator_version == GENERATOR_VERSION


def test_triangle_budget() -> None:
    mesh = build_character_mesh(_jugador1())
    assert 1500 <= mesh.triangle_count <= 3000, mesh.triangle_count


def test_joints_and_bones_match_rig() -> None:
    mesh = build_character_mesh(_jugador1())
    assert set(mesh.joints) == set(RIG_JOINTS)
    # 17 huesos del rig canónico.
    assert len(mesh.bones) == 17


def test_weights_reference_valid_joints() -> None:
    mesh = build_character_mesh(_jugador1())
    assert len(mesh.weights) > 0
    for joint, vert_idx, weight in mesh.weights:
        assert joint in mesh.joints
        assert 0 <= vert_idx < mesh.vertex_count
        assert 0.0 < weight <= 1.0


def test_every_face_has_material() -> None:
    mesh = build_character_mesh(_jugador1())
    assert len(mesh.face_material) == len(mesh.faces)
    valid = set(mesh.materials)
    assert set(mesh.face_material) <= valid


def test_mandatory_features_present() -> None:
    # La máscara de cráneo, rastas, barba y tocado son rasgos obligatorios.
    mesh = build_character_mesh(_jugador1())
    material_names = set(mesh.face_material)
    assert "skull_mask" in material_names
    assert "hair" in material_names
    assert "feathers" in material_names


def test_skull_mask_faces_front() -> None:
    # El personaje mira hacia +Z; la máscara de cráneo debe quedar delante de la
    # cabeza (Z mayor que el centro de la cabeza), nunca en la espalda.
    mesh = build_character_mesh(_jugador1())
    head_z = NEUTRAL_JOINTS["head"][2]
    mask_verts = {
        idx
        for face, mat in zip(mesh.faces, mesh.face_material, strict=True)
        if mat == "skull_mask"
        for idx in face
    }
    assert mask_verts, "no se generó la máscara de cráneo"
    zs = [mesh.vertices[i][2] for i in mask_verts]
    assert max(zs) > head_z + 0.05, "la máscara de cráneo debe sobresalir hacia +Z"


def test_to_dict_roundtrip_shape() -> None:
    mesh = build_character_mesh(_jugador1())
    d = mesh.to_dict()
    assert d["schema"] == MESH_SCHEMA
    assert len(d["vertices"]) == mesh.vertex_count
    assert len(d["faces"]) == mesh.triangle_count
    assert len(d["face_material"]) == mesh.triangle_count
    assert len(d["weights"]) == len(mesh.weights)


def test_uvs_present_and_in_range() -> None:
    mesh = build_character_mesh(_jugador1())
    assert len(mesh.uvs) == mesh.vertex_count
    for u, v in mesh.uvs:
        assert 0.0 <= u <= 1.0
        assert 0.0 <= v <= 1.0


def test_uvs_fall_within_material_cell() -> None:
    # Cada vértice debe caer dentro de la celda del atlas de su material.
    from poligonal_videos.texture import material_cells

    mesh = build_character_mesh(_jugador1())
    cells = material_cells(list(mesh.materials))
    # Material por vértice (los vértices no se comparten entre piezas).
    vert_material: list[str | None] = [None] * mesh.vertex_count
    for face, mat in zip(mesh.faces, mesh.face_material, strict=True):
        for v in face:
            vert_material[v] = mat
    for v, (u, vv) in enumerate(mesh.uvs):
        mat = vert_material[v]
        assert mat is not None
        u0, v0, u1, v1 = cells[mat]
        assert u0 - 1e-9 <= u <= u1 + 1e-9
        assert v0 - 1e-9 <= vv <= v1 + 1e-9
