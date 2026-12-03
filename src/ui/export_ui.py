#!/usr/bin/env python3
"""Art pack 15: the new interface (ROBO-262, ROBO-263, ROBO-305) from the approved GUI round 7, plus medals and snowflake.

Usage: export_ui.py <round7 dir> <pack/main dir>   (Pillow)
Copies the round 7 fonts, pads the 112 px weapon and counter renders to 128 px, copies the 32 px UI glyphs and the
16 px inset tiles, fits the menu background to 2048x1024 and draws the 11 medals and the snowflake.
"""
import math
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

r7, out = Path(sys.argv[1]), Path(sys.argv[2])
ui = out / "textures" / "ui"
ui.mkdir(parents=True, exist_ok=True)
(out / "textures" / "medals").mkdir(parents=True, exist_ok=True)

for f in ["Teko-Bold.ttf", "Teko-SemiBold.ttf", "BarlowSemiCondensed-Medium.ttf", "BarlowSemiCondensed-SemiBold.ttf"]:
    shutil.copy(r7 / "assets/fonts" / f, out / "fonts" / f)
shutil.copy(r7 / "assets/fonts/Barlow-OFL.txt", out / "fonts/OFL-Barlow.txt")

for p in sorted((r7 / "assets/icons").glob("*.png")):
    im = Image.open(p).convert("RGBA")
    if im.size == (112, 112):
        tile = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        tile.alpha_composite(im, (8, 8))
        tile.save(ui / p.name, optimize=True)
    elif im.size == (32, 32):
        im.save(ui / p.name, optimize=True)
for p in sorted((r7 / "assets/textures").glob("*.png")):
    Image.open(p).convert("RGBA").save(ui / p.name, optimize=True)

# Menu background: 16:9 source stretched to 2048x1024; the game draws it back at 16:9 (cover)
Image.open(r7 / "assets/maps/menu-floor.png").convert("RGB").resize((2048, 1024), Image.LANCZOS).save(
    ui / "menu-background.png", optimize=True)

S = 4  # supersampling


def finish(im, size):
    return im.resize((size, size), Image.LANCZOS)


def star(d, cx, cy, r, fill, points=5):
    pts = []
    for i in range(points * 2):
        a = -math.pi / 2 + i * math.pi / points
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


RIBBONS = [(232, 52, 58), (47, 123, 255), (255, 166, 55), (90, 87, 78), (225, 225, 225), (57, 160, 100),
           (150, 90, 200), (200, 120, 60), (60, 170, 190), (170, 170, 60), (120, 40, 40)]
METAL = [(176, 168, 150), (150, 150, 155), (196, 150, 70), (176, 168, 150), (150, 150, 155), (196, 150, 70),
         (176, 168, 150), (150, 150, 155), (196, 150, 70), (150, 150, 155), (196, 150, 70)]


