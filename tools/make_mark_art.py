"""Draw the Marking Dart's HUD markers (tp_marks.nut draws them as scaled overlay pictures).

usage: python mods-src/tools/make_mark_art.py   (needs numpy + Pillow: run WITHOUT -I)
writes markingdarts/intrface/
  TPmk_s<c>.png   128 x 128  a marked creature you can see: a soft glow in its alert colour, a
                             bright ring and a small violet phosphor spark in the middle
  TPmk_h<c>.png   128 x 128  the same creature behind a wall: a dashed ring, fainter glow
  TPmk_p<c>_<d>.png 96 x 96  edge pointer (chevron) toward an off-screen one, 16 directions
                             (d = 0..15, 0 = pointing right, clockwise in screen terms)
  c = 0 calm (pale blue), 1 uneasy (yellow), 2 searching (orange), 3 hunting (red), 4 down (grey)
and a preview sheet in markingdarts/art_src/marks_preview.png.
"""
import math
import os

import numpy as np
from PIL import Image

TOOLS = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(TOOLS)
OUT = os.path.join(SRC, 'markingdarts', 'intrface')
COLOURS = [(150, 200, 235), (235, 210, 90), (240, 150, 50), (235, 70, 55), (130, 130, 130)]
SPARK = (225, 175, 255)        # the phosphor paste: pale violet
SS = 4                         # supersampling


def grid(n):
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    c = (n - 1) / 2.0
    return (xx - c) / (n / 2.0), (yy - c) / (n / 2.0)       # -1 .. 1


def compose(n, layers):
    """layers: [(alpha array 0..1, rgb)] painted back to front -> straight-alpha RGBA array."""
    pre = np.zeros((n, n, 3), np.float32)      # premultiplied colour
    a = np.zeros((n, n), np.float32)
    for al, col in layers:
        al = np.clip(al, 0, 1)
        pre = pre * (1 - al[..., None]) + np.array(col, np.float32) * al[..., None]
        a = a * (1 - al) + al
    out = np.zeros((n, n, 4), np.float32)
    out[..., :3] = pre / np.maximum(a, 1e-4)[..., None]
    out[..., 3] = a * 255
    return out


def marker(col, solid, size=128):
    n = size * SS
    x, y = grid(n)
    r = np.sqrt(x * x + y * y)
    ang = np.arctan2(y, x)
    dark = (12, 10, 18)
    layers = []
    # a dark soft backing so it reads on bright walls
    layers.append((np.exp(-((r - 0.62) / 0.16) ** 2) * (0.35 if solid else 0.22) * (r < 0.95), dark))
    # the glow
    glow = np.exp(-(r / (0.62 if solid else 0.55)) ** 2) * (0.55 if solid else 0.28)
    layers.append((glow * (r < 0.98), col))
    # the ring (dashed behind a wall)
    ring = np.exp(-((r - 0.55) / (0.055 if solid else 0.04)) ** 2)
    if not solid:
        dashes = (np.cos(ang * 8) > -0.15).astype(np.float32)
        ring *= dashes * 0.85
    layers.append((ring, tuple(min(255, int(c * 1.15 + 25)) for c in col)))
    # the phosphor spark in the middle
    spark = np.exp(-(r / 0.13) ** 2) * (1.0 if solid else 0.6)
    layers.append((spark, SPARK))
    layers.append((np.exp(-(r / 0.06) ** 2) * (0.9 if solid else 0.5), (255, 245, 255)))
    img = Image.fromarray(np.clip(compose(n, layers), 0, 255).astype(np.uint8), 'RGBA')
    return img.resize((size, size), Image.LANCZOS)


def pointer(col, d, size=96):
    """A chevron pointing at angle d * 22.5 degrees (screen: 0 right, 90 down)."""
    n = size * SS
    x, y = grid(n)
    a = math.radians(d * 22.5)
    # rotate the grid so the chevron is drawn pointing along +u
    u = x * math.cos(a) + y * math.sin(a)
    v = -x * math.sin(a) + y * math.cos(a)

    def seg(px, py, qx, qy, w):
        dx, dy = qx - px, qy - py
        t = np.clip(((u - px) * dx + (v - py) * dy) / (dx * dx + dy * dy), 0, 1)
        dist = np.sqrt((u - px - t * dx) ** 2 + (v - py - t * dy) ** 2)
        return dist, w
    tip = (0.55, 0.0)
    arms = [(-0.05, -0.5), (-0.05, 0.5)]
    dist = np.minimum(*(seg(arm[0], arm[1], tip[0], tip[1], 0)[0] for arm in arms))
    stroke = np.exp(-(dist / 0.085) ** 4)
    glow = np.exp(-(dist / 0.26) ** 2) * 0.45
    back = np.exp(-(dist / 0.20) ** 2) * 0.45
    layers = [(back, (12, 10, 18)), (glow, col), (stroke, tuple(min(255, int(c * 1.15 + 25)) for c in col))]
    dot = np.exp(-(((u + 0.38) ** 2 + v ** 2) / 0.012)) * 0.9      # the phosphor spark behind it
    layers.append((dot, SPARK))
    img = Image.fromarray(np.clip(compose(n, layers), 0, 255).astype(np.uint8), 'RGBA')
    return img.resize((size, size), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    sheet = Image.new('RGBA', (128 * 5, 128 * 2 + 96 * 2), (70, 66, 60, 255))
    for c, col in enumerate(COLOURS):
        s = marker(col, True); h = marker(col, False)
        s.save(os.path.join(OUT, 'TPmk_s%d.png' % c), optimize=True)
        h.save(os.path.join(OUT, 'TPmk_h%d.png' % c), optimize=True)
        sheet.alpha_composite(s, (c * 128, 0)); sheet.alpha_composite(h, (c * 128, 128))
        for d in range(16):
            p = pointer(col, d)
            p.save(os.path.join(OUT, 'TPmk_p%d_%d.png' % (c, d)), optimize=True)
            if d in (0, 2, 4, 6, 8, 10, 12) and c < 2:
                sheet.alpha_composite(p, ((d // 2) * 90, 256 + c * 96))
    prev = os.path.join(SRC, 'markingdarts', 'art_src', 'marks_preview.png')
    os.makedirs(os.path.dirname(prev), exist_ok=True)
    sheet.save(prev)
    print('wrote', OUT, '(%d files)' % len(os.listdir(OUT)))


if __name__ == '__main__':
    main()
