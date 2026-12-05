"""Geometry shared by the inspection shelter mesh and the daylight reflection bake."""

import math

# Linear diffuse RGB, metallic factor, perceptual roughness.
CANOPY_FINISHES = {
    "canopy_frame": ((0.18, 0.178, 0.155), 0.28, 0.46),
    "canopy_zinc": ((0.44, 0.46, 0.44), 0.66, 0.48),
    "canopy_skylight": ((0.75, 0.72, 0.63), 0.0, 0.38),
    "canopy_roof": ((0.63, 0.62, 0.56), 0.15, 0.55),
    "canopy_footing": ((0.31, 0.285, 0.246), 0.0, 0.91),
    "workshop_render": ((0.65, 0.59, 0.50), 0.0, 0.87),
    "workshop_shutter": ((0.28, 0.31, 0.29), 0.25, 0.57),
    "canopy_diffuser": ((0.78, 0.79, 0.72), 0.0, 0.39),
}


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(v):
    length = math.hypot(*v)
    return tuple(c / length for c in v)


def _quad(material, a, b, c, d):
    yield material, a, b, c
    yield material, a, c, d


def _member(material, start, end, width, depth):
    """Rectangular hollow section with its wide axis horizontal, sizes in metres."""
    axis = _unit(tuple(b - a for a, b in zip(start, end)))
    across = (1, 0, 0) if abs(axis[1]) > 0.9999 else _unit(_cross((0, 1, 0), axis))
    up = _cross(axis, across)
    rings = []
    for point in (start, end):
        rings.append([tuple(p + w * width * u / 2 + h * depth * v / 2
                            for p, u, v in zip(point, across, up))
                      for w, h in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    a, b = rings
    yield from _quad(material, *reversed(a))
    yield from _quad(material, *b)
    for i in range(4):
        j = (i + 1) % 4
        yield from _quad(material, a[i], a[j], b[j], b[i])


def _box(material, x, y, z, width, height, length):
    yield from _member(material, (x, y - height / 2, z), (x, y + height / 2, z), width, length)


def _gusset(x, y, z, at_top):
    # Tapered splice plates welded to each side of the chord.
    direction = -1 if at_top else 1
    for face in (-1, 1):
        front = z + face * 0.139
        corners = [(x - 0.37, y, front), (x + 0.37, y, front),
                   (x + 0.12, y + direction * 0.32, front),
                   (x - 0.12, y + direction * 0.32, front)]
        if direction != face:
            corners.reverse()
        yield from _quad("canopy_frame", *corners)
        for dx in (-0.10, 0.10):
            yield from _box("canopy_zinc", x + dx, y + direction * 0.12,
                            front + face * 0.018, 0.043, 0.043, 0.034)


def _chord(y, z, width, depth):
    # Rolled flanges catch grazing light on either side of the recessed web.
    for side in (-1, 1):
        level = y + side * (depth / 2 - 0.016)
        yield from _member("canopy_frame", (-23, level, z), (23, level, z), width, 0.032)
    yield from _member("canopy_frame", (-23, y, z), (23, y, z), 0.028, depth - 0.064)


def _column(x, z, top):
    # The column flanges face the span. Grouted plinth and anchors rise above the wall.
    yield from _member("canopy_footing", (x, 0, z), (x, 1.22, z), 0.92, 0.82)
    yield from _member("canopy_zinc", (x, 1.22, z), (x, 1.27, z), 0.78, 0.66)
    for side in (-1, 1):
        face = x + side * 0.26
        yield from _member("canopy_frame", (face, 1.27, z), (face, top, z), 0.035, 0.41)
        for fore in (-1, 1):
            pin = (x + side * 0.33, z + fore * 0.24)
            yield from _member("canopy_zinc", (pin[0], 1.27, pin[1]), (pin[0], 1.35, pin[1]), 0.065, 0.065)
    yield from _member("canopy_frame", (x, 1.27, z), (x, top, z), 0.487, 0.027)


def _deck_height(z):
    # Both roof planes drain away from the raised daylight slot.
    return 7.18 - abs(z - 17.6) * 0.092


def _truss(z):
    eave = _deck_height(z) - 0.26
    lower = eave - 2.0
    span = 46.0
    bays = 12
    bay = span / bays
    for x in (-23.0, 23.0):
        yield from _column(x, z, eave)
        knee = x - math.copysign(2.15, x)
        yield from _member("canopy_frame", (x, lower - 1.16, z), (knee, lower, z), 0.185, 0.185)
    for y, width, depth in ((lower, 0.27, 0.265), (eave, 0.29, 0.22)):
        yield from _chord(y, z, width, depth)
    for i in range(bays):
        x = -23 + i * bay
        y0, y1 = (lower, eave) if i % 2 == 0 else (eave, lower)
        yield from _member("canopy_frame", (x, y0, z), (x + bay, y1, z), 0.13, 0.14)
        if i:
            yield from _gusset(x, y0, z, at_top=i % 2 == 1)
            yield from _member("canopy_frame", (x, lower + 0.11, z), (x, eave - 0.10, z), 0.07, 0.08)
    # Linear fixtures bolted underneath the lower chord, with a recessed opal lens.
    for x in (-12, 0, 12):
        yield from _member("canopy_zinc", (x - 0.88, lower - 0.18, z), (x + 0.88, lower - 0.18, z), 0.225, 0.125)
        yield from _member("canopy_diffuser", (x - 0.82, lower - 0.252, z), (x + 0.82, lower - 0.252, z), 0.17, 0.024)


def _roof(z0, z1):
    # Fold the sheet itself. The light underside and the zinc edges remain visible from below.
    half_span = 23.75
    ribs = 152
    pitch = 2 * half_span / ribs
    profile = ((0, 0), (0.15, 0.052), (0.42, 0.052), (0.57, 0), (1, 0))
    for i in range(ribs):
        origin = -half_span + i * pitch
        # Corrugated opal sheets let diffuse daylight into both runs of the bay.
        opal = (i % 32) in range(7, 13)
        underside = "canopy_skylight" if opal else "canopy_roof"
        topside = "canopy_skylight" if opal else "canopy_zinc"
        for (u0, h0), (u1, h1) in zip(profile, profile[1:]):
            x0, x1 = origin + u0 * pitch, origin + u1 * pitch
            a = (x0, _deck_height(z0) + h0, z0)
            b = (x1, _deck_height(z0) + h1, z0)
            c = (x1, _deck_height(z1) + h1, z1)
            d = (x0, _deck_height(z1) + h0, z1)
            yield from _quad(underside, a, b, c, d)
            top = tuple((x, y + 0.014, z) for x, y, z in (d, c, b, a))
            yield from _quad(topside, *top)

    # Light-gauge purlins run down the roof and tie adjacent trusses together.
    for j in range(-6, 7):
        x = j * 3.81
        yield from _member("canopy_frame", (x, _deck_height(z0) - 0.08, z0),
                           (x, _deck_height(z1) - 0.08, z1), 0.105, 0.16)
    # Transverse battens support the folded sheet between the longitudinal purlins.
    courses = math.ceil((z1 - z0) / 1.65)
    for row in range(courses):
        z = z0 + (row + 0.5) / courses * (z1 - z0)
        y = _deck_height(z) - 0.033
        yield from _member("canopy_zinc", (-half_span, y, z), (half_span, y, z), 0.07, 0.065)
    for z in (z0, z1):
        y = _deck_height(z) - 0.05
        yield from _member("canopy_zinc", (-half_span, y, z), (half_span, y, z), 0.15, 0.265)
    # Folded gutter and square downpipes at the low outer eave.
    drain_z = z0 - 0.14 if z1 < 17.6 else z1 + 0.14
    level = _deck_height(drain_z)
    yield from _member("canopy_zinc", (-half_span, level - 0.20, drain_z),
                       (half_span, level - 0.20, drain_z), 0.27, 0.07)
    lip = drain_z + math.copysign(0.11, drain_z - 17.6)
    yield from _member("canopy_zinc", (-half_span, level - 0.11, lip),
                       (half_span, level - 0.11, lip), 0.045, 0.16)
    for x in (-23.24, 23.24):
        column_z = drain_z + math.copysign(0.9, 17.6 - drain_z)
        yield from _member("canopy_zinc", (x, level - 0.18, drain_z),
                           (x, level - 0.84, column_z), 0.14, 0.14)
        yield from _member("canopy_zinc", (x, level - 0.84, column_z),
                           (x, 1.15, column_z), 0.14, 0.14)
    for x in (-half_span, half_span):
        yield from _member("canopy_zinc", (x, _deck_height(z0) - 0.05, z0),
                           (x, _deck_height(z1) - 0.05, z1), 0.13, 0.25)


def canopy_triangles():
    """Yield outward-wound (finish, a, b, c) triangles in Wave world space."""
    frames = (6.15, 10.9, 15.55, 19.7, 24.8)
    for z in frames:
        yield from _truss(z)
    for z0, z1 in ((5.4, 16.15), (19.05, 25.55)):
        yield from _roof(z0, z1)

    # Sparse ties brace the two halves around the open strip.
    for x in (-15.25, 0, 15.25):
        yield from _member("canopy_frame", (x, _deck_height(15.55) - 0.1, 15.55),
                           (x, _deck_height(19.7) - 0.1, 19.7), 0.105, 0.16)
    # Connect both ends of the frames. The entire driving envelope stays clear.
    for x in (-23, 23):
        for z0, z1 in zip(frames, frames[1:]):
            y0, y1 = _deck_height(z0) - 2.26, _deck_height(z1) - 2.26
            yield from _member("canopy_frame", (x, y0, z0), (x, y1, z1), 0.16, 0.24)
            yield from _member("canopy_frame", (x, y0, z0), (x, y1 + 1.9, z1), 0.10, 0.105)

    yield from _workshop()


def _workshop():
    # The maintenance store sits past the far barrier. Its open bay and the
    # adjoining closed shutter give a physical size reference at the end of the pad.
    x0, x1 = -23.4, -4.1
    front, rear = -39.2, -46.3
    center = (x0 + x1) / 2
    width = x1 - x0
    yield from _box("canopy_footing", center, 0.03, -41.75, width + 0.8, 0.12, 10.3)
    yield from _box("workshop_render", center, 2.06, rear, width, 4.10, 0.2)
    for x in (x0, x1):
        yield from _box("workshop_render", x, 2.06, (front + rear) / 2,
                        0.22, 4.10, front - rear)
    # Piers and the lintel leave true openings through the facade.
    bays = ((-20.0, -15.8), (-14.95, -10.75))
    left = x0
    for lo, hi in bays:
        yield from _box("workshop_render", (left + lo) / 2, 1.42, front,
                        lo - left, 2.84, 0.22)
        left = hi
    yield from _box("workshop_render", (left + x1) / 2, 1.42, front, x1 - left, 2.84, 0.22)
    yield from _box("workshop_render", center, 3.48, front, width, 1.28, 0.22)
    yield from _box("canopy_zinc", center, 4.20, -42.6, width + 0.54, 0.18, 7.95)
    yield from _box("canopy_frame", center, 3.33, front + 0.46, width + 0.82, 0.12, 1.13)

    for index, (lo, hi) in enumerate(bays):
        x = (lo + hi) / 2
        sill = 0.12 if index == 0 else 2.23
        level = (sill + 2.85) / 2
        yield from _box("workshop_shutter", x, level, front - 0.15, hi - lo, 2.85 - sill, 0.09)
        for course in range(math.floor((2.85 - sill) / 0.16)):
            z = front - 0.094
            y = sill + course * 0.16 + 0.07
            yield from _member("workshop_shutter", (lo, y, z), (hi, y, z), 0.042, 0.045)
        yield from _box("canopy_frame", x, sill, front - 0.15, hi - lo, 0.06, 0.13)
    # Recessed bins and high shelves read inside the partly raised door.
    for y in (1.05, 2.20):
        yield from _box("canopy_zinc", -12.8, y, -43.5, 3.9, 0.075, 0.9)
    for x in (-14.2, -13.4, -11.6):
        yield from _box("workshop_shutter", x, 1.36, -43.55, 0.60, 0.55, 0.58)
    # A personnel door and a bank of ventilation louvres on the short wing.
    yield from _box("canopy_frame", -8.96, 1.16, front + 0.12, 1.14, 2.26, 0.08)
    yield from _box("workshop_shutter", -8.96, 1.13, front + 0.17, 1.02, 2.13, 0.04)
    yield from _box("canopy_zinc", -8.59, 1.04, front + 0.21, 0.15, 0.034, 0.06)
    yield from _box("canopy_frame", -6.55, 1.87, front + 0.12, 2.21, 0.95, 0.09)
    for row in range(6):
        y = 1.5 + row * 0.145
        yield from _box("workshop_shutter", -6.55, y, front + 0.20, 2.14, 0.10, 0.12)
