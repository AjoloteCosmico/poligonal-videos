from __future__ import annotations

from pathlib import Path
from typing import Protocol

from ..schema import PoseClip


class PoseLoader(Protocol):
    """Interfaz de un adaptador de formato externo hacia pose-clip@1."""

    name: str

    def can_load(self, path: Path) -> bool: ...

    def load(self, path: Path, max_people: int = 1) -> PoseClip: ...
