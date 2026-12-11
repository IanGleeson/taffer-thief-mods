"""Generate the Smoke and Mist particle textures (no image libraries needed).

Writes, next to this script:
    bitmap/TPvsmoke.png   128x128 RGBA  - a thin wisp of torch smoke
    bitmap/TPvmist.png    256x256 RGBA  - a broad, faint patch of mist
    bitmap/TPvember.png    32x32  RGBA  - a glowing spark (drawn additively)

usage: python -I make_fx_textures.py
"""
import math
import os
import random
import struct
import zlib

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
    def __init__(self, seed, size=64):
        rnd = random.Random(seed)
        self.size = size
        self.grid = [[rnd.random() for _ in range(size)] for _ in range(size)]

    def sample(self, x, y):
        s = self.size
        x0, y0 = int(math.floor(x)) % s, int(math.floor(y)) % s
        x1, y1 = (x0 + 1) % s, (y0 + 1) % s
        sm = lambda t: t * t * (3 - 2 * t)
        fx, fy = sm(x - math.floor(x)), sm(y - math.floor(y))
        g = self.grid
        a = g[y0][x0] * (1 - fx) + g[y0][x1] * fx
        b = g[y1][x0] * (1 - fx) + g[y1][x1] * fx
        return a * (1 - fy) + b * fy

    def fractal(self, x, y, octaves=4):
        total, amp, freq, norm = 0.0, 1.0, 1.0, 0.0
        for _ in range(octaves):
            total += self.sample(x * freq, y * freq) * amp
            norm += amp
            amp *= 0.5
            freq *= 2.0
        return total / norm


def soft_blob(size, seed, shade, max_alpha, noise_scale, noise_amount, falloff):
    """A round, soft-edged cloud: alpha falls off from the centre and is broken up by noise."""
    n = ValueNoise(seed)
    rows = []
    for y in range(size):
        row = []
        for x in range(size):
            dx, dy = (x + 0.5) / size * 2 - 1, (y + 0.5) / size * 2 - 1
            r = math.sqrt(dx * dx + dy * dy)
            edge = max(0.0, 1.0 - r) ** falloff
            v = n.fractal(x / size * noise_scale, y / size * noise_scale)
            a = edge * (1 - noise_amount + noise_amount * v * 1.6)
            a = max(0.0, min(1.0, a))
            g = int(shade[0] + (shade[1] - shade[0]) * v)
            row += [g, g, min(255, g + 6), int(a * max_alpha)]
        rows.append(row)
    return rows


def spark(size):
    rows = []
    for y in range(size):
        row = []
        for x in range(size):
            dx, dy = (x + 0.5) / size * 2 - 1, (y + 0.5) / size * 2 - 1
            r = math.sqrt(dx * dx + dy * dy)
            core = max(0.0, 1.0 - r / 0.35)
            glow = max(0.0, 1.0 - r) ** 2.5
            a = min(1.0, core + glow * 0.6)
            # drawn additively: the colour itself must fade to black (alpha is ignored)
            row += [int(255 * a), int((150 + 90 * core) * a), int((60 + 120 * core) * a), int(a * 255)]
        rows.append(row)
    return rows


if __name__ == '__main__':
    out = os.path.join(HERE, 'bitmap')
    write_png(os.path.join(out, 'TPvsmoke.png'), 128, 128,
              soft_blob(128, 31, (95, 150), 210, 5.0, 0.55, 1.6))
    write_png(os.path.join(out, 'TPvmist.png'), 256, 256,
              soft_blob(256, 77, (175, 215), 150, 3.0, 0.65, 1.3))
    write_png(os.path.join(out, 'TPvember.png'), 32, 32, spark(32))
    print('wrote', out)
