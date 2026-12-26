"""Interfaz de línea de comandos (argparse) y orquestación del pipeline."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .ingest.registry import load_pose_clip
from .schema import PoseClip, SkeletonClip, read_json, write_json
from .skeleton import retarget_pose_clip

EXIT_DEPS_MISSING = 2


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="poligonal-videos",
        description="Convierte landmarks de pose (MediaPipe) en clips low-poly "
        "del juego de pelota.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_ingest = sub.add_parser("ingest", help="Convierte JSON de pose a pose-clip@1.")
    p_ingest.add_argument("input", help="Archivo o carpeta de landmarks.")
    p_ingest.add_argument("-o", "--output", required=True, help="Ruta de salida JSON.")
    p_ingest.add_argument("--format", default="auto", help="Formato de entrada (auto por defecto).")
    p_ingest.add_argument("--max-people", type=int, default=1, help="Máximo de personas.")

    p_retarget = sub.add_parser("retarget", help="Convierte pose-clip@1 a skeleton-clip@1.")
    p_retarget.add_argument("input", help="Archivo pose-clip@1.")
    p_retarget.add_argument("-o", "--output", required=True, help="Ruta de salida JSON.")
    p_retarget.add_argument("--fps", type=float, default=0.0, help="FPS de salida (0 = heredar).")
    p_retarget.add_argument(
        "--world-height", type=float, default=2.0, help="Altura de mundo en metros."
    )

    p_pipeline = sub.add_parser("pipeline", help="ingest + retarget en un solo paso.")
    p_pipeline.add_argument("input", help="Archivo o carpeta de landmarks.")
    p_pipeline.add_argument("-o", "--output", required=True, help="Ruta de salida skeleton-clip@1.")
    p_pipeline.add_argument("--format", default="auto")
    p_pipeline.add_argument("--world-height", type=float, default=2.0)

    p_render = sub.add_parser("render", help="Renderiza skeleton-clip@1 a video MP4.")
    p_render.add_argument("input", help="Archivo skeleton-clip@1.")
    p_render.add_argument("-o", "--output", required=True, help="Ruta de salida MP4.")
    p_render.add_argument("--fps", type=float, default=30.0)
    p_render.add_argument("--size", default="1280x720", help="Ancho x alto.")
    p_render.add_argument(
        "--duration", type=float, default=0.0, help="Duración (0 = clip completo)."
    )

    p_demo = sub.add_parser("demo", help="Genera un clip sintético de demostración.")
    p_demo.add_argument("-o", "--output", default="demo.mp4", help="Ruta de salida MP4.")
    p_demo.add_argument("--fps", type=float, default=30.0)
    p_demo.add_argument("--size", default="1080x1920", help="Ancho x alto (por defecto 1080x1920).")
    p_demo.add_argument("--duration", type=float, default=6.0, help="Duración en segundos.")

    p_generate = sub.add_parser(
        "generate", help="Genera malla/armature (.blend y GLB) desde character@2."
    )
    p_generate.add_argument("input", help="Archivo character@2 (JSON).")
    p_generate.add_argument("-o", "--output", default="out", help="Directorio de salida.")
    p_generate.add_argument("--blender", help="Ruta al ejecutable de Blender.")
    p_generate.add_argument("--glb", action="store_true", help="Exportar también GLB.")
    p_generate.add_argument(
        "--render", action="store_true", help="Renderizar vistas front/side/back como evidencia."
    )
    p_generate.add_argument(
        "--mesh-only", action="store_true", help="Solo emitir character-mesh@2 (sin Blender)."
    )

    return parser


def _cmd_ingest(args: argparse.Namespace) -> int:
    clip = load_pose_clip(args.input, fmt=args.format, max_people=args.max_people)
    write_json(clip.to_dict(), args.output)
    n_frames = len(clip.people[0].frames) if clip.people else 0
    print(
        f"[ingest] {len(clip.people)} persona(s), {n_frames} frames, "
        f"fps={clip.fps} -> {args.output}"
    )
    return 0


def _cmd_retarget(args: argparse.Namespace) -> int:
    clip = PoseClip.from_dict(read_json(args.input))
    skeleton = retarget_pose_clip(clip, world_height=args.world_height)
    if args.fps > 0:
        skeleton.fps = args.fps
    write_json(skeleton.to_dict(), args.output)
    n_frames = len(skeleton.people[0].frames) if skeleton.people else 0
    print(f"[retarget] {len(skeleton.people)} persona(s), {n_frames} frames -> {args.output}")
    return 0


def _cmd_pipeline(args: argparse.Namespace) -> int:
    clip = load_pose_clip(args.input, fmt=args.format)
    skeleton = retarget_pose_clip(clip, world_height=args.world_height)
    write_json(skeleton.to_dict(), args.output)
    n_frames = len(skeleton.people[0].frames) if skeleton.people else 0
    print(f"[pipeline] {len(skeleton.people)} persona(s), {n_frames} frames -> {args.output}")
    return 0


def _cmd_render(args: argparse.Namespace) -> int:
    _check_render_deps()
    from .render import render_skeleton_clip  # import perezoso

    clip = SkeletonClip.from_dict(read_json(args.input))
    try:
        w, h = (int(v) for v in args.size.lower().split("x"))
    except ValueError:
        print(f"[render] tamaño inválido: {args.size!r} (esperado WxH)", file=sys.stderr)
        return 2
    render_skeleton_clip(clip, args.output, fps=args.fps, width=w, height=h, duration=args.duration)
    print(f"[render] -> {args.output}")
    return 0


def _cmd_demo(args: argparse.Namespace) -> int:
    _check_render_deps()
    from .render import render_demo  # import perezoso

    render_demo(args.output, fps=args.fps, size=args.size, duration=args.duration)
    print(f"[demo] -> {args.output}")
    return 0


def _cmd_generate(args: argparse.Namespace) -> int:
    from .character import Character
    from .generator import build_character_mesh, write_mesh
    from .texture import save_atlas

    character = Character.from_dict(read_json(args.input))
    mesh = build_character_mesh(character)

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    mesh_path = write_mesh(mesh, out_dir / f"{character.id}.mesh.json")

    seed = (character.generation.params or {}).get("seed", 0)
    atlas_path = out_dir / f"{character.id}.atlas.png"
    atlas_size = save_atlas(mesh.materials, atlas_path, seed=seed)

    print(
        f"[generate] {character.id}: {mesh.vertex_count} vértices, "
        f"{mesh.triangle_count} triángulos -> {mesh_path}"
    )
    print(f"[generate] atlas 256×256 -> {atlas_path} ({atlas_size} bytes)")

    if args.mesh_only:
        return 0

    blender = _resolve_blender(args.blender)
    if blender is None:
        print(
            "[generate] No se encontró Blender; usa --blender <ruta> o instálalo. "
            "Se emitió solo character-mesh@2 y su atlas.",
            file=sys.stderr,
        )
        return EXIT_DEPS_MISSING

    driver = Path(__file__).resolve().parents[2] / "blender" / "generate_character.py"
    cmd = [
        blender,
        "--background",
        "--python",
        str(driver),
        "--",
        "--mesh",
        str(mesh_path),
        "--atlas",
        str(atlas_path),
        "--out",
        str(out_dir),
        "--id",
        character.id,
    ]
    if args.glb:
        cmd.append("--glb")
    if args.render:
        cmd.append("--render")

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stderr or result.stdout, file=sys.stderr)
        return 1
    print(result.stdout.strip())
    return 0


def _resolve_blender(blender_arg: str | None) -> str | None:
    if blender_arg:
        return blender_arg if os.path.isfile(blender_arg) else None
    # Rutas comunes de Windows.
    candidates = [
        os.environ.get("BLENDER_PATH"),
        "blender",
    ]
    for c in candidates:
        if c and shutil.which(c):
            return c
    # Program Files: buscar la versión instalada.
    base = Path("C:/Program Files/Blender Foundation")
    if base.exists():
        for child in sorted(base.iterdir(), reverse=True):
            exe = child / "blender.exe"
            if exe.exists():
                return str(exe)
    return None


def _check_render_deps() -> None:
    missing: list[str] = []
    try:
        import playwright  # noqa: F401
    except ImportError:
        missing.append("playwright")
    try:
        import imageio_ffmpeg  # noqa: F401
    except ImportError:
        missing.append("imageio-ffmpeg")
    if missing:
        print(
            "[render] Faltan dependencias: "
            + ", ".join(missing)
            + '. Instálalas con: pip install -e ".[render]"',
            file=sys.stderr,
        )
        raise RenderDepsMissing(missing)


class RenderDepsMissing(Exception):
    """Dependencias de render ausentes; el CLI lo traduce a código de salida 2."""

    def __init__(self, missing: list[str]):
        self.missing = missing
        super().__init__(", ".join(missing))


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    handlers = {
        "ingest": _cmd_ingest,
        "retarget": _cmd_retarget,
        "pipeline": _cmd_pipeline,
        "render": _cmd_render,
        "demo": _cmd_demo,
        "generate": _cmd_generate,
    }
    handler = handlers.get(args.command)
    if handler is None:
        parser.print_help()
        return 1
    try:
        return handler(args)
    except (ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except RenderDepsMissing as exc:
        print(f"error: faltan dependencias de render: {exc}", file=sys.stderr)
        return EXIT_DEPS_MISSING
