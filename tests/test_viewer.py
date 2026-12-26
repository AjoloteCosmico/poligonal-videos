"""Pruebas del visor de personajes (sin Playwright).

Verifica que la pose neutral del visor 360° mantiene las 18 articulaciones del
rig canónico (schema.RIG_JOINTS), evitando deriva entre el JS del visor y Python.
"""

from __future__ import annotations

import re
from pathlib import Path

from poligonal_videos.schema import RIG_JOINTS

REPO_ROOT = Path(__file__).resolve().parents[1]
NEUTRAL_POSE_JS = REPO_ROOT / "viewer" / "src" / "neutral-pose.js"


def _neutral_pose_joints() -> set[str]:
    text = NEUTRAL_POSE_JS.read_text(encoding="utf-8")
    # Claves del literal del objeto: `  nombre: [x, y, z],`.
    keys = re.findall(r"^\s{2}([a-z_]+):\s*\[", text, flags=re.MULTILINE)
    return set(keys)


def test_neutral_pose_matches_rig() -> None:
    assert _neutral_pose_joints() == set(RIG_JOINTS)


def test_neutral_pose_has_three_components_per_joint() -> None:
    text = NEUTRAL_POSE_JS.read_text(encoding="utf-8")
    values = re.findall(r"^\s{2}[a-z_]+:\s*(\[[^\]]+\])", text, flags=re.MULTILINE)
    assert len(values) == len(RIG_JOINTS)
    for raw in values:
        coords = [float(x) for x in re.findall(r"-?\d+\.?\d*", raw)]
        assert len(coords) == 3