def symbol(d, i, c, r, ink):
    cx = cy = c
    if i == 0:
        star(d, cx, cy, r, ink)
    elif i == 1:  # chevrons
        for k in range(3):
            y = cy - r * 0.6 + k * r * 0.5
            d.line([(cx - r * .7, y), (cx, y + r * .4), (cx + r * .7, y)], fill=ink, width=int(r * .2))
    elif i == 2:  # crosshair
        d.ellipse([cx - r * .7, cy - r * .7, cx + r * .7, cy + r * .7], outline=ink, width=int(r * .16))
        d.line([(cx - r, cy), (cx + r, cy)], fill=ink, width=int(r * .14))
        d.line([(cx, cy - r), (cx, cy + r)], fill=ink, width=int(r * .14))
    elif i == 3:  # flag
        d.rectangle([cx - r * .6, cy - r * .8, cx - r * .45, cy + r * .8], fill=ink)
        d.polygon([(cx - r * .45, cy - r * .8), (cx + r * .7, cy - r * .45), (cx - r * .45, cy - r * .1)], fill=ink)
    elif i == 4:  # bolt
        d.polygon([(cx + r * .2, cy - r), (cx - r * .5, cy + r * .1), (cx, cy + r * .1), (cx - r * .2, cy + r),
                   (cx + r * .5, cy - r * .15), (cx, cy - r * .15)], fill=ink)
    elif i == 5:  # ball robot
        d.ellipse([cx - r * .75, cy - r * .75, cx + r * .75, cy + r * .75], fill=ink)
        d.rectangle([cx - r * .45, cy - r * .15, cx + r * .45, cy + r * .05], fill=(20, 20, 20))
    elif i == 6:  # shield
        d.polygon([(cx - r * .7, cy - r * .7), (cx + r * .7, cy - r * .7), (cx + r * .7, cy), (cx, cy + r * .85),
                   (cx - r * .7, cy)], fill=ink)
    elif i == 7:  # two stars
        star(d, cx - r * .45, cy, r * .55, ink)
        star(d, cx + r * .45, cy, r * .55, ink)
    elif i == 8:  # skull-ish gear: ring of teeth
        for k in range(8):
            a = k * math.pi / 4
            d.ellipse([cx + r * .7 * math.cos(a) - r * .2, cy + r * .7 * math.sin(a) - r * .2,
                       cx + r * .7 * math.cos(a) + r * .2, cy + r * .7 * math.sin(a) + r * .2], fill=ink)
        d.ellipse([cx - r * .6, cy - r * .6, cx + r * .6, cy + r * .6], fill=ink)
        d.ellipse([cx - r * .25, cy - r * .25, cx + r * .25, cy + r * .25], fill=(20, 20, 20))
    elif i == 9:  # wrench-like cross
        d.line([(cx - r * .7, cy - r * .7), (cx + r * .7, cy + r * .7)], fill=ink, width=int(r * .3))
        d.line([(cx + r * .7, cy - r * .7), (cx - r * .7, cy + r * .7)], fill=ink, width=int(r * .3))
    else:  # three stars
        for k, (dx, dy) in enumerate([(-.5, .25), (0, -.3), (.5, .25)]):
            star(d, cx + r * dx, cy + r * dy, r * .4, ink)


for i in range(11):
    n = 64 * S
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rib = RIBBONS[i]
    d.polygon([(n * .3, 0), (n * .5, 0), (n * .52, n * .45), (n * .38, n * .45)], fill=rib + (255,))
    d.polygon([(n * .5, 0), (n * .7, 0), (n * .62, n * .45), (n * .48, n * .45)], fill=tuple(int(c * .7) for c in rib) + (255,))
    c, r = n * .5, n * .3
    cy = n * .64
    metal = METAL[i]
    d.ellipse([c - r - 6, cy - r - 6, c + r + 6, cy + r + 6], fill=(10, 10, 10, 255))
    d.ellipse([c - r, cy - r, c + r, cy + r], fill=metal + (255,))
    d.ellipse([c - r * .82, cy - r * .82, c + r * .82, cy + r * .82], fill=tuple(int(v * .78) for v in metal) + (255,))
    sym = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    symbol(ImageDraw.Draw(sym), i, n / 2, r * .62, tuple(min(255, int(v * 1.15)) for v in metal) + (255,))
    im.alpha_composite(sym, (0, int(cy - n / 2)))
    finish(im, 64).save(out / "textures" / "medals" / f"Medal{i + 1:02d}.png", optimize=True)

# Snowflake: white six-armed flake on transparent, soft edge, 32x32
n = 32 * S
im = Image.new("RGBA", (n, n), (255, 255, 255, 0))
d = ImageDraw.Draw(im)
c = n / 2
for k in range(6):
    a = k * math.pi / 3
    ex, ey = c + c * .9 * math.cos(a), c + c * .9 * math.sin(a)
    d.line([(c, c), (ex, ey)], fill=(255, 255, 255, 255), width=int(n * .07))
    for t in (.45, .7):
        bx, by = c + c * .9 * t * math.cos(a), c + c * .9 * t * math.sin(a)
        for s in (-1, 1):
            b = a + s * math.pi / 4
            d.line([(bx, by), (bx + c * .25 * math.cos(b), by + c * .25 * math.sin(b))], fill=(255, 255, 255, 255),
                   width=int(n * .05))
im = im.filter(ImageFilter.GaussianBlur(S * .6))
finish(im, 32).save(out / "textures" / "snowflake.png", optimize=True)
