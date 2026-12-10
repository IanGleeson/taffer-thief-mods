"""Generate the Night Skies textures (no image libraries needed).

Writes, next to this script:
    fam/skyhw/tpsky_moon.png            256x256 RGBA  - full moon (grey disc, maria, craters, soft edge)
    fam/skyhw/tpsky_moon_gibbous.png, tpsky_moon_half.png, tpsky_moon_crescent.png
                                                      - the same moon lit from one side (the dark part is
                                                        nearly see-through)
    fam/skyhw/tpsky_orb.png             256x256 RGBA  - the Maw of Chaos's sickly glowing orb
    fam/skyhw/tpsky_clouds.png          512x512 RGBA  - one tile of the cloud deck (tiles seamlessly);
                                                        brightness and alpha both follow the cloud density
    fam/skyhw/tpsky_clouds_heavy.png    512x512 RGBA  - a thicker, more overcast deck
    fam/skyhw/stars.bin                       - the star field the engine's sky looks for (the
                                                remaster doesn't ship one, so no stars show without it):
                                                uint32 count, then per star float x, y, z (a unit
                                                direction) and float w, sorted by w (0 = brightest)
The engine looks for sky textures in fam/skyhw/. Re-run after changing the settings below.

usage: python -I make_sky_textures.py
"""
import math
import os
import random
import struct
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'fam', 'skyhw')

# clouds
CLOUD_SIZE = 512
CLOUD_PERIOD = 4          # noise cells across the tile at the coarsest octave (must divide evenly to tile)
CLOUD_OCTAVES = 6
CLOUD_COVER = 0.43        # higher = fewer, smaller clouds
CLOUD_SOFT = 0.30         # width of the fade from clear sky to full cloud
CLOUD_SEED = 1998
HEAVY_COVER = 0.30        # the overcast deck
HEAVY_SEED = 2001

# stars: how many, and the spread of w (0 = brightest) as (fraction of stars, w) points
STAR_COUNT = 1500
STAR_SPREAD = [(0.0, 0.0), (0.1, 0.68), (0.25, 0.81), (0.5, 0.91), (0.75, 0.96), (0.9, 0.985), (0.97, 0.995), (1.0, 1.0)]
STAR_SEED = 1428

# moon
MOON_SIZE = 256
MOON_RADIUS = 0.46        # of the image width
MOON_TINT = (0.88, 0.87, 0.82)
MOON_CRATERS = 16
MOON_SEED = 1066
# moon phases: name -> angle between the sun and the viewer seen from the moon (0 = full)
PHASES = {'gibbous': 50, 'half': 90, 'crescent': 132}


def write_png(path, w, h, rows):
    raw = b''.join(b'\x00' + bytes(r) for r in rows)
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)


class TileNoise:
    """Value noise that wraps every `period` cells (so the texture tiles), summed over octaves."""
    def __init__(self, seed, period, octaves):
        rnd = random.Random(seed)
        self.layers = []
        for o in range(octaves):
            p = period << o
            self.layers.append((p, [[rnd.random() for _ in range(p)] for _ in range(p)], 0.5 ** o))
        self.norm = sum(a for _, _, a in self.layers)

    @staticmethod
    def _s(t):
        return t * t * (3 - 2 * t)

    def at(self, u, v):
        """u, v in 0..1 across the tile."""
        total = 0.0
        for p, g, amp in self.layers:
            x, y = u * p, v * p
            x0, y0 = int(x), int(y)
            fx, fy = self._s(x - x0), self._s(y - y0)
            x0 %= p; y0 %= p
            x1, y1 = (x0 + 1) % p, (y0 + 1) % p
            a = g[y0][x0] + (g[y0][x1] - g[y0][x0]) * fx
            b = g[y1][x0] + (g[y1][x1] - g[y1][x0]) * fx
            total += (a + (b - a) * fy) * amp
        return total / self.norm


def smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def clouds(cover=CLOUD_COVER, seed=CLOUD_SEED):
    n = TileNoise(seed, CLOUD_PERIOD, CLOUD_OCTAVES)
    w = CLOUD_SIZE
    rows = []
    for y in range(w):
        row = bytearray()
        for x in range(w):
            d = smooth(cover, cover + CLOUD_SOFT, n.at(x / w, y / w))
            g = 40 + 200 * d ** 0.8              # thin edges darker, thick middles lighter
            row += bytes((int(g * 0.96), int(g * 0.98), int(g), int(255 * d)))
        rows.append(row)
    return rows


