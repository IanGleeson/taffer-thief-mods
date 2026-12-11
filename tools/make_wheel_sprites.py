"""Turn the wheel art masters into in-game sprites (mods-src/weaponwheel/intrface/).

usage: python -I mods-src/tools/make_wheel_sprites.py [--only key,key] [--stills]

The overlay canvas is always 480 units tall, scaled to the screen (x4.5 at 4K).
Sprites are made big enough to stay sharp at 4K when drawn as scaled overlay
layers, plus small fallbacks for plain drawing (1 pixel = 1 canvas unit).
Runs on all CPU cores. --only rebuilds just those items (and not the pointer).
"""
import os
import sys
from multiprocessing import Pool

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import pngtool  # noqa: E402

SRC = os.path.dirname(TOOLS)
ART = os.path.join(SRC, 'weaponwheel', 'art_src')
OUT = os.path.join(SRC, 'weaponwheel', 'intrface')

STILL_PX, SPIN_PX, PTR_PX = 207, 256, 96          # stills: 46 canvas units x 4.5 px (4K), drawn 1:1 into the ring
DIM = 0.32                                          # unowned items: darkened + greyed (the ring layer drops see-through pixels)
RING_PX = 1692                                      # blank canvas for the ring layer (376 canvas units x 4.5)
BG_PX = 512                                         # the background disc (drawn scaled up: a smooth gradient)
FALLBACK_STILL, FALLBACK_PTR = 44, 22               # canvas-sized (fallback has no revolve)
SPIN_FRAMES, PTR_STEPS = 48, 36


def convert(job):
    src, dst, size = job[:3]
    w, h, px = pngtool.load(src)
    out = pngtool.resize(w, h, px, size, size)
    if len(job) > 3:
        k = job[3]
        for row in out:
            for i in range(0, len(row), 4):
                g = (row[i] * 30 + row[i + 1] * 59 + row[i + 2] * 11) // 100
                for c in range(3):
                    row[i + c] = int((row[i + c] * 0.4 + g * 0.6) * k)
    pngtool.save(dst, size, size, out)
    return dst


def background():
    """The wheel's background: a soft dark disc, darkest in a band under the ring of items
    (0.73 of its radius, as the wheel draws it 444 canvas units across), lighter in the middle,
    fading out just past the item names. Full strength here; the wheel sets how see-through."""
    import math
    rows, c = [], (BG_PX - 1) / 2
    for y in range(BG_PX):
        row = bytearray(BG_PX * 4)
        for x in range(BG_PX):
            r = math.hypot(x - c, y - c) / (BG_PX / 2)
            band = math.exp(-((r - 0.73) / 0.2) ** 2)
            t = min(1.0, max(0.0, (0.99 - r) / 0.15)); edge = t * t * (3 - 2 * t)
            a = int(round(255 * edge * (0.5 + 0.5 * band)))
            row[x * 4:x * 4 + 4] = bytes((6, 5, 4, a))
        rows.append(row)
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    only = None
    if '--only' in sys.argv:
        only = set(sys.argv[sys.argv.index('--only') + 1].split(','))
    keys = sorted({f.rsplit('_still', 1)[0] for f in os.listdir(os.path.join(ART, 'items')) if f.endswith('_still.png')})
    if only:
        keys = [k for k in keys if k in only]
    stills_only = '--stills' in sys.argv           # just stills / dimmed stills / ring (no revolve frames)
    # clear stale sprites of the items being rebuilt (frame counts may change)
    for f in os.listdir(OUT):
        if not f.startswith(('TPww_', 'TPwf_', 'TPwd_')) or f == 'TPww_ring.png':
            continue
        k = f[5:-4]
        if stills_only and '_s' in k[-4:]:
            continue
        if (only is None and not stills_only) or any(k == x or k.startswith(x + '_s') for x in keys):
            os.remove(os.path.join(OUT, f))
    jobs = []
    for k in keys:
        base = os.path.join(ART, 'items', k)
        jobs.append((base + '_still.png', os.path.join(OUT, 'TPww_%s.png' % k), STILL_PX))
        jobs.append((base + '_still.png', os.path.join(OUT, 'TPwd_%s.png' % k), STILL_PX, DIM))
        jobs.append((base + '_still.png', os.path.join(OUT, 'TPwf_%s.png' % k), FALLBACK_STILL))
        # items-wheel art (m_*) ships every other revolve frame (the wheel shows 24)
        for f in (range(0, SPIN_FRAMES, 2 if k.startswith('m_') else 1) if not stills_only else []):
            jobs.append((base + '_spin%02d.png' % f, os.path.join(OUT, 'TPww_%s_s%02d.png' % (k, f)), SPIN_PX))
    if only is None and not stills_only:
        for i in range(PTR_STEPS):
            src = os.path.join(ART, 'pointer', 'ptr%02d.png' % i)
            jobs.append((src, os.path.join(OUT, 'TPww_ptr%02d.png' % i), PTR_PX))
            jobs.append((src, os.path.join(OUT, 'TPwf_ptr%02d.png' % i), FALLBACK_PTR))
    pngtool.save(os.path.join(OUT, 'TPww_bg.png'), BG_PX, BG_PX, background())
    ring = os.path.join(OUT, 'TPww_ring.png')
    if not os.path.exists(ring):
        pngtool.save(ring, RING_PX, RING_PX, [bytearray(RING_PX * 4) for _ in range(RING_PX)])
    with Pool() as pool:
        for n, _ in enumerate(pool.imap_unordered(convert, jobs, chunksize=4)):
            if n % 200 == 0:
                print('%d/%d' % (n, len(jobs)), flush=True)
    n = len(os.listdir(OUT))
    size = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print('%d items, %d files total, %.1f MB in %s' % (len(keys), n, size / 1e6, OUT))


if __name__ == '__main__':
    main()
