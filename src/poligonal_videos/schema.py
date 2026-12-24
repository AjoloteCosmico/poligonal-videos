"""Esquemas canonicos (pose-clip@1 y skeleton-clip@1) y utilidades de E/S."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

POSE_CLIP_SCHEMA = "poligonal-videos/pose-clip@1"
SKELETON_CLIP_SCHEMA = "poligonal-videos/skeleton-clip@1"

# Orden oficial de los 33 landmarks de MediaPipe Pose (BlazePose).
LANDMARK_NAMES: tuple[str, ...] = (
    "nose",
    "left_eye_inner",
    "left_eye",
    "left_eye_outer",
    "right_eye_inner",
    "right_eye",
    "right_eye_outer",
    "left_ear",
    "right_ear",
    "mouth_left",
    "mouth_right",
    "left_shoulder",
    "right_shoulder",
    "left_elbow",
    "right_elbow",
    "left_wrist",
    "right_wrist",
    "left_pinky",
    "right_pinky",
    "left_index",
    "right_index",
    "left_thumb",
    "right_thumb",
    "left_hip",
    "right_hip",
    "left_knee",
    "right_knee",
    "left_ankle",
    "right_ankle",
    "left_heel",
    "right_heel",
    "left_foot_index",
    "right_foot_index",
)
LANDMARK_INDEX: dict[str, int] = {name: i for i, name in enumerate(LANDMARK_NAMES)}

# Rig simplificado del titere low-poly: 18 articulaciones, 17 huesos.
RIG_JOINTS: tuple[str, ...] = (
    "pelvis",
    "chest",
    "neck",
    "head",
    "left_shoulder",
    "left_elbow",
    "left_wrist",
    "right_shoulder",
    "right_elbow",
    "right_wrist",
    "left_hip",
    "left_knee",
    "left_ankle",
    "left_foot",
    "right_hip",
    "right_knee",
    "right_ankle",
    "right_foot",
)

BONES: tuple[tuple[str, str], ...] = (
    ("pelvis", "chest"),
    ("chest", "neck"),
    ("neck", "head"),
    ("chest", "left_shoulder"),
    ("left_shoulder", "left_elbow"),
    ("left_elbow", "left_wrist"),
    ("chest", "right_shoulder"),
    ("right_shoulder", "right_elbow"),
    ("right_elbow", "right_wrist"),
    ("pelvis", "left_hip"),
    ("left_hip", "left_knee"),
    ("left_knee", "left_ankle"),
    ("left_ankle", "left_foot"),
    ("pelvis", "right_hip"),
    ("right_hip", "right_knee"),
    ("right_knee", "right_ankle"),
    ("right_ankle", "right_foot"),
)


@dataclass
class Landmark:
    """Un landmark en coordenadas normalizadas de imagen (como MediaPipe)."""

    x: float
    y: float
    z: float = 0.0
    visibility: float = 1.0
    presence: float | None = None


@dataclass
class Frame:
    index: int
    time_s: float
    landmarks: list[Landmark]


@dataclass
class Person:
    id: str
    frames: list[Frame]


@dataclass
class PoseClip:
    fps: float
    people: list[Person]
    width: int | None = None
    height: int | None = None
    source: str = "unknown"
    schema: str = POSE_CLIP_SCHEMA

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "source": self.source,
            "fps": self.fps,
            "width": self.width,
            "height": self.height,
            "people": [
                {
                    "id": person.id,
                    "frames": [
                        {
                            "index": frame.index,
                            "time_s": round(frame.time_s, 6),
                            "landmarks": [
                                _landmark_to_dict(i, lm) for i, lm in enumerate(frame.landmarks)
                            ],
                        }
                        for frame in person.frames
                    ],
                }
                for person in self.people
            ],
        }

    @classmethod
    def from_dict(cls, data: Any) -> PoseClip:
        if not isinstance(data, dict):
            raise ValueError("pose-clip invalido: se esperaba un objeto JSON")
        schema = data.get("schema", POSE_CLIP_SCHEMA)
        if schema != POSE_CLIP_SCHEMA:
            raise ValueError(f"schema no soportado: {schema!r} (se esperaba {POSE_CLIP_SCHEMA!r})")
        fps = float(data.get("fps", 0.0))
        if fps <= 0:
            raise ValueError("pose-clip invalido: fps debe ser > 0")
        people: list[Person] = []
        for pi, raw_person in enumerate(data.get("people", [])):
            frames: list[Frame] = []
            for fi, raw_frame in enumerate(raw_person.get("frames", [])):
                where = f"persona {pi} frame {fi}"
                landmarks = _parse_landmarks(raw_frame.get("landmarks"), where)
                frames.append(
                    Frame(
                        index=int(raw_frame.get("index", fi)),
                        time_s=float(raw_frame.get("time_s", 0.0)),
                        landmarks=landmarks,
                    )
                )
            people.append(Person(id=str(raw_person.get("id", f"person-{pi}")), frames=frames))
        if not people or not any(p.frames for p in people):
            raise ValueError("pose-clip invalido: no contiene frames")
        return cls(
            fps=fps,
            people=people,
            width=data.get("width"),
            height=data.get("height"),
            source=str(data.get("source", "unknown")),
        )


@dataclass
class SkeletonFrame:
    index: int
    time_s: float
    joints: dict[str, tuple[float, float, float]]


@dataclass
class SkeletonPerson:
    id: str
    frames: list[SkeletonFrame]


@dataclass
class SkeletonClip:
    fps: float
    people: list[SkeletonPerson]
    world_height: float = 2.0
    source: str = "unknown"
    schema: str = SKELETON_CLIP_SCHEMA
    rig: dict[str, list[Any]] = field(
        default_factory=lambda: {
            "joints": list(RIG_JOINTS),
            "bones": [list(bone) for bone in BONES],
        }
    )

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "source": self.source,
            "fps": self.fps,
            "world_height": self.world_height,
            "rig": {"joints": list(RIG_JOINTS), "bones": [list(b) for b in BONES]},
            "people": [
                {
                    "id": person.id,
                    "frames": [
                        {
                            "index": frame.index,
                            "time_s": round(frame.time_s, 6),
                            "joints": {
                                name: [round(v, 4) for v in frame.joints[name]]
                                for name in RIG_JOINTS
                            },
                        }
                        for frame in person.frames
                    ],
                }
                for person in self.people
            ],
        }

    @classmethod
    def from_dict(cls, data: Any) -> SkeletonClip:
        if not isinstance(data, dict):
            raise ValueError("skeleton-clip invalido: se esperaba un objeto JSON")
        schema = data.get("schema", SKELETON_CLIP_SCHEMA)
        if schema != SKELETON_CLIP_SCHEMA:
            raise ValueError(
                f"schema no soportado: {schema!r} (se esperaba {SKELETON_CLIP_SCHEMA!r})"
            )
        fps = float(data.get("fps", 0.0))
        if fps <= 0:
            raise ValueError("skeleton-clip invalido: fps debe ser > 0")
        people: list[SkeletonPerson] = []
        for pi, raw_person in enumerate(data.get("people", [])):
            frames: list[SkeletonFrame] = []
            for fi, raw_frame in enumerate(raw_person.get("frames", [])):
                where = f"persona {pi} frame {fi}"
                raw_joints = raw_frame.get("joints")
                if not isinstance(raw_joints, dict):
                    raise ValueError(f"{where}: falta el objeto 'joints'")
                joints: dict[str, tuple[float, float, float]] = {}
                for name in RIG_JOINTS:
                    value = raw_joints.get(name)
                    if not isinstance(value, (list, tuple)) or len(value) != 3:
                        raise ValueError(
                            f"{where}: articulacion {name!r} invalida (se esperaba [x,y,z])"
                        )
                    joints[name] = (float(value[0]), float(value[1]), float(value[2]))
                frames.append(
                    SkeletonFrame(
                        index=int(raw_frame.get("index", fi)),
                        time_s=float(raw_frame.get("time_s", 0.0)),
                        joints=joints,
                    )
                )
            people.append(
                SkeletonPerson(id=str(raw_person.get("id", f"person-{pi}")), frames=frames)
            )
        if not people or not any(p.frames for p in people):
            raise ValueError("skeleton-clip invalido: no contiene frames")
        return cls(
            fps=fps,
            people=people,
            world_height=float(data.get("world_height", 2.0)),
            source=str(data.get("source", "unknown")),
        )


def _landmark_to_dict(index: int, lm: Landmark) -> dict[str, Any]:
    out: dict[str, Any] = {
        "name": LANDMARK_NAMES[index],
        "x": round(lm.x, 6),
        "y": round(lm.y, 6),
        "z": round(lm.z, 6),
        "visibility": round(lm.visibility, 4),
    }
    if lm.presence is not None:
        out["presence"] = round(lm.presence, 4)
    return out


def _landmark_from_dict(item: dict[str, Any]) -> Landmark:
    raw_presence = item.get("presence")
    return Landmark(
        x=float(item["x"]),
        y=float(item["y"]),
        z=float(item.get("z", 0.0)),
        visibility=float(item.get("visibility", 1.0)),
        presence=float(raw_presence) if raw_presence is not None else None,
    )


def _parse_landmarks(raw: Any, where: str) -> list[Landmark]:
    if not isinstance(raw, list) or len(raw) != len(LANDMARK_NAMES):
        raise ValueError(f"{where}: se esperaban {len(LANDMARK_NAMES)} landmarks")
    by_name = all(isinstance(item, dict) and "name" in item for item in raw)
    out: list[Landmark | None] = [None] * len(LANDMARK_NAMES)
    for pos, item in enumerate(raw):
        if by_name:
            name = item["name"]
            if name not in LANDMARK_INDEX:
                raise ValueError(f"{where}: landmark desconocido {name!r}")
            target = LANDMARK_INDEX[name]
        else:
            target = pos
        out[target] = _landmark_from_dict(item)
    if any(lm is None for lm in out):
        raise ValueError(f"{where}: faltan landmarks")
    return [lm for lm in out if lm is not None]


def write_json(data: dict[str, Any], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def read_json(path: str | Path) -> Any:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"no existe: {path}")
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)
