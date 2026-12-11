"""Generate the Smoke Bombs particle texture (needs numpy + Pillow: run WITHOUT -I).

Writes, next to this script:
    bitmap/TPsmk.png              256x256 RGBA  - base image
    bitmap/txt16/TPsmk00..15.png  128x128 RGBA  - animation frames (a puff
                                                  billowing, in a loop)
Same layout as ThiefEE's NDsmk smoke. Re-run after tweaking the settings below.
The frames loop (FX_FRAME_TIME each in the script).

Smoothness (2026-12-11): the first version had 8 frames of 64 pixels with fine, high-contrast
detail that jumped between frames. Now every frame is a soft round puff with broad, low-contrast
billows, the noise drifts a little per frame, and the edge fades over the outer half.

usage: python make_smoke_texture.py
"""
import os

import numpy as np
from PIL import Image

GREY_DARK = 78        # darkest smoke shade (0-255)
GREY_LIGHT = 150      # lightest smoke shade
MAX_ALPHA = 235       # opacity at the densest point
FRAMES = 16
FRAME_PX = 128
SEED = 1987

HERE = os.path.dirname(os.path.abspath(__file__))


def value_noise(rng, cells):
    """A smooth periodic noise field: random values on a cells x cells grid, smoothstep-interpolated."""
    grid = rng.random((cells, cells))

    def sample(x, y):
        x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - x0, y - y0
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        x0, y0 = x0 % cells, y0 % cells
        x1, y1 = (x0 + 1) % cells, (y0 + 1) % cells
        a = grid[y0, x0] * (1 - fx) + grid[y0, x1] * fx
        b = grid[y1, x0] * (1 - fx) + grid[y1, x1] * fx
        return a * (1 - fy) + b * fy
    return sample


def fractal(noise, x, y, octaves, gain=0.5):
    total, amp, freq, norm = 0.0, 1.0, 1.0, 0.0
    for _ in range(octaves):
        total = total + noise(x * freq, y * freq) * amp
        norm += amp
        amp *= gain
        freq *= 2.0
    return total / norm


def puff(size, na, nb, t):
    """One frame. t in 0..1 around a loop: the billows drift round a small circle in the noise, so the last frame
    leads back into the first (the particles live as long as the cloud and play the frames over and over)."""
    c = (np.arange(size) + 0.5) / size * 2 - 1
    u, v = np.meshgrid(c, c)
    spread = 0.80                      # how far the puff reaches (fraction of half-size)
    density = 0.85
    a2 = 2 * np.pi * t
    dx, dy = 0.45 * np.cos(a2), 0.45 * np.sin(a2)
    # a gently lumpy outline (low-frequency warp, small amplitude)
    warp = fractal(nb, u * 1.2 + 7 + dx * 0.4, v * 1.2 + 3 + dy * 0.4, 2) - 0.5
    r = np.sqrt(u * u + v * v) / (spread * (1 + 0.35 * warp))
    edge = np.clip(1.0 - r, 0.0, 1.0)
    edge = edge * edge * (3 - 2 * edge)                         # smooth fall-off over the whole radius
    # broad billows: few octaves, low frequency, soft contrast
    detail = fractal(na, u * 2.6 + 5 + dx, v * 2.6 + 5 + dy, 3, 0.45)
    d = np.clip((detail - 0.28) * 2.0, 0.0, 1.0)
    a = (edge ** 0.8) * (0.30 + 0.85 * d) * density
    shade = GREY_DARK + (GREY_LIGHT - GREY_DARK) * d
    g = np.clip(shade, 0, 255).astype(np.uint8)
    rgba = np.dstack([g, g, g, (np.clip(a, 0, 1) * MAX_ALPHA).astype(np.uint8)])
    return Image.fromarray(rgba, 'RGBA')


def render(size, na, nb, t, ss=2):
    """Supersampled, then reduced: no stair steps on the soft edge."""
    return puff(size * ss, na, nb, t).resize((size, size), Image.LANCZOS)


def main():
    rng = np.random.default_rng(SEED)
    na, nb = value_noise(rng, 32), value_noise(rng, 32)
    out = os.path.join(HERE, 'bitmap', 'txt16')
    os.makedirs(out, exist_ok=True)
    render(256, na, nb, 0.0).save(os.path.join(HERE, 'bitmap', 'TPsmk.png'), optimize=True)
    for f in os.listdir(out):   # frames from an earlier run (the count may have changed)
        if f.startswith('TPsmk') and f.endswith('.png'):
            os.remove(os.path.join(out, f))
    for i in range(FRAMES):
        render(FRAME_PX, na, nb, i / FRAMES).save(os.path.join(out, 'TPsmk%02d.png' % i), optimize=True)
    print('wrote bitmap/TPsmk.png and %d frames (%d px) in bitmap/txt16/' % (FRAMES, FRAME_PX))


if __name__ == '__main__':
    main()
