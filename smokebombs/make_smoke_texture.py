"""Generate the Smoke Bombs particle texture (no image libraries needed).

Writes, next to this script:
    bitmap/TPsmk.png              256x256 RGBA  - base image
    bitmap/txt16/TPsmk00..07.png  64x64  RGBA  - animation frames (a puff
                                                  billowing out and thinning)
Same layout as ThiefEE's NDsmk smoke. Re-run after tweaking the settings below.

usage: python -I make_smoke_texture.py
"""
import math
import os
import random
import struct
import zlib

GREY_DARK = 70        # darkest smoke shade (0-255)
GREY_LIGHT = 150      # lightest smoke shade
MAX_ALPHA = 235       # opacity at the densest point
FRAMES = 8
SEED = 1987

HERE = os.path.dirname(os.path.abspath(__file__))


def write_png(path, w, h, rgba_rows):
    raw = b''.join(b'\x00' + bytes(row) for row in rgba_rows)
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)


class ValueNoise:
    """Tileable-enough smooth value noise, several octaves."""
    def __init__(self, seed, size=64):
        rnd = random.Random(seed)
        self.size = size
        self.grid = [[rnd.random() for _ in range(size)] for _ in range(size)]

    def _smooth(self, t):
        return t * t * (3 - 2 * t)

    def sample(self, x, y):
        s = self.size
        x0, y0 = int(math.floor(x)) % s, int(math.floor(y)) % s
        x1, y1 = (x0 + 1) % s, (y0 + 1) % s
        fx, fy = self._smooth(x - math.floor(x)), self._smooth(y - math.floor(y))
        g = self.grid
        a = g[y0][x0] * (1 - fx) + g[y0][x1] * fx
        b = g[y1][x0] * (1 - fx) + g[y1][x1] * fx
        return a * (1 - fy) + b * fy

    def fractal(self, x, y, octaves=5):
        total, amp, freq, norm = 0.0, 1.0, 1.0, 0.0
        for _ in range(octaves):
            total += self.sample(x * freq, y * freq) * amp
            norm += amp
            amp *= 0.5
            freq *= 2.0
        return total / norm


def puff(size, noise_a, noise_b, t):
    """One frame. t in 0..1: 0 = fresh dense puff, 1 = spread out and thin."""
    rows = []
    spread = 0.62 + 0.28 * t           # how far the puff reaches (fraction of half-size)
    density = 1.0 - 0.55 * t           # thins out as it ages
    drift = 3.0 * t                    # noise drifts, so frames billow
    for py in range(size):
        row = []
        for px in range(size):
            u = (px + 0.5) / size * 2 - 1
            v = (py + 0.5) / size * 2 - 1
            # lumpy outline: warp the radius with low-frequency noise
            warp = noise_b.fractal(u * 1.8 + 7 + drift * 0.3, v * 1.8 + 3, 3) - 0.5
            r = math.sqrt(u * u + v * v) / (spread * (1 + 0.9 * warp))
            falloff = max(0.0, 1.0 - r)
            falloff = falloff * falloff * (3 - 2 * falloff)          # soft edge
            # wispy detail: higher-frequency noise with a contrast curve
            detail = noise_a.fractal(u * 5.0 + drift, v * 5.0 - drift * 0.5, 5)
            d = max(0.0, min(1.0, (detail - 0.32) * 2.4))
            a = (falloff ** 0.8) * (0.15 + 0.95 * d) * density
            a = max(0.0, min(1.0, a))
            shade = GREY_DARK + (GREY_LIGHT - GREY_DARK) * d
            g = int(max(0, min(255, shade)))
            row += [g, g, g, int(a * MAX_ALPHA)]
        rows.append(row)
    return rows


def main():
    na, nb = ValueNoise(SEED), ValueNoise(SEED + 1)
    write_png(os.path.join(HERE, 'bitmap', 'TPsmk.png'), 256, 256, puff(256, na, nb, 0.15))
    for i in range(FRAMES):
        t = i / (FRAMES - 1)
        write_png(os.path.join(HERE, 'bitmap', 'txt16', 'TPsmk%02d.png' % i), 64, 64, puff(64, na, nb, t))
    print('wrote bitmap/TPsmk.png and %d frames in bitmap/txt16/' % FRAMES)


if __name__ == '__main__':
    main()
