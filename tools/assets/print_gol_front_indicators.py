"""Prepare the reflector cells and moulded cover of the Gol's front lights."""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

TEXTURES = Path(__file__).resolve().parents[2] / "assets/gol/source/textures"


def transition(left, right, position):
    value = np.clip((position - left) / (right - left), 0, 1)
    return value * value * (3 - 2 * value)


def save_rgb(path, rgb):
    Image.fromarray(np.uint8(np.rint(255 * np.clip(rgb, 0.0, 1.0)))).save(
        path, optimize=True
    )


def draw_lens(source, output_dir):
    width, height = 640, 448
    u, v = np.meshgrid(
        (np.arange(width) + 0.5) / width, (np.arange(height) + 0.5) / height
    )
    edge = np.minimum(np.minimum(u, 1 - u) * 0.190, np.minimum(v, 1 - v) * 0.148)
    face = transition(0.0018, 0.006, edge)
    seal = np.exp(-(((edge - 0.0038) / 0.0012) ** 2))
    with Image.open(source) as photo:
        tools = photo.convert("L").resize((width, height), Image.Resampling.LANCZOS)
    marks = (
        np.asarray(tools, dtype=float)
        - np.asarray(tools.filter(ImageFilter.GaussianBlur(4)), dtype=float)
    ) / 255

    # U follows the front face towards the fender. The silver cup and the
    # amber reflex reflector share the seal, but have different optical dies.
    amber = transition(0.280, 0.331, u)
    phase = 2 * np.pi
    front_flutes = phase * (u * 19.5 + 0.048 * np.cos(np.pi * v))
    columns = u * 25.2 + 0.11 * np.floor(v * 16.0)
    rows = v * 16.8
    cell_x = 2 * np.abs((columns + 0.5) % 1 - 0.5)
    cell_y = 2 * np.abs((rows + 0.5) % 1 - 0.5)
    facet = np.maximum(cell_x, cell_y)
    tooling = np.cos(front_flutes)
    cell = 0.72 + 0.20 * (1 - facet) + 0.08 * np.cos(phase * (columns - rows))
    lip = np.exp(-(((v - 0.87 + 0.035 * np.cos(np.pi * u)) / 0.045) ** 2))
    shelf = np.exp(-(((v - 0.55 - 0.025 * np.cos(phase * u)) / 0.035) ** 2))
    bead = np.exp(-(((u - 0.301) / 0.012) ** 2))

    # Aluminised backing behind the clear and amber lens zones.
    silver = 0.89 + 0.112 * tooling + 0.095 * lip - 0.085 * shelf + 0.10 * marks
    backed = 1.12 * cell + 0.090 * lip - 0.18 * shelf + 0.16 * marks
    metal = (1 - amber)[..., None] * silver[..., None] * np.array(
        [0.94, 0.952, 0.96]
    ) + amber[..., None] * backed[..., None] * np.array([0.97, 0.85, 0.63])
    metal *= (1 - 0.32 * (1 - face) + 0.11 * seal - 0.13 * bead)[..., None]

    # The amber bulb also reflects on the walls of the silver cup.
    radius = np.hypot((u - 0.215) * 1.36, v - 0.50)
    wall = np.exp(-((radius / 0.27) ** 2)) * (1 - amber)
    metal *= 1 - (0.84 * wall)[..., None] * np.array([0.0, 0.59, 1.0])
    shoulder = np.exp(-(((v - 0.31 + 0.04 * np.sin(np.pi * u)) / 0.062) ** 2))
    metal *= (1 - 0.115 * shoulder + 0.07 * np.cos(phase * 5.0 * v))[..., None]

    # Side wall partially obscures the reflector in the corners.
    aperture = np.exp(-(((v - 0.51) / 0.315) ** 2))
    rim = np.exp(-(((edge - 0.009) / 0.003) ** 2))
    metal *= (1 - 0.22 * amber * (1 - aperture) + 0.11 * rim)[..., None]

    # The fine square-corner prisms on the wraparound return, and long
    # cylindrical prisms over the silver cup, are specified in metres.
    relief = (1 - amber) * (
        0.00047 * tooling
        + 0.00031 * np.cos(phase * (v * 12.7 + 0.18 * np.cos(front_flutes)))
    ) + amber * (0.00087 * (1 - facet) + 0.00024 * np.sin(phase * (columns - rows)))
    relief = (
        face * (relief + 0.00096 * lip - 0.00047 * shelf + 0.00026 * marks)
        + 0.00045 * seal
    )
    relief += 0.00036 * wall * np.cos(phase * (u * 36 + v * 0.19))
    dy, dx = np.gradient(relief, 0.148 / height, 0.190 / width)
    normal = np.stack((-dx, -dy, np.ones_like(dx)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)

    front_tint = np.array([0.973, 0.957, 0.915])
    amber_tint = np.array([1.0, 0.568, 0.102])
    tint = (1 - amber)[..., None] * front_tint + amber[..., None] * amber_tint
    tint *= (
        1
        - 0.14 * (1 - face)
        + 0.020 * seal
        + 0.08 * np.cos(phase * v * 20) * (1 - amber)
        + 0.08 * tooling * (1 - amber)
        + 0.32 * amber * (0.5 - facet)
        - 0.125 * shelf
        + 0.105 * lip
        + 0.15 * marks
    )[..., None]
    tint *= (1 - 0.24 * (1 - face) - 0.10 * bead + 0.09 * seal)[..., None]
    tint *= (1 - 0.074 * shoulder + 0.11 * np.cos(phase * 2.0 * v))[..., None]
    tint *= (1 - 0.11 * amber * (1 - aperture) + 0.13 * rim)[..., None]
    tint[..., 1] += 0.041 * amber * aperture + 0.021 * wall * aperture
    # Central amber reflection in the clear return, where the capsule sits.
    pearl = np.exp(-(((v - 0.51) / 0.154) ** 2) - ((u - 0.313) / 0.142) ** 2)
    tint += pearl[..., None] * np.array([0.16, 0.058, 0.024])
    tint *= (1 + 0.14 * pearl * np.cos(phase * (u * 36 + v * 0.19)))[..., None]
    # Reflections from the cylindrical bulb aperture break up the otherwise
    # uniform grid. The wall of the cup occludes the extreme upper return.
    throat = np.hypot((u - 0.19) * 1.36, v - 0.53)
    glint = np.exp(-(((throat - 0.166) / 0.048) ** 2)) * (1 - amber)
    tint *= (1 + glint * (0.14 + 0.12 * tooling) - 0.17 * bead)[..., None]
    metal += (0.17 * glint + 0.10 * pearl)[..., None]
    metal *= (1 - 0.28 * np.exp(-(((v - 0.12) / 0.097) ** 2)))[..., None]
    output_dir.mkdir(parents=True, exist_ok=True)
    save_rgb(output_dir / "turn_lamp_front_albedo.png", metal)
    save_rgb(output_dir / "turn_lamp_normal.png", (normal + 1) * 0.5)
    save_rgb(output_dir / "turn_lamp_cover.png", tint)
    # The small position lamp lights the silver cup. Less light reaches
    # the wraparound reflector, with a glint on each moulded prism.
    diffuse = np.exp(-((u - 0.24) / 0.33) ** 2 - ((v - 0.51) / 0.35) ** 2)
    filament = np.exp(-((u - 0.21) / 0.104) ** 2 - ((v - 0.53) / 0.148) ** 2)
    scatter = (0.13 + 0.47 * diffuse + 0.16 * glint) * face
    scatter *= (1 - amber) * (1 + 0.17 * tooling) + amber * cell
    scatter *= 1 - 0.35 * shelf - 0.19 * bead + 0.14 * lip
    save_rgb(
        output_dir / "position_lamp_emission.png",
        scatter[..., None] * np.array([1.0, 0.466, 0.085])
        + filament[..., None] * np.array([0.59, 0.36, 0.13]),
    )


def draw_headlamp(tex):
    def norm(rows):
        return rows / np.linalg.norm(rows, axis=-1, keepdims=True)

    # Reconstruct the pressed lens surface from its three spreader zones.
    # Normals vary under the real light/probe and preserve the clear outer glass.
    width, height = 768, 432
    u, v = np.meshgrid(
        (np.arange(width) + 0.5) / width, (np.arange(height) + 0.5) / height
    )
    edge = np.minimum(np.minimum(u, 1 - u) * 0.238, np.minimum(v, 1 - v) * 0.132)
    face = transition(0.0017, 0.0058, edge)
    corner = np.exp(-(((edge - 0.0034) / 0.0010) ** 2))
    body = v - 0.48
    top = 1 - transition(0.23, 0.252, v)
    lower = transition(0.646, 0.674, v)
    band = transition(0.22, 0.29, v) * (1 - transition(0.635, 0.69, v))

    def scallop(q):
        # The die makes rounded ridges with steeper sides between adjacent cells.
        return np.cos(2 * np.pi * q) * 0.75 + 0.25 * np.cos(4 * np.pi * q)

    centre = scallop(
        u * 28.0 + 0.12 * np.sin(np.pi * body) + 0.55 * np.sin(3.5 * np.pi * u)
    )
    high = scallop(u * 37.0 + 0.165 * v)
    low = scallop(
        u * 28.4 - 0.47 * np.sin(2 * np.pi * v) + 0.39 * np.cos(np.pi * u * 4)
    )
    shoulders = np.exp(-(((u - 0.092) / 0.075) ** 2)) + np.exp(
        -(((u - 0.92) / 0.076) ** 2)
    )
    side = scallop(3.6 * v + 0.34 * u)
    horizon = 0.115 * np.sin(np.pi * (u - 0.16))
    cross = v - 0.60 + horizon
    lens = top * 0.00042 * high + band * 0.00058 * centre + lower * 0.00063 * low
    lens += shoulders * (0.00053 * side + 0.00025 * centre)
    lens += (
        0.00029 * np.cos(2 * np.pi * (2.8 * v + 0.17 * np.cos(2 * np.pi * u))) * band
    )
    # Horizontal transitions in the low-beam fan and rolled perimeter kick.
    lens += 0.00054 * np.exp(-(((v - 0.247) / 0.008) ** 2)) + 0.00063 * np.exp(
        -(((v - 0.658) / 0.010) ** 2)
    )
    lens += 0.00044 * np.exp(-(((v - 0.858) / 0.013) ** 2)) * lower + 0.00056 * corner
    # The pressing rolls into a bevel just inside the clear glass edge.
    # Rounded internal corners, distinct from the outer seal.
    dx_in = np.abs(u - 0.5) * 0.238 - 0.091
    dy_in = np.abs(v - 0.5) * 0.132 - 0.041
    offset = np.hypot(np.maximum(dx_in, 0), np.maximum(dy_in, 0)) - 0.016
    roll = np.exp(-((offset / 0.0039) ** 2))
    kick = v - 0.59 + (u - 0.51) * 0.22
    lens += 0.00074 * roll + 0.00083 * np.exp(-((kick / 0.047) ** 2))
    # The lower spreader sweeps up toward the outer edge. Its vertical
    # flutes continue across the step.
    sweep = v - 0.59 + 0.25 * (u - 0.5) - 0.022 * centre
    flute = np.cos(2 * np.pi * (37 * u + 0.16 * centre + 0.092 * side))
    fan = np.exp(-((sweep / 0.128) ** 2))
    lens += fan * (0.00032 * flute + 0.00065)
    dy, dx = np.gradient(face * lens, 0.132 / height, 0.238 / width)
    n = norm(np.stack((-dx, -dy, np.ones_like(dx)), axis=-1))
    save_rgb(tex / "headlight_glass_normal.png", (1 + n) * 0.5)

    # Flutes stamped into the upper and lower lobes of the aluminium bowl.
    # Their pitch and axis change across the cut-off. A large central
    # parabola still supplies the main change in reflection with viewpoint.
    phi = np.arctan2((v - 0.50) * 0.132, (u - 0.50) * 0.238)
    r = np.hypot((u - 0.50) * 0.238, (v - 0.50) * 0.132)
    draw = transition(0.013, 0.034, r)
    press = 0.00039 * np.cos(9 * phi + 0.54 * np.cos(3 * phi)) * draw
    press += 0.00038 * np.cos(2 * np.pi * (7.4 * u + 0.18 * np.cos(np.pi * v))) * lower
    press += (
        0.00037
        * np.cos(2 * np.pi * (4.25 * v + 0.16 * np.sin(2 * np.pi * u)))
        * (top + lower)
    )
    press += (
        0.00128
        * np.exp(-(((cross) / 0.044) ** 2))
        * (1 - transition(0.39, 0.5, np.abs(u - 0.5)))
    )
    press += 0.00028 * np.cos(2 * np.pi * (u * 15.4 - 0.13 * v)) * (1 - top) * draw
    # Uneven distribution of the upper and lower spreading sections.
    press += 0.00059 * np.cos(18 * phi + 0.9 * np.cos(2 * phi)) * draw * lower
    press += 0.00145 * np.exp(-(((v - 0.29 - 0.15 * (u - 0.4)) / 0.074) ** 2))
    dy, dx = np.gradient(press, 0.132 / height, 0.238 / width)
    n = norm(np.stack((-dx, -dy, np.ones_like(dx)), axis=-1))
    save_rgb(tex / "headlamp_reflector_normal.png", (1 + n) * 0.5)
    # A shadowed socket, a rolled lip and a matte adhesive bead are local;
    # changing sun or surrounding scenery still changes the rest of the bowl.
    socket = transition(0.014, 0.021, r)
    al = (0.89 + 0.028 * draw * np.cos(9 * phi - 0.12)) * (0.37 + 0.63 * socket)
    al *= 0.86 + 0.14 * transition(0.002, 0.009, edge)
    # Deep shade under the visor, bright cut facet below, folded-in lip.
    al *= 1 - 0.32 * transition(0.70, 0.90, v)
    al *= 1 - 0.18 * np.exp(-(((v - 0.33) / 0.14) ** 2))
    al += 0.10 * fan * draw
    # The cap shades the lower wall immediately behind the bulb shroud.
    shroud = np.exp(-(((u - 0.5) / 0.27) ** 2 + ((v - 0.65) / 0.16) ** 2))
    al *= 1 - 0.42 * shroud
    al *= 0.94 + 0.07 * np.cos(11 * phi) * draw + 0.13 * roll
    save_rgb(
        tex / "headlamp_reflector_finish.png",
        al[..., None] * np.array([0.982, 0.991, 1.0]),
    )
    # The light path through each flute is longest near its edges.
    ridges = centre * band + high * top + low * lower
    prism = 0.5 + 0.5 * ridges
    shade = 0.965 - 0.16 * (1 - face) - 0.11 * corner
    shade -= 0.138 * (1 - prism) + 0.09 * shoulders
    # Two secondary bands carry a denser cross-cut section near the bottom.
    phase = 2 * np.pi
    tool = np.sin(phase * (v * 14.0 + 0.15 * low))
    shade += 0.071 * tool * (top + lower) + 0.046 * np.sin(phase * u * 31)
    shade += 0.088 * np.exp(-(((edge - 0.006) / 0.0013) ** 2))
    shade -= 0.107 * lower + 0.14 * np.exp(-(((v - 0.96) / 0.04) ** 2))
    shade += 0.092 * np.cos(phase * (v * 4.5 + 0.25 * centre)) * lower
    shade += 0.106 * roll - 0.084 * np.exp(-((kick / 0.028) ** 2))
    shade += 0.048 * np.cos(phase * 28 * u + 0.11 * tool)
    # Mould seam encircling the optical aperture, inside the aluminium bezel.
    recess = np.exp(-(((offset - 0.003) / 0.0016) ** 2))
    shade += (0.081 + 0.089 * flute) * fan - 0.185 * recess
    shade -= 0.102 * np.exp(-(((v - 0.33) / 0.115) ** 2))
    save_rgb(
        tex / "headlight_glass_albedo.png",
        shade[..., None] * np.array([1.0, 0.996, 0.965]),
    )

    # Ingress of light is highest in the clear centres. The narrow parting
    # lines and milled corners scatter a little more of the incident light.
    trans = (
        0.977
        - 0.049 * (1 - face)
        - 0.072 * corner
        - 0.017 * (0.5 + 0.5 * centre) * band
    )
    trans -= 0.121 * roll
    # Extra internal scattering on the cross-cut lower prisms. Retain some
    # transmission even here, so the backing moves relative to the glass.
    trans -= 0.05 * fan * (1 + 0.70 * flute) * face * draw
    trans -= 0.072 * np.exp(-(((v - 0.165) / 0.085) ** 2)) * face
    trans -= 0.027 * np.exp(-(((v - 0.247) / 0.014) ** 2)) + 0.03 * np.exp(
        -(((v - 0.658) / 0.016) ** 2)
    )
    save_rgb(
        tex / "headlamp_glass_transmission.png", np.repeat(trans[..., None], 3, axis=2)
    )

    # Warm H4 light scattered by the flutes, with a diagonal fan
    # and a second reflection from the bottom half of the parabolic bowl.
    x, y = (u - 0.5) * 2, (v - 0.5) * 2
    beam = np.exp(-1.9 * x * x - 2.5 * (y + 0.03) ** 2)
    bounce = np.exp(-1.4 * x * x - 32 * (y + 0.45 - 0.40 * x * x) ** 2)
    arc = np.exp(-(((np.hypot(x * 0.80, y) - 0.73) / 0.12) ** 2))
    light = (0.026 + 0.228 * beam + 0.18 * bounce) * (0.92 + 0.32 * ridges)
    light += 0.201 * fan * (1 + 0.64 * flute)
    light += 0.084 * arc * (0.8 + 0.28 * low)
    light += 0.062 * roll + 0.059 * top * (0.83 + 0.39 * high)
    light *= 1 + 0.027 * tool + 0.145 * np.cos(11 * phi) * draw
    light *= face * (1 - 0.35 * corner)
    light *= 1 - 0.58 * transition(0.0, 0.005, offset)
    # The core stays close to white, with the warmer return on the flutes.
    core = np.exp(-12 * (x - 0.064) ** 2 - 20 * (y + 0.038) ** 2)
    save_rgb(
        tex / "headlamp_emission.png",
        light[..., None] * np.array([1.0, 0.735, 0.453])
        + core[..., None] * np.array([0.83, 0.79, 0.68]),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=TEXTURES)
    args = parser.parse_args()
    draw_lens(TEXTURES / "turn_lamp_albedo.png", args.output_dir)
    draw_headlamp(args.output_dir)


if __name__ == "__main__":
    main()
