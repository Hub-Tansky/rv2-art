#!/usr/bin/env python3
"""Joins the wall-top pipe and cable ends onto their runs in the wall_props atlases (ROBO-308).

Usage: python3 src/textures/map-b/join_runs.py <export themes dir> <out themes dir>
       python3 src/textures/map-b/join_runs.py --check <themes dir>
  The first form reads <look>/wall_props.png as export_map_b.py wrote it and writes the joined atlas; run it on the
  export output, not on a joined atlas. --check writes nothing and fails when a look is not joined
  (tools/build-release.sh runs it).

The image model drew each end cap (cells 2 and 3) at its own scale: its pipes enter higher, thinner and shaded
differently from the run they close (cells 0 and 1), and export_map_b.py made the run wrap by cross-fading its two
ends, which smears them. Two different drawings of a pipe can't be made to meet, so this step hides every joint
under a collar, the way real pipe sections meet:

1. the cap is scaled and moved across the run so its pipes enter on exactly the run's rows (measured a few pixels in
   from the left edge, like the game's fitRuns), and the run and its caps are centred across the cell together;
2. the run's first bracket (or cable clamp) becomes the collar, and the run is rebuilt as: half a collar, its
   longest clean stretch of pipe, a whole collar, the same stretch, half a collar (the cross-faded ends and its own
   brackets are dropped). The cap starts with the collar's right half. Run after run and run into cap meet in the
   middle of a whole collar, pixel for pixel, also for a starting cap, which the game mirrors; every other place
   where two pieces of drawing meet is a collar's edge. Nothing is cross-faded, so nothing is blurred.

The game's fitRuns then measures a match and leaves the cells where they are. Needs Pillow and numpy.
"""
import math
import os
import sys

import numpy as np

CELL = 256  # atlas cell side, 4 x 4 cells
GUTTER = 4  # rows kept clear at the top and bottom of every cell (export_map_b.py)
ALPHA_MIN = 0.12 * 255  # export_map_b.py drops alpha below this
OPAQUE = 128  # what counts as drawn, as in fitRuns
WRAP_FADE = 24  # columns at each end of a run that export_map_b.py cross-faded to make it wrap: dropped here
TOLERANCE = 4  # px a bracket must stand out of the run's pipes
COLLAR_MIN, COLLAR_MAX = 8, 40  # width of a bracket or clamp that can serve as the collar, px
LOOKS = ["wasteland", "foundry", "winter-coming", "scrap-deck"]
PAIRS = ((0, 2), (1, 3))  # (run cell, end cap cell): pipe, cable


def cell_view(a, i):
    return a[(i // 4) * CELL:(i // 4 + 1) * CELL, (i % 4) * CELL:(i % 4 + 1) * CELL]


def span(cell, x0, x1):
    """Rows [lo, hi) with a drawn pixel in columns [x0, x1); None when fewer than 2."""
    rows = np.where((cell[:, x0:x1, 3] > OPAQUE).any(axis=1))[0]
    if len(rows) == 0 or rows.max() + 1 - rows.min() < 2:
        return None
    return int(rows.min()), int(rows.max()) + 1


def premultiply(c):
    p = c.copy()
    p[..., :3] *= c[..., 3:4] / 255.0
    return p


def unpremultiply(p):
    c = p.copy()
    al = c[..., 3:4]
    c[..., :3] = np.where(al > 0.5, p[..., :3] * 255.0 / np.maximum(al, 1e-3), 0)
    low = c[..., 3] < ALPHA_MIN
    c[low] = 0
    return c


def place_rows(p, scale, offset):
    """Premultiplied cell with its rows scaled by `scale` and moved by `offset` px (dest row = offset + src * scale),
    linear between rows; outside the source is clear."""
    if scale == 1 and offset == int(offset):
        out = np.zeros_like(p)
        k = int(offset)
        if k >= 0:
            out[k:] = p[:CELL - k]
        else:
            out[:CELL + k] = p[-k:]
        return out
    y = (np.arange(CELL, dtype=np.float32) + 0.5 - offset) / scale - 0.5
    y0 = np.floor(y).astype(int)
    t = (y - y0)[:, None, None]
    take = lambda r: np.where(((r >= 0) & (r < CELL))[:, None, None], p[np.clip(r, 0, CELL - 1)], 0)
    return take(y0) * (1 - t) + take(y0 + 1) * t


def stretch_cols(p, width):
    """Premultiplied columns resampled to `width` columns, linear."""
    n = p.shape[1]
    x = (np.arange(width, dtype=np.float32) + 0.5) * n / width - 0.5
    x0 = np.clip(np.floor(x).astype(int), 0, n - 1)
    x1 = np.clip(x0 + 1, 0, n - 1)
    t = np.clip(x - np.floor(x), 0, 1)[None, :, None]
    return p[:, x0] * (1 - t) + p[:, x1] * t


def find_collars(run, lo, hi):
    """Column ranges [b0, b1) of the brackets or clamps in the run's clean middle: drawn rows standing out of the
    pipes' rows [lo, hi) by more than TOLERANCE, COLLAR_MIN to COLLAR_MAX wide."""
    found, b0 = [], None
    for x in range(WRAP_FADE, CELL - WRAP_FADE + 1):
        s = span(run, x, x + 1) if x < CELL - WRAP_FADE else None
        out = s is not None and (s[0] < lo - TOLERANCE or s[1] > hi + TOLERANCE)
        if out and b0 is None:
            b0 = x
        elif not out and b0 is not None:
            if COLLAR_MIN <= x - b0 <= COLLAR_MAX:
                found.append((b0, x))
            b0 = None
    return found


def clean_stretch(collars):
    """The longest columns [a, b) of the run's clean middle between its collars."""
    edges = [WRAP_FADE] + [x for c in collars for x in c] + [CELL - WRAP_FADE]
    gaps = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2)]
    return max(gaps, key=lambda g: g[1] - g[0])


