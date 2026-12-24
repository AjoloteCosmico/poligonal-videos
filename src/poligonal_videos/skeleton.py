"""Retargeting: pose-clip@1 -> skeleton-clip@1.

Convierte landmarks normalizados de MediaPipe (imagen) a articulaciones del rig
low-poly en espacio de mundo (metros, Y arriba).
"""

from __future__ import annotations

from collections.abc import Callable

from .schema import (
    LANDMARK_INDEX,
    PoseClip,
    SkeletonClip,
    SkeletonFrame,
    SkeletonPerson,
)

# Umbral por debajo del cual un landmark se considera no visible y se interpola/hereda.
MIN_VISIBILITY = 0.5

# Escala acotada para la profundidad z de MediaPipe (evita piernas "saliéndose" de la pantalla).
Z_SCALE = 1.0
Z_MAX = 0.6


def _mid(
    a: tuple[float, float, float], b: tuple[float, float, float]
) -> tuple[float, float, float]:
    return ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0)


def _visibility(landmarks: list, index: int) -> float:
    return landmarks[index].visibility if index < len(landmarks) else 0.0


def _landmark_xyz(landmarks: list, index: int) -> tuple[float, float, float]:
    lm = landmarks[index]
    return (lm.x, lm.y, lm.z)


def _derive_joints(landmarks: list) -> dict[str, tuple[float, float, float]]:
    """Deriva las 18 articulaciones del rig a partir de los 33 landmarks de MediaPipe.

    Las coordenadas quedan normalizadas en el espacio de imagen (x derecha, y abajo);
    la conversión a mundo la hace `_to_world`.
    """
    def p(name: str) -> tuple[float, float, float]:
        return _landmark_xyz(landmarks, LANDMARK_INDEX[name])

    l_shoulder = p("left_shoulder")
    r_shoulder = p("right_shoulder")
    l_hip = p("left_hip")
    r_hip = p("right_hip")

    pelvis = _mid(l_hip, r_hip)
    chest = _mid(l_shoulder, r_shoulder)
    head = p("nose")
    neck = _mid(chest, head)

    return {
        "pelvis": pelvis,
        "chest": chest,
        "neck": neck,
        "head": head,
        "left_shoulder": l_shoulder,
        "left_elbow": p("left_elbow"),
        "left_wrist": p("left_wrist"),
        "right_shoulder": r_shoulder,
        "right_elbow": p("right_elbow"),
        "right_wrist": p("right_wrist"),
        "left_hip": l_hip,
        "left_knee": p("left_knee"),
        "left_ankle": p("left_ankle"),
        "left_foot": p("left_foot_index"),
        "right_hip": r_hip,
        "right_knee": p("right_knee"),
        "right_ankle": p("right_ankle"),
        "right_foot": p("right_foot_index"),
    }


def _to_world(
    joints: dict[str, tuple[float, float, float]],
    aspect: float,
    world_height: float,
) -> dict[str, tuple[float, float, float]]:
    """Convierte articulaciones normalizadas de imagen a metros (mundo, Y arriba).

    - x: centrada (0.5 -> 0) y escalada por `aspect` (relación ancho/alto).
    - y: invertida (arriba -> positivo) y escalada por `world_height`.
    - z: profundidad de MediaPipe acotada y escalada.
    """
    out: dict[str, tuple[float, float, float]] = {}
    for name, (x, y, z) in joints.items():
        wx = (x - 0.5) * aspect * world_height
        wy = (0.5 - y) * world_height
        wz = max(-Z_MAX, min(Z_MAX, z)) * Z_SCALE * world_height
        out[name] = (wx, wy, wz)
    return out


