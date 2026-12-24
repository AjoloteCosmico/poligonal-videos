from __future__ import annotations

from pathlib import Path

from ..schema import PoseClip
from .base import PoseLoader
from .mediapipe import MediaPipePoseLoader

_LOADERS: tuple[PoseLoader, ...] = (MediaPipePoseLoader(),)

_FORMAT_ALIASES: dict[str, str | None] = {
    "auto": None,
    "mediapipe": "mediapipe-pose",
    "mediapipe-pose": "mediapipe-pose",
    "mediapipe-tasks": "mediapipe-pose",
    "mediapipe-solutions": "mediapipe-pose",
}


def load_pose_clip(path: str | Path, fmt: str = "auto", max_people: int = 1) -> PoseClip:
    """Carga un archivo o carpeta de landmarks y devuelve un pose-clip@1."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"no existe la entrada: {path}")
    if fmt not in _FORMAT_ALIASES:
        raise ValueError(f"formato desconocido: {fmt!r} (usa: {', '.join(_FORMAT_ALIASES)})")
    wanted = _FORMAT_ALIASES[fmt]
    for loader in _LOADERS:
        if wanted and loader.name != wanted:
            continue
        if loader.can_load(path):
            return loader.load(path, max_people=max_people)
    raise ValueError(
        f"formato no reconocido en {path}: se esperaba salida de MediaPipe Pose (Tasks o Solutions)"
    )
