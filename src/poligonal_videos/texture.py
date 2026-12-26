"""Atlas de textura `style@1`: 256×256, paleta plana con sombreado pintado.

Genera de forma determinista un atlas PNG de 256×256 donde cada material del
personaje ocupa una celda independiente (piezas intercambiables: recolorar una
pieza = repintar su celda). El sombreado es "pintado a mano" (IDENTIDAD_VISUAL §4):
degradado de oclusión hacia la base de la celda, grano leve y contorno oscuro.

Se escribe PNG con la librería estándar (zlib + struct), sin dependencias de imagen.
El empaquetado de UVs (celdas) se comparte con `generator.py` para que malla y
textura coincidan.
"""

from __future__ import annotations

import math
import struct
import zlib
from typing import Any

import numpy as np

ATLAS_SIZE = 256


def material_cells(materials: list[str]) -> dict[str, tuple[float, float, float, float]]:
    """Asigna a cada material una celda rectangular del atlas (UV en [0,1]).

    Devuelve `{nombre: (u0, v0, u1, v1)}` con `v` creciente hacia arriba (origen
    abajo, como en las UVs de Blender).
    """
    n = max(1, len(materials))
    cols = math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)
    cells: dict[str, tuple[float, float, float, float]] = {}
    for i, name in enumerate(materials):
        r, c = divmod(i, cols)
        u0 = c / cols
        u1 = (c + 1) / cols
        v0 = 1.0 - (r + 1) / rows
        v1 = 1.0 - r / rows
        cells[name] = (u0, v0, u1, v1)
    return cells


def pack_uv(
    cell: tuple[float, float, float, float], u: float, v: float
) -> tuple[float, float]:
    """Mapea una UV paramétrica (0..1) dentro de la celda del material."""
    u0, v0, u1, v1 = cell
    return (u0 + u * (u1 - u0), v0 + v * (v1 - v0))


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def generate_atlas(
    materials: dict[str, str],
    size: int = ATLAS_SIZE,
    seed: int = 0,
) -> np.ndarray:
    """Devuelve un array RGBA (H, W, 4) uint8 con el atlas pintado por celda."""
    rng = np.random.default_rng(seed)
    order = list(materials.keys())
    cells = material_cells(order)

    img = np.zeros((size, size, 4), dtype=np.uint8)
    # Fondo neutro (no debería verse: las UVs cubren toda la celda).
    img[..., 3] = 255

    for name, cell in cells.items():
        base = _hex_to_rgb(materials[name])
        u0, v0, u1, v1 = cell
        # Píxeles de la celda (v de imagen crece hacia abajo; invertimos).
        x0 = int(round(u0 * size))
        x1 = int(round(u1 * size))
        y1 = size - int(round(v0 * size))  # fila superior (v alto)
        y0 = size - int(round(v1 * size))  # fila inferior (v bajo)
        x0 = max(0, x0)
        x1 = min(size, x1)
        y0 = max(0, y0)
        y1 = min(size, y1)
        h = y1 - y0
        w = x1 - x0
        if h <= 0 or w <= 0:
            continue

        # Columna vertical: de claro (arriba) a oscuro (abajo), oclusión pintada.
        t = np.linspace(0.0, 1.0, h)[:, None]  # 0 arriba, 1 abajo
        shade = 1.0 - 0.28 * t  # oscurece hacia la base
        # Grano leve "pintado a mano".
        noise = rng.normal(0.0, 0.02, size=(h, w, 3))
        rgb = np.array(base, dtype=np.float32)[None, None, :] * shade[..., None]
        rgb = np.clip(rgb + noise * 255.0, 0.0, 255.0)

        region = np.empty((h, w, 4), dtype=np.uint8)
        region[..., :3] = rgb.astype(np.uint8)
        region[..., 3] = 255

        # Contorno oscuro de 2 px (trazo "dibujado").
        border = np.zeros((h, w), dtype=bool)
        border[0:2, :] = True
        border[-2:, :] = True
        border[:, 0:2] = True
        border[:, -2:] = True
        region[border, :3] = (region[border, :3].astype(np.uint16) * 0.55).astype(np.uint8)

        img[y0:y1, x0:x1] = region

    return img


def _write_png(pixels: np.ndarray) -> bytes:
    """Codifica un array (H, W, 4) uint8 RGBA a PNG (sin dependencias)."""
    h, w, _ = pixels.shape
    raw = b"".join(b"\x00" + pixels[y].tobytes() for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, 6))
        + chunk(b"IEND", b"")
    )


def save_atlas(materials: dict[str, str], path: Any, seed: int = 0) -> int:
    """Escribe el atlas PNG y devuelve el tamaño en bytes."""
    from pathlib import Path

    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    img = generate_atlas(materials, seed=seed)
    data = _write_png(img)
    p.write_bytes(data)
    return len(data)
