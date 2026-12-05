"""Draw the Gol's rear reflector and emission maps for its glTF source."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

TEXTURES = Path(__file__).resolve().parents[2] / "assets/gol/source/textures"
TILE_WIDTH, TILE_HEIGHT = 256, 128


def smoothstep(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(hex_color):
    return np.frombuffer(bytes.fromhex(hex_color), dtype=np.uint8).astype(np.float32) / 255


def srgb_to_linear(color):
    color = color.astype(np.float64)
    return np.where(color < .04045, color / 12.92, ((color + .055) / 1.055) ** 2.4).astype(np.float32)


def linear_to_srgb(color):
    color = color.astype(np.float64)
    return np.where(color < .0031308, color * 12.92, 1.055 * color ** (1 / 2.4) - .055).astype(np.float32)


def save_map(folder, name, pixels):
    packed = np.clip(pixels * 255, 0, 255).astype(np.uint8)
    Image.fromarray(packed).save(folder / (name + ".png"), optimize=True)


def draw_cell(folder, name, dye, tiles, light=None, passive=False):
    """Each horizontal tile maps to a moulded section of the wraparound lens."""
    clear = name == "reverse_lamps"
    columns = np.arange(tiles * TILE_WIDTH)[None, :]
    u = ((columns % TILE_WIDTH) + .5) / TILE_WIDTH
    v = (np.arange(TILE_HEIGHT)[:, None] + .5) / TILE_HEIGHT
    wide = (columns < TILE_WIDTH) & (tiles > 1)
    x = (u - .5).astype(np.float32)
    y = (v - .51).astype(np.float32)
    edge = np.minimum(np.minimum(u, 1 - u) * np.where(wide, 1.85, 1), np.minimum(v, 1 - v))
    gasket = smoothstep(.003, .025, edge)
    rim = np.exp(-((edge - .047) / .017) ** 2)
    groove = np.exp(-((edge - .071) / .008) ** 2)
    field = smoothstep(.074, .092, edge)

    # The outer shoulders have vertical flutes. Inboard lenslets focus the
    # filament, while the passive red cell uses a trihedral pattern throughout.
    gx = 2 * np.pi * u * np.where(wide, 45, 24)
    gy = 2 * np.pi * v * (25 if passive else 18)
    lenslets = (1 - smoothstep(.25, .42, np.abs(x).astype(np.float64))) * field
    facets = .5 + .5 * np.cos(gx) * (1 + (np.cos(gy) - 1) * lenslets)
    if passive:
        facets = .5 + .5 * np.cos(gx + gy) * np.cos(gx - gy)
    radius = np.sqrt((x * 1.48) ** 2 + y ** 2).astype(np.float64)
    bowl = np.exp(-4.5 * radius ** 2)
    center = np.exp(-37 * radius ** 2)
    shoulder = np.exp(-((radius - .34) / .11) ** 2)
    shade = .57 + .15 * bowl + .05 * shoulder + .12 * facets * field + .23 * rim - .11 * groove + .08 * field
    if clear:
        shade += .12 * center
    rim_color = rgb("2a1f1d")
    inner_color = rgb(dye) * shade[..., None].astype(np.float32)
    color = rim_color + (inner_color - rim_color) * gasket[..., None].astype(np.float32)
    prefix = name + "_reflector"
    save_map(folder, prefix + "_albedo", color)

    # Brake and indicator moulds share the same tangent-space relief in glTF.
    if name != "brake_lamps":
        nx = ((.23 * np.sin(gx) * field + .32 * x) * gasket).astype(np.float32)
        ny = ((.17 * np.sin(gy) * lenslets + .36 * y) * gasket).astype(np.float32)
        length = np.sqrt(1 + nx * nx + ny * ny)
        normal_xy = np.stack((nx / length, ny / length), axis=-1)
        encoded = ((.5 + .5 * normal_xy) * 255).astype(np.uint8)
        tangent = encoded.astype(np.float32) / 255 * 2 - 1
        # Preserve the source's reconstructed positive Z using its quantized XY.
        z = (np.sqrt(1 - np.sum(tangent ** 2, axis=-1)) * 255).astype(np.uint8)
        normal = np.dstack((encoded, z, np.full_like(z, 255)))
        Image.fromarray(normal).save(folder / (prefix + "_normal.png"), optimize=True)

    if light:
        power = np.clip((.12 + .32 * bowl + .49 * center + .12 * shoulder) * (.84 + .16 * facets) * gasket, 0, 1)
        power *= np.where(columns < TILE_WIDTH, 1, .075)
        emission = srgb_to_linear(rgb(light)) * power[..., None].astype(np.float32)
        save_map(folder, prefix + "_emission", linear_to_srgb(emission))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=TEXTURES)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    draw_cell(args.output_dir, "rear_indicators", "e39831", 3)
    draw_cell(args.output_dir, "brake_lamps", "bc221b", 3, light="ff3013")
    draw_cell(args.output_dir, "reverse_lamps", "cbd0c8", 1, light="fff2d8")
    draw_cell(args.output_dir, "rear_retroreflectors", "bc221b", 1, passive=True)


if __name__ == "__main__":
    main()
