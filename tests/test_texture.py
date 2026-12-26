"""Pruebas del atlas de textura `style@1` (F1.5)."""

from __future__ import annotations

import numpy as np

from poligonal_videos.texture import (
    ATLAS_SIZE,
    _write_png,
    generate_atlas,
    material_cells,
    pack_uv,
    save_atlas,
)

MATERIALS = {
    "skin": "#ad7650",
    "fabric": "#11747f",
    "accent": "#e8a21e",
    "feathers": "#3b1458",
    "yoke": "#8a5634",
    "skull_mask": "#e8e2d4",
    "hair": "#1c1c1c",
}


def test_material_cells_non_overlapping_and_cover() -> None:
    cells = material_cells(list(MATERIALS))
    assert set(cells) == set(MATERIALS)
    for _name, (u0, v0, u1, v1) in cells.items():
        assert 0.0 <= u0 < u1 <= 1.0
        assert 0.0 <= v0 < v1 <= 1.0
    # Sin solapamiento: cada celda es única.
    rects = list(cells.values())
    assert len(set(rects)) == len(rects)


def test_pack_uv_stays_in_cell() -> None:
    cell = (0.0, 0.5, 0.5, 1.0)
    for u, v in [(0.0, 0.0), (1.0, 1.0), (0.3, 0.7)]:
        pu, pv = pack_uv(cell, u, v)
        assert 0.0 <= pu <= 0.5
        assert 0.5 <= pv <= 1.0


def test_atlas_size_and_rgba() -> None:
    img = generate_atlas(MATERIALS)
    assert img.shape == (ATLAS_SIZE, ATLAS_SIZE, 4)
    assert img.dtype == np.uint8
    # Todo opaco.
    assert (img[..., 3] == 255).all()


def test_atlas_deterministic() -> None:
    a = generate_atlas(MATERIALS, seed=7)
    b = generate_atlas(MATERIALS, seed=7)
    assert np.array_equal(a, b)
    c = generate_atlas(MATERIALS, seed=8)
    assert not np.array_equal(a, c)


def test_png_roundtrip_via_save(tmp_path) -> None:
    path = tmp_path / "atlas.png"
    nbytes = save_atlas(MATERIALS, path, seed=3)
    assert nbytes > 0
    assert path.read_bytes().startswith(b"\x89PNG")
    # El PNG codifica exactamente lo que genera generate_atlas.
    assert _write_png(generate_atlas(MATERIALS, seed=3)) == path.read_bytes()
