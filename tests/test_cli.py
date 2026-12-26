"""Pruebas del CLI (subcomandos ingest, retarget, pipeline)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from poligonal_videos.cli import main


def _tasks_json(n_frames: int = 3) -> str:
    frames = []
    for _ in range(n_frames):
        lms = [{"x": 0.5, "y": 0.5, "z": 0.0, "visibility": 1.0} for _ in range(33)]
        frames.append({"landmarks": lms})
    return json.dumps({"fps": 30.0, "frames": frames})


def test_cli_ingest(tmp_path: Path, capsys):
    src = tmp_path / "in.json"
    src.write_text(_tasks_json(), encoding="utf-8")
    out = tmp_path / "clip.json"
    rc = main(["ingest", str(src), "-o", str(out)])
    assert rc == 0
    assert out.exists()
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["schema"] == "poligonal-videos/pose-clip@1"


def test_cli_retarget(tmp_path: Path):
    src = tmp_path / "in.json"
    src.write_text(_tasks_json(), encoding="utf-8")
    clip = tmp_path / "clip.json"
    main(["ingest", str(src), "-o", str(clip)])
    out = tmp_path / "skeleton.json"
    rc = main(["retarget", str(clip), "-o", str(out)])
    assert rc == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["schema"] == "poligonal-videos/skeleton-clip@1"


def test_cli_pipeline(tmp_path: Path):
    src = tmp_path / "in.json"
    src.write_text(_tasks_json(), encoding="utf-8")
    out = tmp_path / "skeleton.json"
    rc = main(["pipeline", str(src), "-o", str(out)])
    assert rc == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["schema"] == "poligonal-videos/skeleton-clip@1"


def test_cli_missing_input(tmp_path: Path):
    rc = main(["ingest", str(tmp_path / "nope.json"), "-o", str(tmp_path / "o.json")])
    assert rc == 1


def test_cli_render_missing_deps(tmp_path: Path, monkeypatch):
    # Simula la ausencia de las dependencias de render para que la prueba sea
    # independiente del entorno (F0.4): render debe salir con código 2.
    monkeypatch.setitem(sys.modules, "playwright", None)
    monkeypatch.setitem(sys.modules, "imageio_ffmpeg", None)
    clip = tmp_path / "s.json"
    clip.write_text("{}", encoding="utf-8")
    rc = main(["render", str(clip), "-o", str(tmp_path / "v.mp4")])
    assert rc == 2