def join_pair(run, cap):
    """Fits the cap (premultiplied) onto the run (premultiplied) and puts a collar on every joint; returns both, or
    None when it can't measure them."""
    edge = max(2, CELL // 32)
    r_edge, c_edge = span(run, 1, 1 + edge), span(cap, 1, 1 + edge)
    r_all, c_all = span(run, 0, CELL), span(cap, 0, CELL)
    if not (r_edge and c_edge and r_all and c_all):
        return None
    sc = (r_edge[1] - r_edge[0]) / (c_edge[1] - c_edge[0])
    if sc < 0.5 or sc > 2.0:
        return None  # not a cap for this run
    g0 = r_edge[0] - c_edge[0] * sc  # where the cap's row 0 lands
    u0, u1 = min(r_all[0], g0 + c_all[0] * sc), max(r_all[1], g0 + c_all[1] * sc)
    shift = math.floor((CELL - u0 - u1) / 2)  # centre the run and its caps together; whole rows keep the run exact
    shift = min(max(shift, GUTTER - math.floor(u0)), CELL - GUTTER - math.ceil(u1))
    run = place_rows(run, 1, shift)
    cap = place_rows(cap, sc, g0 + shift)

    lo, hi = span(run, WRAP_FADE, WRAP_FADE + edge)
    collars = find_collars(run, lo, hi)
    if not collars:
        return None
    b0, b1 = collars[0]
    h = (b1 - b0 + 1) // 2
    collar = run[:, b0:b0 + 2 * h]
    # the run becomes: collar half, clean pipe, whole collar, the same clean pipe, collar half. Every place where two
    # pieces of drawing meet is the edge of a collar, and the collars sit at 0, 1/2 and 1 of the cell.
    a, b = clean_stretch(collars)
    seg_w = (CELL - 4 * h) // 2
    take = min(b - a, seg_w)
    start = a + (b - a - take) // 2
    seg = run[:, start:start + take]
    if take < seg_w:
        seg = stretch_cols(seg, seg_w)  # a short clean stretch: widened, at most COLLAR_MAX px on a 256 px cell
    run = np.concatenate([collar[:, h:], seg, collar, seg, collar[:, :h]], axis=1)
    if run.shape[1] < CELL:  # odd leftover column: the middle collar keeps one more column of pipe
        run = np.concatenate([run[:, :h + seg_w], run[:, h + seg_w - 1:h + seg_w], run[:, h + seg_w:]], axis=1)
    cap = cap.copy()
    cap[:, :h] = collar[:, h:]
    return run, cap


def check_pair(run, cap):
    """True when the cap is joined: it enters on the run's rows and starts with the same collar half as the run."""
    edge = max(2, CELL // 32)
    if span(run, 1, 1 + edge) != span(cap, 1, 1 + edge) or span(run, 1, 1 + edge) is None:
        return False
    return bool(np.abs(run[:, :edge] - cap[:, :edge]).max() <= 1.0)


def join_runs(a):
    """Joins the atlas (float RGBA, 4 x 4 cells of CELL px) in place: its pipe and cable ends onto their runs.
    Returns the end cap cells it could not measure, which stay as drawn."""
    skipped = []
    for run_i, cap_i in PAIRS:
        run_v, cap_v = cell_view(a, run_i), cell_view(a, cap_i)
        got = join_pair(premultiply(run_v), premultiply(cap_v))
        if got is None:
            skipped.append(cap_i)
            continue
        for view, p in zip((run_v, cap_v), got):
            c = unpremultiply(p)
            c[:GUTTER] = 0
            c[-GUTTER:] = 0
            view[...] = c
    return skipped


def main():
    from PIL import Image

    args = sys.argv[1:]
    check = args[:1] == ["--check"]
    if (check and len(args) != 2) or (not check and len(args) != 2):
        sys.exit(__doc__.split("\n\n")[1])
    bad = []
    for look in LOOKS:
        path = os.path.join(args[-1] if check else args[0], look, "wall_props.png")
        a = np.asarray(Image.open(path).convert("RGBA"), dtype=np.float32)
        if a.shape != (4 * CELL, 4 * CELL, 4):
            sys.exit(f"{path}: expected {4 * CELL} px RGBA")
        if check:
            ok = all(check_pair(cell_view(a, r), cell_view(a, c)) for r, c in PAIRS)
            print(f"{look}: {'joined' if ok else 'NOT joined'}")
            if not ok:
                bad.append(look)
            continue
        skipped = join_runs(a)
        if skipped:
            bad.append(look)
            print(f"{look}: can't join end cap cell(s) {skipped} to their run (no measurable pipe or collar)")
            continue
        out = os.path.join(args[1], look, "wall_props.png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8), "RGBA").save(out, optimize=True)
        print(f"{look}: joined -> {out}")
    if bad:
        sys.exit("pipe and cable ends not joined onto their runs: " + ", ".join(bad))


if __name__ == "__main__":
    main()
