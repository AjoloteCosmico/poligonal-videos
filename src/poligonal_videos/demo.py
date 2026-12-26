"""Generador de clips sintéticos de demostración (skeleton-clip@1).

Produce un clip determinista y autocontenido para probar el pipeline y el render
sin depender de captura real. No usa aleatoriedad: el movimiento es una función
suave del tiempo.
"""

from __future__ import annotations

import math

from .schema import SkeletonClip, SkeletonFrame, SkeletonPerson

# Proporciones del títere de demostración (metros, Y arriba, pies en y=0).
_HEAD_Y = 1.70
_NECK_Y = 1.55
_CHEST_Y = 1.35
_PELVIS_Y = 0.95
_HIP_Y = 0.95
_KNEE_Y = 0.48
_ANKLE_Y = 0.06
_FOOT_Y = 0.0


def _demo_pose(t: float) -> dict[str, tuple[float, float, float]]:
    """Pose del títere en el instante `t` (segundos).

    El brazo derecho saluda subiendo y bajando; el cuerpo respira con un
    desplazamiento vertical sutil. Todo es determinista.
    """
    wave = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 3.0)  # 0..1, período 3 s
    bob = 0.03 * math.sin(2.0 * math.pi * t / 3.0)  # respiración

    # Brazo derecho: codo y muñeca suben por el costado con `wave`.
    r_shoulder = (0.28, _CHEST_Y + 0.03, 0.0)
    r_elbow = (0.28 + 0.38 * wave, _CHEST_Y - 0.32 + 0.30 * wave, 0.0)
    r_wrist = (0.28 + 0.60 * wave, _CHEST_Y - 0.60 + 0.95 * wave, 0.0)

    # Brazo izquierdo cuelga quieto, con un ligero balanceo opuesto.
    l_shoulder = (-0.28, _CHEST_Y + 0.03, 0.0)
    l_elbow = (-0.42, _CHEST_Y - 0.32, 0.0)
    l_wrist = (-0.46, _CHEST_Y - 0.60, 0.0)

    return {
        "pelvis": (0.0, _PELVIS_Y + bob, 0.0),
        "chest": (0.0, _CHEST_Y + bob, 0.0),
        "neck": (0.0, _NECK_Y + bob, 0.0),
        "head": (0.0, _HEAD_Y + bob, 0.0),
        "left_shoulder": l_shoulder,
        "left_elbow": l_elbow,
        "left_wrist": l_wrist,
        "right_shoulder": r_shoulder,
        "right_elbow": r_elbow,
        "right_wrist": r_wrist,
        "left_hip": (-0.12, _HIP_Y + bob, 0.0),
        "left_knee": (-0.13, _KNEE_Y + bob, 0.0),
        "left_ankle": (-0.14, _ANKLE_Y, 0.0),
        "left_foot": (-0.14, _FOOT_Y, 0.12),
        "right_hip": (0.12, _HIP_Y + bob, 0.0),
        "right_knee": (0.13, _KNEE_Y + bob, 0.0),
        "right_ankle": (0.14, _ANKLE_Y, 0.0),
        "right_foot": (0.14, _FOOT_Y, 0.12),
    }


def build_demo_clip(
    fps: float = 30.0,
    duration_s: float = 6.0,
    world_height: float = 1.75,
) -> SkeletonClip:
    """Construye un clip de demostración determinista.

    Parámetros:
        fps: cuadros por segundo de salida.
        duration_s: duración en segundos (se redondea al cuadro más cercano).
        world_height: altura de mundo (escala) declarada en el clip.
    """
    if fps <= 0:
        raise ValueError("fps debe ser > 0")
    if duration_s <= 0:
        raise ValueError("duration_s debe ser > 0")
    n = max(2, int(round(fps * duration_s)))
    frames = [
        SkeletonFrame(index=i, time_s=round(i / fps, 6), joints=_demo_pose(i / fps))
        for i in range(n)
    ]
    return SkeletonClip(
        fps=fps,
        people=[SkeletonPerson(id="demo", frames=frames)],
        world_height=world_height,
        source="demo",
    )
