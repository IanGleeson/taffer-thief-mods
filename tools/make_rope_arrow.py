"""Build the Rope Arrow's look for Taffer's Visuals (Item looks): the game's own arrow (ThiefEE's
remastered ARROW.bin, as the game shows it) with a coil of hemp rope wound round the shaft, as
Weapon Wheel+ draws it (render_wheel_assets.add_rope_coil: from 55% to 78% of the length, from the
fletching end; rope half as thick as the shaft, wound tight).

usage: python mods-src/tools/make_rope_arrow.py      (needs numpy + Pillow: run WITHOUT -I)
writes
  itemlooks/obj/tpropear.bin            the model (the arrow keeps ThiefEE's material, ND-arrow, by
                                        name: no game texture is copied into the mod)
  itemlooks/obj/txt16/TPrope.png        the rope's texture, + TPrope_s.png and TPrope.mtl
"""
import math
import os
import sys
import tempfile
import zipfile

import numpy as np
from PIL import Image

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import darkbin  # noqa: E402
from make_item_models import Mesh, tube, write_material, noise  # noqa: E402

SRC = os.path.dirname(TOOLS)
GAME = os.path.dirname(SRC)
OUT = os.path.join(SRC, 'itemlooks', 'obj')
NAME = 'tpropear'
ROPE_TEX = 'TPrope'
SPAN = (0.55, 0.78)          # the wheel's coil: fractions of the length from the fletching end
STEPS_PER_TURN, SIDES = 8, 5


def game_arrow():
    z = zipfile.ZipFile(os.path.join(GAME, 'mods', 'thiefee.kpf'))
    p = os.path.join(tempfile.gettempdir(), 'tp_ee_arrow.bin')
    open(p, 'wb').write(z.read('obj/ARROW.bin'))
    return darkbin.read(p)


def newell(P):
    n = [0.0, 0.0, 0.0]
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1])
    l = math.sqrt(sum(c * c for c in n)) or 1.0
    return [c / l for c in n]


def build():
    src = game_arrow()
    V = darkbin.world_verts(src)
    mesh = Mesh([src.mats[0]['name'], ROPE_TEX + '.png'])
    vi = [mesh.v(v) for v in V]
    ti = [mesh.t(uv) for uv in src.uvs]
    # Dark polygons are clockwise seen from outside: the outward normal is the reverse of Newell's
    polys = []
    for pg in src.pgons:
        P = [V[i] for i in pg['verts']]
        n = [-c for c in newell(P)]
        polys.append((pg, n))
    # smooth normals per corner: the faces round a vertex within 50 degrees of this one
    around = {}
    for k, (pg, n) in enumerate(polys):
        for i in pg['verts']:
            around.setdefault(i, []).append(n)
    cos_lim = math.cos(math.radians(50))
    for pg, n in polys:
        ns = []
        for i in pg['verts']:
            acc = [0.0, 0.0, 0.0]
            for m in around[i]:
                if sum(a * b for a, b in zip(m, n)) >= cos_lim:
                    acc = [a + b for a, b in zip(acc, m)]
            l = math.sqrt(sum(c * c for c in acc)) or 1.0
            ns.append(tuple(c / l for c in acc))
        vs = [vi[i] for i in pg['verts']][::-1]          # counter-clockwise for Mesh.face / write_bin
        ts = [ti[i] for i in pg['uvs']][::-1]
        mesh.face(vs, ts, ns[::-1], 0)

    # the coil (as the wheel draws it)
    A = np.array(V)
    lo, hi = A[:, 0].min(), A[:, 0].max()
    mid = A[(A[:, 0] > lo + (hi - lo) * 0.25) & (A[:, 0] < lo + (hi - lo) * 0.75)]
    shaft = float(np.hypot(mid[:, 1], mid[:, 2]).max())
    rr = shaft * 0.55
    R = shaft + rr * 0.9
    x0, x1 = lo + (hi - lo) * SPAN[0], lo + (hi - lo) * SPAN[1]
    turns = max(3, int((x1 - x0) / (rr * 2.1)))
    steps = turns * STEPS_PER_TURN
    pts = []
    for i in range(steps + 1):
        t = i / steps
        a = 2 * math.pi * turns * t
        pts.append((x0 + (x1 - x0) * t, R * math.cos(a), R * math.sin(a)))
    first = len(mesh.faces)
    tube(mesh, pts, [rr] * len(pts), (0.0, 0.0, 1.0, 1.0), SIDES)
    for f in mesh.faces[first:]:
        f['mat'] = 1
    print('shaft radius %.4f ft, rope %.4f ft, %d turns from %.2f to %.2f ft, %d faces in all' % (shaft, rr, turns, x0, x1, len(mesh.faces)))
    return mesh


def rope_texture(W=128, H=128):
    """Hemp: tan, with strands twisting along the rope (u round it, v along)."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    twist = 0.5 + 0.5 * np.sin((x / W * 3 + y / H * 6) * 2 * math.pi)       # three strands, twisting
    fibre = noise(H, W, 6, seed=7)
    dark, light = np.array([62, 42, 22], np.float32), np.array([128, 96, 56], np.float32)
    f = np.clip(0.25 + 0.55 * twist + 0.35 * (fibre - 0.5), 0, 1)[..., None]
    return dark + (light - dark) * f


def main():
    os.makedirs(os.path.join(OUT, 'txt16'), exist_ok=True)
    m = build()
    tex = rope_texture()
    Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8), 'RGB').save(os.path.join(OUT, 'txt16', ROPE_TEX + '.png'), optimize=True)
    spec = np.full((128, 128), 12, np.uint8)                  # dull: hemp hardly shines
    Image.fromarray(np.dstack([spec] * 3), 'RGB').save(os.path.join(OUT, 'txt16', ROPE_TEX + '_s.png'), optimize=True)
    write_material(os.path.join(OUT, 'txt16'), ROPE_TEX)
    info = darkbin.write_bin(os.path.join(OUT, NAME + '.bin'), NAME, m.__dict__)
    back = darkbin.read(os.path.join(OUT, NAME + '.bin'))
    print('%s %s (re-read: %d verts, %d pgons, mats %s)' % (NAME, info, back.nverts, len(back.pgons), [x['name'] for x in back.mats]))


if __name__ == '__main__':
    main()
