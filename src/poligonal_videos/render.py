"""Render headless a MP4 con Playwright + FFmpeg.

Abre el visor three.js (`viewer/index.html`) en Chromium headless, avanza el clip
cuadro a cuadro mediante la API determinista `window.__pv` y captura un PNG por
cuadro. Los PNG se codifican a H.264 con FFmpeg (provisto por `imageio-ffmpeg`).
"""

from __future__ import annotations

import base64
import http.server
import json
import shutil
import subprocess
import tempfile
import threading
from functools import partial
from pathlib import Path

from .schema import SkeletonClip

# Raíz del repositorio, donde viven viewer/, vendor/ y examples/.
_REPO_ROOT = Path(__file__).resolve().parents[2]

_CLIP_ROUTE = "/__render_clip__.json"


class _RepoServer:
    """Sirve la raíz del repositorio en un puerto efímero (hilo daemon)."""

    def __init__(self) -> None:
        handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(_REPO_ROOT))
        self._httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)

    @property
    def port(self) -> int:
        return self._httpd.server_address[1]

    def __enter__(self) -> _RepoServer:
        self._thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self._httpd.shutdown()
        self._httpd.server_close()


def _effective_fps(clip: SkeletonClip, fps: float) -> float:
    return clip.fps if clip.fps > 0 else fps


def _frame_count(clip: SkeletonClip, duration: float, fps: float) -> int:
    n = len(clip.people[0].frames) if clip.people else 0
    if n == 0:
        raise ValueError("skeleton-clip vacío: no contiene frames")
    if duration > 0:
        n = min(n, max(1, int(round(duration * fps))))
    return n


def _capture_frames(
    clip: SkeletonClip,
    fps: float,
    width: int,
    height: int,
    n_frames: int,
) -> Path:
    """Captura `n_frames` PNG del visor en un directorio temporal y lo devuelve."""
    payload = json.dumps(clip.to_dict(), ensure_ascii=False)

    from playwright.sync_api import sync_playwright  # import perezoso

    frames_dir = Path(tempfile.mkdtemp(prefix="pv-frames-"))

    with _RepoServer() as server:
        url = (
            f"http://127.0.0.1:{server.port}/viewer/index.html"
            f"?clip={_CLIP_ROUTE}&w={width}&h={height}&autoplay=0"
        )
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page(
                    viewport={"width": width, "height": height},
                    device_scale_factor=1,
                )
                page.route(
                    f"**{_CLIP_ROUTE}",
                    lambda route: route.fulfill(
                        status=200,
                        content_type="application/json",
                        body=payload,
                    ),
                )
                page.goto(url, wait_until="load")
                page.evaluate("async () => { await window.__pv.ready; }")
                for i in range(n_frames):
                    data_url = page.evaluate(
                        "(i) => { window.__pv.setFrame(i); return window.__pv.captureDataURL(); }",
                        i,
                    )
                    b64 = data_url.split(",", 1)[1]
                    (frames_dir / f"frame_{i:06d}.png").write_bytes(base64.b64decode(b64))
            finally:
                browser.close()

    return frames_dir


def _encode(frames_dir: Path, output: str, fps: float) -> None:
    """Codifica los PNG de `frames_dir` a un MP4 H.264 con FFmpeg."""
    import imageio_ffmpeg  # import perezoso

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    pattern = str(frames_dir / "frame_%06d.png")
    cmd = [
        ffmpeg,
        "-y",
        "-framerate",
        str(fps),
        "-i",
        pattern,
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "18",
        "-movflags",
        "+faststart",
        str(output),
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def render_skeleton_clip(
    clip: SkeletonClip,
    output: str,
    fps: float = 30.0,
    width: int = 1280,
    height: int = 720,
    duration: float = 0.0,
) -> None:
    """Renderiza un skeleton-clip@1 a un video MP4 (H.264).

    Parámetros:
        clip: clip de esqueleto a renderizar (se usa la primera persona).
        output: ruta del MP4 de salida.
        fps: cuadros por segundo de salida (se ignora si el clip declara fps).
        width, height: resolución del visor y del video.
        duration: duración máxima en segundos (0 = clip completo).
    """
    if width <= 0 or height <= 0:
        raise ValueError("width y height deben ser > 0")
    effective_fps = _effective_fps(clip, fps)
    n_frames = _frame_count(clip, duration, effective_fps)

    frames_dir = _capture_frames(clip, effective_fps, width, height, n_frames)
    try:
        _encode(frames_dir, output, effective_fps)
    finally:
        shutil.rmtree(frames_dir, ignore_errors=True)


def render_demo(
    output: str,
    fps: float = 30.0,
    size: str = "1080x1920",
    duration: float = 6.0,
) -> None:
    """Genera un clip sintético de demostración y lo renderiza a MP4.

    Parámetros:
        output: ruta del MP4 de salida.
        fps: cuadros por segundo.
        size: resolución `WxH` (por defecto 1080x1920, vertical 9:16).
        duration: duración del clip en segundos.
    """
    from .demo import build_demo_clip  # import perezoso

    try:
        w, h = (int(v) for v in size.lower().split("x"))
    except ValueError:
        raise ValueError(f"tamaño inválido: {size!r} (esperado WxH)") from None
    clip = build_demo_clip(fps=fps, duration_s=duration)
    render_skeleton_clip(clip, output, fps=fps, width=w, height=h, duration=duration)
