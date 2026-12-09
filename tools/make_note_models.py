"""Treasure Notes item models: loose papers that aren't scrolls.

usage: python mods-src/tools/make_note_models.py     (numpy + Pillow; run WITHOUT -I)

  tpfold   a folded letter, lying flat, the fold slightly tented
  tpseal   the same letter closed with a red wax seal
  tpcrump  a crumpled ball of paper
  tpnbook  a small leather pocket notebook, lying flat
Writes treasurenotes/obj/<model>.bin + obj/txt16/<texture>.png. Units are feet; every model is
centred on the origin and lies flat (thin in z) so it can rest on a table like the vanilla scroll.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import darkbin                                        # noqa: E402
from make_item_models import Mesh, box, noise         # noqa: E402

SRC = os.path.dirname(TOOLS)
OBJ = os.path.join(SRC, 'treasurenotes', 'obj')
TXT = os.path.join(OBJ, 'txt16')
WORK = os.path.join(SRC, 'treasurenotes', 'art_src', 'models')
SCALE = 1.8


# ---------------------------------------------------------------------------- textures
def paper(W, H, seed, tone=(214, 196, 150), dark=0.22):
    n = noise(H, W, 40, seed=seed) * 0.6 + noise(H, W, 9, seed=seed + 1) * 0.4
    a = np.array(tone, np.float32)[None, None, :] * (1 - dark * 0.5 + dark * n[..., None])
    return a


def scribble_lines(img, box_, seed, rows=9, col=(52, 34, 20)):
    """Faint lines of 'handwriting' (wavy strokes) inside box_."""
    d = ImageDraw.Draw(img); r = random.Random(seed)
    x0, y0, x1, y1 = box_
    for i in range(rows):
        y = y0 + (y1 - y0) * (i + 0.5) / rows
        x = x0 + r.uniform(0, 8); end = x1 - r.uniform(0, (x1 - x0) * 0.35)
        while x < end:
            w = r.uniform(10, 34)
            pts = [(x + t, y + math.sin((x + t) * 0.6 + r.random()) * 1.6) for t in np.linspace(0, w, 8)]
            d.line(pts, fill=col, width=2)
            x += w + r.uniform(5, 9)


def fold_texture(seal=False):
    W = H = 512
    a = paper(W, H, 21)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB')
    d = ImageDraw.Draw(img)
    # top half (u 0..1, v 0..0.5): the outside of the letter - a few smudges and an address line
    scribble_lines(img, (60, 70, 452, 190), 3, rows=3)
    # bottom half (v 0.5..1): the underside / edges, plain with a fold shadow
    d.line([(0, 256), (512, 256)], fill=(150, 128, 92), width=3)
    if seal:
        d.ellipse((360, 300, 470, 410), fill=(140, 20, 16)); d.ellipse((380, 320, 450, 390), outline=(90, 10, 8), width=4)
    return img.filter(ImageFilter.GaussianBlur(0.6))


def crump_texture():
    W = H = 512
    a = paper(W, H, 33, tone=(206, 190, 148), dark=0.35)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB')
    d = ImageDraw.Draw(img); r = random.Random(5)
    for _ in range(40):                                   # creases
        x, y = r.uniform(0, W), r.uniform(0, H); ang = r.uniform(0, math.pi); L = r.uniform(40, 160)
        d.line([(x, y), (x + math.cos(ang) * L, y + math.sin(ang) * L)], fill=(160, 140, 100), width=2)
    scribble_lines(img, (20, 20, 490, 490), 9, rows=14, col=(60, 40, 24))
    return img.filter(ImageFilter.GaussianBlur(0.7))


def nbook_texture():
    W = H = 512
    leather = noise(H, W, 30, seed=7) * 0.5 + noise(H, W, 6, seed=8) * 0.5
    a = np.array((74, 40, 22), np.float32)[None, None, :] * (0.75 + 0.5 * leather[..., None])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB')
    d = ImageDraw.Draw(img)
    d.rectangle((24, 24, 488, 232), outline=(40, 20, 10), width=6)          # cover (top half)
    d.line([(60, 24), (60, 232)], fill=(46, 24, 12), width=8)               # spine edge
    d.rectangle((0, 256, 512, 512), fill=(222, 208, 170))                   # page edges (bottom half)
    for y in range(262, 512, 6): d.line([(0, y), (512, y)], fill=(190, 174, 136), width=1)
    d.rectangle((0, 256, 512, 300), fill=(70, 38, 20))                      # band of cover on the edges
    return img.filter(ImageFilter.GaussianBlur(0.5))


# ---------------------------------------------------------------------------- meshes
def fold_mesh(tex, seal=False):
    """Two panels hinged along y (the fold), tented 0.03 ft; flat underside; thin edges."""
    m = Mesh([tex + '.png'])
    hx, hy, t, lift = 0.30, 0.22, 0.01, 0.03
    z0 = -0.02
    top = [(-hx, -hy, z0 + t), (0, -hy, z0 + t + lift), (hx, -hy, z0 + t), (hx, hy, z0 + t), (0, hy, z0 + t + lift), (-hx, hy, z0 + t)]
    bot = [(-hx, -hy, z0), (hx, -hy, z0), (hx, hy, z0), (-hx, hy, z0)]
    V = [m.v(p) for p in top]; B = [m.v(p) for p in bot]
    uv = lambda x, y, v0=0.0, v1=0.5: m.t(((x + hx) / (2 * hx), v0 + (y + hy) / (2 * hy) * (v1 - v0)))
    def tri_norm(a, b, c):
        u = [b[k] - a[k] for k in range(3)]; w = [c[k] - a[k] for k in range(3)]
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        l = math.sqrt(sum(k * k for k in n)); return tuple(k / l for k in n)
    for quad in ([0, 1, 4, 5], [1, 2, 3, 4]):
        P = [top[i] for i in quad]; n = tri_norm(P[0], P[1], P[2])
        if n[2] < 0: n = tuple(-k for k in n)
        m.face([V[i] for i in quad], [uv(top[i][0], top[i][1]) for i in quad], [n] * 4)
    m.face(B[::-1], [uv(p[0], p[1], 0.5, 1.0) for p in bot[::-1]], [(0, 0, -1)] * 4)
    # edges: four sides (the two long sides are bent: split at the fold)
    edge_uv = lambda: [m.t((0.1, 0.96)), m.t((0.9, 0.96)), m.t((0.9, 0.99)), m.t((0.1, 0.99))]
    sides = [([0, 1], (-hx, -hy, z0), (0, -hy, z0), (0, -1, 0)), ([1, 2], (0, -hy, z0), (hx, -hy, z0), (0, -1, 0)),
             ([4, 3], (0, hy, z0), (hx, hy, z0), (0, 1, 0)), ([5, 4], (-hx, hy, z0), (0, hy, z0), (0, 1, 0))]
    for (ia, ib), pa, pb, n in sides:
        a, b = m.v(pa), m.v(pb)
        m.face([a, b, V[ib], V[ia]], edge_uv(), [n] * 4)
    m.face([B[1], B[2], V[3], V[2]], edge_uv(), [(1, 0, 0)] * 4)
    m.face([B[3], B[0], V[0], V[5]], edge_uv(), [(-1, 0, 0)] * 4)
    if seal:                                               # wax blob: an octagonal button on the top-right panel
        cx, cy, r, h = 0.17, 0.08, 0.055, 0.018
        zb = z0 + t + lift * (1 - cx / hx)
        ring_b = [m.v((cx + r * math.cos(a), cy + r * math.sin(a), zb)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
        ring_t = [m.v((cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a), zb + h)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
        seal_uv = lambda: m.t((0.81, 0.69))
        m.face(ring_t, [seal_uv() for _ in ring_t], [(0, 0, 1)] * 8)
        for i in range(8):
            j = (i + 1) % 8; a = (i + 0.5) * 2 * math.pi / 8
            m.face([ring_b[i], ring_b[j], ring_t[j], ring_t[i]], [seal_uv() for _ in range(4)], [(math.cos(a), math.sin(a), 0.4)] * 4)
    return m


def crump_mesh(tex):
    """Icosphere (2 subdivisions), radii jittered: a balled-up page. Faceted shading (face normals)."""
    m = Mesh([tex + '.png'])
    t = (1 + 5 ** 0.5) / 2
    P = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    P = [tuple(c / math.sqrt(sum(k * k for k in p)) for c in p) for p in P]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(2):
        cache = {}; NF = []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in cache:
                p = tuple((P[a][i] + P[b][i]) / 2 for i in range(3)); l = math.sqrt(sum(c * c for c in p))
                P.append(tuple(c / l for c in p)); cache[k] = len(P) - 1
            return cache[k]
        for a, b, c in F:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            NF += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = NF
    r = random.Random(11)
    R = [0.19 * (0.72 + 0.5 * r.random()) for _ in P]
    Q = [(p[0] * R[i], p[1] * R[i] * 1.1, p[2] * R[i] * 0.8) for i, p in enumerate(P)]
    zmin = min(q[2] for q in Q); zmax = max(q[2] for q in Q)
    Q = [(q[0], q[1], q[2] - (zmin + zmax) / 2) for q in Q]
    V = [m.v(q) for q in Q]
    for a, b, c in F:
        A, B, C = Q[a], Q[b], Q[c]
        u = [B[k] - A[k] for k in range(3)]; w = [C[k] - A[k] for k in range(3)]
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        l = math.sqrt(sum(k * k for k in n)) or 1; n = tuple(k / l for k in n)
        cen = [(A[k] + B[k] + C[k]) / 3 for k in range(3)]
        if sum(n[k] * cen[k] for k in range(3)) < 0: n = tuple(-k for k in n)
        ts = [m.t((0.5 + math.atan2(p[1], p[0]) / (2 * math.pi), 0.5 + p[2] * 2.0)) for p in (A, B, C)]
        m.face([V[a], V[b], V[c]], ts, [n] * 3)
    return m


def nbook_mesh(tex):
    m = Mesh([tex + '.png'])
    hx, hy, hz = 0.20, 0.28, 0.045
    box(m, (-hx, -hy, -hz), (hx, hy, hz), {'+z': (0.0, 0.0, 1.0, 0.5), '-z': (0.0, 0.0, 1.0, 0.5), '*': (0.0, 0.5, 1.0, 1.0)})
    return m


MODELS = [  # model name, texture name, mesh builder, painter
    ('tpfold', 'TPnoteFold', lambda t: fold_mesh(t), lambda: fold_texture()),
    ('tpseal', 'TPnoteSeal', lambda t: fold_mesh(t, seal=True), lambda: fold_texture(seal=True)),
    ('tpcrump', 'TPnoteCrmp', crump_mesh, crump_texture),
    ('tpnbook', 'TPnoteBook', nbook_mesh, nbook_texture),
]


def main():
    os.makedirs(TXT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
    for name, tex, build, paint in MODELS:
        m = build(tex)
        m.verts = [tuple(c * SCALE for c in v) for v in m.verts]   # Thief props are bigger than life
        img = paint(); img.save(os.path.join(TXT, tex + '.png'), optimize=True)
        info = darkbin.write_bin(os.path.join(OBJ, name + '.bin'), name, m.__dict__)
        img.save(os.path.join(WORK, tex + '.png'))
        m.write_obj(os.path.join(WORK, name + '.obj'), os.path.join(WORK, name + '.mtl'), tex + '.png')
        back = darkbin.read(os.path.join(OBJ, name + '.bin'))
        zs = [v[2] for v in m.verts]
        print('%-8s %s  (%d verts, %d pgons, z %.3f..%.3f)' % (name, info, back.nverts, len(back.pgons), min(zs), max(zs)))


if __name__ == '__main__':
    main()
