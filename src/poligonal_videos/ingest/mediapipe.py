"""Adaptador de MediaPipe Pose (Tasks API y Solutions API) hacia pose-clip@1."""

from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Any

from ..schema import LANDMARK_NAMES, Frame, Landmark, Person, PoseClip

DEFAULT_FPS = 30.0


def _looks_like_frame(item: Any) -> bool:
    if isinstance(item, list):
        return True
    if isinstance(item, dict):
        return any(k in item for k in ("landmarks", "pose_landmarks", "pose_landmarker_result"))
    return False


def _frame_items(data: Any) -> tuple[list[Any], float | None]:
    """Devuelve (lista de frames crudos, fps declarado o None)."""
    if isinstance(data, dict):
        for key in ("frames", "results"):
            if isinstance(data.get(key), list):
                fps = data.get("fps", data.get("frame_rate"))
                return data[key], (float(fps) if fps else None)
        if _looks_like_frame(data):
            fps = data.get("fps")
            return [data], (float(fps) if fps else None)
    elif isinstance(data, list) and data:
        return data, None
    raise ValueError("formato no reconocido: se esperaba una lista de frames o {'frames': [...]}")


def _raw_persons(item: Any) -> tuple[list[Any], str]:
    """Devuelve (lista de personas, variante detectada) para un frame crudo."""
    if isinstance(item, list):
        return [item], "mediapipe-tasks"
    if not isinstance(item, dict):
        raise ValueError(f"frame invalido: {type(item).__name__}")
    if isinstance(item.get("pose_landmarker_result"), dict):
        return _raw_persons(item["pose_landmarker_result"])
    if "landmarks" in item:
        val = item["landmarks"]
        if val and isinstance(val[0], dict):
            return [val], "mediapipe-tasks"
        return list(val), "mediapipe-tasks"
    if "pose_landmarks" in item:
        val = item["pose_landmarks"]
        variant = "mediapipe-solutions"
        if isinstance(val, dict):
            return [val.get("landmark", [])], variant
        if val and isinstance(val[0], list):
            return list(val), "mediapipe-tasks"
        if val and isinstance(val[0], dict):
            if "landmark" in val[0]:
                return [person.get("landmark", []) for person in val], variant
            return [val], variant
        return [val], variant
    raise ValueError("frame sin 'landmarks' ni 'pose_landmarks'")


def _to_landmark(raw: Any) -> Landmark:
    if isinstance(raw, dict):
        raw_presence = raw.get("presence")
        return Landmark(
            x=float(raw["x"]),
            y=float(raw["y"]),
            z=float(raw.get("z", 0.0)),
            visibility=float(raw.get("visibility", 1.0)),
            presence=float(raw_presence) if raw_presence is not None else None,
        )
    if isinstance(raw, (list, tuple)) and len(raw) >= 3:
        return Landmark(
            x=float(raw[0]),
            y=float(raw[1]),
            z=float(raw[2]),
            visibility=float(raw[3]) if len(raw) > 3 else 1.0,
            presence=float(raw[4]) if len(raw) > 4 else None,
        )
    raise ValueError(f"landmark invalido: {raw!r}")


def _to_person(raw_person: Any, where: str) -> list[Landmark]:
    if isinstance(raw_person, dict) and "landmark" in raw_person:
        raw_person = raw_person["landmark"]
    if not isinstance(raw_person, list) or len(raw_person) != len(LANDMARK_NAMES):
        count = len(raw_person) if isinstance(raw_person, list) else type(raw_person).__name__
        raise ValueError(f"{where}: se esperaban {len(LANDMARK_NAMES)} landmarks y hay {count}")
    return [_to_landmark(item) for item in raw_person]


