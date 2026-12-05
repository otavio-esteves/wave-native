"""Prepare the Gol's clear front indicator and its amber wraparound section."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

TEXTURES = Path(__file__).resolve().parents[2] / "assets/gol/source/textures"


def transition(left, right, position):
    value = np.clip((position - left) / (right - left), 0, 1)
    return value * value * (3 - 2 * value)


def draw_lens(source, output_dir):
    # U follows the lens from the headlamp to the side of the fender on both
    # sides of the car. Width and height below are in metres along the mould.
    width, height = 640, 448
    u = (np.arange(width)[None, :] + .5) / width
    v = (np.arange(height)[:, None] + .5) / height
    edge = np.minimum(np.minimum(u, 1 - u) * .190, np.minimum(v, 1 - v) * .148)
    face = transition(.002, .006, edge)
    bead = np.exp(-((edge - .0038) / .00115) ** 2)

    # Preserve the fine tooling from the Wave's original indicator photograph.
    # Remove the low-frequency lighting before using it on either face.
    with Image.open(source) as photo:
        relief = photo.convert("L").resize((width, height), Image.Resampling.LANCZOS)
    tool_marks = (np.asarray(relief, dtype=float)
                  - np.asarray(relief.filter(ImageFilter.GaussianBlur(5)), dtype=float)) / 255

    # The optical die has three broad patterns. The silvered front has tall
    # cylindrical spreaders, an amber bulb shows through the middle section,
    # and a separate amber outboard return has two opposed reflector banks.
    amber = transition(.50, .55, u)
    flutes = 2 * np.pi * (u*11.5 + .035*np.sin(np.pi*v) + .014*np.sin(4*np.pi*v))
    rows = 2 * np.pi * (v*6.5 + .12*np.cos(flutes))
    lenslet = np.cos(flutes)*np.cos(rows)
    cup = np.sqrt(((u-.31)/.45)**2 + ((v-.47)/.64)**2)
    bulb = np.exp(-1.8*(((u-.34)/.20)**2 + ((v-.49)/.34)**2))
    clear = np.array([.98,.97,.92]) + bulb[...,None]*(np.array([.98,.55,.105])-np.array([.98,.97,.92]))
    # The middle shelf of the return recesses behind its lower catadioptric
    # cells. Parallel V-grooves appear in the clear face over the silver cup.
    silver_bowl = (.65+.30*np.cos(flutes)**2 + .10*lenslet +
                   .19*np.exp(-((cup-.80)/.22)**2))
    amber_bowl = (.82+.11*np.tanh((.45-v)/.065) - .22*np.exp(-((v-.46)/.049)**2) + .03*lenslet +
                  .07*np.cos(2*np.pi*(u*5.5-.12*np.sin(np.pi*v))))
    # Internal shelf and the wide chrome kick at the lower perimeter. A band
    # in the cup continues across the ribs, as in a moulded corner lamp.
    shelf=np.exp(-((v-.82-.06*np.cos(np.pi*u))/.085)**2)
    silver_bowl+=.19*shelf - .17*np.exp(-((v-.53)/.085)**2)
    clear *= silver_bowl[...,None]
    warm = np.array([1.0,.53,.105])*amber_bowl[...,None]
    color = clear*(1-amber[...,None]) + warm*amber[...,None]
    color *= (1 + .36*tool_marks - .32*(1-face) + .09*bead)[...,None]
    output_dir.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.uint8(np.rint(255*np.clip(color,0,1)))).save(
        output_dir / "turn_lamp_front_albedo.png", optimize=True)

    # Facet transitions are wide enough to survive the camera's minification.
    # Graduated polycarbonate radii keep the return and inset bowl distinct.
    relief_m = face * ( .00130*np.cos(flutes)*(1-amber)
        + .00056*np.cos(rows)*(.58+.42*np.cos(flutes))*(1-.5*amber)
        + .00036*np.cos(2*np.pi*u*10)*amber
        + .0018*np.exp(-((v-.64)/.105)**2)*amber
        + .0032*np.exp(-((v-.84)/.12)**2)*(1-amber)
        + .00021*tool_marks
        + .00055*np.exp(-((u-.528)/.012)**2)
    ) + .00048*bead
    dy, dx = np.gradient(relief_m, .148 / height, .190 / width)
    # glTF's tangent bitangent follows increasing V (down in this image).
    normal = np.stack((-dx, -dy, np.ones_like(dx)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    Image.fromarray(np.uint8(np.rint((normal + 1) * 127.5))).save(
        output_dir / "turn_lamp_normal.png", optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=TEXTURES)
    args = parser.parse_args()
    draw_lens(TEXTURES / "turn_lamp_albedo.png", args.output_dir)


if __name__ == "__main__":
    main()
