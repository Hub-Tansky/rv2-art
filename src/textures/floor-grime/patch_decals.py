#!/usr/bin/env python3
"""Puts the wall-base grime masters into the floor and wall decal atlases (ROBO-444). Needs Pillow and numpy.

Usage: python3 src/textures/floor-grime/patch_decals.py pack/main/textures/themes
Replaces only cell 11 (<look>-edge.png) and cell 12 (<look>-corner.png) of each look's floor_decals.png, and cell 11
(<look>-edge.png) of its wall_decals.png. Re-run it after any export_map_a.py re-export.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

LOOKS = ("wasteland", "foundry", "winter-coming", "scrap-deck")
CELL = 256
CELLS = {  # atlas: {master: (row, column)}
    "floor_decals.png": {"edge": (2, 3), "corner": (3, 0)},
    "wall_decals.png": {"edge": (2, 3)},
}


def shrink(path):
    """The 1024 px master at cell size, averaged by alpha. Clear pixels keep the grime colour, so filtering makes no fringe."""
    px = np.asarray(Image.open(path).convert("RGBA")).astype(np.float64)
    step = px.shape[0] // CELL
    alpha = px[..., 3:] / 255
    flat = (px[..., :3] * alpha).sum((0, 1)) / alpha.sum()
    both = np.concatenate([px[..., :3] * alpha, alpha], 2).reshape(CELL, step, CELL, step, 4).mean((1, 3))
    a = both[..., 3:]
    rgb = np.where(a > 1 / 255, both[..., :3] / np.maximum(a, 1e-9), flat)
    return np.concatenate([rgb, a * 255], 2).round().clip(0, 255).astype(np.uint8)


def main(themes):
    here = Path(__file__).resolve().parent
    for look in LOOKS:
        for name, cells in CELLS.items():
            atlas = Path(themes) / look / name
            px = np.array(Image.open(atlas).convert("RGBA"))
            for master, (row, col) in cells.items():
                px[row * CELL:(row + 1) * CELL, col * CELL:(col + 1) * CELL] = shrink(here / f"{look}-{master}.png")
            Image.fromarray(px).save(atlas, optimize=True)
            print(f"{look}/{name}: {', '.join(cells)} patched")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
