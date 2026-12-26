"""Pruebas del generador de demostración y del render (sin Playwright)."""

from __future__ import annotations

import pytest

from poligonal_videos.demo import build_demo_clip
from poligonal_videos.schema import RIG_JOINTS, SkeletonClip


def test_demo_clip_structure() -> None:
    clip = build_demo_clip(fps=30.0, duration_s=2.0)
    assert isinstance(clip, SkeletonClip)
    assert clip.source == "demo"
    assert clip.fps == 30.0
    assert len(clip.people) == 1
    frames = clip.people[0].frames
    assert len(frames) == 60  # 2 s a 30 fps
    for frame in frames:
        assert set(frame.joints) == set(RIG_JOINTS)
        for name in RIG_JOINTS:
            x, y, z = frame.joints[name]
            assert isinstance(x, float) and isinstance(y, float) and isinstance(z, float)


def test_demo_clip_is_animated() -> None:
    """El brazo derecho debe moverse: la muñeca cambia entre el pico y el valle de la onda.

    `wave` tiene período 3 s: pico en t≈0.75 s (frame 22) y valle en t≈2.25 s (frame 67).
    """
    clip = build_demo_clip(fps=30.0, duration_s=3.0)
    frames = clip.people[0].frames
    peak = frames[22].joints["right_wrist"]
    trough = frames[67].joints["right_wrist"]
    assert peak[0] > trough[0]


def test_demo_clip_deterministic() -> None:
    a = build_demo_clip(fps=30.0, duration_s=2.0).to_dict()
    b = build_demo_clip(fps=30.0, duration_s=2.0).to_dict()
    assert a == b


def test_demo_clip_invalid_args() -> None:
    with pytest.raises(ValueError):
        build_demo_clip(fps=0.0)
    with pytest.raises(ValueError):
        build_demo_clip(duration_s=0.0)
