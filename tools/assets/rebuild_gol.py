"""Regenerate the yard GLB in an isolated Godot project from the recorded sources."""
import argparse
import io
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[2]
ASSET = ROOT / "assets/gol"
REVISION = "d8374de68c2f42a1da254d03858b81a301c85aa9"
MODELS = Path("assets/models/hatch_1000")
TEXTURES = Path("assets/textures/hatch_1000")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy", type=Path, required=True, help="Checkout local do Wave legado")
    parser.add_argument("--godot", default="godot", help="Editor Godot 4.7.2")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    payload = subprocess.check_output([
        "git", "-C", args.legacy, "archive", REVISION, str(TEXTURES), "assets/shaders",
        "assets/textures/jabuticabeiras/ceu-diurno-da-serra.png",
    ])
    with tempfile.TemporaryDirectory(prefix="wave-gol-") as folder:
        stage = Path(folder)
        with tarfile.open(fileobj=io.BytesIO(payload)) as archive:
            archive.extractall(stage, filter="data")
        (stage / MODELS).mkdir(parents=True)
        for name in ["body_street.res", "wheel_street.res"]:
            shutil.copyfile(ASSET / "source" / name, stage / MODELS / name)
        for src, dest in [
            ("source/console.png", "console.png"),
            ("art/seat_ribbed_color.jpg", "tecido-canelado.jpg"),
            ("art/seat_ribbed_normal.png", "tecido-canelado-relevo.png"),
        ]:
            shutil.copyfile(ASSET / src, stage / TEXTURES / dest)
        (stage / "project.godot").write_text(
            'config_version=5\n[application]\nconfig/name="Wave Gol export"\n'
            '[rendering]\nrenderer/rendering_method="gl_compatibility"\n',encoding="utf-8")
        command = [args.godot, "--headless", "--path", stage]
        subprocess.run([*command, "--import"], check=True)
        target = stage / "gol.glb"
        subprocess.run([*command, "--script", ROOT/"tools/assets/export_gol.gd",
                        "--", target, ASSET/"art"], check=True)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as temp:
            pending = Path(temp.name)
        try:
            shutil.copyfile(target,pending)
            pending.replace(args.output)
        finally:
            pending.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
