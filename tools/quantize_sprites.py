"""Shrink the wheel sprites: 256-colour PNGs (with per-colour transparency).

usage: python mods-src/tools/quantize_sprites.py [--only key,key] [--test outdir]
(needs Pillow + numpy - run WITHOUT -I so the user site-packages are found)

One palette per item, shared by its revolve frames and stills, chosen with k-means in
premultiplied RGBA so soft shading keeps its gradients; light ordered dithering hides
what banding is left. Files already in palette mode are skipped (safe to re-run).
"""
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(SRC, 'weaponwheel', 'intrface')
COLORS = 256
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16.0 - 0.5)


def groups(names):
    """item key -> files (stills, dimmed still, revolve frames)."""
    g = {}
    for f in names:
        if not f.endswith('.png') or f.startswith('TPwf_') or f == 'TPww_ring.png':
            continue
        stem = f[5:-4]
        if f.startswith('TPww_ptr'):
            key = 'ptr'
        elif len(stem) > 4 and stem[-4:-2] == '_s' and stem[-2:].isdigit():
            key = stem[:-4]
        else:
            key = stem
        g.setdefault(key, []).append(f)
    return g


def kmeans(samples, k, iters=12, seed=1):
    rng = np.random.default_rng(seed)
    k = min(k, len(samples))
    cent = samples[rng.choice(len(samples), k, replace=False)].copy()
    for _ in range(iters):
        idx = nearest(samples, cent)
        for j in range(k):
            m = samples[idx == j]
            if len(m):
                cent[j] = m.mean(0)
            else:                                    # dead centre: reseed on a random sample
                cent[j] = samples[rng.integers(len(samples))]
    return cent


def nearest(px, cent):
    out = np.empty(len(px), np.int32)
    cn = (cent ** 2).sum(1)
    for i in range(0, len(px), 16384):
        c = px[i:i + 16384]
        d = cn[None, :] - 2.0 * c @ cent.T
        out[i:i + 16384] = d.argmin(1)
    return out


def premul(a):
    """RGBA uint8 -> premultiplied float (alpha weighted x2 so edges keep their shape)."""
    f = a.astype(np.float32)
    al = f[..., 3:4] / 255.0
    return np.concatenate([f[..., :3] * al, f[..., 3:4] * 2.0], -1)


def do_group(job):
    key, files = job
    arrs = {}
    for f in files:
        im = Image.open(os.path.join(DIR, f))
        if im.mode == 'P':
            continue
        arrs[f] = np.asarray(im.convert('RGBA'))
    if not arrs:
        return key, 0, 0
    # palette from visible pixels of all the item's pictures
    samp = []
    for a in arrs.values():
        p = premul(a).reshape(-1, 4)
        vis = p[:, 3] > 0
        if vis.any():
            samp.append(p[vis][:: max(1, vis.sum() // 4000)])
    samp = np.concatenate(samp) if samp else np.zeros((1, 4), np.float32)
    cent = kmeans(samp, COLORS - 1)                   # entry 0 = fully transparent
    before = after = 0
    for f, a in arrs.items():
        path = os.path.join(DIR, f)
        before += os.path.getsize(path)
        h, w = a.shape[:2]
        p = premul(a)
        # ordered dither: nudge colours by a fraction of a palette step before matching
        p[..., :3] += (np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w] * 10.0)[..., None]
        idx = nearest(p.reshape(-1, 4), cent).reshape(h, w) + 1
        idx[a[..., 3] == 0] = 0
        al = np.clip(cent[:, 3] / 2.0, 0, 255)
        rgb = np.clip(cent[:, :3] / np.maximum(al[:, None] / 255.0, 1e-3), 0, 255)
        pal = np.vstack([[0, 0, 0], rgb]).astype(np.uint8)
        alpha = np.concatenate([[0], al]).astype(np.uint8)
        out = Image.fromarray(idx.astype(np.uint8), 'P')
        out.putpalette(pal.flatten().tolist())
        out.info['transparency'] = bytes(alpha)
        dst = path if not TEST else os.path.join(TEST, f)
        out.save(dst, optimize=True, transparency=bytes(alpha))
        after += os.path.getsize(dst)
    return key, before, after


TEST = None


def main():
    global TEST
    if '--test' in sys.argv:
        TEST = sys.argv[sys.argv.index('--test') + 1]
        os.makedirs(TEST, exist_ok=True)
    g = groups(os.listdir(DIR))
    if '--only' in sys.argv:
        only = set(sys.argv[sys.argv.index('--only') + 1].split(','))
        g = {k: v for k, v in g.items() if k in only}
    tb = ta = 0
    with Pool(initializer=_init, initargs=(TEST,)) as pool:
        for key, b, a in pool.imap_unordered(do_group, sorted(g.items())):
            tb += b; ta += a
    print('%d items: %.1f MB -> %.1f MB' % (len(g), tb / 1e6, ta / 1e6))


def _init(test):
    global TEST
    TEST = test


if __name__ == '__main__':
    main()
