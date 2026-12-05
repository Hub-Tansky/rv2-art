#!/usr/bin/env python3
"""Ball skins with readable faces (ROBO-309): re-project each approved face onto the ball.

The export sources (owner Mac Assets/new_assets/design/export/src/K*-faceNN-*-vN.png, 2:1 equirectangular, face
plate in the upper middle) put the face in one patch near the pole, about a tenth of the ball, so a rolling ball
mostly showed plating. This tool takes the face plate (a fixed crop, all 17 faces sit in the same place) and maps it
with an azimuthal equidistant projection onto a whole hemisphere, centred on the equator at u = 0.5. The same face
goes on the back hemisphere (centre u = 0, the seam), and a team-colour belt runs on the great circle between them.
Seen from above, one face centre is always within 90 degrees of the camera and the belt always crosses the ball.

Output per skin: skins/<stem>.png (512x256 RGB) and skins/<stem>_mask.png (white = team colour, the belt only).
The belt is drawn in team red (#E8343A) shaded by the plating, as the game's paintMask expects.

  python3 tools/skin-faces.py <export/src folder> pack/main/skins [--review src/skins/review.jpg --old <old skins>]
"""
import glob, os, sys
import numpy as np
from PIL import Image

PICKS = {"K01": 1, "K02": 2, "K03": 2, "K04": 1, "K05": 1, "K06": 2, "K07": 1, "K08": 1, "K09": 2, "K10": 1,
         "K11": 2, "K12": 1, "K13": 2, "K14": 1, "K15": 2, "K16": 2, "K17": 1}   # export_assets.py PICKS
RED = np.array([232, 52, 58], np.float32)
W, H = 512, 256
REACH = 80.0      # degrees from a face centre to the edge of its face plate
BELT = 10.0       # half width of the team belt, degrees
LIP = 1.5         # dark lip between belt and face plate, degrees
CROP = (0.30, 0.03, 0.70, 0.58)   # face plate box in the source, fractions of width and height


def bilinear(img, x, y):
    h, w = img.shape[:2]
    x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001)
    x0 = x.astype(int); y0 = y.astype(int); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) +
            img[y0 + 1, x0] * (1 - fx) * fy + img[y0 + 1, x0 + 1] * fx * fy)


def directions():
    """Unit vector of every texel: +x = front face centre (u 0.5, equator), +z = top pole (row 0)"""
    v, u = np.mgrid[0:H, 0:W] + 0.5
    lon = (u / W - 0.5) * 2 * np.pi; lat = (0.5 - v / H) * np.pi
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)


def skin(src_path):
    s = np.asarray(Image.open(src_path).convert("RGB"), np.float32)
    sh, sw = s.shape[:2]
    x0, y0, x1, y1 = CROP[0] * sw, CROP[1] * sh, CROP[2] * sw, CROP[3] * sh
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    p = directions()
    q = np.where((p[..., 0] >= 0)[..., None], p, p * np.array([-1, -1, 1]))  # back face: front turned 180 deg
    alpha = np.degrees(np.arccos(np.clip(q[..., 0], -1, 1)))                # degrees from the nearer face centre
    beta = np.arctan2(q[..., 2], q[..., 1])                                    # 0 = right of the face, 90 = up
    r = np.minimum(alpha / REACH, 1.0)
    face = bilinear(s, cx + r * np.cos(beta) * rx, cy - r * np.sin(beta) * ry)
    # belt: team red shaded by the source's plating below the face (rows 62..100 %), stretched round the ball
    plate = np.asarray(Image.fromarray(s[int(sh * .62):].astype(np.uint8)).resize((W, H), Image.LANCZOS), np.float32)
    lum = plate @ np.array([.3, .59, .11], np.float32)
    belt = RED * np.clip(lum / np.median(lum), 0.45, 1.3)[..., None]
    edge = 90 - alpha                                                          # degrees from the belt's centre line
    mask = edge < BELT
    out = np.where(mask[..., None], belt, face)
    out = np.where(((edge >= BELT) & (edge < BELT + LIP))[..., None], face * 0.35, out)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), Image.fromarray((mask * 255).astype(np.uint8))


def render(tex, R, size=96):
    """Top-down orthographic view of the ball, rotated by R, lit from the upper left (review sheet only)"""
    tex = np.asarray(tex.convert("RGB"), np.float32); h, w = tex.shape[:2]
    y, x = (np.mgrid[0:size, 0:size] + .5) / size * 2 - 1; rr = x * x + y * y
    n = np.stack([x, -y, np.sqrt(np.clip(1 - rr, 0, 1))], -1); p = n @ R
    lon = np.arctan2(p[..., 1], p[..., 0]); lat = np.arcsin(np.clip(p[..., 2], -1, 1))
    u = ((lon / (2 * np.pi) + .5) * w).astype(int) % w; v = np.clip(((.5 - lat / np.pi) * h).astype(int), 0, h - 1)
    light = np.clip(n @ np.array([-.3, .3, .9]), 0, 1) * .8 + .25
    img = np.where((rr < 1)[..., None], tex[v, u] * light[..., None], 48)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def rotations(n, seed=7):
    rng = np.random.default_rng(seed); out = []
    for _ in range(n):
        a, b, c, d = (lambda q: q / np.linalg.norm(q))(rng.normal(size=4))
        out.append(np.array([[a*a+b*b-c*c-d*d, 2*(b*c-a*d), 2*(b*d+a*c)], [2*(b*c+a*d), a*a-b*b+c*c-d*d, 2*(c*d-a*b)],
                             [2*(b*d-a*c), 2*(c*d+a*b), a*a-b*b-c*c+d*d]]))
    return out


def main(argv):
    src, dest = argv[0], argv[1]
    review = argv[argv.index("--review") + 1] if "--review" in argv else None
    old = argv[argv.index("--old") + 1] if "--old" in argv else None
    os.makedirs(dest, exist_ok=True)
    rows = []
    for k, v in sorted(PICKS.items()):
        path = glob.glob(os.path.join(src, f"{k}-*-v{v}.png"))
        if len(path) != 1: sys.exit(f"{k}: expected one source *-v{v}.png in {src}, found {path}")
        stem = os.path.basename(path[0]).split("-")[1]
        colour, mask = skin(path[0])
        colour.save(os.path.join(dest, f"{stem}.png")); mask.save(os.path.join(dest, f"{stem}_mask.png"))
        rows.append((stem, colour, mask)); print(f"{os.path.basename(path[0])} -> {stem}")
    if review:
        Rs = rotations(8); cell = 100; blue = np.array([47, 123, 255], np.float32)
        sheet = Image.new("RGB", (cell * (16 if old else 16), cell * len(rows)), (48, 48, 48))
        for i, (stem, colour, mask) in enumerate(rows):
            a = np.asarray(colour, np.float32); m = np.asarray(mask) > 127
            lum = (a @ np.array([.3, .59, .11])) / (RED @ np.array([.3, .59, .11]))
            b = a.copy(); b[m] = np.clip(lum[m, None] * blue, 0, 255); b = Image.fromarray(b.astype(np.uint8))
            left = Image.open(os.path.join(old, f"{stem}.png")) if old else b
            for j, R in enumerate(Rs):
                sheet.paste(render(left, R), (j * cell, i * cell))
                sheet.paste(render(colour if j % 2 == 0 else b, R), ((8 + j) * cell, i * cell))
        sheet.save(review, quality=88)


if __name__ == "__main__":
    main(sys.argv[1:])
