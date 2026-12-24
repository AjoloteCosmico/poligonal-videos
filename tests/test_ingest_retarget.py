"""Pruebas del adaptador de ingesta (MediaPipe Tasks/Solutions) y del retarget."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from poligonal_videos.ingest.registry import load_pose_clip
from poligonal_videos.skeleton import retarget_pose_clip


def _tasks_json(fps: float = 30.0, n_frames: int = 3) -> str:
    frames = []
    for _ in range(n_frames):
        lms = [{"x": 0.5, "y": 0.5, "z": 0.0, "visibility": 1.0} for _ in range(33)]
        frames.append({"landmarks": lms})
    return json.dumps({"fps": fps, "frames": frames})


def _solutions_json(n_frames: int = 3) -> str:
    frames = []
    for _ in range(n_frames):
        lms = [{"x": 0.5, "y": 0.5, "z": 0.0, "visibility": 1.0} for _ in range(33)]
        frames.append({"pose_landmarks": [{"landmark": lms}]})
    return json.dumps({"fps": 30, "frames": frames})


def test_load_tasks(tmp_path: Path):
    p = tmp_path / "tasks.json"
    p.write_text(_tasks_json(), encoding="utf-8")
    clip = load_pose_clip(p)
    assert clip.fps == 30.0
    assert len(clip.people) == 1
    assert len(clip.people[0].frames) == 3


def test_load_solutions(tmp_path: Path):
    p = tmp_path / "solutions.json"
    p.write_text(_solutions_json(), encoding="utf-8")
    clip = load_pose_clip(p, fmt="mediapipe-solutions")
    assert len(clip.people[0].frames) == 3


def test_load_directory(tmp_path: Path):
    (tmp_path / "a.json").write_text(_tasks_json(n_frames=2), encoding="utf-8")
    (tmp_path / "b.json").write_text(_tasks_json(n_frames=2), encoding="utf-8")
    clip = load_pose_clip(tmp_path)
    # 4 frames concatenados
    assert len(clip.people[0].frames) == 4


def test_load_missing_file(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_pose_clip(tmp_path / "nope.json")


def test_load_bad_format(tmp_path: Path):
    p = tmp_path / "x.json"
    p.write_text('{"foo": 1}', encoding="utf-8")
    with pytest.raises(ValueError):
        load_pose_clip(p)


def test_retarget_anchors_feet_to_ground(tmp_path: Path):
    p = tmp_path / "tasks.json"
    p.write_text(_tasks_json(n_frames=2), encoding="utf-8")
    clip = load_pose_clip(p)
    skeleton = retarget_pose_clip(clip, world_height=2.0)
    joints = skeleton.people[0].frames[0].joints
    assert set(joints.keys()) == {
        "pelvis", "chest", "neck", "head",
        "left_shoulder", "left_elbow", "left_wrist",
        "right_shoulder", "right_elbow", "right_wrist",
        "left_hip", "left_knee", "left_ankle", "left_foot",
        "right_hip", "right_knee", "right_ankle", "right_foot",
    }
    # Con landmarks todos en y=0.5, el anclaje lleva los tobillos a y≈0.
    assert joints["left_ankle"][1] == pytest.approx(0.0, abs=1e-6)
    assert joints["right_ankle"][1] == pytest.approx(0.0, abs=1e-6)


def test_retarget_rejects_bad_height(tmp_path: Path):
    p = tmp_path / "tasks.json"
    p.write_text(_tasks_json(), encoding="utf-8")
    clip = load_pose_clip(p)
    with pytest.raises(ValueError):
        retarget_pose_clip(clip, world_height=0.0)
