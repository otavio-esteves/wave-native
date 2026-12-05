"""Cook the fixed 44 × 72 m test pad, surface paint and a daylight probe."""

import json
import math
import struct
import sys
from pathlib import Path

from inspection_canopy import CANOPY_FINISHES, canopy_triangles

OUT = Path(sys.argv[1])
SURFACES = Path(__file__).resolve().parents[2] / "assets/yard"
OUT.mkdir(parents=True, exist_ok=True)
# glTF baseColorFactor values are linear RGB.
colors = {
    "asphalt": (0.36, 0.36, 0.36),
    "paint": (0.62, 0.64, 0.60),
    "amber": (0.94, 0.51, 0.034),
    "reflector": (0.94, 0.51, 0.034),
    "concrete": (0.83, 0.81, 0.79),
    "rubber": (0.035, 0.045, 0.047),
    "steel": (0.23, 0.26, 0.26),
}
colors.update({name: finish[0] for name, finish in CANOPY_FINISHES.items()})
faces = {k: [] for k in colors}


def polygon(material, vertices):
    a, b, c = vertices[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    cross = [
        u[(i + 1) % 3] * v[(i + 2) % 3] - u[(i + 2) % 3] * v[(i + 1) % 3]
        for i in range(3)
    ]
    normal = tuple(x / math.hypot(*cross) for x in cross)
    for i in range(1, len(vertices) - 1):
        faces[material].extend((p, normal) for p in (a, vertices[i], vertices[i + 1]))


def box(material, x, y, z, sx, sy, sz):
    points = [
        (x + i * sx / 2, y + j * sy / 2, z + k * sz / 2)
        for k in (-1, 1)
        for j in (-1, 1)
        for i in (-1, 1)
    ]
    for side in (
        (0, 2, 3, 1),
        (4, 5, 7, 6),
        (0, 4, 6, 2),
        (1, 3, 7, 5),
        (2, 6, 7, 3),
        (0, 1, 5, 4),
    ):
        polygon(material, [points[i] for i in side])


def paint(x, z, width, length, material="paint", y=0.012):
    polygon(
        material,
        [
            (x - width / 2, y, z - length / 2),
            (x - width / 2, y, z + length / 2),
            (x + width / 2, y, z + length / 2),
            (x + width / 2, y, z - length / 2),
        ],
    )


# The coarse per-vertex variation keeps the aggregate scan from repeating
# identically across the entire pad. The Jolt surface is still planar.
for row in range(24):
    for col in range(16):
        x, z = -22.5 + col * 45 / 16, -36.5 + row * 73 / 24
        dx, dz = 45 / 16, 73 / 24
        polygon("asphalt", [(x, 0, z), (x, 0, z + dz), (x + dx, 0, z + dz), (x + dx, 0, z)])
# Continuous barriers share their inner faces with the Jolt colliders.
for sign in (-1, 1):
    box("concrete", sign * 22.25, 0.5, 0, 0.5, 1, 73)
    box("concrete", 0, 0.5, sign * 36.25, 44, 1, 0.5)
    for z in range(-34, 36, 4):
        box("reflector", sign * 22.003, 0.78, z, 0.014, 0.115, 0.72)
    for x in range(-20, 22, 4):
        box("reflector", x, 0.78, sign * 36.003, 0.72, 0.115, 0.014)
    paint(sign * 20.4, 0, 0.22, 68, "amber")
    paint(0, sign * 34, 40.8, 0.22, "amber")

# Acceleration lane, segmented centre line and chevrons.
for z in range(-30, 32, 6):
    paint(-6.2, z, 0.20, 2.9)
for z in (-23, 0, 23):
    polygon(
        "paint",
        [
            (-2.1, 0.015, z + 0.5),
            (-2.1, 0.015, z + 0.95),
            (0, 0.015, z - 0.50),
            (0, 0.015, z - 0.95),
        ],
    )
    polygon(
        "paint",
        [
            (0, 0.015, z - 0.95),
            (0, 0.015, z - 0.5),
            (2.1, 0.015, z + 0.95),
            (2.1, 0.015, z + 0.5),
        ],
    )
for i in range(14):
    for row in range(2):
        if (i + row) % 2 == 0:
            paint(-4.725 + 0.70 * i, 13.0 + 0.70 * row, 0.70, 0.70)
# Reversing bays and turning circle.
for z in range(3, 30, 3):
    paint(16.6, z, 5.4, 0.13)
paint(19.24, 15, 0.13, 24.1)
for seg in range(72):
    a, b = seg * math.tau / 72, (seg + 1) * math.tau / 72
    polygon(
        "amber",
        [
            (11 + r * math.sin(t), 0.012, -17 + r * math.cos(t))
            for t, r in ((a, 6), (b, 6), (b, 5.76), (a, 5.76))
        ],
    )
# Short distance marks at the edge of the braking strip.
for z in range(-29, 31, 2):
    paint(-19.6, z, 1.45 if z % 10 == 1 else 0.65, 0.12)

# Simple scenery beyond the barrier gives landmarks in both directions.
for x in (-26.2, 26.2):
    for z in (-28, 0, 28):
        box("steel", x, 3.8, z, 0.16, 7.6, 0.16)
        inward = -math.copysign(1, x)
        box("steel", x + inward * 0.78, 7.6, z, 1.72, 0.13, 0.11)
        box("rubber", x + inward * 1.52, 7.51, z, 0.68, 0.17, 0.4)
for material, a, b, c in canopy_triangles():
    polygon(material, (a, b, c))

blob = bytearray()
views, accessors = [], []


def view(data, *, target=None):
    blob.extend(bytes((-len(blob)) % 4))
    views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data)})
    if target is not None:
        views[-1]["target"] = target
    blob.extend(data)
    return len(views) - 1