def moon(phase=0):
    lx, lz = math.sin(math.radians(phase)), math.cos(math.radians(phase))   # sunlight from the right
    rnd = random.Random(MOON_SEED)
    w = MOON_SIZE
    c = w / 2.0
    R = w * MOON_RADIUS
    maria = TileNoise(MOON_SEED + 1, 3, 3)
    grain = TileNoise(MOON_SEED + 2, 16, 3)
    craters = []
    for _ in range(MOON_CRATERS):
        r = rnd.uniform(0.02, 0.11) ** 1.6 * 2.4 * R / 2.0 + 1.5
        a, d = rnd.uniform(0, 2 * math.pi), R * math.sqrt(rnd.random()) * 0.92
        craters.append((c + math.cos(a) * d, c + math.sin(a) * d, r))
    rows = []
    for y in range(w):
        row = bytearray()
        for x in range(w):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            dist = math.hypot(dx, dy)
            cover = min(1.0, max(0.0, R - dist + 0.5))
            if cover <= 0:
                row += b'\x00\x00\x00\x00'
                continue
            rr = min(1.0, dist / R)
            z = math.sqrt(max(0.0, 1.0 - rr * rr))
            shade = 0.62 + 0.38 * z                                  # darker towards the rim
            shade *= 1.0 - 0.42 * smooth(0.46, 0.62, maria.at(x / w, y / w))   # the dark "seas"
            shade *= 0.94 + 0.12 * grain.at(x / w, y / w)
            for cx, cy, r in craters:
                q = math.hypot(x - cx, y - cy) / r
                if q < 1.0:
                    shade *= 0.95 + 0.03 * q                         # floor
                elif q < 1.35:
                    lit = ((x - cx) * -0.6 + (y - cy) * -0.8) / (q * r)   # rim lit from the upper left
                    shade *= 1.0 + 0.06 * lit * (1.35 - q) / 0.35
            shade = min(1.0, shade)
            lit = smooth(-0.04, 0.10, (dx / R) * lx + z * lz) if phase else 1.0
            shade *= 0.06 + 0.94 * lit
            a = cover * (0.10 + 0.90 * lit)
            row += bytes((int(255 * MOON_TINT[0] * shade), int(255 * MOON_TINT[1] * shade),
                          int(255 * MOON_TINT[2] * shade), int(255 * a)))
        rows.append(row)
    return rows


def orb():
    """A swollen, sickly orb with banded swirls and a soft halo (the Maw of Chaos)."""
    w = MOON_SIZE
    c = w / 2.0
    R = w * 0.34
    swirl = TileNoise(MOON_SEED + 7, 4, 4)
    rows = []
    for y in range(w):
        row = bytearray()
        for x in range(w):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            dist = math.hypot(dx, dy)
            if dist > R + 0.5:                                       # halo
                h = max(0.0, 1.0 - (dist - R) / (w * 0.15)) ** 2.2
                row += bytes((int(150 * h), int(200 * h), int(80 * h), int(140 * h)))
                continue
            cover = min(1.0, max(0.0, R - dist + 0.5))
            rr = dist / R
            z = math.sqrt(max(0.0, 1.0 - rr * rr))
            ang = math.atan2(dy, dx)
            band = swirl.at((ang / (2 * math.pi)) % 1.0, (rr * 0.6 + 0.2 * swirl.at(x / w, y / w)) % 1.0)
            v = (0.55 + 0.45 * z) * (0.45 + 1.1 * band)
            col = (0.70 * v + 0.15, 0.95 * v + 0.05, 0.45 * v)
            row += bytes(tuple(int(255 * min(1.0, k)) for k in col) + (int(255 * cover),))
        rows.append(row)
    return rows


def stars():
    rnd = random.Random(STAR_SEED)
    out = []
    for _ in range(STAR_COUNT):
        z = rnd.uniform(-1.0, 1.0)                     # even over the whole sphere
        a = rnd.uniform(0.0, 2 * math.pi)
        r = math.sqrt(1.0 - z * z)
        f = rnd.random()
        for (f0, w0), (f1, w1) in zip(STAR_SPREAD, STAR_SPREAD[1:]):
            if f <= f1:
                w = w0 + (w1 - w0) * (f - f0) / (f1 - f0)
                break
        out.append((r * math.cos(a), r * math.sin(a), z, w))
    out.sort(key=lambda s: s[3])
    return struct.pack('<I', len(out)) + b''.join(struct.pack('<4f', *s) for s in out)


if __name__ == '__main__':
    with open(os.path.join(OUT, 'stars.bin'), 'wb') as f:
        f.write(stars())
    print('stars done')
    write_png(os.path.join(OUT, 'tpsky_moon.png'), MOON_SIZE, MOON_SIZE, moon())
    for name, angle in PHASES.items():
        write_png(os.path.join(OUT, 'tpsky_moon_%s.png' % name), MOON_SIZE, MOON_SIZE, moon(angle))
    write_png(os.path.join(OUT, 'tpsky_orb.png'), MOON_SIZE, MOON_SIZE, orb())
    print('moons done')
    write_png(os.path.join(OUT, 'tpsky_clouds.png'), CLOUD_SIZE, CLOUD_SIZE, clouds())
    write_png(os.path.join(OUT, 'tpsky_clouds_heavy.png'), CLOUD_SIZE, CLOUD_SIZE, clouds(HEAVY_COVER, HEAVY_SEED))
    print('clouds done')
