"""Draw the Gol instruments, backlight, heater controls, radio and tailgate lettering."""
import argparse
from math import cos, pi, radians, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TEXTURES = Path(__file__).resolve().parents[2] / "assets/gol/source/textures"
INK = (244, 236, 212)
ORANGE = (203, 82, 24)
FONT = "DejaVuSansCondensed.ttf"
BOLD = "DejaVuSansCondensed-Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def centered(g, xy, text, size, fill=INK, bold=False):
    g.text(xy, text, font=font(size, bold), anchor="mm", fill=fill, stroke_width=0)


def radial(center, radius, deg):
    theta = radians(deg)
    return center[0] + radius * cos(theta), center[1] - radius * sin(theta)


def odometer(g, center_x, top, digits, height):
    # A common recessed window exposes separate drums. Each drum catches a
    # narrow band of light across its crown. The last trip digit counts tenths.
    pitch = round(height * .70)
    left = center_x - len(digits) * pitch // 2
    right = left + len(digits) * pitch
    g.rounded_rectangle((left-4, top-3, right+4, top+height+4), 3,
                        fill=(12, 13, 13), outline=(52, 51, 48), width=2)
    for i, digit in enumerate(digits):
        x = left + i * pitch
        tenths = len(digits) == 4 and i == 3
        for row in range(height):
            crown = sin((row + .5) * pi / height)
            shade = round(121 + 61*crown) if tenths else round(21 + 23*crown)
            g.line((x+1, top+row, x+pitch-2, top+row), fill=(shade, shade, shade-2))
        centered(g, (x + pitch/2, top + height/2), digit, round(height*.94),
                 (34, 31, 30) if tenths else INK)


def auxiliary(g, x, kind):
    # The hubs and pointers are separate parts above this silk screen.
    pivot = (x, 240)
    for step in range(21):
        angle = 145 - 5.5 * step
        danger = step <= 3 if kind == "fuel" else step >= 17
        g.line([radial(pivot, 103, angle), radial(pivot, 103, angle-5.5)],
               fill=ORANGE if danger else INK, width=3)
        if step in (0, 5, 10, 15, 20):
            g.line([radial(pivot, 107, angle), radial(pivot, 96, angle)],
                   fill=ORANGE if danger else INK, width=4)
    for deg, label in [(145, "0" if kind == "fuel" else "50"),
                       (90, "½" if kind == "fuel" else "90"),
                       (35, "1" if kind == "fuel" else "130")]:
        lx, ly = radial(pivot, 125, deg)
        centered(g, (x + .91 * (lx - x), ly), label, 19)
    y = 320
    if kind == "fuel":
        g.rounded_rectangle((x-15,y-15,x+4,y+12),radius=2,outline=INK,width=4)
        g.rectangle((x-10,y-10,x-1,y-2),fill=INK)
        g.line((x-18,y+13,x+8,y+13),fill=INK,width=3)
        g.line([(x+5,y-7),(x+11,y-2),(x+11,y+7),(x+16,y+9),(x+19,y+7),
                (x+19,y-10),(x+12,y-17)], fill=INK,width=3)
    else:
        g.line((x-1,y-17,x-1,y+4),fill=INK,width=4)
        g.ellipse((x-6,y-1,x+4,y+9),fill=INK)
        for dx in (0, 6, 12):
            g.line((x+2,y-15+dx,x+8,y-15+dx),fill=INK,width=2)
        for row in (0, 6):
            g.line([(x-18+i*6,y+12+row+(i%2)*3) for i in range(7)],fill=INK,width=2)


def draw_cluster(destination):
    # 1200 by 468 texels cover the 312 by 121.68 mm face. Its origin, the
    # screen-printed zero and the raised speed pointer share the same pivot.
    face = Image.new("RGB", (1200, 468), (18, 18, 17))
    g = ImageDraw.Draw(face)
    c = (600, 240)
    g.ellipse((c[0]-218,c[1]-218,c[0]+218,c[1]+218),fill=(31, 30, 28))
    for speed in range(0, 201, 5):
        angle = -135 - 270 * speed / 200
        major = speed % 20 == 0
        length = 20 if major else 14 if speed % 10 == 0 else 8
        g.line([radial(c, 206, angle), radial(c, 206-length, angle)],
               fill=INK, width=4 if major else 3)
        if major:
            centered(g, radial(c, 157, angle), str(speed), 35)
    odometer(g, 600, 149, "046217", 29)
    centered(g,(600,271),"km/h",21)
    odometer(g,600,307,"0124",22)
    for x, kind in ((198, "fuel"), (1002, "temp")):
        g.rounded_rectangle((x-113, 76, x+113, 368), 8, fill=(28, 28, 26))
        g.line((x-111, 284, x+111, 284), fill=(13, 14, 13), width=5)
        auxiliary(g, x, kind)
    # Only the translucent ink and the odometer windows transmit the bulbs.
    # The calibration of the pointers is independent of this light mask.
    transmission = face.convert("L").point(lambda code: max(0, (code - 52) * 1.25))
    backlight = Image.new("RGB", face.size, (0, 0, 0))
    backlight.paste((231, 214, 179), (0, 0, *face.size), transmission)
    backlight.save(destination / "cluster_backlight.png", optimize=True)
    face.save(destination / "cluster.png", optimize=True)
    # Raised silver type over a black carrier on the left of the tailgate.
    word=Image.new("RGBA",(600,76),(0,0,0,0))
    g=ImageDraw.Draw(word)
    g.rounded_rectangle((2,3,597,72),radius=10,fill=(28,26,25,255))
    centered(g,(300,41),"VOLKSWAGEN",65,(248,247,242,255),True)
    # The carrier behind the raised metal lettering is transparent on the car.
    opacity = []
    for red in range(256):
        t = min(1.0, max(0.0, (red / 255 - 0.14) / 0.20))
        opacity.append(t * t * (3 - 2 * t))
    red = word.getchannel("R").tobytes()
    alpha = word.getchannel("A").tobytes()
    mask = bytes(int(a * opacity[r]) for a, r in zip(alpha, red))
    word.putalpha(Image.frombytes("L", word.size, mask))
    word.save(destination/"hatch_script.png",optimize=True)
    badge=Image.new("RGBA",(310,120),(0,0,0,0))
    g=ImageDraw.Draw(badge)
    for text, xy, size in [("GOL",(140,44),90), ("1000",(206,94),38)]:
        g.text(xy,text,font=ImageFont.truetype("DejaVuSansCondensed-BoldOblique.ttf",size),
               anchor="mm",fill=(248,247,242,255),stroke_width=4,stroke_fill=(34,32,31,255))
    badge.save(destination/"model_1000.png",optimize=True)


