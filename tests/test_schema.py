"""Pruebas de esquemas canónicos (pose-clip@1 y skeleton-clip@1)."""

from __future__ import annotations

import pytest

from poligonal_videos.schema import (
    LANDMARK_NAMES,
    POSE_CLIP_SCHEMA,
    RIG_JOINTS,
    SKELETON_CLIP_SCHEMA,
    PoseClip,
    SkeletonClip,
    read_json,
    write_json,
)


def _pose_dict() -> dict:
    lm = [{"name": n, "x": 0.5, "y": 0.5, "z": 0.0, "visibility": 1.0} for n in LANDMARK_NAMES]
    return {
        "schema": POSE_CLIP_SCHEMA,
        "source": "test",
        "fps": 30.0,
        "width": 1280,
        "height": 720,
        "people": [{"id": "p0", "frames": [{"index": 0, "time_s": 0.0, "landmarks": lm}]}],
    }


def _skeleton_dict() -> dict:
    joints = {name: [0.0, 0.0, 0.0] for name in RIG_JOINTS}
    return {
        "schema": SKELETON_CLIP_SCHEMA,
        "source": "test",
        "fps": 30.0,
        "world_height": 2.0,
        "people": [{"id": "p0", "frames": [{"index": 0, "time_s": 0.0, "joints": joints}]}],
    }


def test_pose_clip_roundtrip():
    clip = PoseClip.from_dict(_pose_dict())
    assert clip.fps == 30.0
    assert len(clip.people) == 1
    assert len(clip.people[0].frames[0].landmarks) == 33
    again = PoseClip.from_dict(clip.to_dict())
    assert again.people[0].frames[0].landmarks[0].x == 0.5


def test_pose_clip_rejects_wrong_schema():
    data = _pose_dict()
    data["schema"] = "poligonal-videos/other@9"
    with pytest.raises(ValueError):
        PoseClip.from_dict(data)


def test_pose_clip_rejects_bad_fps():
    data = _pose_dict()
    data["fps"] = 0.0
    with pytest.raises(ValueError):
        PoseClip.from_dict(data)


def test_skeleton_clip_roundtrip():
    clip = SkeletonClip.from_dict(_skeleton_dict())
    assert set(clip.rig["joints"]) == set(RIG_JOINTS)
    assert clip.world_height == 2.0
    again = SkeletonClip.from_dict(clip.to_dict())
    assert again.people[0].frames[0].joints["head"] == (0.0, 0.0, 0.0)


def test_skeleton_clip_rejects_missing_joint():
    data = _skeleton_dict()
    del data["people"][0]["frames"][0]["joints"]["head"]
    with pytest.raises(ValueError):
        SkeletonClip.from_dict(data)


def test_skeleton_clip_rejects_bad_joint_value():
    data = _skeleton_dict()
    data["people"][0]["frames"][0]["joints"]["head"] = [0.0, 0.0]
    with pytest.raises(ValueError):
        SkeletonClip.from_dict(data)


def test_write_read_json(tmp_path):
    data = _pose_dict()
    path = write_json(data, tmp_path / "clip.json")
    assert path.exists()
    assert read_json(path)["schema"] == POSE_CLIP_SCHEMA
