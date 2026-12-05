"""Draw the instrument face and tailgate lettering used by the Gol's glTF."""
import argparse
from math import cos, radians, sin
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TEXTURES = Path(__file__).resolve().parents[2] / "assets/gol/source/textures"
INK = (244, 236, 212)
GRAPHITE = (29, 30, 28)
DARK = (18, 19, 18)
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


def odometer(g, x, y, digits, size):
    width = round(size * 0.78)
    for i, ch in enumerate(digits):
        left = x + i * width
        g.rectangle((left, y, left+width-2, y+size+4), fill=(13, 14, 14), outline=(61, 61, 57))
        centered(g, (left + width/2, y + size/2 + 3), ch, size)


def auxiliary(g, x, y, mode):
    c = (x, y + 65)
    g.rounded_rectangle((x-90,y-85,x+90,y+85),radius=8,fill=(30,31,29),outline=(58,58,54),width=3)
    for i in range(11):
        theta = 125 - 7 * i
        color = ORANGE if (i <= 2 if mode == "fuel" else i >= 8) else INK
        g.line([radial(c, 103, theta),radial(c, 92 if i % 5 else 85, theta)],fill=color,width=3)
    for angle,label in [(125,"0" if mode=="fuel" else "50"), (55,"1" if mode=="fuel" else "130")]:
        centered(g,radial(c,125,angle),label,16)
    # Passive side gauges at their indicated fuel and temperature levels.
    needle_end = radial(c, 95, 72 if mode == "fuel" else 91)
    g.polygon([(x-4,y+65),needle_end,(x+4,y+65)],fill=ORANGE)
    g.ellipse((x-7, y+58, x+7, y+72), fill=(13,14,13))
    if mode == "fuel":
        g.rectangle((x-10,y+5,x+5,y+26), outline=INK,width=2)
        g.rectangle((x-7,y+8,x+2,y+14),outline=INK)
        g.line([(x+5,y+10),(x+12,y+14),(x+12,y+23),(x+16,y+23),(x+16,y+9),(x+11,y+5)], fill=INK,width=2)
    else:
        g.line((x,y+5,x,y+21),fill=INK,width=3)
        g.ellipse((x-4,y+18,x+4,y+26),fill=INK)
        for j in [0,1]:
            g.line([(x-15+i*5,y+28+j*5+(i%2)*2) for i in range(7)], fill=INK,width=2)


def draw_cluster(destination):
    face = Image.new("RGB", (1200, 468), (20, 21, 20))
    g = ImageDraw.Draw(face)
    c = (600, 240)
    g.rounded_rectangle((10,10,1189,457),radius=22,fill=(19,20,19),outline=(51,51,48),width=5)
    for radius, color in [(223,(9,10,9)),(217,(59,60,55)),(214,GRAPHITE)]:
        g.ellipse((c[0]-radius,c[1]-radius,c[0]+radius,c[1]+radius),fill=color)
    for i in range(101):
        angle = -135 - 2.7 * i
        major = i % 10 == 0
        half = i % 5 == 0
        g.line([radial(c,199,angle), radial(c,177 if major else 183 if half else 191,angle)],
               fill=INK if half else (169,168,159),width=5 if major else 3)
        if major:
            centered(g,radial(c,151,angle),str(i*2),34,bold=True)
    odometer(g,535,154,"046217",26)
    odometer(g,555,273,"0124",24)
    centered(g,(600,210),"km/h",17)
    for x, mode in [(251,"fuel"),(950,"temp")]:
        auxiliary(g, x, 194, mode)
    for k in range(6):
        x=473+k*48
        g.rounded_rectangle((x,413,x+39,433),radius=3,fill=(44,35,32) if k in (1,2) else (31,39,33))
    face.save(destination/"cluster.png",optimize=True)
    # Raised silver type over a black carrier on the left of the tailgate.
    word=Image.new("RGBA",(600,76),(0,0,0,0))
    g=ImageDraw.Draw(word)
    g.rounded_rectangle((2,3,597,72),radius=10,fill=(28,26,25,255))
    centered(g,(300,41),"VOLKSWAGEN",65,(207,205,197,255),True)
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
               anchor="mm",fill=(215,209,195,255),stroke_width=4,stroke_fill=(34,32,31,255))
    badge.save(destination/"model_1000.png",optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=TEXTURES)
    destination = parser.parse_args().output_dir
    destination.mkdir(parents=True, exist_ok=True)
    draw_cluster(destination)
