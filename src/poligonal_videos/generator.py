"""Generador de malla `character-mesh@2` a partir de una especificación `character@2`.

Construye, de forma determinista y sin depender de Blender, una malla low-poly
**continua** (un solo buffer de vértices/caras) del cuerpo humanoide y sus rasgos
obligatorios, con pesos de piel (vertex groups) referidos al rig canónico de 18
articulaciones / 17 huesos y materiales planos por pieza. Un driver Blender
(`blender/generate_character.py`) consume este JSON para producir el `.blend`
editable y el GLB (F1.4/F1.6).

La malla no es topológicamente "watertight" (las piezas se sueldan visualmente
con esferas en las articulaciones), pero sí es una sola malla con pesos continuos:
se modela como un único objeto, no como primitivas separadas (a diferencia del
visor actual). El soldado topológico real es un refinamiento posterior dentro de
F1.4.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from .character import Character
from .schema import BONES

MESH_SCHEMA = "poligonal-videos/character-mesh@2"
GENERATOR_VERSION = "0.2.0"

# Pose neutral (A-pose) del rig, en metros, Y arriba, pies en y=0.
# Debe coincidir con viewer/src/neutral-pose.js y demo.py.
NEUTRAL_JOINTS: dict[str, tuple[float, float, float]] = {
    "pelvis": (0.0, 0.95, 0.0),
    "chest": (0.0, 1.35, 0.0),
    "neck": (0.0, 1.55, 0.0),
    "head": (0.0, 1.70, 0.0),
    "left_shoulder": (-0.28, 1.38, 0.0),
    "left_elbow": (-0.42, 1.03, 0.0),
    "left_wrist": (-0.46, 0.75, 0.0),
    "right_shoulder": (0.28, 1.38, 0.0),
    "right_elbow": (0.42, 1.03, 0.0),
    "right_wrist": (0.46, 0.75, 0.0),
    "left_hip": (-0.12, 0.95, 0.0),
    "left_knee": (-0.13, 0.48, 0.0),
    "left_ankle": (-0.14, 0.06, 0.0),
    "left_foot": (-0.14, 0.0, 0.12),
    "right_hip": (0.12, 0.95, 0.0),
    "right_knee": (0.13, 0.48, 0.0),
    "right_ankle": (0.14, 0.06, 0.0),
    "right_foot": (0.14, 0.0, 0.12),
}

# Radio de cada hueso (tubo) en metros: (radio_inicio, radio_fin).
_BONE_RADII: dict[tuple[str, str], tuple[float, float]] = {
    ("pelvis", "chest"): (0.11, 0.16),
    ("chest", "neck"): (0.07, 0.06),
    ("neck", "head"): (0.06, 0.05),
    ("chest", "left_shoulder"): (0.06, 0.05),
    ("chest", "right_shoulder"): (0.06, 0.05),
    ("left_shoulder", "left_elbow"): (0.05, 0.045),
    ("left_elbow", "left_wrist"): (0.045, 0.04),
    ("right_shoulder", "right_elbow"): (0.05, 0.045),
    ("right_elbow", "right_wrist"): (0.045, 0.04),
    ("pelvis", "left_hip"): (0.08, 0.07),
    ("pelvis", "right_hip"): (0.08, 0.07),
    ("left_hip", "left_knee"): (0.07, 0.06),
    ("left_knee", "left_ankle"): (0.06, 0.05),
    ("left_ankle", "left_foot"): (0.05, 0.05),
    ("right_hip", "right_knee"): (0.07, 0.06),
    ("right_knee", "right_ankle"): (0.06, 0.05),
    ("right_ankle", "right_foot"): (0.05, 0.05),
}

# Radio de las esferas de articulación (suelda visual).
_JOINT_RADII: dict[str, float] = {
    "pelvis": 0.12,
    "chest": 0.17,
    "neck": 0.065,
    "head": 0.14,
    "left_shoulder": 0.06,
    "right_shoulder": 0.06,
    "left_elbow": 0.05,
    "right_elbow": 0.05,
    "left_wrist": 0.045,
    "right_wrist": 0.045,
    "left_hip": 0.08,
    "right_hip": 0.08,
    "left_knee": 0.065,
    "right_knee": 0.065,
    "left_ankle": 0.05,
    "right_ankle": 0.05,
    "left_foot": 0.05,
    "right_foot": 0.05,
}

# Detalle de la malla (caras por vuelta). Se ajusta para 1 500–3 000 triángulos.
_SIDES_BODY = 10
_SIDES_LIMB = 8
_HEAD_RINGS = 5  # bandas de latitud de la cabeza (sin contar polos)


@dataclass
class CharacterMesh:
    """Malla intermedia `character-mesh@2` lista para consumir en Blender."""

    vertices: list[tuple[float, float, float]]
    faces: list[tuple[int, int, int]]
    face_material: list[str]
    weights: list[tuple[str, int, float]] = field(default_factory=list)
    uvs: list[tuple[float, float]] = field(default_factory=list)
    materials: dict[str, str] = field(default_factory=dict)
    joints: dict[str, tuple[float, float, float]] = field(default_factory=dict)
    bones: list[tuple[str, str]] = field(default_factory=list)
    schema: str = MESH_SCHEMA
    generator_version: str = GENERATOR_VERSION

    @property
    def triangle_count(self) -> int:
        return len(self.faces)

    @property
    def vertex_count(self) -> int:
        return len(self.vertices)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "generator_version": self.generator_version,
            "joints": {k: list(v) for k, v in self.joints.items()},
            "bones": [list(b) for b in self.bones],
            "vertices": [list(v) for v in self.vertices],
            "faces": [list(f) for f in self.faces],
            "face_material": self.face_material,
            "materials": self.materials,
            "uvs": [list(uv) for uv in self.uvs],
            "weights": [[j, i, round(w, 6)] for j, i, w in self.weights],
        }


class _MeshBuilder:
    """Acumula vértices/caras con material, pesos y UVs, y solda por rejilla."""

    def __init__(self) -> None:
        self.verts: list[np.ndarray] = []
        self.faces: list[tuple[int, int, int]] = []
        self.face_material: list[str] = []
        self.weights: list[tuple[str, int, float]] = []
        self.uvs: list[tuple[float, float]] = []
        self.vertex_material: list[str | None] = []

    def add_verts(
        self,
        pts: list[np.ndarray],
        joint: str,
        weight: float = 1.0,
        uvs: list[tuple[float, float]] | None = None,
    ) -> list[int]:
        start = len(self.verts)
        self.verts.extend(p.tolist() for p in pts)
        if uvs is None:
            uvs = [(0.0, 0.0)] * len(pts)
        self.uvs.extend(uvs)
        self.vertex_material.extend([None] * len(pts))
        for i in range(len(pts)):
            self.weights.append((joint, start + i, weight))
        return list(range(start, start + len(pts)))

    def add_faces(self, faces: list[tuple[int, int, int]], material: str) -> None:
        for f in faces:
            self.faces.append(f)
            self.face_material.append(material)
            for v in f:
                self.vertex_material[v] = material


def _orthonormal_basis(d: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    d = d / (np.linalg.norm(d) + 1e-12)
    helper = np.array([0.0, 1.0, 0.0]) if abs(d[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(d, helper)
    u = u / (np.linalg.norm(u) + 1e-12)
    v = np.cross(d, u)
    return u, v


def _tube(
    builder: _MeshBuilder,
    a: np.ndarray,
    b: np.ndarray,
    r0: float,
    r1: float,
    sides: int,
    joint_a: str,
    joint_b: str,
    material: str,
) -> None:
    """Tubo abierto entre `a` y `b` con radio lineal `r0 -> r1` y pesos por caída."""
    d = b - a
    u, v = _orthonormal_basis(d)
    ring_a: list[np.ndarray] = []
    ring_b: list[np.ndarray] = []
    uvs_a: list[tuple[float, float]] = []
    uvs_b: list[tuple[float, float]] = []
    for i in range(sides):
        ang = 2.0 * math.pi * i / sides
        off = u * math.cos(ang) + v * math.sin(ang)
        ring_a.append(a + off * r0)
        ring_b.append(b + off * r1)
        uu = i / sides
        uvs_a.append((uu, 0.0))
        uvs_b.append((uu, 1.0))
    ia = builder.add_verts(ring_a, joint_a, uvs=uvs_a)
    ib = builder.add_verts(ring_b, joint_b, uvs=uvs_b)
    faces: list[tuple[int, int, int]] = []
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((ia[i], ia[j], ib[j]))
        faces.append((ia[i], ib[j], ib[i]))
    builder.add_faces(faces, material)


def _sphere(
    builder: _MeshBuilder,
    center: np.ndarray,
    radius: float,
    sides: int,
    rings: int,
    joint: str,
    material: str,
) -> None:
    """Esfera por torneado (anillos de latitud) para soldar articulaciones."""
    poles: list[int] = []
    ring_idxs: list[list[int]] = []
    # Polo superior.
    top = builder.add_verts([center + np.array([0.0, radius, 0.0])], joint, uvs=[(0.5, 1.0)])
    poles.append(top[0])
    # Anillos intermedios.
    for r in range(1, rings):
        lat = math.pi * r / rings  # 0 en el polo, pi en el opuesto
        y = math.cos(lat) * radius
        rr = math.sin(lat) * radius
        ring: list[np.ndarray] = []
        ring_uvs: list[tuple[float, float]] = []
        for i in range(sides):
            ang = 2.0 * math.pi * i / sides
            ring.append(center + np.array([math.cos(ang) * rr, y, math.sin(ang) * rr]))
            ring_uvs.append((i / sides, 1.0 - r / rings))
        ring_idxs.append(builder.add_verts(ring, joint, uvs=ring_uvs))
    # Polo inferior.
    bottom = builder.add_verts([center + np.array([0.0, -radius, 0.0])], joint, uvs=[(0.5, 0.0)])
    poles.append(bottom[0])

    faces: list[tuple[int, int, int]] = []
    # Casquete superior.
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((poles[0], ring_idxs[0][i], ring_idxs[0][j]))
    # Bandas intermedias.
    for k in range(len(ring_idxs) - 1):
        r0, r1 = ring_idxs[k], ring_idxs[k + 1]
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((r0[i], r0[j], r1[j]))
            faces.append((r0[i], r1[j], r1[i]))
    # Casquete inferior.
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((poles[1], ring_idxs[-1][j], ring_idxs[-1][i]))
    builder.add_faces(faces, material)


def _tube_chain(
    builder: _MeshBuilder,
    joints: list[str],
    sides: int,
    material: str,
) -> None:
    for i in range(len(joints) - 1):
        a_name, b_name = joints[i], joints[i + 1]
        key = (a_name, b_name)
        r0, r1 = _BONE_RADII.get(key, (0.05, 0.05))
        _tube(
            builder,
            np.asarray(NEUTRAL_JOINTS[a_name], float),
            np.asarray(NEUTRAL_JOINTS[b_name], float),
            r0,
            r1,
            sides,
            a_name,
            b_name,
            material,
        )


def _add_features(builder: _MeshBuilder, character: Character) -> None:
    """Rasgos obligatorios de silueta: máscara de cráneo, rastas, barba, tocado, maxtlatl."""
    app = character.appearance
    headdress = app.headdress or {}
    wardrobe = app.wardrobe
    head = np.asarray(NEUTRAL_JOINTS["head"], float)

    mandatory = character.decisions.get("mandatory_features", [])

    # 1. Máscara de cráneo: casquete frontal sobre el rostro (mirando a +Z).
    if "skull_mask" in mandatory or wardrobe.get("headpiece"):
        _skull_mask(builder, head)

    # 2. Rastas: tubos delgados colgando de la cabeza.
    if "dreadlocks" in mandatory:
        _dreadlocks(builder, head)

    # 3. Barba: banda en la mandíbula.
    if "beard" in mandatory:
        _beard(builder, head)

    # 4. Tocado de plumas.
    if "headpiece" in mandatory or wardrobe.get("headpiece"):
        _headpiece(builder, head, int(headdress.get("feathers", 7)))

    # 5. Maxtlatl: paño colgante en la pelvis.
    if wardrobe.get("maxtlatl", True):
        _maxtlatl(builder)

    # 6. Yugo (si la pieza está activa).
    if wardrobe.get("yoke") is True:
        _yoke(builder)


def _skull_mask(builder: _MeshBuilder, head: np.ndarray) -> None:
    """Media esfera frontal blanca cubriendo el rostro superior."""
    center = head + np.array([0.0, 0.0, 0.05])
    radius = 0.155
    sides = 10
    # Media esfera hacia +Z (hemisferio frontal): latitudes con z >= 0.
    ring_idxs: list[list[int]] = []
    for r in range(1, _HEAD_RINGS):
        lat = math.pi * r / (_HEAD_RINGS * 2)  # solo latitudes bajas (frente)
        y = math.cos(lat) * radius
        rr = math.sin(lat) * radius
        ring: list[np.ndarray] = []
        ring_uvs: list[tuple[float, float]] = []
        for i in range(sides + 1):
            ang = math.pi * i / sides  # 0..pi en el plano XZ (media esfera frontal)
            ring.append(center + np.array([math.cos(ang) * rr, y, math.sin(ang) * rr]))
            ring_uvs.append((i / sides, 1.0 - r / _HEAD_RINGS))
        ring_idxs.append(builder.add_verts(ring, "head", uvs=ring_uvs))
    # Casquete superior (frente de la frente).
    apex = builder.add_verts(
        [center + np.array([0.0, radius, 0.05])], "head", uvs=[(0.5, 1.0)]
    )
    faces: list[tuple[int, int, int]] = []
    for i in range(sides):
        faces.append((apex[0], ring_idxs[0][i], ring_idxs[0][i + 1]))
    for k in range(len(ring_idxs) - 1):
        r0, r1 = ring_idxs[k], ring_idxs[k + 1]
        for i in range(sides):
            faces.append((r0[i], r0[i + 1], r1[i + 1]))
            faces.append((r0[i], r1[i + 1], r1[i]))
    builder.add_faces(faces, "skull_mask")


def _dreadlocks(builder: _MeshBuilder, head: np.ndarray) -> None:
    """Varias rastas (tubos) colgando del casco/parte trasera de la cabeza."""
    count = 8
    sides = 4
    for i in range(count):
        ang = math.pi * (0.15 + 0.7 * i / (count - 1))  # arco trasero
        root = head + np.array([math.cos(ang) * 0.10, 0.02, math.sin(ang) * 0.10])
        tip = root + np.array([0.0, -0.42, -0.05])
        _tube(builder, root, tip, 0.018, 0.012, sides, "head", "head", "hair")


def _beard(builder: _MeshBuilder, head: np.ndarray) -> None:
    """Banda corta de barba bajo la mandíbula (mirando a +Z)."""
    center = head + np.array([0.0, -0.16, 0.03])
    # Tubo horizontal corto (arco) en la zona del mentón.
    _tube(
        builder,
        center + np.array([-0.05, 0.0, 0.0]),
        center + np.array([0.05, 0.0, 0.0]),
        0.03,
        0.03,
        6,
        "head",
        "head",
        "hair",
    )


def _headpiece(builder: _MeshBuilder, head: np.ndarray, feathers: int) -> None:
    """Tocado: abanico de plumas cónicas sobre la cabeza."""
    top = head + np.array([0.0, 0.14, 0.0])
    for i in range(feathers):
        ang = 2.0 * math.pi * i / feathers
        off = np.array([math.cos(ang) * 0.08, 0.0, math.sin(ang) * 0.08])
        base = top + off
        apex = base + np.array([0.0, 0.35, 0.0])
        # Cono de 4 lados.
        ring: list[np.ndarray] = []
        ring_uvs: list[tuple[float, float]] = []
        u, v = _orthonormal_basis(np.array([0.0, 1.0, 0.0]))
        for k in range(4):
            a = 2.0 * math.pi * k / 4
            ring.append(base + (u * math.cos(a) + v * math.sin(a)) * 0.03)
            ring_uvs.append((k / 4, 0.0))
        ir = builder.add_verts(ring, "head", uvs=ring_uvs)
        ia = builder.add_verts([apex], "head", uvs=[(0.5, 1.0)])
        faces: list[tuple[int, int, int]] = []
        for k in range(4):
            faces.append((ir[k], ir[(k + 1) % 4], ia[0]))
        builder.add_faces(faces, "feathers")


def _maxtlatl(builder: _MeshBuilder) -> None:
    """Paño delantero/trasero colgando de la pelvis."""
    pelvis = np.asarray(NEUTRAL_JOINTS["pelvis"], float)
    # Panel frontal (hacia +Z) y trasero (-Z).
    for sign in (1.0, -1.0):
        top = pelvis + np.array([0.0, 0.0, 0.10 * sign])
        bottom = top + np.array([0.0, -0.28, 0.0])
        left = top + np.array([-0.11, 0.0, 0.0])
        right = top + np.array([0.11, 0.0, 0.0])
        lb = bottom + np.array([-0.10, 0.0, 0.0])
        rb = bottom + np.array([0.10, 0.0, 0.0])
        iv = builder.add_verts(
            [left, right, lb, rb],
            "pelvis",
            uvs=[(0.0, 1.0), (1.0, 1.0), (0.0, 0.0), (1.0, 0.0)],
        )
        faces = [
            (iv[0], iv[1], iv[3]),
            (iv[0], iv[3], iv[2]),
        ]
        builder.add_faces(faces, "accent")


def _yoke(builder: _MeshBuilder) -> None:
    """Yugo de cadera: anillo ancho (toroide aplanado) en la pelvis."""
    pelvis = np.asarray(NEUTRAL_JOINTS["pelvis"], float)
    center = pelvis + np.array([0.0, 0.0, 0.0])
    radius = 0.18
    inner_radius = radius - 0.05
    sides = 12
    ring: list[np.ndarray] = []
    inner: list[np.ndarray] = []
    ring_uvs: list[tuple[float, float]] = []
    inner_uvs: list[tuple[float, float]] = []
    for i in range(sides):
        ang = 2.0 * math.pi * i / sides
        ring.append(center + np.array([math.cos(ang) * radius, 0.0, math.sin(ang) * radius]))
        inner.append(
            center + np.array([math.cos(ang) * inner_radius, 0.0, math.sin(ang) * inner_radius])
        )
        ring_uvs.append((i / sides, 0.0))
        inner_uvs.append((i / sides, 1.0))
    ir = builder.add_verts(ring, "pelvis", uvs=ring_uvs)
    ii = builder.add_verts(inner, "pelvis", uvs=inner_uvs)
    faces: list[tuple[int, int, int]] = []
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((ir[i], ir[j], ii[j]))
        faces.append((ir[i], ii[j], ii[i]))
    builder.add_faces(faces, "yoke")


def _materials(character: Character) -> dict[str, str]:
    app = character.appearance
    headdress = app.headdress or {}
    return {
        "skin": app.colors.get("skin", "#ad7650"),
        "fabric": app.colors.get("fabric", "#11747f"),
        "accent": app.colors.get("accent", "#e8a21e"),
        "feathers": headdress.get("feather_color") or app.colors.get("feathers", "#3b1458"),
        "yoke": app.colors.get("yoke", "#8a5634"),
        "skull_mask": "#e8e2d4",
        "hair": "#1c1c1c",
    }


def build_character_mesh(character: Character) -> CharacterMesh:
    """Construye la malla low-poly del personaje (cuerpo + rasgos obligatorios)."""
    builder = _MeshBuilder()

    # Cuerpo: tubos de huesos + esferas de articulación + cabeza.
    # Torso y cuello.
    _tube_chain(builder, ["pelvis", "chest", "neck", "head"], _SIDES_BODY, "fabric")
    # Brazos.
    for side in ("left", "right"):
        _tube_chain(
            builder,
            [f"{side}_shoulder", f"{side}_elbow", f"{side}_wrist"],
            _SIDES_LIMB,
            "skin",
        )
    # Piernas.
    for side in ("left", "right"):
        _tube_chain(
            builder,
            [f"{side}_hip", f"{side}_knee", f"{side}_ankle", f"{side}_foot"],
            _SIDES_LIMB,
            "fabric",
        )

    # Esferas de articulación para soldar visualmente (excepto la cabeza, que es mayor).
    for joint, radius in _JOINT_RADII.items():
        if joint == "head":
            continue
        material = (
            "skin" if any(k in joint for k in ("shoulder", "elbow", "wrist")) else "fabric"
        )
        _sphere(
            builder,
            np.asarray(NEUTRAL_JOINTS[joint], float),
            radius,
            _SIDES_BODY,
            _HEAD_RINGS,
            joint,
            material,
        )

    # Cabeza (esfera completa).
    _sphere(
        builder,
        np.asarray(NEUTRAL_JOINTS["head"], float),
        _JOINT_RADII["head"],
        _SIDES_BODY,
        _HEAD_RINGS,
        "head",
        "skin",
    )

    # Rasgos obligatorios de silueta.
    _add_features(builder, character)

    # Pies como cajas (punto de apoyo) y manos.
    _hands_feet(builder)

    # Empaquetar UVs en las celdas del atlas de materiales.
    from . import texture

    materials = _materials(character)
    cells = texture.material_cells(list(materials))
    packed_uvs = [
        texture.pack_uv(cells[m or "skin"], u, v)
        for m, (u, v) in zip(builder.vertex_material, builder.uvs, strict=True)
    ]

    return CharacterMesh(
        vertices=[(float(v[0]), float(v[1]), float(v[2])) for v in builder.verts],
        faces=builder.faces,
        face_material=builder.face_material,
        weights=builder.weights,
        uvs=[(float(u), float(v)) for u, v in packed_uvs],
        materials=materials,
        joints=dict(NEUTRAL_JOINTS),
        bones=[(a, b) for a, b in BONES],
    )


def _hands_feet(builder: _MeshBuilder) -> None:
    """Cajas simples para manos y pies (silueta de extremidades)."""
    for side in ("left", "right"):
        wrist = np.asarray(NEUTRAL_JOINTS[f"{side}_wrist"], float)
        _box(builder, wrist, np.array([0.05, 0.05, 0.06]), f"{side}_wrist", "skin")
        foot = np.asarray(NEUTRAL_JOINTS[f"{side}_foot"], float)
        _box(
            builder,
            foot + np.array([0.0, 0.03, 0.0]),
            np.array([0.05, 0.03, 0.09]),
            f"{side}_foot",
            "fabric",
        )


def _box(
    builder: _MeshBuilder,
    center: np.ndarray,
    half: np.ndarray,
    joint: str,
    material: str,
) -> None:
    hx, hy, hz = float(half[0]), float(half[1]), float(half[2])
    corners = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                corners.append(center + np.array([sx * hx, sy * hy, sz * hz]))
    iv = builder.add_verts(
        corners,
        joint,
        uvs=[
            (0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0),  # -z
            (0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0),  # +z
        ],
    )
    quads = [
        (0, 1, 3, 2),  # -z
        (4, 6, 7, 5),  # +z
        (0, 4, 5, 1),  # -x
        (2, 3, 7, 6),  # +x
        (0, 2, 6, 4),  # -y
        (1, 5, 7, 3),  # +y
    ]
    faces: list[tuple[int, int, int]] = []
    for q in quads:
        faces.append((iv[q[0]], iv[q[1]], iv[q[2]]))
        faces.append((iv[q[0]], iv[q[2]], iv[q[3]]))
    builder.add_faces(faces, material)


def write_mesh(mesh: CharacterMesh, path: str | Path) -> Path:
    """Serializa la malla a JSON `character-mesh@2`."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    import json

    path.write_text(
        json.dumps(mesh.to_dict(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return path
