"""Prepare as texturas das lanternas traseiras a partir das fotografias do Wave."""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


GOL = Path(__file__).resolve().parents[2] / "assets/gol"
TEXTURES = GOL / "source/textures"
PHOTOS = GOL / "optics-source"
WIDTH = 384
HEIGHT = 192


def smooth(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def save_cells(path, cells):
    channels = np.concatenate(cells, axis=1)
    pixels = np.rint(np.clip(channels, 0, 1) * 255).astype("uint8")
    Image.fromarray(pixels).save(path, optimize=True)


def draw(output, source, name, photo, cells, dye, emission=None, passive=False):
    with Image.open(source / photo) as image:
        field = image.convert("RGB").resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    intensity = (np.asarray(field, dtype=float) / 255).max(axis=2)
    gray = Image.fromarray(np.rint(255 * intensity).astype("uint8"))
    broad = np.asarray(gray.filter(ImageFilter.GaussianBlur(24)), dtype=float) / 255
    detail = intensity - broad

    # Each UV island covers a single socket. Diffuse shading from the original
    # photograph is attenuated so the geometry responds to the light in game.
    u, v = np.meshgrid((np.arange(WIDTH) + 0.5) / WIDTH, (np.arange(HEIGHT) + 0.5) / HEIGHT)
    edge = np.minimum(np.minimum(u, 1 - u) * 1.34, np.minimum(v, 1 - v))
    ring = np.exp(-((edge - 0.039) / 0.011) ** 2)
    field_weight = smooth(0.018, 0.052, edge)
    relief = detail * 0.00105 + 0.0008 * ring
    bulb_distance = np.sqrt(((u - 0.50) / 0.40) ** 2 + ((v - 0.55) / 0.47) ** 2)
    # Shallow square prisms modulate the photos of the recessed reflector.
    phase = 2 * np.pi
    gx = np.cos(phase * u * (19 if cells > 1 else 16))
    gy = np.cos(phase * v * 13)
    tool = gx * gy + 0.42 * gx + 0.32 * gy
    relief += field_weight * (0.00029 * tool + 0.0005 * np.cos(phase * v * 3.8))
    detail_gain = 1.12 if name == "rear_indicators" else 1.48
    colors, normals, emissions = [], [], []

    for cell in range(cells):
        flip = cell == 1
        prisms = detail[:, ::-1] if flip else detail
        low = broad[:, ::-1] if flip else broad
        backing = 0.91 + 0.4 * (low / max(broad.mean(), 0.01) - 1)
        well = np.clip(backing + detail_gain * prisms, 0.27, 1.45)
        silver = np.clip((prisms - 0.105) * 1.65, 0, 0.24)
        if passive:
            silver *= 0.40
        well *= 0.97 + 0.18 * tool + 0.19 * ring
        color = np.asarray(dye) * well[:, :, None]
        color += silver[:, :, None] * np.array([0.58, 0.57, 0.48])
        color *= (1 - 0.45 * (1 - field_weight) + 0.21 * ring)[:, :, None]
        colors.append(color)

        # Gradient in metres on the tangent plane of the reflector.
        surface = relief[:, ::-1] if flip else relief
        socket_width = 0.13 if cells > 1 else 0.10
        gy, gx = np.gradient(surface, 0.088 / HEIGHT, socket_width / WIDTH)
        normal = np.stack((-gx, -gy, np.ones_like(gx)), axis=-1)
        normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
        normals.append(0.5 + 0.5 * normal)

        if emission:
            # The inner chamber contains the bulb. The adjoining chambers
            # receive only a small fraction of its light through the cover.
            d = bulb_distance
            energy = (0.085 + 0.43 * np.exp(-1.32 * d * d) + 0.88 * np.exp(-6 * d * d)) * field_weight
            energy *= np.clip(0.92 + 1.35 * prisms, 0.53, 1.33) * (1 if cell == 0 else 0.075)
            energy *= 1 + 0.29 * tool
            linear = energy[:, :, None] * np.asarray(emission)
            srgb = np.where(linear <= 0.0031308, 12.92 * linear, 1.055 * linear ** (1 / 2.4) - 0.055)
            emissions.append(srgb)

    save_cells(output / f"{name}_reflector_albedo.png", colors)
    save_cells(output / f"{name}_reflector_normal.png", normals)
    if emissions:
        save_cells(output / f"{name}_reflector_emission.png", emissions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=TEXTURES)
    parser.add_argument("--source-dir", type=Path, default=PHOTOS)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for spec in (
        ("rear_indicators", "seta.jpg", 3, (1.00, 0.487, 0.08)),
        ("brake_lamps", "lanterna.jpg", 3, (0.87, 0.046, 0.029), (1, 0.008, 0.002)),
        ("reverse_lamps", "re.jpg", 1, (0.9, 0.89, 0.856), (1, 0.86, 0.69)),
        ("rear_retroreflectors", "lanterna.jpg", 1, (0.853, 0.028, 0.032), None, True),
    ):
        draw(args.output_dir, args.source_dir, *spec)


if __name__ == "__main__":
    main()
