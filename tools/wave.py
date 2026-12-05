#!/usr/bin/env python3
"""Build, play and check the first Wave Native yard."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCENARIO = ROOT / "data/scenarios/yard.json"
PRESETS = ("linux-yard", "linux-headless")


def environment():
    env = os.environ.copy()
    # Optional relocatable tools from Debian packages on the development machine.
    prefix = ROOT / "deps/sdk/linux-tools/usr"
    if sys.platform.startswith("linux") and prefix.is_dir():
        for key, path in (("PATH", prefix / "bin"),
                          ("LD_LIBRARY_PATH", prefix / "lib/x86_64-linux-gnu"),
                          ("CMAKE_PREFIX_PATH", prefix)):
            env[key] = str(path) + (os.pathsep + env[key] if env.get(key) else "")
    return env


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--version", action="version", version="Wave Native 0.1")
    sub = cli.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Inspeciona ferramentas e modelo do Gol")
    for command in ("configure", "build", "test", "play", "simulate"):
        p = sub.add_parser(command)
        p.add_argument("--preset", choices=PRESETS, default="linux-yard")
        if command == "build":
            p.add_argument("--target")
        if command == "play":
            p.add_argument("--windowed", action="store_true", help="Iniciar em janela")
        if command == "test":
            p.add_argument("--suite", choices=("sim", "presentation", "assets"))
        if command == "simulate":
            p.add_argument("--scenario", type=Path, default=DEFAULT_SCENARIO)
            p.add_argument("--ticks", type=int)
            p.add_argument("--output", type=Path, help="Grava o resultado em um diretório novo")
    args = cli.parse_args()
    env = environment()

    def run(command, **kwargs):
        return subprocess.run(command, cwd=ROOT, env=env, **kwargs)

    if args.command == "doctor":
        print(f"{platform.system()} {platform.machine()} · Python {platform.python_version()}")
        success = True
        for name in ("clang++-18", "cmake", "ninja", "ctest"):
            path = shutil.which(name, path=env["PATH"])
            print(f"{name}: {path or 'ausente'}")
            success &= path is not None
        car = ROOT / "assets/gol/source/gol.gltf"
        print(f"Fonte do Gol ({car.relative_to(ROOT)}): {'presente' if car.is_file() else 'ausente'}")
        return 0 if success and car.is_file() else 3

    target_dir = ROOT / "build" / args.preset
    if args.command == "configure":
        return run(["cmake", "--preset", args.preset]).returncode
    if args.command == "build":
        target = ["--target", args.target] if args.target else []
        return run(["cmake", "--build", "--preset", args.preset, "--parallel", "3", *target]).returncode
    if args.command == "test":
        labels = ["-L", args.suite] if args.suite else []
        return run(["ctest", "--test-dir", str(target_dir), "--output-on-failure",
                    "--no-tests=error", *labels]).returncode
    if args.command == "play":
        return run([target_dir / "wave_app", *(["--windowed"] if args.windowed else [])]).returncode

    scenario = args.scenario.resolve()
    command = [target_dir / "wave_cli", scenario]
    if args.ticks is not None:
        if args.ticks < 0:
            cli.error("--ticks deve ser positivo ou zero")
        command.append(str(args.ticks))
    if args.output and args.output.exists():
        cli.error(f"o diretório de saída já existe: {args.output}")

    result = run(command, stdout=subprocess.PIPE, text=True)
    if result.returncode:
        return result.returncode
    state = json.loads(result.stdout)
    state["scenario_sha256"] = hashlib.sha256(scenario.read_bytes()).hexdigest()
    identity = f'{state["scenario_sha256"]}:{state["physics_hz"]}:{state["state_tick"]}'
    state["configuration_sha256"] = hashlib.sha256(identity.encode()).hexdigest()
    output = json.dumps(state, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
            staging = Path(temp) / "run"
            staging.mkdir()
            (staging / "snapshot.json").write_text(output, encoding="utf-8")
            staging.rename(args.output)
    print(output, end="")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except OSError as error:
        print(f"Wave: {error}", file=sys.stderr)
        sys.exit(3)
