#!/usr/bin/env python3
"""Art pack 15: the new interface (ROBO-262, ROBO-263, ROBO-305) from the approved GUI round 7, plus the snowflake.

Usage: export_ui.py <round7 dir> <pack/main dir>   (Pillow)
Copies the round 7 fonts, pads the 112 px weapon and counter renders to 128 px, copies the 32 px UI glyphs and the
16 px inset tiles, fits the menu background to 2048x1024 and draws the snowflake.
"""
import math
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

r7, out = Path(sys.argv[1]), Path(sys.argv[2])
ui = out / "textures" / "ui"
ui.mkdir(parents=True, exist_ok=True)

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