def _fps_from_timestamps(items: list[Any], default: float) -> float:
    stamps = [
        float(item["timestamp_ms"])
        for item in items
        if isinstance(item, dict) and item.get("timestamp_ms") is not None
    ]
    if len(stamps) >= 2:
        deltas = [b - a for a, b in zip(stamps, stamps[1:], strict=False) if b > a]
        if deltas:
            median_ms = statistics.median(deltas)
            if median_ms > 0:
                return round(1000.0 / median_ms, 3)
    return default


class MediaPipePoseLoader:
    """Lee JSON de MediaPipe Pose (Tasks PoseLandmarker o Solutions Pose)."""

    name = "mediapipe-pose"

    def can_load(self, path: Path) -> bool:
        path = Path(path)
        if path.is_dir():
            return any(p.suffix.lower() == ".json" for p in path.iterdir())
        if path.suffix.lower() != ".json":
            return False
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return False
        try:
            items, _ = _frame_items(data)
            if not items:
                return False
            _raw_persons(items[0])
            return True
        except (ValueError, TypeError, KeyError):
            return False

    def load(self, path: Path, max_people: int = 1) -> PoseClip:
        path = Path(path)
        if max_people < 1:
            raise ValueError("max_people debe ser >= 1")
        if path.is_dir():
            return self._load_directory(path, max_people)
        return self._load_file(path, max_people)

    def _load_file(self, path: Path, max_people: int) -> PoseClip:
        data = json.loads(path.read_text(encoding="utf-8"))
        items, declared_fps = _frame_items(data)
        if not items:
            raise ValueError(f"{path}: no contiene frames")
        fps = declared_fps if declared_fps else _fps_from_timestamps(items, DEFAULT_FPS)
        variant: str | None = None
        per_person: list[list[tuple[int, list[Landmark]]]] = []
        for frame_idx, item in enumerate(items):
            persons, detected = _raw_persons(item)
            variant = variant or detected
            parsed = [_to_person(p, f"{path.name} frame {frame_idx}") for p in persons]
            if not parsed:
                continue
            ranked = sorted(
                parsed,
                key=lambda lms: sum(lm.visibility for lm in lms) / len(lms),
                reverse=True,
            )[:max_people]
            for person_idx, landmarks in enumerate(ranked):
                while len(per_person) <= person_idx:
                    per_person.append([])
                per_person[person_idx].append((frame_idx, landmarks))
        if not per_person:
            raise ValueError(f"{path}: ningun frame contiene landmarks")
        people = [
            Person(
                id=f"person-{person_idx}",
                frames=[
                    Frame(index=fi, time_s=round(fi / fps, 6), landmarks=landmarks)
                    for fi, landmarks in frames
                ],
            )
            for person_idx, frames in enumerate(per_person)
        ]
        width = data.get("width") if isinstance(data, dict) else None
        height = data.get("height") if isinstance(data, dict) else None
        return PoseClip(
            fps=fps,
            people=people,
            width=width,
            height=height,
            source=variant or "mediapipe-pose",
        )

    def _load_directory(self, path: Path, max_people: int) -> PoseClip:
        files = sorted(
            p for p in path.iterdir() if p.suffix.lower() == ".json" and self.can_load(p)
        )
        if not files:
            raise ValueError(f"{path}: no hay archivos JSON de pose")
        clips = [self._load_file(p, max_people) for p in files]
        fps = clips[0].fps
        for clip in clips[1:]:
            if abs(clip.fps - fps) > 1e-3:
                raise ValueError(f"{path}: fps distintos entre archivos ({clip.fps} vs {fps})")
        n_people = min(len(clip.people) for clip in clips)
        people: list[Person] = []
        for person_idx in range(n_people):
            frames: list[Frame] = []
            for clip in clips:
                for frame in clip.people[person_idx].frames:
                    idx = len(frames)
                    frames.append(
                        Frame(index=idx, time_s=round(idx / fps, 6), landmarks=frame.landmarks)
                    )
            people.append(Person(id=f"person-{person_idx}", frames=frames))
        first = clips[0]
        return PoseClip(
            fps=fps, people=people, width=first.width, height=first.height, source=first.source
        )