def accessor(rows, position=False):
    count = len(rows[0])
    acc = {
        "bufferView": view(b"".join(struct.pack("<" + "f" * count, *p) for p in rows), target=34962),
        "componentType": 5126,
        "count": len(rows),
        "type": f"VEC{count}",
    }
    if position:
        acc.update(min=list(map(min, zip(*rows))), max=list(map(max, zip(*rows))))
    accessors.append(acc)
    return len(accessors) - 1


images, textures = [], []


def texture(filename, clamp=False):
    image_index = len(images)
    mime = "image/png" if filename.endswith(".png") else "image/jpeg"
    images.append({"bufferView": view((SURFACES / filename).read_bytes()), "mimeType": mime})
    textures.append({"source": image_index})
    if clamp:
        textures[-1]["sampler"] = 0
    return {"index": len(textures) - 1}


def surface_mapping(verts, normals, scale):
    # On the floor +V runs towards +Z. On each vertical wall it runs down.
    # glTF reconstructs the bitangent as cross(normal, tangent.xyz) * tangent.w.
    uvs, tangents = [], []
    for (x, y, z), (nx, ny, nz) in zip(verts, normals):
        if abs(ny) > 0.5:
            u, v = x, z
            tangent = (1, 0, 0, -ny)
        elif abs(nx) > 0.5:
            u, v = z, -y
            tangent = (0, 0, 1, nx)
        else:
            u, v = x, -y
            tangent = (1, 0, 0, -nz)
        uvs.append((u / scale, v / scale))
        tangents.append(tangent)
    return {"TEXCOORD_0": accessor(uvs), "TANGENT": accessor(tangents)}


materials, primitives = [], []
surface_textures = {}
visibility = texture("gol_ground_visibility.png", clamp=True)
for name, color in colors.items():
    pbr = {"baseColorFactor": [*color, 1], "metallicFactor": 0, "roughnessFactor": 0.86}
    verts, normals = zip(*faces[name])
    attrs = {"POSITION": accessor(verts, True), "NORMAL": accessor(normals)}
    material = {"name": name, "pbrMetallicRoughness": pbr}
    if name == "canopy_skylight":
        material["emissiveFactor"] = [0.81, 0.78, 0.69]
    if name in CANOPY_FINISHES:
        _, pbr["metallicFactor"], pbr["roughnessFactor"] = CANOPY_FINISHES[name]
    if name in ("asphalt", "concrete"):
        # Physical tile widths from the scanned materials, converted to metres.
        scale = 4.04 if name == "asphalt" else 1.59
        attrs.update(surface_mapping(verts, normals, scale))
        pbr["baseColorTexture"] = texture(name + "_color.jpg")
        material["normalTexture"] = {**texture(name + "_normal.jpg"), "scale": 0.65}
        arm = texture(name + "_arm.jpg")
        surface_textures[name] = (pbr["baseColorTexture"], material["normalTexture"], arm)
        if name == "asphalt":
            tones = []
            for x, _, z in verts:
                tone = 0.81 + 0.10 * math.sin(x * .35 + z * .09) + 0.07 * math.cos(z * .23 - x * .14)
                tones.append((tone, tone, tone))
            attrs["COLOR_0"] = accessor(tones)
        material["occlusionTexture"] = arm
        pbr["roughnessFactor"] = 1
        pbr["metallicRoughnessTexture"] = arm
    elif name == "workshop_render":
        attrs.update(surface_mapping(verts, normals, 1.59))
        color_map, grain, arm = surface_textures["concrete"]
        pbr["baseColorTexture"] = color_map
        pbr["metallicRoughnessTexture"] = arm
        material["normalTexture"] = {**grain, "scale": 0.40}
    elif name in ("paint", "amber", "reflector"):
        # Paint sits on the same aggregate, with the road normal and roughness
        # continuing across the edge of each stripe.
        attrs.update(surface_mapping(verts, normals, 4.04))
        _, grain, arm = surface_textures["asphalt"]
        material["normalTexture"] = {**grain, "scale": 0.4}
        pbr["metallicRoughnessTexture"] = arm
    if name in ("asphalt", "paint", "amber"):
        # The second coordinate set is the fixed yard plane in metres. At
        # runtime only its occlusion transform follows the car.
        attrs["TEXCOORD_1"] = accessor([(x, z) for x, _, z in verts])
        material["occlusionTexture"] = {
            **visibility, "texCoord": 1, "extensions": {"KHR_texture_transform": {
                "scale": [1 / 6, 1 / 8], "offset": [0.5, 0.5]}}
        }
    primitives.append({"attributes": attrs, "material": len(materials)})
    materials.append(material)

doc = {
    "asset": {"version": "2.0", "generator": "Wave test pad"},
    "scene": 0,
    "scenes": [{"nodes": [0]}],
    "nodes": [{"mesh": 0}],
    "meshes": [{"primitives": primitives}],
    "materials": materials,
    "textures": textures,
    "samplers": [{"wrapS": 33071, "wrapT": 33071}],
    "extensionsUsed": ["KHR_texture_transform"],
    "images": images,
    "buffers": [{"byteLength": len(blob)}],
    "bufferViews": views,
    "accessors": accessors,
}
meta = json.dumps(doc, separators=(",", ":")).encode()
meta += b" " * ((-len(meta)) % 4)
blob.extend(bytes((-len(blob)) % 4))
(OUT / "yard.glb").write_bytes(
    struct.pack("<4sII", b"glTF", 2, 28 + len(meta) + len(blob))
    + struct.pack("<I4s", len(meta), b"JSON")
    + meta
    + struct.pack("<I4s", len(blob), b"BIN\0")
    + blob
)