def _fix_low_visibility(
    joints: dict[str, tuple[float, float, float]],
    prev: dict[str, tuple[float, float, float]] | None,
    landmarks: list,
) -> dict[str, tuple[float, float, float]]:
    """Sustituye articulaciones con landmarks de baja visibilidad.

    Si hay frame anterior, hereda la articulación; si no, la deja (se interpola después).
    """
    # Mapa de articulación -> índice(s) de landmark del que depende.
    dependencies: dict[str, list[int]] = {
        "pelvis": [LANDMARK_INDEX["left_hip"], LANDMARK_INDEX["right_hip"]],
        "chest": [LANDMARK_INDEX["left_shoulder"], LANDMARK_INDEX["right_shoulder"]],
        "neck": [LANDMARK_INDEX["nose"], LANDMARK_INDEX["left_shoulder"]],
        "head": [LANDMARK_INDEX["nose"]],
        "left_shoulder": [LANDMARK_INDEX["left_shoulder"]],
        "left_elbow": [LANDMARK_INDEX["left_elbow"]],
        "left_wrist": [LANDMARK_INDEX["left_wrist"]],
        "right_shoulder": [LANDMARK_INDEX["right_shoulder"]],
        "right_elbow": [LANDMARK_INDEX["right_elbow"]],
        "right_wrist": [LANDMARK_INDEX["right_wrist"]],
        "left_hip": [LANDMARK_INDEX["left_hip"]],
        "left_knee": [LANDMARK_INDEX["left_knee"]],
        "left_ankle": [LANDMARK_INDEX["left_ankle"]],
        "left_foot": [LANDMARK_INDEX["left_foot_index"]],
        "right_hip": [LANDMARK_INDEX["right_hip"]],
        "right_knee": [LANDMARK_INDEX["right_knee"]],
        "right_ankle": [LANDMARK_INDEX["right_ankle"]],
        "right_foot": [LANDMARK_INDEX["right_foot_index"]],
    }
    out = dict(joints)
    for name, indices in dependencies.items():
        if all(_visibility(landmarks, i) >= MIN_VISIBILITY for i in indices):
            continue
        if prev is not None and name in prev:
            out[name] = prev[name]
    return out


def _interpolate(
    joints: dict[str, tuple[float, float, float]],
    prev: dict[str, tuple[float, float, float]] | None,
    nxt: dict[str, tuple[float, float, float]] | None,
) -> dict[str, tuple[float, float, float]]:
    """Interpola articulaciones que siguen vacías usando vecinos temporales."""
    out = dict(joints)
    for name in joints:
        if name in out and (prev is None or name not in prev):
            continue
        # Si ya tiene valor válido, no tocar.
        if out.get(name) is not None and out[name] != (0.0, 0.0, 0.0):
            continue
        if prev is not None and nxt is not None and name in prev and name in nxt:
            a = prev[name]
            b = nxt[name]
            out[name] = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0)
    return out


def _anchor_to_ground(
    joints: dict[str, tuple[float, float, float]],
) -> dict[str, tuple[float, float, float]]:
    """Desplaza verticalmente para que los pies (tobillos) queden en y = 0 (suelo)."""
    ankle_y = (
        joints["left_ankle"][1] + joints["right_ankle"][1]
    ) / 2.0
    offset = -ankle_y
    return {
        name: (x, y + offset, z)
        for name, (x, y, z) in joints.items()
    }


def retarget_pose_clip(
    clip: PoseClip,
    world_height: float = 2.0,
    on_warning: Callable[[str], None] | None = None,
) -> SkeletonClip:
    """Retargeting completo de un pose-clip@1 a un skeleton-clip@1."""
    if world_height <= 0:
        raise ValueError("world_height debe ser > 0")
    aspect = 1.0
    if clip.width and clip.height and clip.height > 0:
        aspect = clip.width / clip.height

    people: list[SkeletonPerson] = []
    for person in clip.people:
        frames: list[SkeletonFrame] = []
        prev_world: dict[str, tuple[float, float, float]] | None = None
        for i, frame in enumerate(person.frames):
            raw = _derive_joints(frame.landmarks)
            fixed = _fix_low_visibility(raw, prev_world, frame.landmarks)
            world = _to_world(fixed, aspect, world_height)
            # Segunda pasada: interpolar con el frame siguiente si sigue habiendo huecos.
            if i + 1 < len(person.frames):
                nxt_raw = _derive_joints(person.frames[i + 1].landmarks)
                nxt_world = _to_world(nxt_raw, aspect, world_height)
                world = _interpolate(world, prev_world, nxt_world)
            world = _anchor_to_ground(world)
            frames.append(
                SkeletonFrame(index=frame.index, time_s=frame.time_s, joints=world)
            )
            prev_world = world
        people.append(SkeletonPerson(id=person.id, frames=frames))

    return SkeletonClip(
        fps=clip.fps,
        people=people,
        world_height=world_height,
        source="retarget",
    )