def draw_heater(destination):
    # The printable area of the 198 × 55 mm heater face uses the first
    # 760 × 124 texels. Leave the two through-slots clear of the screen print.
    size = (1024, 256)
    scale = 4
    sheet = Image.new("RGBA", (size[0] * scale, size[1] * scale))
    pen = ImageDraw.Draw(sheet)
    ivory = (193, 189, 176, 255)

    def line(points, width=2.4, color=ivory):
        pixels = [(round(x * scale), round(y * scale)) for x, y in points]
        pen.line(pixels, fill=color, width=int(width * scale), joint="curve")

    def disc(x, y, radius):
        box = (x - radius, y - radius, x + radius, y + radius)
        pen.ellipse(tuple(int(edge * scale) for edge in box), fill=ivory)

    # Fan, upper outlets, footwell and windscreen defrost.
    disc(117, 22, 2.8)
    blade = [(1, 1), (6, 1), (11, -2), (11, -6), (8, -8),
             (4, -8), (2, -6), (3, -3), (1, -1)]
    for quarter in range(4):
        angle = quarter * pi / 2
        points = [((117 + x * cos(angle) - y * sin(angle)) * scale,
                   (22 + x * sin(angle) + y * cos(angle)) * scale) for x, y in blade]
        pen.polygon(points, fill=ivory)

    for center in (275, 438):
        disc(center + 3, 13, 3.4)
        line([(center + 1, 18), (center - 2, 23), (center + 1, 27),
              (center + 8, 27), (center + 11, 32)], width=3.2)
        if center == 275:
            for y in (18, 23):
                line([(center - 14, y), (center - 6, y), (center - 9, y - 2)])
        else:
            line([(center - 12, 19), (center - 6, 25), (center - 11, 24)])
            line([(center - 6, 25), (center - 7, 20)])

    center = 626
    line([(center - 15, 14), (center - 7, 12), (center + 7, 12),
          (center + 15, 14), (center + 10, 29), (center - 10, 29),
          (center - 15, 14)], width=2.5)
    for x in (center - 7, center, center + 7):
        line([(x - 2, 26), (x, 20), (x - 1, 17)], width=1.8)

    for x in range(91, 675):
        color = (43, 132, 195, 255) if x < 375 else (200, 65, 43, 255)
        height = 3.5 + 1.8 * abs((x - 382) / 291)
        box = (x * scale, int((83 - height / 2) * scale),
               (x + 1) * scale, int((83 + height / 2) * scale))
        pen.rectangle(box, fill=color)
    for x in (91, 238, 382, 529, 674):
        top = 73 if x in (91, 674) else 75
        line([(x, 78), (x, top)], width=1.5, color=(162, 160, 149, 255))

    sheet.resize(size, Image.Resampling.LANCZOS).save(
        destination / "control_ink_albedo.png", optimize=True)


def draw_radio(destination):
    # Two scales behind the dial glass. The red needle is a separate mesh.
    sheet = Image.new("RGB", (1024, 160))
    pen = ImageDraw.Draw(sheet)
    for y in range(sheet.height):
        shade = round(30 - 16 * ((y - 80) / 80) ** 2)
        pen.line((0, y, sheet.width, y), (shade, shade + 2, shade + 3))
    cream, amber = (245, 240, 205), (229, 163, 83)
    for y, band, unit, color in [(42, "FM", "MHz", cream), (118, "AM", "kHz", amber)]:
        centered(pen, (45, y), band, 33, color, bold=True)
        centered(pen, (970, y), unit, 24, color, bold=True)
    for i in range(51):
        x = 130 + 15 * i
        major = i % 5 == 0
        length = 18 if major else (9 if i % 2 == 0 else 6)
        pen.line((x, 76, x, 76 - length), cream, 5 if major else 3)
        pen.line((x, 84, x, 84 + length), amber, 4 if major else 3)
    for i, khz in enumerate((530, 600, 700, 900, 1200, 1600)):
        x = 130 + 150 * i
        centered(pen, (x, 36), str(88 + 4 * i), 34, cream, bold=True)
        centered(pen, (x, 124), str(khz), 31, amber, bold=True)
    pen.line((112, 80, 900, 80), (175, 175, 158), 3)
    sheet.save(destination / "radio_dial.png", optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=TEXTURES)
    destination = parser.parse_args().output_dir
    destination.mkdir(parents=True, exist_ok=True)
    draw_cluster(destination)
    draw_heater(destination)
    draw_radio(destination)
