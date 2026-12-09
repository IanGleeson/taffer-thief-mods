"""Draw the Slow-Fall Potion's HUD icon: a small pale feather, quill at the top right, tip at
the bottom left, with a soft dark edge so it reads on light and dark scenes.

usage: python mods-src/tools/make_feather_icon.py   (needs numpy + Pillow: run WITHOUT -I)
writes slowfall/intrface/TPsf_feather.png (128 x 128 RGBA) and a preview in the art source folder.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TOOLS = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(TOOLS)
OUT = os.path.join(SRC, 'slowfall', 'intrface', 'TPsf_feather.png')
SIZE, SS = 128, 4                  # final size, supersampling
N = SIZE * SS


def quill(t):
    """Point on the quill (t = 0 quill end, 1 tip), in supersampled pixels: a gentle arc."""
    x0, y0, x1, y1 = 0.80, 0.14, 0.17, 0.86
    x = x0 + (x1 - x0) * t
    y = y0 + (y1 - y0) * t
    bow = math.sin(math.pi * t) * 0.06                     # bowed towards the top left
    return ((x - bow * 0.7) * N, (y - bow * 0.7) * N)


def width(t):
    """Vane half-width (fraction of N) along the quill."""
    if t < 0.18:
        return 0.0
    u = (t - 0.18) / 0.82
    return 0.135 * math.sin(math.pi * min(1.0, u * 1.15) ** 0.8) ** 0.9 + 0.01 * (1 - u)


def main():
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(5)
    steps = 220
    # splits: places where the barbs part
    splits = {('L', 0.50), ('L', 0.71), ('R', 0.42), ('R', 0.63), ('R', 0.80)}
    for side in ('L', 'R'):
        sgn = 1 if side == 'L' else -1
        scale = 0.75 if side == 'L' else 1.0
        for i in range(steps):
            t = 0.18 + 0.80 * i / steps
            if any(sd == side and abs(t - ts) < 0.012 for sd, ts in splits):
                continue
            px, py = quill(t)
            qx, qy = quill(min(1.0, t + 0.004))
            dx, dy = qx - px, qy - py
            l = math.hypot(dx, dy) or 1.0
            dx, dy = dx / l, dy / l
            nx, ny = -dy * sgn, dx * sgn                    # out to this side
            w = width(t) * scale * N * (0.92 + 0.08 * rng.random())
            # barbs sweep towards the tip, and curl a little at their ends
            sweep = 0.55
            ex = px + (nx + dx * sweep) * w
            ey = py + (ny + dy * sweep) * w
            shade = 0.80 + 0.20 * rng.random()
            tipband = max(0.0, 1 - abs(t - 0.84) / 0.06) * 0.35
            c = int(232 * (shade - tipband)), int(234 * (shade - tipband)), int(242 * (shade - tipband * 0.8))
            d.line([(px, py), (ex, ey)], fill=c + (255,), width=SS + 1)
    # soft down at the base of the vanes
    for k in range(60):
        t = 0.16 + 0.08 * rng.random()
        px, py = quill(t)
        a = rng.random() * 2 * math.pi
        r = (0.02 + 0.05 * rng.random()) * N
        d.line([(px, py), (px + math.cos(a) * r, py + math.sin(a) * r)], fill=(236, 236, 240, 150), width=SS)
    # the quill itself: cream, tapering to the tip
    pts = [quill(i / 100) for i in range(101)]
    for i in range(100):
        w = int(SS * (3.2 - 2.4 * i / 100))
        d.line([pts[i], pts[i + 1]], fill=(244, 236, 214, 255), width=max(2, w))
    # dark soft edge behind it, for contrast on bright scenes
    a = img.split()[3]
    halo = a.filter(ImageFilter.MaxFilter(SS * 2 + 1)).filter(ImageFilter.GaussianBlur(SS * 1.5))
    back = Image.new('RGBA', (N, N), (12, 12, 18, 0))
    back.putalpha(halo.point(lambda v: int(v * 0.75)))
    out = Image.alpha_composite(back, img).resize((SIZE, SIZE), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT, optimize=True)
    prev = os.path.join(SRC, 'slowfall', 'art_src', 'feather_preview.png')
    os.makedirs(os.path.dirname(prev), exist_ok=True)
    sheet = Image.new('RGBA', (SIZE * 6, SIZE * 2), (0, 0, 0, 255))
    for i, bg in enumerate([(20, 20, 24), (90, 80, 60), (200, 196, 180)]):
        tile = Image.new('RGBA', (SIZE * 2, SIZE * 2), bg + (255,))
        tile.alpha_composite(out.resize((SIZE * 2, SIZE * 2), Image.LANCZOS))
        sheet.paste(tile, (i * SIZE * 2, 0))
    sheet.save(prev)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
