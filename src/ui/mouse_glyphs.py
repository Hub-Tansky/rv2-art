#!/usr/bin/env python3
"""Art pack 20 (ROBO-314): mouse button pictograms for key chips, white on transparent like the other UI glyphs.

Usage: mouse_glyphs.py <pack/main dir>   (Pillow)
Writes textures/ui/mouse-left, mouse-right and mouse-middle (64 px, so they stay sharp in 32 unit chips at 4K):
a mouse outline with the pressed button filled; the middle click fills the wheel.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

out = Path(sys.argv[1]) / "textures" / "ui"
out.mkdir(parents=True, exist_ok=True)

SIZE, S = 64, 8  # output px, supersampling
n = SIZE * S
W = (255, 255, 255, 255)
stroke = round(4.5 * S)
# body: a tall rounded rectangle centred in the tile
left, right, top, bottom = 15 * S, 49 * S, 4 * S, 60 * S
radius = 17 * S
split = 27 * S  # where the buttons end
cx = n // 2


def body(d):
    d.rounded_rectangle([left, top, right, bottom], radius=radius, outline=W, width=stroke)
    d.line([(left, split), (right, split)], fill=W, width=stroke)


def draw(kind):
    im = Image.new("RGBA", (n, n), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    if kind in ("left", "right"):
        # fill the pressed button: the body's inside above the split, on its side of the middle line
        mask = Image.new("L", (n, n), 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle([left, top, right, bottom], radius=radius, fill=255)
        md.rectangle([0, split, n, n], fill=0)
        if kind == "left":
            md.rectangle([cx, 0, n, n], fill=0)
        else:
            md.rectangle([0, 0, cx, n], fill=0)
        im.paste(Image.new("RGBA", (n, n), W), (0, 0), mask)
        body(d)
        d.line([(cx, top), (cx, split)], fill=W, width=stroke)
    else:
        # middle click: both buttons outlined, the wheel a filled pill standing clear of the middle line
        body(d)
        ww, wt, wb = 5 * S, 10 * S, 23 * S
        d.line([(cx, top), (cx, wt - 3 * S)], fill=W, width=stroke)
        d.line([(cx, wb + 3 * S), (cx, split)], fill=W, width=stroke)
        d.rounded_rectangle([cx - ww, wt, cx + ww, wb], radius=ww, fill=W)
    return im.resize((SIZE, SIZE), Image.LANCZOS)


for kind in ("left", "right", "middle"):
    draw(kind).save(out / f"mouse-{kind}.png", optimize=True)
