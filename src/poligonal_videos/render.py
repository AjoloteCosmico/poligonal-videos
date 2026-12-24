"""Render headless a MP4 (Fase 2/3).

Este módulo es un *stub* de la Fase 0: la interfaz pública existe para que el CLI y las
pruebas tengan una referencia estable, pero la implementación real (Playwright + ffmpeg)
se completa en las Fases 2 y 3.
"""

from __future__ import annotations

from .schema import SkeletonClip


class RenderNotImplemented(NotImplementedError):
    """El render headless aún no está implementado (Fase 2/3)."""


def render_skeleton_clip(
    clip: SkeletonClip,
    output: str,
    fps: float = 30.0,
    width: int = 1280,
    height: int = 720,
    duration: float = 0.0,
) -> None:
    """Renderiza un skeleton-clip@1 a un video MP4.

    No implementado en la Fase 0; ver docs/PLAN.md (Fases 2 y 3).
    """
    raise RenderNotImplemented(
        "El render headless se implementa en la Fase 2/3. "
        "Instala el extra [render] y usa un visor para previsualizar."
    )


def render_demo(output: str) -> None:
    """Genera un clip sintético de demostración como MP4.

    No implementado en la Fase 0.
    """
    raise RenderNotImplemented("El comando demo se implementa en la Fase 2/3.")
