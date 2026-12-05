#!/usr/bin/env python3
"""Joins the wall-top pipe and cable ends onto their runs in the wall_props atlases (ROBO-308).

Usage: python3 -I src/textures/map-b/join_runs.py [--check] pack/main/textures/themes
  rewrites <look>/wall_props.png; with --check writes nothing and fails when a look is not joined yet
  (tools/build-release.sh runs the check)

The image model drew each end cap (cells 2 and 3) at its own scale: its pipes enter higher, thinner and shaded
differently from the run they close (cells 0 and 1), so a run of three or more cells showed a step at every cap
(owner playtest 2026-12-05). The game's fitRuns (game/src/MapProps.h) lines up the outer edges, but it can't make two
different drawings of a pair of pipes meet. This step fixes the art, after export_map_b.py:

1. the cap is scaled and moved across the run so its pipes enter on exactly the run's rows (measured a few pixels in
   from the left edge, like fitRuns), and the run and its caps are centred across the cell together;
2. the cap's straight part is replaced by the run's own first columns, cross-faded into the cap's drawing just before
   the cap's first feature (a bracket, the elbow, the junction box) or the run's first bracket, whichever comes
   first, so no second bracket comes along. The run tiles left to right, so its first
   column is what follows its last one: the joint is pixel for pixel, also for a starting cap, which the game mirrors.

The game's fitRuns then measures a match and leaves the cells where they are. Running this twice changes nothing.
Needs Pillow and numpy.
"""
import math
import os
import sys

import numpy as np

CELL = 256  # atlas cell side, 4 x 4 cells
GUTTER = 4  # rows kept clear at the top and bottom of every cell (export_map_b.py)
ALPHA_MIN = 0.12 * 255  # export_map_b.py drops alpha below this
OPAQUE = 128  # what counts as drawn, as in fitRuns
FADE = 24  # columns over which the run's pixels give way to the cap's drawing
TOLERANCE = 4  # px a cap's pipes may wander from the run's rows before it counts as the cap's own feature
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


def join_pair(run, cap):
    """Fits the cap (premultiplied) onto the run (premultiplied); returns both, or None when it can't measure them."""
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

    # where the cap stops being plain pipe (its bracket, elbow or junction box), or the run does (its first bracket,
    # which the copy must not bring along next to the cap's own): their drawn rows leave the run's edge rows
    lo, hi = span(run, 1, 1 + edge)

    def plain_until(cell):
        for x in range(2 * edge, CELL // 2):
            s = span(cell, x, x + 1)
            if s is None or abs(s[0] - lo) > TOLERANCE or abs(s[1] - hi) > TOLERANCE:
                return x - 2
        return CELL // 2

    end = max(2 * edge, min(plain_until(cap), plain_until(run)))
    start = max(edge, end - FADE)
    if np.abs(cap[:, :start] - run[:, :start]).max() <= 1.0:
        return run, cap  # joined already
    w = np.ones(CELL, np.float32)
    w[:start] = 0
    w[start:end] = np.linspace(0, 1, end - start, endpoint=False)
    w = w[None, :, None]
    cap = run * (1 - w) + cap * w
    return run, cap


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
    args = sys.argv[1:]
    check = args[:1] == ["--check"]
    args = args[1:] if check else args
    if len(args) != 1:
        sys.exit(__doc__.split("\n\n")[1])
    from PIL import Image

    bad = []
    for look in LOOKS:
        path = os.path.join(args[0], look, "wall_props.png")
        a = np.asarray(Image.open(path).convert("RGBA"), dtype=np.float32)
        if a.shape != (4 * CELL, 4 * CELL, 4):
            sys.exit(f"{path}: expected {4 * CELL} px RGBA")
        joined = a.copy()
        skipped = join_runs(joined)
        out = np.clip(joined + 0.5, 0, 255).astype(np.uint8)
        change = int(np.abs(out.astype(np.float32) - a).max())
        if skipped:
            bad.append(look)
            print(f"{look}: can't measure end cap cell(s) {skipped} against their run; fix the export")
        if check:
            if change > 1:
                bad.append(look)
            print(f"{look}: {'joined' if change <= 1 else 'NOT joined'} (max change {change})")
        else:
            if change:
                Image.fromarray(out, "RGBA").save(path, optimize=True)
            print(f"{look}: joined, max change {change}")
    if bad:
        sys.exit("pipe and cable ends not joined onto their runs: " + ", ".join(sorted(set(bad))) +
                 "; run src/textures/map-b/join_runs.py on the themes folder")


if __name__ == "__main__":
    main()
