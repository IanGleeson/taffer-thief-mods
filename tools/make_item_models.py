"""Build the custom models: the Sleep Dart, the Smoke Bomb, the parlour Music Box, the Flare Arrow,
the Decoy Bell and the other tools (see MODELS).

usage: python mods-src/tools/make_item_models.py      (needs numpy + Pillow: run WITHOUT -I)

Each model is made from turned (lathe) parts and flat vanes, with a hand-laid UV atlas
and a procedurally painted texture. Writes, per model:
  <package>/obj/<model>.bin            game model (LGMD v4, like ThiefEE's)
  <package>/obj/txt16/<texture>.png    its texture, + <texture>_s.png (shininess) and <texture>.mtl
  _shared/obj/txt16/TPenv.png, TPrim.png  reflection + rim textures the materials use
  weaponwheel/art_src/_work/<model>.obj (+ texture copy) for the wheel art renders
Units are feet. Dart: tip at +x (like the arrows). Pot: centred on its body, neck up (+z).
"""
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import darkbin  # noqa: E402

SRC = os.path.dirname(TOOLS)
WORK = os.path.join(SRC, 'weaponwheel', 'art_src', '_work')


# ---------------------------------------------------------------------------- mesh building
class Mesh:
    def __init__(self, mats):
        self.verts, self.uvs, self.faces, self.mats = [], [], [], mats
        self.sub, self.vsub = 0, []          # current sub-object (moving part) for new vertices/faces

    def v(self, p):
        self.verts.append(tuple(float(c) for c in p)); self.vsub.append(self.sub); return len(self.verts) - 1

    def t(self, uv):
        self.uvs.append((float(uv[0]), float(uv[1]))); return len(self.uvs) - 1

    def face(self, vs, ts, ns, mat=0):
        """Adds a flat convex polygon, wound counter-clockwise around its corner normals."""
        P = [self.verts[i] for i in vs]
        nx = ny = nz = 0.0
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1])
        want = [sum(n[k] for n in ns) for k in range(3)]
        if nx * want[0] + ny * want[1] + nz * want[2] < 0:
            vs, ts, ns = vs[::-1], ts[::-1], ns[::-1]
        # convexity check (Dark polygons must be convex)
        sgn = 0
        for i in range(len(P)):
            a, b, c = (self.verts[vs[(i + j) % len(vs)]] for j in range(3))
            u = [b[k] - a[k] for k in range(3)]; w = [c[k] - b[k] for k in range(3)]
            cr = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
            d = cr[0] * nx + cr[1] * ny + cr[2] * nz
            if abs(d) > 1e-12:
                if sgn and (d > 0) != (sgn > 0):
                    raise ValueError('non-convex polygon %r' % (P,))
                sgn = 1 if d > 0 else -1
        self.faces.append({'v': vs, 't': ts, 'n': ns, 'mat': mat, 'sub': self.sub})

    def lathe(self, prof, rect, sides, axis='x', phase=0.0, smooth=True, xform=None):
        """Surface of revolution. prof = [(a, r)] along the axis (a increasing = UV v increasing);
        rect = (u0, v0, u1, v1) texture region (u around, v along the profile)."""
        u0, v0, u1, v1 = rect
        L = [0.0]
        for i in range(1, len(prof)):
            L.append(L[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
        tot = L[-1] or 1.0

        def pos(a, r, ang):
            c, s = math.cos(ang), math.sin(ang)
            p = (a, r * c, r * s) if axis == 'x' else (r * c, r * s, a)
            return xform(p) if xform else p

        def nrm(da, dr, ang):            # profile tangent (da, dr) -> outward normal
            na, nr = -dr, da             # rotate tangent: (a,r) plane normal pointing to +r
            c, s = math.cos(ang), math.sin(ang)
            n = (na, nr * c, nr * s) if axis == 'x' else (nr * c, nr * s, na)
            if xform:
                o = xform((0, 0, 0)); p = xform(n); n = (p[0] - o[0], p[1] - o[1], p[2] - o[2])
            return n

        angs = [phase + 2 * math.pi * k / sides for k in range(sides)]
        rings, tans = [], []
        for i, (a, r) in enumerate(prof):
            rings.append([self.v(pos(a, r, g)) for g in angs] if r > 1e-6 else [self.v(pos(a, 0, 0))] * sides)
        for i in range(len(prof) - 1):
            da = prof[i + 1][0] - prof[i][0]; dr = prof[i + 1][1] - prof[i][1]
            l = math.hypot(da, dr) or 1.0
            tans.append((da / l, dr / l))
        uvr = []
        for i in range(len(prof)):
            vv = v0 + (v1 - v0) * L[i] / tot
            uvr.append([self.t((u0 + (u1 - u0) * k / sides, vv)) for k in range(sides + 1)])
        for i in range(len(prof) - 1):
            ta = tans[i]
            for k in range(sides):
                k2 = (k + 1) % sides
                g1, g2 = angs[k], angs[k] + 2 * math.pi / sides

                def cn(row, g):
                    if not smooth:
                        return nrm(ta[0], ta[1], (g1 + g2) / 2)
                    ts = [tans[j] for j in (row - 1, row) if 0 <= j < len(tans)]
                    return nrm(sum(x[0] for x in ts), sum(x[1] for x in ts), g)
                a0, a1 = rings[i][k], rings[i][k2]
                b0, b1 = rings[i + 1][k], rings[i + 1][k2]
                ta0, ta1, tb0, tb1 = uvr[i][k], uvr[i][k + 1], uvr[i + 1][k], uvr[i + 1][k + 1]
                # CCW seen from outside (increasing angle, then along the axis)
                quad = [(a0, ta0, cn(i, g1)), (b0, tb0, cn(i + 1, g1)), (b1, tb1, cn(i + 1, g2)), (a1, ta1, cn(i, g2))]
                quad =[q for j, q in enumerate(quad) if j == 0 or q[0] != quad[j - 1][0]]
                if len(quad) > 1 and quad[-1][0] == quad[0][0]:
                    quad.pop()
                if len(quad) >= 3:
                    self.face([q[0] for q in quad], [q[1] for q in quad], [q[2] for q in quad])

    def vane(self, outline, ang, thick, rect, mat=0):
        """Flat two-sided fin in the plane at angle `ang` around the x axis.
        outline = [(x, h)] convex polygon, h = distance from the axis."""
        c, s = math.cos(ang), math.sin(ang)
        side = (0.0, -s, c)                      # normal of the fin plane
        xs = [p[0] for p in outline]; hs = [p[1] for p in outline]
        x0, x1, h0, h1 = min(xs), max(xs), min(hs), max(hs)
        u0, v0, u1, v1 = rect
        for sgn in (1, -1):
            off = sgn * thick / 2
            vs, ts = [], []
            for x, h in outline:
                vs.append(self.v((x, h * c + off * side[1], h * s + off * side[2])))
                ts.append(self.t((u0 + (u1 - u0) * (x - x0) / (x1 - x0), v1 - (v1 - v0) * (h - h0) / (h1 - h0))))
            n = (0.0, side[1] * sgn, side[2] * sgn)
            self.face(vs, ts, [n] * len(vs), mat)

    def write_obj(self, path, mtl_name, tex_name):
        lines = ['mtllib %s' % os.path.basename(mtl_name)]
        lines += ['v %.6f %.6f %.6f' % p for p in self.verts]
        lines += ['vt %.6f %.6f' % (u, 1.0 - v) for u, v in self.uvs]
        ns = []
        for f in self.faces:
            for n in f['n']:
                l = math.sqrt(sum(c * c for c in n)) or 1.0
                ns.append(tuple(c / l for c in n))
        lines += ['vn %.5f %.5f %.5f' % n for n in ns]
        lines.append('usemtl %s' % self.mats[0])
        k = 1
        for f in self.faces:
            lines.append('f ' + ' '.join('%d/%d/%d' % (a + 1, b + 1, k + j) for j, (a, b) in enumerate(zip(f['v'], f['t']))))
            k += len(f['v'])
        open(path, 'w').write('\n'.join(lines) + '\n')
        open(mtl_name, 'w').write('newmtl %s\nmap_Kd %s\n' % (self.mats[0], tex_name))


# ---------------------------------------------------------------------------- painting
rng = np.random.default_rng(7)


def noise(h, w, cell, octaves=4, seed=None):
    """Tileable-ish fractal value noise in 0..1."""
    r = np.random.default_rng(seed) if seed is not None else rng
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        gh, gw = max(2, int(h / cell) + 2), max(2, int(w / cell) + 2)
        g = r.random((gh, gw)).astype(np.float32)
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((w + int(w / (gw - 1)), h + int(h / (gh - 1))), Image.BICUBIC)
        out += amp * np.asarray(img, np.float32)[:h, :w] / 255.0
        tot += amp; amp *= 0.5; cell = max(1.0, cell / 2)
    return out / tot


def lerp(a, b, t):
    a = np.asarray(a, np.float32); b = np.asarray(b, np.float32)
    return a + (b - a) * t[..., None]


def put(tex, rect, rgb):
    """rect in UV units (u0, v0, u1, v1); v=0 is the top row."""
    H, W = tex.shape[:2]
    x0, y0, x1, y1 = int(rect[0] * W), int(rect[1] * H), int(rect[2] * W), int(rect[3] * H)
    tex[y0:y1, x0:x1] = np.clip(rgb, 0, 255)


def size(rect, W, H):
    return int(rect[3] * H) - int(rect[1] * H), int(rect[2] * W) - int(rect[0] * W)


# ---------------------------------------------------------------------------- Sleep Dart
DART_TEX = 'TPdart'
D_SHAFT = (0.0, 0.0, 0.25, 1.0)
D_FLETCH = (0.25, 0.0, 0.75, 0.5)
D_VIAL = (0.75, 0.0, 0.875, 0.5)
D_BRASS = (0.875, 0.0, 1.0, 0.5)
D_NEEDLE = (0.75, 0.5, 0.875, 1.0)
D_NOCK = (0.875, 0.5, 1.0, 1.0)
D_BAND = (0.25, 0.5, 0.75, 1.0)          # dyed binding wraps on the shaft


DART_LEN = 1.0       # length: full arrow length, 3.5 ft (a 2.2 ft dart was tried and reverted)
DART_GIRTH = 0.50    # ...and slimmer (shaft, vial, fletching). The Marking Dart uses both too.


def dart_mesh():
    m = Mesh([DART_TEX + '.png'])
    S = 10                                   # sides for the thin parts
    L, G = DART_LEN, DART_GIRTH
    def P(prof): return [(x * L, r * G) for x, r in prof]
    R = 0.026                                # shaft radius (before scaling)
    # nock (bone) - with a notch suggested by a waist
    m.lathe(P([(-1.79, 0.0), (-1.79, 0.020), (-1.775, 0.030), (-1.745, 0.031), (-1.73, R)]), D_NOCK, S)
    # shaft (dark wood) up to the binding
    m.lathe(P([(-1.73, R), (0.86, R)]), D_SHAFT, S)
    # dyed binding wraps where the fletching sits and behind the collar
    m.lathe(P([(-1.66, R + 0.004), (-1.02, R + 0.004)]), D_BAND, S, phase=0.3)
    m.lathe(P([(-1.66, R), (-1.66, R + 0.004)]), D_BAND, S, smooth=False)
    m.lathe(P([(-1.02, R + 0.004), (-1.02, R)]), D_BAND, S, smooth=False)
    # brass rear collar (holds the vial)
    m.lathe(P([(0.86, R), (0.86, 0.050), (0.89, 0.058), (0.95, 0.058), (0.97, 0.052), (0.98, 0.047)]), D_BRASS, 14, smooth=False)
    # the vial: slim glass capsule of indigo draught
    m.lathe(P([(0.98, 0.047), (1.00, 0.049), (1.27, 0.049), (1.29, 0.047)]), D_VIAL, 14)
    # brass front cap tapering into the needle socket
    m.lathe(P([(1.29, 0.047), (1.29, 0.054), (1.32, 0.054), (1.37, 0.026), (1.39, 0.016)]), D_BRASS, 14, smooth=False)
    # steel needle
    m.lathe(P([(1.39, 0.016), (1.40, 0.012), (1.62, 0.006), (1.70, 0.0)]), D_NEEDLE, 8)
    # three vanes (fletching), swept back
    out = P([(-1.64, 0.026), (-1.07, 0.026), (-1.16, 0.060), (-1.34, 0.098), (-1.56, 0.118), (-1.66, 0.112)])
    for k in range(3):
        m.vane(out, math.pi / 2 + k * 2 * math.pi / 3, 0.006, D_FLETCH)
    return m


def dart_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    # shaft: dark stained ash, grain along the length (v)
    h, w = size(D_SHAFT, W, H)
    grain = noise(h, w, 3, 3) * 0.5 + np.repeat(noise(1, w, 2, 2), h, 0) * 0.5
    streak = np.repeat(noise(h, 1, 40, 3), w, 1)
    put(tex, D_SHAFT, lerp((34, 30, 38), (70, 60, 66), grain * 0.8 + streak * 0.2))
    # binding: indigo-dyed thread wraps (diagonal stripes)
    h, w = size(D_BAND, W, H)
    yy, xx = np.mgrid[0:h, 0:w]
    stripe = (np.sin((yy * 0.9 + xx * 0.25)) * 0.5 + 0.5) ** 1.5
    put(tex, D_BAND, lerp((18, 20, 52), (70, 78, 150), stripe * 0.8 + noise(h, w, 4, 2) * 0.2))
    # fletching: dark blue-grey feathers with a pale quill and barbs (x = along, y = height from shaft)
    h, w = size(D_FLETCH, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t_h = 1.0 - yy / h                              # 0 at the shaft? (v1 = shaft side)
    barbs = (np.sin((xx * 0.55 + (h - yy) * 0.9) * 0.9) * 0.5 + 0.5)
    base = lerp((22, 28, 58), (56, 70, 120), barbs * 0.55 + noise(h, w, 6, 3) * 0.45)
    edge = np.clip((yy / h - 0.0) * 1.2, 0, 1)      # darker toward the outer edge (top rows)
    base = base * (0.55 + 0.45 * edge[..., None])
    quill = np.exp(-((yy - (h - 3)) / 3.0) ** 2)    # pale line along the shaft edge
    base = base * (1 - quill[..., None]) + np.array([150, 150, 160]) * quill[..., None]
    put(tex, D_FLETCH, base)
    # vial: deep indigo liquid with a soft lengthwise sheen
    h, w = size(D_VIAL, W, H)
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32) / h            # 0 = rear end of the vial
    glow = 0.55 + 0.45 * np.sin(np.clip(yy, 0, 1) * math.pi)      # brighter in the middle of the glass
    liquid = lerp((40, 22, 96), (120, 80, 230), np.clip(glow * 0.8 + noise(h, w, 12, 2) * 0.2, 0, 1))
    bubble = np.exp(-((yy - 0.1) / 0.035) ** 2)                   # air gap at the back
    put(tex, D_VIAL, liquid * (1 - bubble[..., None] * 0.7) + np.array([190, 180, 230]) * bubble[..., None] * 0.7)
    # brass
    h, w = size(D_BRASS, W, H)
    put(tex, D_BRASS, lerp((92, 64, 24), (196, 150, 70), noise(h, w, 8, 3) ** 0.8))
    # needle: blued steel
    h, w = size(D_NEEDLE, W, H)
    put(tex, D_NEEDLE, lerp((70, 76, 92), (170, 178, 196), noise(h, w, 6, 2)))
    # nock: bone
    h, w = size(D_NOCK, W, H)
    put(tex, D_NOCK, lerp((150, 140, 118), (210, 200, 176), noise(h, w, 6, 3)))
    return tex


# ---------------------------------------------------------------------------- Marking Dart
# Its own model (a pen-nib head, cross flights) on the dart's texture layout: the nib's tip
# coated in glowing purple phosphor paste, ochre twine and pale grey flights.
MDART_TEX = 'TPmdart'


def mdart_mesh():
    """Its own shape: a broad flat pen nib (slit, breather hole, tip coated in glowing
    phosphor paste) on a brass ink-reservoir ferrule, a twine-wrapped shaft and four
    rounded cross flights."""
    m = Mesh([MDART_TEX + '.png'])
    S, R = 10, 0.024
    L, G = DART_LEN, DART_GIRTH
    def P(prof): return [(x * L, r * G) for x, r in prof]
    m.lathe(P([(-1.79, 0.0), (-1.79, 0.020), (-1.775, 0.029), (-1.745, 0.030), (-1.73, R)]), D_NOCK, S)
    m.lathe(P([(-1.73, R), (0.62, R)]), D_SHAFT, S)
    m.lathe(P([(-1.72, R), (-1.72, R + 0.005), (-1.62, R + 0.005), (-1.62, R)]), D_BAND, S, phase=0.3, smooth=False)
    m.lathe(P([(0.48, R), (0.48, R + 0.005), (0.62, R + 0.005), (0.62, R)]), D_BAND, S, phase=0.3, smooth=False)
    # brass reservoir: a ribbed ferrule narrowing into the nib's seat
    m.lathe(P([(0.62, R), (0.62, 0.034), (0.66, 0.036), (0.68, 0.031), (0.70, 0.036), (0.72, 0.031),
             (0.74, 0.036), (0.86, 0.036), (0.92, 0.026), (0.95, 0.018)]), D_BRASS, 14, smooth=False)
    # the nib: two flat halves either side of the axis, slightly dished (a shallow V)
    # body (shoulders, breather hole) and tines (slit, paste) - a waisted nib, as two convex pieces
    body = P([(0.90, 0.0), (0.90, 0.034), (0.97, 0.088), (1.13, 0.094), (1.22, 0.058), (1.22, 0.0)])
    tines = P([(1.22, 0.0), (1.22, 0.058), (1.36, 0.039), (1.56, 0.0)])
    for ang in (math.radians(12), math.radians(180 - 12)):
        m.vane(body, ang, 0.006, D_NEEDLE)
        m.vane(tines, ang, 0.006, D_VIAL)
    # four rounded cross flights
    out = P([(-1.70, R), (-1.30, R), (-1.33, 0.075), (-1.42, 0.112), (-1.56, 0.128), (-1.68, 0.118), (-1.71, 0.08)])
    for k in range(4):
        m.vane(out, math.pi / 4 + k * math.pi / 2, 0.005, D_FLETCH)
    return m


def mdart_texture(W=512, H=512):
    tex = dart_texture(W, H)
    h, w = size(D_BAND, W, H)
    yy, xx = np.mgrid[0:h, 0:w]
    stripe = (np.sin((yy * 0.9 + xx * 0.25)) * 0.5 + 0.5) ** 1.5
    put(tex, D_BAND, lerp((64, 46, 14), (170, 128, 46), stripe * 0.8 + noise(h, w, 4, 2) * 0.2))
    h, w = size(D_FLETCH, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    barbs = (np.sin((xx * 0.55 + (h - yy) * 0.9) * 0.9) * 0.5 + 0.5)
    base = lerp((96, 100, 92), (176, 180, 168), barbs * 0.55 + noise(h, w, 6, 3) * 0.45)
    edge = np.clip(yy / h * 1.2, 0, 1)
    base = base * (0.6 + 0.4 * edge[..., None])
    quill = np.exp(-((yy - (h - 3)) / 3.0) ** 2)
    base = base * (1 - quill[..., None]) + np.array([210, 206, 190]) * quill[..., None]
    put(tex, D_FLETCH, base)
    h, w = size(D_VIAL, W, H)
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32) / h
    glow = 0.55 + 0.45 * np.sin(np.clip(yy, 0, 1) * math.pi)
    paste = lerp((60, 120, 40), (190, 255, 120), np.clip(glow * 0.85 + noise(h, w, 10, 2) * 0.15, 0, 1))
    bubble = np.exp(-((yy - 0.1) / 0.035) ** 2)
    put(tex, D_VIAL, paste * (1 - bubble[..., None] * 0.6) + np.array([220, 240, 200]) * bubble[..., None] * 0.6)
    # the nib (u = along the dart, v = from its outer edge (0) to the axis (1)), blued steel.
    # Body (D_NEEDLE): engraved border, the breather hole on the axis, the start of the slit.
    def steel(h, w, seed):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        st = lerp((70, 76, 92), (184, 192, 208), noise(h, w, 5, 2, seed=seed))
        return st * (0.72 + 0.28 * (yy / h))[..., None], xx / w, yy / h
    h, w = size(D_NEEDLE, W, H)
    nib, u, v = steel(h, w, 33)
    hole = np.hypot((u - 0.78) * w, (v - 0.97) * h * 0.18) < 9
    slit = (v > 0.94) & (u > 0.78)
    border = (v < 0.06) | (np.abs(v - 0.10) < 0.02)
    dark = (hole | slit).astype(np.float32)
    nib = nib * (1 - 0.35 * border[..., None]) * (1 - dark[..., None]) + np.array([10, 10, 12]) * dark[..., None]
    put(tex, D_NEEDLE, nib)
    # Tines (D_VIAL): the slit runs to the point; the front half is coated in glowing paste.
    h, w = size(D_VIAL, W, H)
    t, u, v = steel(h, w, 34)
    paste = np.clip((u - 0.35) / 0.25, 0, 1) * (0.85 + 0.15 * noise(h, w, 3, 2, seed=35))
    glow = lerp((96, 30, 150), (214, 130, 255), noise(h, w, 4, 2, seed=36))      # purple phosphor paste
    t = t * (1 - paste[..., None]) + glow * paste[..., None]
    slit = (v > 0.92).astype(np.float32)
    t = t * (1 - slit[..., None]) + np.array([10, 10, 12]) * slit[..., None]
    put(tex, D_VIAL, t)
    return tex


# ---------------------------------------------------------------------------- Smoke Bomb (clay pot)
POT_TEX = 'TPsmkpot'
P_BODY = (0.0, 0.0, 1.0, 0.625)
P_CORK = (0.0, 0.625, 0.5, 0.875)
P_TWINE = (0.5, 0.625, 1.0, 0.875)
P_FUSE = (0.0, 0.875, 0.5, 1.0)
P_LIP = (0.5, 0.875, 1.0, 1.0)


def pot_mesh():
    m = Mesh([POT_TEX + '.png'])
    S = 20
    body = [(-0.40, 0.0), (-0.40, 0.14), (-0.385, 0.22), (-0.34, 0.31), (-0.26, 0.385), (-0.15, 0.425),
            (-0.03, 0.44), (0.09, 0.425), (0.19, 0.38), (0.27, 0.30), (0.32, 0.21), (0.345, 0.14),
            (0.36, 0.115), (0.40, 0.108)]
    m.lathe(body, P_BODY, S, axis='z')
    # rolled lip
    m.lathe([(0.40, 0.108), (0.415, 0.122), (0.435, 0.126), (0.455, 0.118), (0.46, 0.100)], P_LIP, S, axis='z')
    # twine lashing around the neck
    m.lathe([(0.355, 0.118), (0.362, 0.128), (0.375, 0.131), (0.388, 0.128), (0.395, 0.118)], P_TWINE, S, axis='z', phase=0.15)
    # cork stopper (slightly tapered), sitting proud of the lip
    m.lathe([(0.46, 0.092), (0.535, 0.098), (0.545, 0.090), (0.548, 0.0)], P_CORK, 16, axis='z')
    # fuse cord out of the cork, bent over to one side
    def bend(p, ang=math.radians(28), base=(0.02, 0.0, 0.54)):
        x, y, z = p
        c, s = math.cos(ang), math.sin(ang)
        return (base[0] + x * c + z * s, base[1] + y, base[2] - x * s + z * c)
    m.lathe([(0.0, 0.0), (0.0, 0.016), (0.12, 0.014), (0.135, 0.008), (0.14, 0.0)], P_FUSE, 8, axis='z', xform=bend)
    # centre the bounding box on the origin: the physics sphere sits there, so the pot
    # rests on its base and rolls (a little lopsided, like a real pot) without sinking in
    zc = (max(v[2] for v in m.verts) + min(v[2] for v in m.verts)) / 2
    m.verts = [(x, y, z - zc) for x, y, z in m.verts]
    return m


def pot_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    # body: dark, smoke-blackened fired clay (v = from the base up to the neck)
    h, w = size(P_BODY, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = yy / h
    clay = lerp((58, 44, 36), (104, 80, 64), noise(h, w, 24, 4))
    grit = (noise(h, w, 2, 1, seed=3) > 0.72) * 0.25
    clay = clay * (1 - grit[..., None]) + np.array([30, 24, 20]) * grit[..., None]
    # throwing rings (lathe marks) around the pot
    rings = (np.sin(yy * 0.9) * 0.5 + 0.5) * 0.08
    clay = clay * (1 - rings[..., None])
    # soot: darker toward the neck, in drips
    drip = np.repeat(noise(1, w, 10, 3), h, 0)
    soot = np.clip((t - 0.45) * 2.2 + (drip - 0.5) * 0.9, 0, 1) * 0.75
    clay = clay * (1 - soot[..., None]) + np.array([16, 15, 15]) * soot[..., None]
    # a painted pale band with a wave ("smoke") pattern around the belly
    band_c = 0.47
    wave = np.abs((t - band_c) * h - np.sin(xx / w * 2 * math.pi * 6) * 7.0)
    line = np.clip(1.6 - wave / 1.8, 0, 1) * (0.6 + 0.4 * noise(h, w, 4, 2, seed=5))
    rule = (np.clip(1.4 - np.abs((t - band_c) * h - 15) / 1.4, 0, 1) + np.clip(1.4 - np.abs((t - band_c) * h + 15) / 1.4, 0, 1))
    paint = np.clip(line + rule * 0.8, 0, 1) * 0.85
    clay = clay * (1 - paint[..., None]) + np.array([176, 168, 150]) * paint[..., None]
    put(tex, P_BODY, clay)
    # lip: same clay, sooty
    h, w = size(P_LIP, W, H)
    put(tex, P_LIP, lerp((28, 24, 22), (64, 52, 44), noise(h, w, 8, 3)))
    # cork
    h, w = size(P_CORK, W, H)
    cork = lerp((120, 86, 52), (176, 134, 88), noise(h, w, 3, 3))
    pits = (noise(h, w, 2, 1, seed=9) > 0.7) * 0.5
    put(tex, P_CORK, cork * (1 - pits[..., None]) + np.array([70, 48, 28]) * pits[..., None])
    # twine: twisted strands
    h, w = size(P_TWINE, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    strands = np.sin((xx * 0.7 + yy * 0.7)) * 0.5 + 0.5
    put(tex, P_TWINE, lerp((84, 66, 40), (170, 140, 96), strands * 0.7 + noise(h, w, 3, 2) * 0.3))
    # fuse: tarred cord
    h, w = size(P_FUSE, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    put(tex, P_FUSE, lerp((20, 18, 16), (60, 52, 40), (np.sin(xx * 0.8 + yy * 0.8) * 0.5 + 0.5) * 0.6 + noise(h, w, 3, 2) * 0.4))
    return tex



# ---------------------------------------------------------------------------- Flare Arrow
# A broadhead-length arrow whose head is a waxed paper flare canister in a brass ferrule,
# capped with a grey magnesium striker. Tip at +x like the other arrows.
FLARE_TEX = 'TPflare'
F_SHAFT = (0.0, 0.0, 0.25, 1.0)
F_FLETCH = (0.25, 0.0, 0.75, 0.5)
F_CAN = (0.75, 0.0, 1.0, 0.5)            # canister paper (u around, v along)
F_BRASS = (0.25, 0.5, 0.5, 0.75)
F_TIP = (0.5, 0.5, 0.75, 0.75)
F_NOCK = (0.75, 0.5, 1.0, 0.75)
F_BAND = (0.25, 0.75, 0.75, 1.0)


def flare_mesh():
    m = Mesh([FLARE_TEX + '.png'])
    S = 10
    R = 0.026
    m.lathe([(-1.79, 0.0), (-1.79, 0.020), (-1.775, 0.030), (-1.745, 0.031), (-1.73, R)], F_NOCK, S)
    m.lathe([(-1.73, R), (0.80, R)], F_SHAFT, S)
    m.lathe([(-1.66, R + 0.004), (-1.02, R + 0.004)], F_BAND, S, phase=0.3)
    m.lathe([(-1.66, R), (-1.66, R + 0.004)], F_BAND, S, smooth=False)
    m.lathe([(-1.02, R + 0.004), (-1.02, R)], F_BAND, S, smooth=False)
    # brass ferrule gripping the canister
    m.lathe([(0.80, R), (0.80, 0.046), (0.83, 0.062), (0.90, 0.066)], F_BRASS, 14, smooth=False)
    # the flare canister: waxed paper tube, slightly swollen
    m.lathe([(0.90, 0.066), (0.92, 0.068), (1.30, 0.068), (1.32, 0.066)], F_CAN, 14)
    # brass front cap and the magnesium striker
    m.lathe([(1.32, 0.066), (1.32, 0.070), (1.35, 0.070), (1.38, 0.050), (1.40, 0.034)], F_BRASS, 14, smooth=False)
    m.lathe([(1.40, 0.034), (1.43, 0.032), (1.52, 0.018), (1.58, 0.0)], F_TIP, 10)
    out = [(-1.64, 0.026), (-1.07, 0.026), (-1.16, 0.060), (-1.34, 0.098), (-1.56, 0.118), (-1.66, 0.112)]
    for k in range(3):
        m.vane(out, math.pi / 2 + k * 2 * math.pi / 3, 0.006, F_FLETCH)
    return m


def flare_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    # shaft: pale ash
    h, w = size(F_SHAFT, W, H)
    grain = noise(h, w, 3, 3, seed=41) * 0.5 + np.repeat(noise(1, w, 2, 2, seed=42), h, 0) * 0.5
    put(tex, F_SHAFT, lerp((118, 98, 70), (176, 150, 112), grain))
    # binding: red thread
    h, w = size(F_BAND, W, H)
    yy, xx = np.mgrid[0:h, 0:w]
    stripe = (np.sin((yy * 0.9 + xx * 0.25)) * 0.5 + 0.5) ** 1.5
    put(tex, F_BAND, lerp((70, 14, 12), (170, 40, 30), stripe * 0.8 + noise(h, w, 4, 2, seed=43) * 0.2))
    # fletching: white feathers with a red cock feather band near the shaft
    h, w = size(F_FLETCH, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    barbs = (np.sin((xx * 0.55 + (h - yy) * 0.9) * 0.9) * 0.5 + 0.5)
    base = lerp((168, 164, 156), (236, 232, 224), barbs * 0.5 + noise(h, w, 6, 3, seed=44) * 0.5)
    red = np.clip(1.4 - np.abs(yy / h - 0.62) * 9, 0, 1)
    base = base * (1 - red[..., None]) + np.array([170, 34, 28]) * red[..., None]
    quill = np.exp(-((yy - (h - 3)) / 3.0) ** 2)
    base = base * (1 - quill[..., None]) + np.array([200, 196, 186]) * quill[..., None]
    put(tex, F_FLETCH, base)
    # canister: red waxed paper, a white band and black stamped marks, darker at the ends
    h, w = size(F_CAN, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = yy / h
    paper = lerp((120, 18, 16), (186, 38, 30), noise(h, w, 10, 3, seed=45))
    wax = np.exp(-((xx / w - 0.3) / 0.08) ** 2) * 0.25                     # waxy highlight streak
    paper = paper * (1 + wax[..., None])
    band = (np.abs(t - 0.5) < 0.09)
    paper[band] = np.array([226, 220, 204], np.float32) * (0.9 + 0.1 * noise(h, w, 3, 1, seed=46)[band][:, None])
    marks = band & (np.abs(t - 0.5) < 0.04) & (np.sin(xx / w * math.pi * 2 * 9) > 0.55)
    paper[marks] = np.array([30, 24, 22], np.float32)
    ends = np.clip(1 - np.minimum(t, 1 - t) * 14, 0, 1) * 0.45
    paper = paper * (1 - ends[..., None])
    put(tex, F_CAN, paper)
    # brass
    h, w = size(F_BRASS, W, H)
    put(tex, F_BRASS, lerp((92, 64, 24), (196, 150, 70), noise(h, w, 8, 3, seed=47) ** 0.8))
    # magnesium striker: dull silver-grey, a little pitted
    h, w = size(F_TIP, W, H)
    tip = lerp((110, 112, 116), (186, 188, 192), noise(h, w, 4, 3, seed=48))
    pits = noise(h, w, 2, 1, seed=49) > 0.78
    tip[pits] *= 0.6
    put(tex, F_TIP, tip)
    # nock: bone
    h, w = size(F_NOCK, W, H)
    put(tex, F_NOCK, lerp((150, 140, 118), (210, 200, 176), noise(h, w, 6, 3, seed=50)))
    return tex


def flare_spec():
    return spec_map([(F_SHAFT, 15, 35, 6), (F_BAND, 20, 40, 4), (F_FLETCH, 4, 12, 6), (F_CAN, 70, 120, 10),
                     (F_BRASS, 170, 235, 6), (F_TIP, 130, 190, 6), (F_NOCK, 40, 70, 6)])


# ---------------------------------------------------------------------------- Vine Arrow
# A rope-arrow-length arrow with a three-pronged iron grappling claw for a head and a thin green
# vine wound tightly round the shaft behind it, a few small leaves on the vine and two tendrils
# trailing loose. Tip at +x like the other arrows.
VINE_TEX = 'TPvine'
V_SHAFT = (0.0, 0.0, 0.25, 1.0)
V_FLETCH = (0.25, 0.0, 0.75, 0.5)
V_COIL = (0.75, 0.0, 1.0, 0.5)           # the vine strand (u around, v along)
V_IRON = (0.25, 0.5, 0.5, 0.75)
V_LEAF = (0.5, 0.5, 1.0, 0.75)
V_BAND = (0.25, 0.75, 0.75, 1.0)
V_NOCK = (0.75, 0.75, 1.0, 1.0)


def tube(m, pts, radii, rect, sides=6):
    """A bent tube through pts (3D), radius radii[i] at each point: one short lathe per segment."""
    for i in range(len(pts) - 1):
        p0, p1 = np.array(pts[i], float), np.array(pts[i + 1], float)
        d = p1 - p0
        L = float(np.linalg.norm(d))
        if L < 1e-6:
            continue
        d /= L
        h = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([0.0, 1.0, 0.0])
        u = np.cross(d, h); u /= np.linalg.norm(u)
        v = np.cross(d, u)

        def xf(q, p0=p0, d=d, u=u, v=v):
            return tuple(p0 + d * q[0] + u * q[1] + v * q[2])
        prof = [(0.0, radii[i]), (L, radii[i + 1])]
        if i == len(pts) - 2:
            prof.append((L + radii[i + 1] * 0.6, 0.0))           # rounded end
        m.lathe(prof, rect, sides, xform=xf)


def vine_mesh():
    m = Mesh([VINE_TEX + '.png'])
    S = 10
    R = 0.026
    m.lathe([(-1.79, 0.0), (-1.79, 0.020), (-1.775, 0.030), (-1.745, 0.031), (-1.73, R)], V_NOCK, S)
    m.lathe([(-1.73, R), (1.22, R)], V_SHAFT, S)
    m.lathe([(-1.66, R + 0.004), (-1.02, R + 0.004)], V_BAND, S, phase=0.3)
    m.lathe([(-1.66, R), (-1.66, R + 0.004)], V_BAND, S, smooth=False)
    m.lathe([(-1.02, R + 0.004), (-1.02, R)], V_BAND, S, smooth=False)
    # the claw: an iron socket, a short spike, and three prongs curving out and back
    m.lathe([(1.18, R), (1.18, 0.036), (1.22, 0.040), (1.30, 0.036), (1.33, 0.026)], V_IRON, 12, smooth=False)
    m.lathe([(1.33, 0.026), (1.42, 0.016), (1.50, 0.004), (1.52, 0.0)], V_IRON, 8, smooth=False)
    prong = [(1.27, 0.032), (1.34, 0.070), (1.39, 0.115), (1.39, 0.155), (1.35, 0.180), (1.30, 0.184)]
    for k in range(3):
        g = math.pi / 2 + k * 2 * math.pi / 3
        pts = [(x, r * math.cos(g), r * math.sin(g)) for x, r in prong]
        tube(m, pts, [0.016, 0.015, 0.013, 0.011, 0.009, 0.006], V_IRON, 6)
    # the vine: wound round the shaft from just behind the claw most of the way down to the
    # fletching, tight near the head and looser further back
    x0, x1, rr = -0.92, 1.16, R + 0.011
    n = 150
    hel, ang = [], 0.0
    for i in range(n + 1):
        t = i / n                                      # 0 = back end .. 1 = by the claw
        x = x0 + (x1 - x0) * t
        hel.append((x, rr * math.cos(ang), rr * math.sin(ang)))
        pitch = 0.20 - 0.10 * t                        # ft per turn: 0.2 at the back, 0.1 by the claw
        ang += 2 * math.pi * ((x1 - x0) / n) / pitch
    tube(m, hel, [0.0095 + 0.0015 * i / n for i in range(n + 1)], V_COIL, 5)
    # two loose tendrils curling off the back end of the winding
    for g, curl in ((0.4, 1), (3.5, -1)):
        pts = []
        for i in range(9):
            t = i / 8
            r = rr + 0.02 + 0.14 * t
            a = g + curl * 2.2 * t
            pts.append((x0 + 0.02 - 0.26 * t, r * math.cos(a), r * math.sin(a)))
        tube(m, pts, [0.008 - 0.005 * i / 8 for i in range(9)], V_COIL, 5)
    # small leaves along the winding
    for x, g in ((-0.70, 0.6), (-0.38, 3.3), (-0.05, 1.8), (0.28, 4.6), (0.58, 1.2), (0.82, 4.0), (0.98, 2.4), (1.08, 5.4)):
        leaf = [(x - 0.035, rr + 0.004), (x - 0.01, rr + 0.04), (x + 0.03, rr + 0.065), (x + 0.07, rr + 0.07), (x + 0.095, rr + 0.055), (x + 0.10, rr + 0.03), (x + 0.06, rr + 0.006)]
        m.vane(leaf, g, 0.003, V_LEAF)
    out = [(-1.64, 0.026), (-1.07, 0.026), (-1.16, 0.060), (-1.34, 0.098), (-1.56, 0.118), (-1.66, 0.112)]
    for k in range(3):
        m.vane(out, math.pi / 2 + k * 2 * math.pi / 3, 0.006, V_FLETCH)
    return m


def vine_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    # shaft: dark-stained ash with a green tinge
    h, w = size(V_SHAFT, W, H)
    grain = noise(h, w, 3, 3, seed=71) * 0.5 + np.repeat(noise(1, w, 2, 2, seed=72), h, 0) * 0.5
    put(tex, V_SHAFT, lerp((70, 66, 44), (124, 116, 80), grain))
    # binding: green thread
    h, w = size(V_BAND, W, H)
    yy, xx = np.mgrid[0:h, 0:w]
    stripe = (np.sin((yy * 0.9 + xx * 0.25)) * 0.5 + 0.5) ** 1.5
    put(tex, V_BAND, lerp((22, 52, 20), (70, 130, 50), stripe * 0.8 + noise(h, w, 4, 2, seed=73) * 0.2))
    # fletching: grey-brown feathers with a green band
    h, w = size(V_FLETCH, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    barbs = (np.sin((xx * 0.55 + (h - yy) * 0.9) * 0.9) * 0.5 + 0.5)
    base = lerp((96, 88, 74), (170, 160, 140), barbs * 0.5 + noise(h, w, 6, 3, seed=74) * 0.5)
    grn = np.clip(1.4 - np.abs(yy / h - 0.62) * 9, 0, 1)
    base = base * (1 - grn[..., None]) + np.array([50, 110, 44]) * grn[..., None]
    quill = np.exp(-((yy - (h - 3)) / 3.0) ** 2)
    base = base * (1 - quill[..., None]) + np.array([200, 196, 186]) * quill[..., None]
    put(tex, V_FLETCH, base)
    # the vine strand: a green stem with fine lengthwise fibres and a few woody nodes
    h, w = size(V_COIL, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    fibre = np.sin(xx / w * 2 * math.pi * 7 + yy / h * 3.0) * 0.5 + 0.5
    col = lerp((30, 64, 22), (96, 146, 58), fibre * 0.5 + noise(h, w, 6, 3, seed=75) * 0.5)
    nodes = (np.sin(yy / h * 2 * math.pi * 14) > 0.93) * 0.45
    col = col * (1 - nodes[..., None]) + np.array([90, 70, 40]) * nodes[..., None]
    f = (np.abs(xx / w - 0.5) * 2) ** 2
    col = col * (1 - f[..., None]) + np.roll(col, w // 2, axis=1) * f[..., None]
    put(tex, V_COIL, col)
    # iron
    h, w = size(V_IRON, W, H)
    iron = lerp((40, 38, 36), (112, 108, 100), noise(h, w, 6, 3, seed=77))
    rust = np.clip(noise(h, w, 5, 3, seed=80) - 0.6, 0, 1) * 1.6
    put(tex, V_IRON, iron * (1 - rust[..., None] * 0.5) + np.array([110, 60, 30]) * (rust[..., None] * 0.5))
    # leaves: green with a pale midrib and veins (u along the leaf, v across)
    h, w = size(V_LEAF, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c = np.abs(yy / h - 0.5) * 2
    veins = (np.abs(np.sin((xx / w * 9 - c * 2.2) * math.pi)) < 0.12) * (c > 0.08) * 0.35
    leafc = lerp((34, 86, 26), (84, 150, 52), noise(h, w, 8, 3, seed=78) * 0.6 + (1 - c) * 0.4)
    leafc = leafc * (1 + veins[..., None] * 0.6)
    mid = np.clip(1 - c * h / 3.0, 0, 1)
    leafc = leafc * (1 - mid[..., None]) + np.array([150, 186, 100]) * mid[..., None]
    put(tex, V_LEAF, leafc)
    # nock: bone
    h, w = size(V_NOCK, W, H)
    put(tex, V_NOCK, lerp((150, 140, 118), (210, 200, 176), noise(h, w, 6, 3, seed=79)))
    return tex


def vine_spec():
    sp = spec_map([(V_SHAFT, 15, 35, 6), (V_BAND, 20, 40, 4), (V_FLETCH, 4, 12, 6), (V_IRON, 120, 170, 6),
                   (V_LEAF, 40, 70, 6), (V_NOCK, 40, 70, 6)])
    h, w = size(V_COIL, 512, 512)
    x0 = int(V_COIL[0] * 512)
    sp[:h, x0:x0 + w] = 30.0                      # the coil: even, so its wrap seam doesn't show
    return sp


# ---------------------------------------------------------------------------- Music Box
# A parlour music box (furniture, not an item). Front faces +x, width along y, base at z=0.
# Moving parts (sub-objects): the lid (JointPos "Joint 1": 0 = closed .. 102 deg open, hinged
# along the back top edge) and the pinned cylinder ("Joint 2": 0..360 deg). 1024 px atlas.
MBOX_TEX = 'TPmbox'
M_FRONT = (0.0, 0.0, 0.5, 0.125)        # long case sides (front/back), 4:1
M_SIDE = (0.5, 0.0, 0.75, 0.125)        # short case sides, 2:1
M_STRIP = (0.75, 0.0, 1.0, 0.0625)      # plain wood: edges, rim, inner walls, knob
M_STRIP2 = (0.75, 0.0625, 1.0, 0.125)
M_LIDTOP = (0.0, 0.125, 0.5, 0.375)     # lid outside: inlaid rosette
M_LIDIN = (0.5, 0.125, 1.0, 0.375)      # lid inside: painted tune card
M_DECK = (0.0, 0.375, 0.5, 0.625)       # green baize floor
M_CYL = (0.5, 0.375, 1.0, 0.5)          # pinned brass cylinder (u around, v along)
M_COMB = (0.5, 0.5, 1.0, 0.625)         # steel comb on its brass base
M_BRASS = (0.0, 0.625, 0.25, 0.75)      # plain brass: feet, bearings, crank, bedplate
M_PLATE = (0.25, 0.625, 0.375, 0.75)    # keyhole escutcheon

MB_W, MB_D, MB_H = 0.80, 0.40, 0.45     # half width (y), half depth (x), case top height
MB_FOOT = 0.06
MB_LID_T = 0.06
MB_OPEN = math.radians(102)             # lid opening angle (joint limit)
MB_AXES = ((0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0))   # part x along -y: +angle lifts the lid's front


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def rect_face(m, c, n, up, hw, hh, rect, xf=None, nf=None):
    """Flat quad centred at c, facing n, texture 'up' along up (as seen from outside)."""
    right = _cross(tuple(-k for k in n), up)
    u0, v0, u1, v1 = rect
    corners = [(-1, -1, u0, v1), (1, -1, u1, v1), (1, 1, u1, v0), (-1, 1, u0, v0)]
    vs, ts = [], []
    for sr, su, uu, vv in corners:
        p = tuple(c[k] + right[k] * hw * sr + up[k] * hh * su for k in range(3))
        vs.append(m.v(xf(p) if xf else p)); ts.append(m.t((uu, vv)))
    nn = nf(n) if nf else n
    m.face(vs, ts, [nn] * 4)


def box(m, lo, hi, rects, xf=None, nf=None, skip=()):
    """Axis-aligned box; rects = dict face -> UV rect ('+x', '-x', '+y', '-y', '+z', '-z')."""
    c = tuple((lo[k] + hi[k]) / 2 for k in range(3)); h = tuple((hi[k] - lo[k]) / 2 for k in range(3))
    spec = {'+x': ((1, 0, 0), (0, 0, 1), h[1], h[2]), '-x': ((-1, 0, 0), (0, 0, 1), h[1], h[2]),
            '+y': ((0, 1, 0), (0, 0, 1), h[0], h[2]), '-y': ((0, -1, 0), (0, 0, 1), h[0], h[2]),
            '+z': ((0, 0, 1), (-1, 0, 0), h[1], h[0]), '-z': ((0, 0, -1), (1, 0, 0), h[1], h[0])}
    for f, (n, up, hw, hh) in spec.items():
        if f in skip:
            continue
        fc = tuple(c[k] + n[k] * h[k] for k in range(3))
        rect_face(m, fc, n, up, hw, hh, rects.get(f, rects.get('*')), xf, nf)


def mbox_mesh():
    m = Mesh([MBOX_TEX + '.png'])
    W, D, H, F = MB_W, MB_D, MB_H, MB_FOOT
    wall, deck = 0.04, 0.22
    # case: outer walls and bottom
    box(m, (-D, -W, F), (D, W, H), {'+x': M_FRONT, '-x': M_FRONT, '+y': M_SIDE, '-y': M_SIDE, '*': M_STRIP}, skip=('+z',))
    # rim (top of the walls) and the inside of the walls down to the deck
    for lo, hi in [((D - wall, -W, H - 0.001), (D, W, H)), ((-D, -W, H - 0.001), (-D + wall, W, H)),
                   ((-D + wall, -W, H - 0.001), (D - wall, -W + wall, H)), ((-D + wall, W - wall, H - 0.001), (D - wall, W, H))]:
        box(m, lo, hi, {'*': M_STRIP2}, skip=('-z', '+x', '-x', '+y', '-y'))
    iD, iW = D - wall, W - wall
    rect_face(m, (iD, 0, (H + deck) / 2), (-1, 0, 0), (0, 0, 1), iW, (H - deck) / 2, M_STRIP)
    rect_face(m, (-iD, 0, (H + deck) / 2), (1, 0, 0), (0, 0, 1), iW, (H - deck) / 2, M_STRIP)
    rect_face(m, (0, iW, (H + deck) / 2), (0, -1, 0), (0, 0, 1), iD, (H - deck) / 2, M_STRIP)
    rect_face(m, (0, -iW, (H + deck) / 2), (0, 1, 0), (0, 0, 1), iD, (H - deck) / 2, M_STRIP)
    rect_face(m, (0, 0, deck), (0, 0, 1), (-1, 0, 0), iW, iD, M_DECK)
    # bun feet
    for fx in (-D + 0.07, D - 0.07):
        for fy in (-W + 0.08, W - 0.08):
            m.lathe([(0.0, 0.0), (0.0, 0.035), (0.02, 0.05), (0.045, 0.045), (F, 0.03), (F + 0.001, 0.0)], M_BRASS, 10, axis='z',
                    xform=lambda p, fx=fx, fy=fy: (p[0] + fx, p[1] + fy, p[2]))
    # the movement: bedplate, pinned cylinder between two bearings, comb in front of it
    box(m, (-0.30, -0.62, deck), (0.24, 0.62, deck + 0.03), {'*': M_BRASS}, skip=('-z',))
    cz, cx, cr, cl = deck + 0.03 + 0.085, -0.11, 0.075, 0.54
    along_y = lambda p: (p[1] + cx, p[0], p[2] + cz)        # lathe 'x' axis -> world y
    m.sub = 2
    m.lathe([(-cl, 0.0), (-cl, cr), (cl, cr), (cl, 0.0)], M_CYL, 20, axis='x', xform=along_y, smooth=False)
    m.sub = 0
    for s in (-1, 1):
        box(m, (cx - 0.05, s * (cl + 0.005) - 0.025, deck + 0.03), (cx + 0.05, s * (cl + 0.005) + 0.025, cz + 0.03), {'*': M_BRASS})
    # comb: a steel plate sloping down from the cylinder toward the front, plus its front edge
    x0, x1, z0, z1, hwc = -0.03, 0.20, cz - 0.01, deck + 0.05, 0.50
    ang = math.atan2(z0 - z1, x1 - x0)
    n = (math.sin(ang), 0.0, math.cos(ang))
    hd = math.hypot(x1 - x0, z0 - z1) / 2
    rect_face(m, ((x0 + x1) / 2, 0, (z0 + z1) / 2), n, (-math.cos(ang), 0.0, math.sin(ang)), hwc, hd, M_COMB)
    box(m, (x1 - 0.012, -hwc, deck + 0.03), (x1 + 0.03, hwc, z1 + 0.012), {'*': M_BRASS}, skip=('-z',))
    # keyhole plate on the front, winding crank on the right side (+y)
    rect_face(m, (D + 0.004, 0, (F + H) / 2 + 0.03), (1, 0, 0), (0, 0, 1), 0.05, 0.065, M_PLATE)
    box(m, (D, -0.052, (F + H) / 2 + 0.03 - 0.067), (D + 0.004, 0.052, (F + H) / 2 + 0.03 + 0.067), {'*': M_BRASS}, skip=('+x', '-x'))
    sz = 0.24
    m.lathe([(W, 0.0), (W, 0.03), (W + 0.012, 0.03), (W + 0.012, 0.016), (W + 0.06, 0.016), (W + 0.06, 0.0)], M_BRASS, 10, axis='x',
            xform=lambda p: (p[1], p[0], p[2] + sz))
    box(m, (-0.02, W + 0.06, sz - 0.15), (0.02, W + 0.085, sz + 0.02), {'*': M_BRASS})
    m.lathe([(W + 0.085, 0.0), (W + 0.085, 0.022), (W + 0.11, 0.026), (W + 0.15, 0.02), (W + 0.155, 0.0)], M_STRIP, 10, axis='x',
            xform=lambda p: (p[1], p[0], p[2] + sz - 0.13))
    # lid, hinged along the back top edge; modelled closed (joint 0)
    hx, hz = -D, H
    m.sub = 1
    first = len(m.verts)
    box(m, (-D, -W, H), (D, W, H + MB_LID_T), {'+z': M_LIDTOP, '-z': M_LIDIN, '*': M_STRIP2})
    m.sub = 0
    c, s = math.cos(MB_OPEN), math.sin(MB_OPEN)
    opened = [(hx + (x - hx) * c - (z - hz) * s, y, hz + (x - hx) * s + (z - hz) * c) for x, y, z in m.verts[first:]]
    m.extent_verts = m.verts + opened                   # header bounds cover the open lid too
    m.subs = [{'name': 'lid', 'parm': 0, 'min': 0.0, 'max': MB_OPEN, 'R': MB_AXES, 'p': (hx, 0.0, hz)},
              {'name': 'cylinder', 'parm': 1, 'min': 0.0, 'max': 2 * math.pi, 'R': MB_AXES, 'p': (cx, 0.0, cz)}]
    return m


def wood(h, w, seed, dark=(52, 22, 16), light=(118, 56, 34), along=True):
    """Lacquered rosewood: long wavy grain lines."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    warp = noise(h, w, 40, 3, seed=seed) * 18
    a, b = (yy, xx) if along else (xx, yy)
    grain = np.sin(a * 0.55 + warp + np.sin(b * 0.01) * 3) * 0.5 + 0.5
    fine = noise(h, w, 3, 2, seed=seed + 1)
    t = np.clip(grain * 0.55 + fine * 0.3 + noise(h, w, 60, 2, seed=seed + 2) * 0.3, 0, 1)
    return lerp(dark, light, t)


def stringing(img, inset, width=3, color=(206, 166, 96)):
    """An inlaid pale line (with a dark edge) inset from the panel's border."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)).astype(np.float32)
    line = np.abs(d - inset) <= width / 2
    edge = (np.abs(d - inset) <= width / 2 + 1.5) & ~line
    img[edge] = img[edge] * 0.35
    img[line] = np.array(color, np.float32) * (0.85 + 0.3 * noise(h, w, 3, 1, seed=31)[line][:, None])
    return img


def mbox_texture(W=1024, H=1024):
    tex = np.zeros((H, W, 3), np.float32)
    h, w = size(M_FRONT, W, H); put(tex, M_FRONT, stringing(wood(h, w, 1), 10))
    h, w = size(M_SIDE, W, H); put(tex, M_SIDE, stringing(wood(h, w, 2), 10))
    h, w = size(M_STRIP, W, H); put(tex, M_STRIP, wood(h, w, 3))
    h, w = size(M_STRIP2, W, H); put(tex, M_STRIP2, wood(h, w, 4))
    # lid top: rosewood with a satinwood oval and an inlaid rosette
    h, w = size(M_LIDTOP, W, H)
    top = stringing(stringing(wood(h, w, 5), 12), 22, 2)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ex, ey = (xx - w / 2) / (w * 0.30), (yy - h / 2) / (h * 0.36)
    r = np.sqrt(ex ** 2 + ey ** 2); ang = np.arctan2(ey, ex)
    satin = wood(h, w, 6, dark=(168, 122, 66), light=(222, 180, 112), along=False)
    oval = r < 1.0
    top[oval] = satin[oval]
    ring = np.abs(r - 0.93) < 0.025
    top[ring] = top[ring] * 0.3
    petal = (r < 0.62 * (0.55 + 0.45 * np.abs(np.cos(ang * 4)))) & (r > 0.12)
    top[petal] = wood(h, w, 7)[petal] * 0.9
    leaf = (np.abs(r - 0.78) < 0.06 * np.abs(np.sin(ang * 12))) & oval
    top[leaf] = np.array([86, 96, 52], np.float32)
    top[r < 0.1] = np.array([60, 30, 20], np.float32)
    put(tex, M_LIDTOP, top)
    # lid inside: deep blue paper, gilt border, cream tune card with lines of "writing"
    h, w = size(M_LIDIN, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    paper = lerp((22, 30, 70), (40, 52, 104), noise(h, w, 30, 3, seed=8))
    paper = stringing(paper, 8, 4, (214, 176, 92))
    paper = stringing(paper, 16, 2, (214, 176, 92))
    # little gilt stars scattered on the blue
    st = (noise(h, w, 1.5, 1, seed=9) > 0.985)
    paper[st] = np.array([220, 190, 110], np.float32)
    ex, ey = (xx - w / 2) / (w * 0.26), (yy - h / 2) / (h * 0.34)
    r = np.sqrt(ex ** 2 + ey ** 2)
    card = r < 1.0
    cream = lerp((196, 180, 140), (232, 220, 186), noise(h, w, 20, 3, seed=10))
    paper[card] = cream[card]
    paper[np.abs(r - 1.0) < 0.03] = np.array([180, 140, 60], np.float32)
    ink = np.zeros((h, w), bool)
    rngl = np.random.default_rng(4)
    title_y = h / 2 - h * 0.17
    ink |= (np.abs(yy - title_y) < 5) & (np.abs(xx - w / 2) < w * 0.13)
    for i, ly in enumerate(np.linspace(h / 2 - h * 0.05, h / 2 + h * 0.2, 6)):
        half = w * (0.18 - 0.02 * abs(i - 2.5)) * (0.75 + 0.25 * rngl.random())
        words = np.sin(xx * 0.35 + rngl.random() * 6) > -0.6
        ink |= (np.abs(yy - ly) < 1.6) & (np.abs(xx - w / 2) < half) & words
    paper[ink] = np.array([60, 40, 30], np.float32)
    put(tex, M_LIDIN, paper)
    # baize
    h, w = size(M_DECK, W, H)
    put(tex, M_DECK, lerp((22, 46, 30), (44, 78, 52), noise(h, w, 2, 2, seed=11) * 0.6 + noise(h, w, 30, 2, seed=12) * 0.4))
    # cylinder: brass with rows of steel pins
    h, w = size(M_CYL, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    brass = lerp((150, 108, 42), (226, 184, 96), noise(h, w, 12, 3, seed=13))
    pins = np.zeros((h, w), bool)
    rp = np.random.default_rng(14)
    for col in range(0, w, 6):                     # one track per comb tooth along the cylinder
        for row in rp.choice(h, size=rp.integers(2, 7), replace=False):
            pins |= ((xx - col - 3) ** 2 + (yy - row) ** 2) < 3.2
    brass[pins] = np.array([236, 236, 230], np.float32)
    put(tex, M_CYL, brass)
    # comb: steel teeth (long bass on the left, short treble on the right) on a brass base
    h, w = size(M_COMB, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    comb = lerp((140, 100, 40), (210, 170, 86), noise(h, w, 10, 2, seed=15))
    n_teeth = 64
    k = (xx / w * n_teeth)
    in_tooth = (k - np.floor(k)) < 0.72
    length = 0.75 - 0.35 * np.floor(k) / n_teeth
    steel = lerp((150, 156, 164), (226, 230, 236), noise(h, w, 4, 2, seed=16))
    teeth = in_tooth & (yy / h < length)
    gaps = ~in_tooth & (yy / h < length)
    comb[gaps] = np.array([18, 16, 14], np.float32)
    comb[teeth] = steel[teeth]
    put(tex, M_COMB, comb)
    # plain brass + keyhole escutcheon
    h, w = size(M_BRASS, W, H); put(tex, M_BRASS, lerp((120, 84, 34), (206, 164, 80), noise(h, w, 10, 3, seed=17)))
    h, w = size(M_PLATE, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    plate = lerp((150, 108, 42), (220, 178, 90), noise(h, w, 8, 2, seed=18))
    hole = (((xx - w / 2) ** 2 + (yy - h * 0.42) ** 2) < (w * 0.09) ** 2) | ((np.abs(xx - w / 2) < w * 0.04) & (yy > h * 0.42) & (yy < h * 0.66))
    plate[hole] = 10
    put(tex, M_PLATE, plate)
    return tex


def mbox_spec():
    return spec_map([(M_FRONT, 95, 135, 16), (M_SIDE, 95, 135, 16), (M_STRIP, 90, 125, 8), (M_STRIP2, 90, 125, 8),
                     (M_LIDTOP, 100, 140, 16), (M_LIDIN, 10, 25, 8), (M_DECK, 2, 8, 4), (M_CYL, 175, 230, 6),
                     (M_COMB, 190, 245, 6), (M_BRASS, 165, 225, 6), (M_PLATE, 170, 230, 6)], 1024, 1024)


# ---------------------------------------------------------------------------- specular maps + material
# The KEX material (same passes as ThiefEE's 'specular_special' template): the lit texture,
# plus an environment reflection scaled by the grey _s map, plus a soft rim light.
# result ~ diffuse * (1 + 2 * spec * env) + rim, so _s is "how shiny" per texel.

def spec_map(regions, W=512, H=512, base=10):
    sp = np.full((H, W), float(base), np.float32)
    for rect, lo, hi, cell in regions:
        h, w = size(rect, W, H)
        x0, y0 = int(rect[0] * W), int(rect[1] * H)
        sp[y0:y0 + h, x0:x0 + w] = lo + (hi - lo) * noise(h, w, cell, 3)
    return sp


def dart_spec():
    return spec_map([(D_SHAFT, 18, 40, 6), (D_BAND, 25, 50, 4), (D_FLETCH, 4, 14, 6),
                     (D_VIAL, 170, 215, 12), (D_BRASS, 170, 235, 6), (D_NEEDLE, 215, 255, 6), (D_NOCK, 40, 70, 6)])


def pot_spec():
    sp = spec_map([(P_BODY, 28, 70, 16), (P_LIP, 30, 55, 8), (P_CORK, 2, 10, 4), (P_TWINE, 2, 10, 4), (P_FUSE, 20, 40, 4)])
    # the soot dulls the glaze toward the neck; the painted band is a little glossier
    h, w = size(P_BODY, 512, 512)
    t = np.mgrid[0:h, 0:w][0] / h
    sp[:h, :w] *= np.clip(1.25 - t, 0.35, 1.0)
    return sp


def write_material(txt16, texname):
    """<texname>.mtl next to the texture; uses the shared TPenv / TPrim textures (also in obj/txt16)."""
    open(os.path.join(txt16, texname + '.mtl'), 'w').write(f"""//
// {texname}: specular material (same passes as ThiefEE's 'specular_special' template)
//

render_material_only 1

// specular base texture pass
render_pass
{{
   texture obj/txt16/{texname}_s
   shaded 0
}}

// env reflection pass
render_pass
{{
  texture obj/txt16/TPenv
  blend DST_COLOR SRC_COLOR
  uv_source ENVIRONMENT
  mipmap_bias 3
  shaded 0
}}

// specular render pass
render_pass
{{
  texture $TEXTURE
  blend DST_COLOR ZERO
  shaded 1
}}

render_pass
{{
  texture $TEXTURE
  blend ONE ONE
  shaded 1
}}

// fill render pass
render_pass
{{
   texture $TEXTURE
   blend SRC_ALPHA ONE
   RGB 0.1 0.1 0.1
   alpha func INCIDENCE 1.0 1.0 obj/txt16/TPrim
   shaded 0
}}

// rim render pass
render_pass
{{
   texture $TEXTURE
   blend SRC_ALPHA ONE
   RGB 1.0 1.0 1.0
   alpha func INCIDENCE 1.0 1.0 obj/txt16/TPrim
   shaded 1
}}
""")


def shared_textures():
    """Our own environment map and rim ramp (ThiefEE's live only in its own package)."""
    d = os.path.join(SRC, '_shared', 'obj', 'txt16')
    os.makedirs(d, exist_ok=True)
    # env: a soft, dim, blurry "room" - a lighter band (windows/sky) above a dark floor
    n = 256
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    room = 14 + 40 * np.exp(-((yy - 0.38) / 0.12) ** 2) * (0.6 + 0.4 * noise(n, n, 40, 3, seed=11))
    room += 30 * np.exp(-(((xx - 0.3) / 0.1) ** 2 + ((yy - 0.3) / 0.08) ** 2))     # a lamp
    room *= 0.8 + 0.4 * noise(n, n, 24, 3, seed=12)
    env = np.clip(room, 0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([env] * 3), 'RGB').save(os.path.join(d, 'TPenv.png'), optimize=True)
    # rim ramp: bright at grazing angles, gone by a quarter of the way in (like ThiefEE's)
    x = np.arange(64, dtype=np.float32) / 63
    ramp = np.clip(243 * np.exp(-x * 9.5), 0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([np.tile(ramp, (16, 1))] * 3), 'RGB').save(os.path.join(d, 'TPrim.png'), optimize=True)


# ---------------------------------------------------------------------------- Decoy Bell
# A palm-sized brass ball like a sleigh bell: two cast halves joined by a raised seam, a
# slot across the underside ending in two round holes, an engraved rosette on top.
# Centred on the origin (the physics sphere), seam horizontal (z up).
BELL_TEX = 'TPbell'
B_BODY = (0.0, 0.0, 1.0, 0.75)           # the ball (u around, v from the bottom pole to the top)
B_SEAM = (0.0, 0.75, 1.0, 0.875)         # the seam ridge
BELL_R = 0.21


def bell_mesh():
    m = Mesh([BELL_TEX + '.png'])
    S, N = 20, 14
    prof = []
    for i in range(N + 1):
        th = math.pi * i / N
        prof.append((-BELL_R * math.cos(th), BELL_R * math.sin(th)))
    m.lathe(prof, B_BODY, S, axis='z')
    r = BELL_R
    m.lathe([(-0.016, r * 0.997), (-0.009, r + 0.012), (0.009, r + 0.012), (0.016, r * 0.997)], B_SEAM, S, axis='z')
    return m


def bell_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    h, w = size(B_BODY, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h                                    # 0 = bottom pole, 1 = top pole
    u = xx / w
    brass = lerp((120, 86, 34), (206, 164, 82), noise(h, w, 20, 4))
    tarnish = np.clip(noise(h, w, 14, 3, seed=21) - 0.45, 0, 1) * 1.4
    brass = brass * (1 - 0.55 * tarnish[..., None]) + np.array([52, 50, 30]) * (0.55 * tarnish[..., None])
    # rub marks: brighter where it rolls (around the middle)
    rub = np.exp(-((v - 0.5) / 0.22) ** 2) * 0.18 * noise(h, w, 6, 2, seed=22)
    brass = brass * (1 + rub[..., None])
    # the slot: along a meridian on both sides of the bottom pole (u = 0.25 and 0.75), from
    # the pole up to 40 %, ending in round holes
    dark = np.zeros((h, w), np.float32)
    for uc in (0.25, 0.75):
        du = np.abs(u - uc) * w                   # pixels across
        slot = (du < 5.0) & (v < 0.38)
        dark = np.maximum(dark, slot * 1.0)
        hole = np.hypot(du, (v - 0.38) * h) < 11.0
        dark = np.maximum(dark, hole * 1.0)
    edge = np.zeros_like(dark)
    edge[1:-1, 1:-1] = np.clip(dark[1:-1, 1:-1] * 4 - dark[:-2, 1:-1] - dark[2:, 1:-1] - dark[1:-1, :-2] - dark[1:-1, 2:], 0, 1)
    brass = brass * (1 - dark[..., None]) + np.array([10, 8, 6]) * dark[..., None]
    brass = brass * (1 - 0.45 * edge[..., None])
    # engraved rosette near the top: rings and petals
    top = 1 - v
    ring = (np.abs(top * h - 34) < 1.4) | (np.abs(top * h - 52) < 1.2)
    petals = (np.abs(np.sin(u * math.pi * 16)) > 0.93) & (top * h > 36) & (top * h < 50)
    eng = (ring | petals).astype(np.float32) * 0.55
    # and a pair of rings either side of the seam
    eng = np.maximum(eng, ((np.abs((v - 0.5) * h - 16) < 1.1) | (np.abs((v - 0.5) * h + 16) < 1.1)) * 0.4)
    brass = brass * (1 - eng[..., None]) + np.array([60, 40, 16]) * eng[..., None]
    put(tex, B_BODY, brass)
    h, w = size(B_SEAM, W, H)
    seam = lerp((150, 110, 48), (226, 186, 104), noise(h, w, 4, 3, seed=23))
    put(tex, B_SEAM, seam)
    return tex


def bell_spec():
    return spec_map([(B_BODY, 150, 230, 12), (B_SEAM, 190, 250, 4)])


# ---------------------------------------------------------------------------- Glass Eye
# A riveted copper ball with a glass lens at +x (where it looks) in a brass bezel.
EYE_TEX = 'TPeye'
E_BALL = (0.0, 0.0, 1.0, 0.75)         # u around, v from the back (-x) to the pupil (+x)
E_RING = (0.0, 0.75, 1.0, 0.875)
EYE_R = 0.11


def eye_mesh():
    m = Mesh([EYE_TEX + '.png'])
    N = 16
    prof = [(-EYE_R * math.cos(math.pi * i / N), EYE_R * math.sin(math.pi * i / N)) for i in range(N + 1)]
    m.lathe(prof, E_BALL, 20)
    a0 = EYE_R * math.cos(math.radians(52))
    r0 = EYE_R * math.sin(math.radians(52))
    m.lathe([(a0 - 0.012, r0 + 0.002), (a0 - 0.008, r0 + 0.010), (a0 + 0.004, r0 + 0.006), (a0 + 0.006, r0 - 0.004)], E_RING, 20, smooth=False)
    return m


def eye_texture(W=512, H=512):
    """A riveted copper shell (seam round the middle, patina in the cracks) holding a dark,
    green-tinted glass lens with iris-like aperture rings."""
    tex = np.zeros((H, W, 3), np.float32)
    h, w = size(E_BALL, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h                                  # 0 back .. 1 lens centre
    u = xx / w
    copper = lerp((92, 44, 22), (196, 112, 64), noise(h, w, 14, 4, seed=51) ** 0.9)
    patina = np.clip(noise(h, w, 8, 3, seed=52) - 0.58, 0, 1) * 2.2
    copper = copper * (1 - 0.6 * patina[..., None]) + np.array([60, 120, 100]) * (0.6 * patina[..., None])
    # plate seams: one round the middle, four meridians on the back half
    seam = np.exp(-((v - 0.42) / 0.006) ** 2)
    for m in (0.0, 0.25, 0.5, 0.75):
        du = np.minimum(np.abs(u - m), 1 - np.abs(u - m))
        seam = np.maximum(seam, np.exp(-(du / 0.004) ** 2) * (v < 0.42))
    copper = copper * (1 - 0.55 * seam[..., None])
    # rivets along the seams
    riv = np.zeros_like(v)
    for k in range(24):
        cu = k / 24
        riv = np.maximum(riv, np.exp(-(((u - cu) * w) ** 2 + ((v - 0.45) * h) ** 2) / 10.0))
        riv = np.maximum(riv, np.exp(-(((u - cu) * w) ** 2 + ((v - 0.39) * h) ** 2) / 10.0))
    copper = copper * (1 + 0.5 * riv[..., None]) - 30 * (np.exp(-(((v - 0.45) * h) ** 2) / 30) * 0)[..., None]
    # the lens
    t_lens = np.clip((v - 0.79) / 0.015, 0, 1)
    ang = u * 2 * math.pi
    rings = (np.sin((v - 0.79) / 0.21 * math.pi * 7) * 0.5 + 0.5)
    blades = (np.sin(ang * 9 + v * 30) * 0.5 + 0.5) * np.clip((v - 0.84) / 0.05, 0, 1)
    glass = lerp((10, 28, 22), (70, 130, 96), np.clip(rings * 0.45 + blades * 0.35 + noise(h, w, 6, 2, seed=53) * 0.2, 0, 1))
    glass = glass * (1 - np.clip((v - 0.93) / 0.02, 0, 1)[..., None] * 0.85)        # dark centre
    col = copper * (1 - t_lens[..., None]) + glass * t_lens[..., None]
    put(tex, E_BALL, col)
    h, w = size(E_RING, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    knurl = (np.sin(xx / w * 2 * math.pi * 60) * 0.5 + 0.5) * 0.3
    put(tex, E_RING, lerp((120, 86, 30), (226, 184, 96), noise(h, w, 4, 3, seed=55) * 0.7 + knurl))
    return tex


def eye_spec():
    return spec_map([(E_BALL, 150, 225, 12), (E_RING, 180, 240, 4)])


# ---------------------------------------------------------------------------- Slow-Fall Potion
# A round-bellied flask with a long neck, pale pearly liquid, a cork stopper, and a
# small grey feather tied at the neck with twine. Z up, centred on its bounding box
# (vanilla potions are ~0.34 x 0.84 ft).
SLOW_TEX = 'TPslowf'
S_BODY = (0.03, 0.0, 0.47, 1.0)        # u around, v from the base centre up to the neck top (kept off the
                                        # atlas edges, so smaller mipmaps don't pick up the feather)
S_FEATH = (0.5, 0.0, 1.0, 0.72)        # feather (u along the quill, v across)
S_QUILL = (0.5, 0.73, 1.0, 0.75)       # the quill shaft (cream)
S_TWINE = (0.5, 0.75, 1.0, 0.875)
S_LIP = (0.5, 0.875, 0.75, 1.0)
S_CORK = (0.75, 0.875, 1.0, 1.0)
SLOW_PROF = [(-0.40, 0.0), (-0.40, 0.06), (-0.395, 0.095), (-0.375, 0.13), (-0.34, 0.158), (-0.29, 0.175),
             (-0.23, 0.182), (-0.17, 0.178), (-0.11, 0.163), (-0.06, 0.138), (-0.02, 0.105), (0.01, 0.072),
             (0.04, 0.052), (0.07, 0.045), (0.16, 0.042), (0.22, 0.040)]
SLOW_LEVEL = -0.075                     # liquid surface (z, before centring)
FEATHER = [(-0.03, 0.005), (0.04, 0.028), (0.18, 0.048), (0.27, 0.045), (0.32, 0.030), (0.35, 0.012), (0.356, 0.0)]


def slow_mesh():
    m = Mesh([SLOW_TEX + '.png'])
    S = 20
    m.lathe(SLOW_PROF, S_BODY, S, axis='z')
    m.lathe([(0.22, 0.040), (0.225, 0.050), (0.255, 0.051), (0.265, 0.044)], S_LIP, S, axis='z')
    m.lathe([(0.262, 0.037), (0.268, 0.043), (0.325, 0.047), (0.332, 0.045), (0.335, 0.0)], S_CORK, 16, axis='z')
    m.lathe([(0.082, 0.044), (0.087, 0.051), (0.097, 0.053), (0.107, 0.051), (0.112, 0.044)], S_TWINE, S, axis='z', phase=0.15)
    # the feather: tied under the twine, lying out over the shoulder, flat to the bottle
    p0 = np.array([0.0, 0.052, 0.092]); p1 = np.array([0.0, 0.27, -0.22])
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    t = np.array([1.0, 0.0, 0.0])
    n = np.cross(t, d)
    if n[1] + n[2] < 0:
        n = -n
    # the quill: a thin tapering shaft along the feather
    def frame(q):
        return tuple(p0 + d * q[0] + t * q[1] + n * q[2])
    m.lathe([(FEATHER[0][0] - 0.01, 0.0), (FEATHER[0][0] - 0.008, 0.0045), (0.2, 0.0035), (FEATHER[-1][0], 0.0012),
             (FEATHER[-1][0] + 0.004, 0.0)], S_QUILL, 6, xform=frame)
    # two vanes either side of the quill (a narrow leading one, a wide trailing one), each made
    # of a few strips with small splits between them, the barbs swept toward the tip and tilted
    # up a little from the quill so the feather has a shallow V, like a real one
    s0, s1 = FEATHER[0][0], FEATHER[-1][0]
    L = s1 - s0
    u0, v0, u1, v1 = S_FEATH
    W = max(w for _, w in FEATHER)

    def width(sv):
        for i in range(1, len(FEATHER)):
            if sv <= FEATHER[i][0]:
                a0, w0 = FEATHER[i - 1]; a1, w1 = FEATHER[i]
                return w0 + (w1 - w0) * (sv - a0) / (a1 - a0)
        return 0.0

    def uv(sv, wv, side):
        return (u0 + (u1 - u0) * (sv - s0) / L, v0 + (v1 - v0) * (0.5 + side * wv / (2 * W)))
    for side, scale, tilt, cuts in ((1, 0.55, 0.30, [0.02, 0.13, 0.25]), (-1, 1.0, 0.22, [0.02, 0.10, 0.19, 0.27])):
        ct, st = math.cos(tilt), math.sin(tilt)
        sweep, gap = 0.03 * scale + 0.012, 0.006
        bounds = [s0 + 0.01] + cuts[1:] + [s1 - 0.012]
        for k in range(len(bounds) - 1):
            a_in, b_in = bounds[k] + (gap if k else 0.0), bounds[k + 1]
            a_out, b_out = min(a_in + sweep, s1 - 0.004), min(b_in + sweep, s1)
            wa, wb = width(a_out) * scale, width(b_out) * scale
            if wa < 0.004 and wb < 0.004:
                continue
            pts = [(a_in, 0.0), (b_in, 0.0), (b_out, wb), (a_out, wa)]
            for sgn in (1, -1):
                vs, ts = [], []
                for sv, wv in pts:
                    vs.append(m.v(p0 + d * sv + t * (side * wv * ct) + n * (wv * st + 0.0012 * sgn)))
                    ts.append(m.t(uv(sv, wv, side)))
                nv = n * ct - t * (side * st)
                m.face(vs, ts, [tuple(nv * sgn)] * len(vs))
    zc = (max(v[2] for v in m.verts) + min(v[2] for v in m.verts)) / 2
    m.verts = [(x, y, z - zc) for x, y, z in m.verts]
    return m


def slow_level_v():
    """Texture v (0..1 within S_BODY) where the profile crosses the liquid surface."""
    L = [0.0]
    for i in range(1, len(SLOW_PROF)):
        L.append(L[-1] + math.hypot(SLOW_PROF[i][0] - SLOW_PROF[i - 1][0], SLOW_PROF[i][1] - SLOW_PROF[i - 1][1]))
    for i in range(1, len(SLOW_PROF)):
        a0, a1 = SLOW_PROF[i - 1][0], SLOW_PROF[i][0]
        if a0 <= SLOW_LEVEL <= a1 and a1 > a0:
            return (L[i - 1] + (L[i] - L[i - 1]) * (SLOW_LEVEL - a0) / (a1 - a0)) / L[-1]
    return 0.6


def feather_paint(h, w, seed=61):
    """Grey feather: cream quill along the middle (u = along the quill), barbs slanting
    toward the tip, soft down near the base, a darker band near the tip. Returns RGB."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    s = xx / w                                   # 0 quill end .. 1 tip
    c = np.abs(yy / h - 0.5) * 2                 # 0 at the quill .. 1 at the edge
    barbs = np.sin((s * w * 3.0 - c * h * 0.5) * 0.9) * 0.5 + 0.5
    base = lerp((70, 64, 58), (150, 142, 132), noise(h, w, 6, 3, seed=seed) * 0.4 + barbs * 0.6)
    band = np.clip(1 - np.abs(s - 0.78) / 0.08, 0, 1) * 0.8
    base = base * (1 - band[..., None]) + np.array([40, 36, 34]) * band[..., None]
    down = np.clip((0.22 - s) / 0.22, 0, 1) * 0.5
    tip = np.clip((s - 0.86) / 0.05, 0, 1) * 0.75
    base = base * (1 - tip[..., None]) + np.array([214, 208, 196]) * tip[..., None]
    base = base * (1 - down[..., None]) + np.array([228, 226, 222]) * down[..., None]
    gaps = (noise(h, w, 3, 1, seed=seed + 1) > 0.8) * np.clip(c - 0.5, 0, 1) * 0.5     # ragged splits
    base = base * (1 - gaps[..., None])
    quill = np.clip(1 - c * h / 3.0, 0, 1) * np.clip(1.1 - s, 0, 1)
    return base * (1 - quill[..., None]) + np.array([232, 220, 190]) * quill[..., None]


def slow_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    BODY_PAINT = (0.0, 0.0, 0.5, 1.0)        # the whole block (S_BODY's UVs sit inside it)
    h, w = size(S_BODY, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h
    lv = slow_level_v()
    # the liquid: pale pearl with a lavender cast, cloudy swirls drifting round the flask
    swirl = noise(h, w, 18, 4, seed=62)
    wisps = np.sin((xx / w * 2 * math.pi * 3 + v * 9 + swirl * 5)) * 0.5 + 0.5
    liquid = lerp((150, 146, 170), (232, 230, 240), np.clip(swirl * 0.6 + wisps * 0.4, 0, 1))
    liquid = liquid * (1 - np.clip((0.12 - v) / 0.12, 0, 1)[..., None] * 0.45)        # darker underneath
    # the glass above it: clear, so dark, with a faint grey-green tint and a long highlight
    glass = lerp((24, 30, 30), (58, 66, 64), noise(h, w, 10, 3, seed=63))
    hl = np.exp(-((xx / w - 0.18) / 0.025) ** 2) * 0.8 + np.exp(-((xx / w - 0.68) / 0.015) ** 2) * 0.4
    glass = glass + np.array([150, 160, 160]) * hl[..., None]
    t = np.clip((v - lv) * h / 2.0 + 0.5, 0, 1)
    col = liquid * (1 - t[..., None]) + glass * t[..., None]
    men = np.exp(-(((v - lv) * h) / 1.6) ** 2) * 0.7                                  # meniscus
    col = col * (1 - men[..., None]) + np.array([245, 245, 250]) * men[..., None]
    # wrap it seamlessly round the flask: towards the left/right edges, cross-fade to a copy
    # shifted by half a turn (whose own seam then falls in the middle, where it isn't used)
    f = (np.abs(xx / w - 0.5) * 2) ** 2
    col = col * (1 - f[..., None]) + np.roll(col, w // 2, axis=1) * f[..., None]
    # pad out to the whole block by wrapping, so the margins (and smaller mipmaps) match too
    left = int(S_BODY[0] * W); right = int(BODY_PAINT[2] * W) - int(S_BODY[2] * W)
    col = np.concatenate([col[:, w - left:], col, col[:, :right]], axis=1)
    put(tex, BODY_PAINT, col)
    h, w = size(S_FEATH, W, H)
    put(tex, S_FEATH, feather_paint(h, w))
    h, w = size(S_TWINE, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    put(tex, S_TWINE, lerp((84, 66, 40), (170, 140, 96), (np.sin(xx * 0.7 + yy * 0.7) * 0.5 + 0.5) * 0.7 + noise(h, w, 3, 2) * 0.3))
    h, w = size(S_LIP, W, H)
    put(tex, S_LIP, lerp((40, 48, 46), (96, 108, 104), noise(h, w, 4, 2, seed=64)))
    h, w = size(S_CORK, W, H)
    cork = lerp((120, 86, 52), (176, 134, 88), noise(h, w, 3, 3, seed=65))           # like the Smoke Bomb's
    pits = (noise(h, w, 2, 1, seed=66) > 0.7) * 0.5
    put(tex, S_CORK, cork * (1 - pits[..., None]) + np.array([70, 48, 28]) * pits[..., None])
    h, w = size(S_QUILL, W, H)
    put(tex, S_QUILL, lerp((150, 138, 112), (226, 214, 186), np.clip(np.mgrid[0:h, 0:w][1] / w * 0.4 + 0.5, 0, 1)))
    return tex


def slow_spec():
    sp = spec_map([(S_FEATH, 4, 14, 6), (S_QUILL, 30, 50, 2), (S_TWINE, 2, 10, 4), (S_LIP, 190, 240, 4), (S_CORK, 2, 10, 4)])
    # the flask: even shine all round (noise here would show as a seam where the texture wraps);
    # bare glass is shinier than the liquid
    h, w = size((0.0, 0.0, 0.5, 1.0), 512, 512)
    v = np.mgrid[0:h, 0:w][0] / h
    sp[:h, :w] = np.where(v > slow_level_v(), 225.0, 145.0)
    return sp


# ---------------------------------------------------------------------------- Invisibility Potion
# A tall, slim vial of clear glass, the draught inside almost as clear (a faint blue-silver
# shimmer that seems to move), sealed with a ground-glass stopper and a dark purple wax ring.
# Z up, centred (vanilla potions are ~0.34 x 0.84 ft).
INVIS_TEX = 'TPinvis'
I_BODY = (0.03, 0.0, 0.47, 1.0)        # u around, v from the base centre up to the neck top
I_WAX = (0.5, 0.0, 1.0, 0.25)
I_LIP = (0.5, 0.25, 1.0, 0.5)
I_STOP = (0.5, 0.5, 1.0, 1.0)          # the glass stopper
INVIS_PROF = [(-0.40, 0.0), (-0.40, 0.05), (-0.395, 0.078), (-0.38, 0.092), (-0.34, 0.098), (-0.05, 0.098),
              (-0.01, 0.094), (0.03, 0.080), (0.07, 0.056), (0.10, 0.040), (0.13, 0.034), (0.21, 0.033)]
INVIS_LEVEL = 0.0                       # liquid surface (z, before centring)


def invis_mesh():
    m = Mesh([INVIS_TEX + '.png'])
    S = 18
    m.lathe(INVIS_PROF, I_BODY, S, axis='z')
    m.lathe([(0.21, 0.033), (0.215, 0.043), (0.245, 0.044), (0.255, 0.036)], I_LIP, S, axis='z')
    m.lathe([(0.12, 0.035), (0.125, 0.043), (0.150, 0.045), (0.175, 0.043), (0.18, 0.035)], I_WAX, S, axis='z', phase=0.2)
    # stopper: a ground-glass plug with a flattened ball for a grip
    m.lathe([(0.25, 0.028), (0.27, 0.030), (0.28, 0.022), (0.30, 0.040), (0.33, 0.052), (0.37, 0.050),
             (0.40, 0.034), (0.415, 0.0)], I_STOP, 14, axis='z')
    zc = (max(v[2] for v in m.verts) + min(v[2] for v in m.verts)) / 2
    m.verts = [(x, y, z - zc) for x, y, z in m.verts]
    return m


def invis_level_v():
    L = [0.0]
    for i in range(1, len(INVIS_PROF)):
        L.append(L[-1] + math.hypot(INVIS_PROF[i][0] - INVIS_PROF[i - 1][0], INVIS_PROF[i][1] - INVIS_PROF[i - 1][1]))
    for i in range(1, len(INVIS_PROF)):
        a0, a1 = INVIS_PROF[i - 1][0], INVIS_PROF[i][0]
        if a0 <= INVIS_LEVEL <= a1 and a1 > a0:
            return (L[i - 1] + (L[i] - L[i - 1]) * (INVIS_LEVEL - a0) / (a1 - a0)) / L[-1]
    return 0.6


def invis_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    BODY_PAINT = (0.0, 0.0, 0.5, 1.0)
    h, w = size(I_BODY, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h
    lv = invis_level_v()
    # the draught: nearly clear, a cold blue-silver shimmer in thin bright threads
    swirl = noise(h, w, 22, 4, seed=71)
    threads = np.sin(xx / w * 2 * math.pi * 4 + v * 14 + swirl * 7) * 0.5 + 0.5
    threads = threads ** 6
    liquid = lerp((34, 44, 58), (92, 112, 140), swirl) + np.array([150, 170, 200]) * (threads * 0.55)[..., None]
    liquid = liquid * (1 - np.clip((0.10 - v) / 0.10, 0, 1)[..., None] * 0.4)
    glass = lerp((22, 26, 30), (50, 56, 60), noise(h, w, 10, 3, seed=72))
    hl = np.exp(-((xx / w - 0.20) / 0.022) ** 2) * 0.9 + np.exp(-((xx / w - 0.70) / 0.014) ** 2) * 0.45
    glass = glass + np.array([160, 170, 176]) * hl[..., None]
    liquid = liquid + np.array([120, 140, 160]) * (hl * 0.6)[..., None]
    t = np.clip((v - lv) * h / 2.0 + 0.5, 0, 1)
    col = liquid * (1 - t[..., None]) + glass * t[..., None]
    men = np.exp(-(((v - lv) * h) / 1.6) ** 2) * 0.7
    col = col * (1 - men[..., None]) + np.array([220, 236, 250]) * men[..., None]
    f = (np.abs(xx / w - 0.5) * 2) ** 2
    col = col * (1 - f[..., None]) + np.roll(col, w // 2, axis=1) * f[..., None]
    left = int(I_BODY[0] * W); right = int(BODY_PAINT[2] * W) - int(I_BODY[2] * W)
    col = np.concatenate([col[:, w - left:], col, col[:, :right]], axis=1)
    put(tex, BODY_PAINT, col)
    h, w = size(I_WAX, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wax = lerp((36, 12, 40), (104, 46, 110), noise(h, w, 5, 3, seed=73))
    drip = (np.sin(xx / w * 2 * math.pi * 5) > 0.7) * np.clip(yy / h - 0.4, 0, 1)
    put(tex, I_WAX, wax * (1 + 0.4 * drip[..., None]))
    h, w = size(I_LIP, W, H)
    put(tex, I_LIP, lerp((40, 46, 50), (104, 116, 120), noise(h, w, 4, 2, seed=74)))
    h, w = size(I_STOP, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    frost = lerp((70, 80, 92), (170, 182, 196), noise(h, w, 3, 3, seed=75))
    facets = (np.sin(xx / w * 2 * math.pi * 7) * 0.5 + 0.5) * 0.25
    put(tex, I_STOP, frost * (1 + facets[..., None]))
    return tex


def invis_spec():
    sp = spec_map([(I_WAX, 40, 80, 4), (I_LIP, 190, 240, 4), (I_STOP, 120, 170, 4)])
    h, w = size((0.0, 0.0, 0.5, 1.0), 512, 512)
    v = np.mgrid[0:h, 0:w][0] / h
    sp[:h, :w] = np.where(v > invis_level_v(), 230.0, 200.0)
    return sp


# ---------------------------------------------------------------------------- Flash Mine
# A squat brass drum with a riveted rim, a domed lid of frosted white glass over the flash
# powder (a pale star of wire under the glass), and a short steel trigger pin on top.
# Z up, centred; about the size of the game's own mine.
FMINE_TEX = 'TPfmine'
M_BODY = (0.0, 0.0, 1.0, 0.5)           # u around, v from the base centre up the side to the rim
M_DOME = (0.0, 0.5, 1.0, 0.875)         # v from the dome's edge to its top
M_PIN = (0.0, 0.875, 1.0, 1.0)


def fmine_mesh():
    m = Mesh([FMINE_TEX + '.png'])
    S = 20
    m.lathe([(-0.09, 0.0), (-0.09, 0.17), (-0.085, 0.20), (-0.07, 0.215), (0.02, 0.215), (0.03, 0.205),
             (0.035, 0.19), (0.035, 0.15)], M_BODY, S, axis='z')
    N = 8
    m.lathe([(0.035 + 0.075 * math.sin(math.pi / 2 * i / N), 0.15 * math.cos(math.pi / 2 * i / N)) for i in range(N + 1)],
            M_DOME, S, axis='z')
    m.lathe([(0.105, 0.016), (0.13, 0.016), (0.135, 0.022), (0.145, 0.022), (0.15, 0.0)], M_PIN, 8, axis='z', smooth=False)
    zc = (max(v[2] for v in m.verts) + min(v[2] for v in m.verts)) / 2
    m.verts = [(x, y, z - zc) for x, y, z in m.verts]
    return m


def fmine_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    h, w = size(M_BODY, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h; u = xx / w
    brass = lerp((84, 58, 22), (196, 152, 72), noise(h, w, 10, 4, seed=81) ** 0.85)
    tarnish = np.clip(noise(h, w, 6, 3, seed=82) - 0.55, 0, 1) * 1.6
    brass = brass * (1 - 0.5 * tarnish[..., None])
    # base plate darker; a band of rivets round the side; a dark seam below the rim
    brass = brass * (1 - 0.45 * (v < 0.30)[..., None])
    riv = np.zeros_like(v)
    for k in range(16):
        riv = np.maximum(riv, np.exp(-(((u - (k + 0.5) / 16) * w) ** 2 + ((v - 0.55) * h) ** 2) / 14.0))
    brass = brass * (1 + 0.6 * riv[..., None])
    seam = np.exp(-((v - 0.80) / 0.012) ** 2)
    brass = brass * (1 - 0.6 * seam[..., None])
    # stamped warning chevrons, dull red, on the side
    chev = (np.abs(((u * 8) % 1.0) - 0.5) * 2 - (v - 0.38) * 6)
    red = (np.abs(chev) < 0.18) & (v > 0.34) & (v < 0.48)
    brass[red] = brass[red] * 0.4 + np.array([120, 24, 18], np.float32) * 0.6
    put(tex, M_BODY, brass)
    h, w = size(M_DOME, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h; u = xx / w
    frost = lerp((150, 156, 164), (232, 236, 242), noise(h, w, 4, 3, seed=83))
    star = np.abs(np.sin(u * math.pi * 6)) < 0.08 + 0.15 * v            # wire spokes meeting at the top
    frost[star] *= 0.55
    put(tex, M_DOME, frost * (0.85 + 0.15 * v)[..., None])
    h, w = size(M_PIN, W, H)
    put(tex, M_PIN, lerp((70, 72, 76), (168, 172, 178), noise(h, w, 3, 2, seed=84)))
    return tex


def fmine_spec():
    return spec_map([(M_BODY, 150, 220, 8), (M_DOME, 90, 140, 4), (M_PIN, 200, 245, 4)])


# ---------------------------------------------------------------------------- Hand Flare
# A stubby flare: a waxed red paper tube with a white band, a turned wooden grip at one end and
# a dark striker cap at the other. Along x (striker at +x), centred.
HFLARE_TEX = 'TPhflare'
H_TUBE = (0.0, 0.0, 1.0, 0.5)
H_GRIP = (0.0, 0.5, 0.5, 1.0)
H_CAP = (0.5, 0.5, 1.0, 1.0)


def hflare_mesh():
    m = Mesh([HFLARE_TEX + '.png'])
    S = 12
    m.lathe([(-0.36, 0.0), (-0.36, 0.030), (-0.35, 0.038), (-0.30, 0.040), (-0.26, 0.036), (-0.24, 0.044)], H_GRIP, S)
    m.lathe([(-0.24, 0.044), (-0.23, 0.048), (0.22, 0.048), (0.23, 0.046)], H_TUBE, S)
    m.lathe([(0.23, 0.046), (0.24, 0.052), (0.30, 0.052), (0.32, 0.044), (0.34, 0.026), (0.345, 0.0)], H_CAP, S, smooth=False)
    return m


def hflare_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    h, w = size(H_TUBE, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = yy / h
    paper = lerp((116, 20, 16), (190, 44, 32), noise(h, w, 10, 3, seed=91))
    wax = np.exp(-((xx / w - 0.25) / 0.07) ** 2) * 0.3
    paper = paper * (1 + wax[..., None])
    band = np.abs(t - 0.62) < 0.07
    paper[band] = np.array([224, 216, 196], np.float32) * (0.9 + 0.1 * noise(h, w, 3, 1, seed=92)[band][:, None])
    twine = (np.abs(t - 0.18) < 0.03) | (np.abs(t - 0.86) < 0.03)
    paper[twine] = np.array([150, 120, 80], np.float32) * (0.8 + 0.4 * (np.sin(xx[twine] * 0.9) * 0.5 + 0.5))[:, None]
    put(tex, H_TUBE, paper)
    h, w = size(H_GRIP, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    put(tex, H_GRIP, lerp((60, 36, 20), (128, 84, 50), noise(h, w, 3, 3, seed=93) * 0.5 + (np.sin(yy * 0.6) * 0.5 + 0.5) * 0.5))
    h, w = size(H_CAP, W, H)
    cap = lerp((24, 22, 20), (70, 64, 58), noise(h, w, 3, 3, seed=94))
    grit = noise(h, w, 1.5, 1, seed=95) > 0.72
    cap[grit] = cap[grit] * 0.6 + np.array([120, 100, 60], np.float32) * 0.4
    put(tex, H_CAP, cap)
    return tex


def hflare_spec():
    return spec_map([(H_TUBE, 60, 110, 8), (H_GRIP, 20, 40, 4), (H_CAP, 10, 30, 4)])


# ---------------------------------------------------------------------------- Scouting Orb
# A ball of smoky violet glass in a brass cage (four meridian bands and an equator), with a small
# brass crown at the top and a lens set in the front. Z up, centred.
ORB_TEX = 'TPorb'
O_BALL = (0.0, 0.0, 1.0, 0.75)          # u around, v from the bottom pole to the top pole
O_CROWN = (0.0, 0.75, 1.0, 1.0)
ORB_R = 0.12


def orb_mesh():
    m = Mesh([ORB_TEX + '.png'])
    N = 14
    prof = [(-ORB_R * math.cos(math.pi * i / N), ORB_R * math.sin(math.pi * i / N)) for i in range(N + 1)]
    m.lathe(prof, O_BALL, 20, axis='z')
    m.lathe([(ORB_R - 0.004, 0.034), (ORB_R + 0.010, 0.036), (ORB_R + 0.018, 0.026), (ORB_R + 0.022, 0.0)], O_CROWN, 12, axis='z', smooth=False)
    m.lathe([(-ORB_R - 0.010, 0.0), (-ORB_R - 0.008, 0.026), (-ORB_R + 0.004, 0.034)], O_CROWN, 12, axis='z', smooth=False)
    return m


def orb_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    h, w = size(O_BALL, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h; u = xx / w
    swirl = noise(h, w, 16, 4, seed=101)
    wisps = (np.sin(u * 2 * math.pi * 3 + v * 10 + swirl * 6) * 0.5 + 0.5) ** 4
    glass = lerp((22, 14, 36), (74, 50, 112), swirl) + np.array([120, 100, 170]) * (wisps * 0.35)[..., None]
    hl = np.exp(-(((u - 0.3) / 0.05) ** 2 + ((v - 0.68) / 0.06) ** 2)) * 0.9
    glass = glass + np.array([200, 190, 230]) * hl[..., None]
    band = np.zeros_like(v)
    for k in range(4):
        du = np.minimum(np.abs(u - k / 4), 1 - np.abs(u - k / 4))
        band = np.maximum(band, (du * w < 5.0).astype(np.float32))
    band = np.maximum(band, (np.abs(v - 0.5) * h < 5.0).astype(np.float32))
    brass = lerp((92, 64, 24), (206, 160, 80), noise(h, w, 6, 3, seed=102) ** 0.8)
    col = glass * (1 - band[..., None]) + brass * band[..., None]
    # the lens: a brass-ringed disc of clear green-tinted glass on the equator at the front
    d = np.sqrt(((u - 0.125) * w * 0.5) ** 2 + ((v - 0.5) * h * 0.75) ** 2)
    lens = d < 34
    ring = (d >= 34) & (d < 44)
    col[lens] = lerp((10, 30, 24), (60, 120, 96), noise(h, w, 4, 2, seed=103)[lens] * 0.5 + np.clip(1 - d[lens] / 34, 0, 1) * 0.3)
    col[ring] = brass[ring] * 1.1
    put(tex, O_BALL, col)
    h, w = size(O_CROWN, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    knurl = (np.sin(xx / w * 2 * math.pi * 24) * 0.5 + 0.5) * 0.3
    put(tex, O_CROWN, lerp((100, 70, 28), (220, 176, 96), noise(h, w, 4, 3, seed=104) * 0.7 + knurl))
    return tex


def orb_spec():
    sp = spec_map([(O_CROWN, 180, 240, 4)])
    h, w = size(O_BALL, 512, 512)
    sp[:h, :w] = 215.0
    return sp


# ---------------------------------------------------------------------------- Grave Dust
# A small pouch of old dark leather, gathered at the neck with a twine tie, its mouth folded
# over and grey with the dust inside; a bone toggle hangs from the tie. Z up, centred.
GDUST_TEX = 'TPgdust'
G_BAG = (0.0, 0.0, 0.75, 1.0)          # u around, v from the bottom centre up over the lip to the inside
G_TIE = (0.75, 0.0, 1.0, 0.5)
G_BONE = (0.75, 0.5, 1.0, 1.0)
GDUST_PROF = [(-0.22, 0.0), (-0.217, 0.06), (-0.20, 0.115), (-0.165, 0.155), (-0.11, 0.176), (-0.05, 0.178),
              (0.01, 0.160), (0.06, 0.125), (0.095, 0.085), (0.118, 0.058), (0.135, 0.052), (0.155, 0.066),
              (0.18, 0.088), (0.205, 0.100), (0.222, 0.094), (0.226, 0.078), (0.215, 0.050), (0.200, 0.0)]
GDUST_LIP = 13                          # profile index of the lip's top: after it, the inside (dust)


def gdust_mesh():
    m = Mesh([GDUST_TEX + '.png'])
    m.lathe(GDUST_PROF, G_BAG, 16, axis='z')
    m.lathe([(0.108, 0.060), (0.112, 0.070), (0.124, 0.073), (0.136, 0.070), (0.140, 0.058)], G_TIE, 16, axis='z', phase=0.1)
    # the toggle: a cord from the tie down the bag's side to a short bone peg lying across it
    p0 = np.array([0.074, 0.0, 0.124]); p1 = np.array([0.176, 0.0, 0.010])
    ln = float(np.linalg.norm(p1 - p0)); d = (p1 - p0) / ln
    t = np.array([0.0, 1.0, 0.0]); n = np.cross(d, t)
    m.lathe([(0.0, 0.0), (0.0, 0.006), (ln, 0.006), (ln, 0.0)], G_TIE, 5,
            xform=lambda q: tuple(p0 + d * q[0] + t * q[1] + n * q[2]))
    c = np.array([0.184, 0.0, 0.004])
    m.lathe([(-0.08, 0.0), (-0.078, 0.012), (-0.05, 0.016), (0.0, 0.013), (0.05, 0.016), (0.078, 0.012), (0.08, 0.0)],
            G_BONE, 8, xform=lambda q: tuple(c + np.array([0.0, q[0], 0.0]) + np.array([q[1], 0.0, q[2]])))
    zc = (max(v[2] for v in m.verts) + min(v[2] for v in m.verts)) / 2
    m.verts = [(x, y, z - zc) for x, y, z in m.verts]
    return m


def gdust_lip_v():
    L = [0.0]
    for i in range(1, len(GDUST_PROF)):
        L.append(L[-1] + math.hypot(GDUST_PROF[i][0] - GDUST_PROF[i - 1][0], GDUST_PROF[i][1] - GDUST_PROF[i - 1][1]))
    return L[GDUST_LIP] / L[-1], L[9] / L[-1]          # (lip top, neck)


def gdust_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    h, w = size(G_BAG, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h; u = xx / w
    lip, neck = gdust_lip_v()
    leather = lerp((40, 26, 16), (86, 58, 36), noise(h, w, 24, 3, seed=111))
    # creases: gathered folds running up into the neck, deeper near it
    gather = np.clip(1 - np.abs(v - neck) / 0.35, 0, 1)
    folds = (np.sin(u * 2 * math.pi * 9 + noise(h, w, 20, 2, seed=112) * 4) * 0.5 + 0.5) ** 1.5
    leather = leather * (1 - (0.75 * gather * folds)[..., None]) * (1 + (0.35 * gather * (1 - folds))[..., None])
    scuff = np.clip(noise(h, w, 12, 3, seed=113) - 0.68, 0, 1) * 1.6                # a few worn pale patches
    leather = leather * (1 - scuff[..., None]) + np.array([120, 96, 70]) * scuff[..., None]
    # grey dust: caked in the folds of the mouth and inside it, a little sifted down the side
    dust = lerp((88, 86, 80), (168, 164, 154), noise(h, w, 2, 3, seed=114))
    t = np.clip((v - (lip - 0.08)) / 0.08, 0, 1) * 0.55 + (v > lip) * 0.45
    sift = np.clip(noise(h, w, 6, 3, seed=115) - 0.6, 0, 1) * 2 * np.clip(1 - np.abs(v - neck) / 0.25, 0, 1)
    t = np.clip(t + sift * 0.5, 0, 1)
    col = leather * (1 - t[..., None]) + dust * t[..., None]
    f = (np.abs(u - 0.5) * 2) ** 2                                                  # seamless wrap
    col = col * (1 - f[..., None]) + np.roll(col, w // 2, axis=1) * f[..., None]
    put(tex, G_BAG, col)
    h, w = size(G_TIE, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    put(tex, G_TIE, lerp((70, 56, 36), (150, 126, 88), (np.sin(xx * 0.8 + yy * 0.8) * 0.5 + 0.5) * 0.7 + noise(h, w, 3, 2, seed=116) * 0.3))
    h, w = size(G_BONE, W, H)
    bone = lerp((150, 136, 108), (226, 214, 186), noise(h, w, 4, 3, seed=117))
    crack = noise(h, w, 2, 1, seed=118) > 0.82
    bone[crack] *= 0.6
    put(tex, G_BONE, bone)
    return tex


def gdust_spec():
    return spec_map([(G_BAG, 8, 26, 6), (G_TIE, 2, 10, 4), (G_BONE, 40, 70, 4)])


# ---------------------------------------------------------------------------- Blessed Oil
# A squat flask of thick green glass holding amber oil, a turned wooden stopper, and a disc of
# lead pressed over the stopper's neck with the Hammer stamped in it. Z up, centred.
BOIL_TEX = 'TPboil'
B_BODY = (0.03, 0.0, 0.47, 1.0)         # u around, v from the base centre up to the neck top
B_SEAL = (0.5, 0.0, 1.0, 0.25)
B_LIP = (0.5, 0.25, 1.0, 0.5)
B_STOP = (0.5, 0.5, 1.0, 1.0)
BOIL_PROF = [(-0.20, 0.0), (-0.20, 0.07), (-0.195, 0.11), (-0.18, 0.14), (-0.15, 0.158), (-0.11, 0.162),
             (-0.07, 0.158), (-0.03, 0.140), (0.00, 0.110), (0.025, 0.074), (0.045, 0.050), (0.06, 0.042), (0.12, 0.040)]
BOIL_LEVEL = -0.02


def boil_mesh():
    m = Mesh([BOIL_TEX + '.png'])
    S = 18
    m.lathe(BOIL_PROF, B_BODY, S, axis='z')
    m.lathe([(0.12, 0.040), (0.125, 0.050), (0.15, 0.051), (0.158, 0.043)], B_LIP, S, axis='z')
    m.lathe([(0.155, 0.036), (0.16, 0.044), (0.20, 0.050), (0.23, 0.046), (0.24, 0.030), (0.245, 0.0)], B_STOP, 14, axis='z')
    # the lead seal: a flat disc round the neck under the lip, crimped
    m.lathe([(0.085, 0.041), (0.088, 0.066), (0.100, 0.068), (0.104, 0.041)], B_SEAL, S, axis='z', phase=0.17, smooth=False)
    zc = (max(v[2] for v in m.verts) + min(v[2] for v in m.verts)) / 2
    m.verts = [(x, y, z - zc) for x, y, z in m.verts]
    return m


def boil_level_v():
    L = [0.0]
    for i in range(1, len(BOIL_PROF)):
        L.append(L[-1] + math.hypot(BOIL_PROF[i][0] - BOIL_PROF[i - 1][0], BOIL_PROF[i][1] - BOIL_PROF[i - 1][1]))
    for i in range(1, len(BOIL_PROF)):
        a0, a1 = BOIL_PROF[i - 1][0], BOIL_PROF[i][0]
        if a0 <= BOIL_LEVEL <= a1 and a1 > a0:
            return (L[i - 1] + (L[i] - L[i - 1]) * (BOIL_LEVEL - a0) / (a1 - a0)) / L[-1]
    return 0.6


def boil_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    BODY_PAINT = (0.0, 0.0, 0.5, 1.0)
    h, w = size(B_BODY, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h
    lv = boil_level_v()
    # the oil: deep amber, glowing gold where it's thin, a few slow streaks
    swirl = noise(h, w, 20, 4, seed=121)
    oil = lerp((46, 22, 4), (150, 92, 22), np.clip(swirl * 0.6 + v * 0.6, 0, 1))
    streak = (np.sin(xx / w * 2 * math.pi * 2 + v * 6 + swirl * 4) * 0.5 + 0.5) ** 5
    oil = oil + np.array([90, 70, 20]) * (streak * 0.5)[..., None]
    oil = oil * (1 - np.clip((0.10 - v) / 0.10, 0, 1)[..., None] * 0.45)
    # thick green glass above it, with bubbles and two highlights
    glass = lerp((18, 30, 20), (46, 70, 50), noise(h, w, 10, 3, seed=122))
    hl = np.exp(-((xx / w - 0.20) / 0.025) ** 2) * 0.8 + np.exp(-((xx / w - 0.70) / 0.015) ** 2) * 0.4
    glass = glass + np.array([140, 170, 140]) * hl[..., None]
    oil = oil + np.array([220, 190, 120]) * (hl * 0.75)[..., None]
    t = np.clip((v - lv) * h / 2.0 + 0.5, 0, 1)
    col = oil * (1 - t[..., None]) + glass * t[..., None]
    men = np.exp(-(((v - lv) * h) / 1.6) ** 2) * 0.6
    col = col * (1 - men[..., None]) + np.array([250, 214, 120]) * men[..., None]
    bub = noise(h, w, 1.5, 1, seed=123) > 0.9
    col[bub] = col[bub] * 0.7 + 60
    f = (np.abs(xx / w - 0.5) * 2) ** 2
    col = col * (1 - f[..., None]) + np.roll(col, w // 2, axis=1) * f[..., None]
    left = int(B_BODY[0] * W); right = int(BODY_PAINT[2] * W) - int(B_BODY[2] * W)
    col = np.concatenate([col[:, w - left:], col, col[:, :right]], axis=1)
    put(tex, BODY_PAINT, col)
    # lead: dull grey, crimped; the Hammer stamped in it (a T-shape, darker) four times round
    h, w = size(B_SEAL, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / w; v = yy / h
    lead = lerp((64, 66, 70), (132, 134, 138), noise(h, w, 3, 3, seed=124))
    cu = (u * 4) % 1.0
    ham = ((np.abs(cu - 0.5) < 0.22) & (np.abs(v - 0.30) < 0.10)) | ((np.abs(cu - 0.5) < 0.05) & (v > 0.30) & (v < 0.85))
    lead[ham] *= 0.5
    put(tex, B_SEAL, lead)
    h, w = size(B_LIP, W, H)
    put(tex, B_LIP, lerp((24, 38, 26), (70, 96, 74), noise(h, w, 4, 2, seed=125)))
    h, w = size(B_STOP, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    put(tex, B_STOP, lerp((54, 32, 18), (120, 80, 46), noise(h, w, 3, 3, seed=126) * 0.5 + (np.sin(yy * 0.5) * 0.5 + 0.5) * 0.5))
    return tex


def boil_spec():
    sp = spec_map([(B_SEAL, 60, 100, 4), (B_LIP, 190, 240, 4), (B_STOP, 15, 35, 4)])
    h, w = size((0.0, 0.0, 0.5, 1.0), 512, 512)
    v = np.mgrid[0:h, 0:w][0] / h
    sp[:h, :w] = np.where(v > boil_level_v(), 225.0, 190.0)
    return sp


# ---------------------------------------------------------------------------- Votive Candle
# A short, thick church candle of cream wax with a few drips, standing in a brass cup on a small
# dish, the Hammer stamped round the cup. Z up; the origin sits on the dish's underside (it is
# stood on the floor), the wick tip at VOTIVE_WICK.
VOTIVE_TEX = 'TPvotive'
V_WAX = (0.0, 0.0, 0.5, 1.0)            # u around, v from the cup's rim up the side over the top
V_CUP = (0.5, 0.0, 1.0, 0.5)            # u around, v from the dish's underside centre up to the cup's rim
V_INSIDE = (0.5, 0.5, 1.0, 0.75)
V_WICK = (0.5, 0.75, 1.0, 1.0)
VOTIVE_WICK = 0.40


def votive_mesh():
    m = Mesh([VOTIVE_TEX + '.png'])
    S = 18
    # the dish and the cup, one turned piece: underside, dish rim, up the stem, flaring to the cup
    m.lathe([(0.0, 0.0), (0.0, 0.14), (0.012, 0.16), (0.028, 0.158), (0.034, 0.13), (0.04, 0.07), (0.06, 0.060),
             (0.08, 0.072), (0.10, 0.098), (0.20, 0.112), (0.215, 0.118)], V_CUP, S, axis='z')
    m.lathe([(0.215, 0.118), (0.21, 0.104), (0.12, 0.096)], V_INSIDE, S, axis='z')
    # the candle, standing in the cup, the top melted into a shallow dish round the wick
    m.lathe([(0.12, 0.094), (0.33, 0.094), (0.345, 0.090), (0.352, 0.078), (0.345, 0.05), (0.340, 0.0)], V_WAX, S, axis='z')
    m.lathe([(0.335, 0.0), (0.335, 0.006), (VOTIVE_WICK - 0.01, 0.005), (VOTIVE_WICK, 0.0)], V_WICK, 6, axis='z')
    return m


def votive_texture(W=512, H=512):
    tex = np.zeros((H, W, 3), np.float32)
    h, w = size(V_WAX, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h; u = xx / w
    wax = lerp((176, 160, 122), (236, 226, 196), noise(h, w, 14, 3, seed=131))
    drips = np.zeros_like(v)
    for k, (uc, ln) in enumerate([(0.08, 0.55), (0.31, 0.30), (0.52, 0.70), (0.77, 0.42), (0.90, 0.25)]):
        width = 0.018 * (1 + 0.5 * math.sin(k * 2.1))
        top = 0.72
        drips = np.maximum(drips, np.exp(-((u - uc) / width) ** 2) * ((v > top - ln * 0.72) & (v < top)))
    wax = wax * (1 - 0.18 * drips[..., None]) + np.array([30, 26, 10]) * drips[..., None]
    wax = wax * (1 - 0.35 * np.clip((0.12 - v) / 0.12, 0, 1)[..., None])                 # shadowed down in the cup
    wax = wax * (1 - 0.25 * np.clip((v - 0.85) / 0.15, 0, 1)[..., None])                 # melted top, a little sooty
    f = (np.abs(u - 0.5) * 2) ** 2
    wax = wax * (1 - f[..., None]) + np.roll(wax, w // 2, axis=1) * f[..., None]
    put(tex, V_WAX, wax)
    h, w = size(V_CUP, W, H)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h; u = xx / w
    brass = lerp((80, 56, 20), (200, 156, 76), noise(h, w, 8, 4, seed=132) ** 0.85)
    tarnish = np.clip(noise(h, w, 5, 3, seed=133) - 0.55, 0, 1) * 1.6
    brass = brass * (1 - 0.5 * tarnish[..., None])
    cu = (u * 3) % 1.0                                    # the Hammer, three times round the cup
    ham = ((np.abs(cu - 0.5) < 0.09) & (np.abs(v - 0.84) < 0.022)) | ((np.abs(cu - 0.5) < 0.018) & (v > 0.68) & (v < 0.84))
    brass[ham] *= 0.45
    put(tex, V_CUP, brass)
    h, w = size(V_INSIDE, W, H)
    put(tex, V_INSIDE, lerp((40, 28, 12), (100, 74, 36), noise(h, w, 4, 2, seed=134)))
    h, w = size(V_WICK, W, H)
    put(tex, V_WICK, lerp((10, 8, 6), (40, 32, 24), noise(h, w, 2, 2, seed=135)))
    return tex


def votive_spec():
    return spec_map([(V_WAX, 40, 70, 6), (V_CUP, 150, 220, 8), (V_INSIDE, 40, 80, 4), (V_WICK, 2, 8, 2)])


# ---------------------------------------------------------------------------- main
MODELS = [
    # (package, model file name (<= 8 chars), mesh builder, texture name, painter)
    ('sleepdarts', 'tpdart', dart_mesh, DART_TEX, dart_texture, dart_spec),
    ('smokebombs', 'tpsmkpot', pot_mesh, POT_TEX, pot_texture, pot_spec),
    ('musicbox', 'tpmbox', mbox_mesh, MBOX_TEX, mbox_texture, mbox_spec),
    ('flarearrows', 'tpflare', flare_mesh, FLARE_TEX, flare_texture, flare_spec),
    ('decoybell', 'tpbell', bell_mesh, BELL_TEX, bell_texture, bell_spec),
    ('markingdarts', 'tpmdart', mdart_mesh, MDART_TEX, mdart_texture, dart_spec),
    ('glasseye', 'tpeye', eye_mesh, EYE_TEX, eye_texture, eye_spec),
    ('slowfall', 'tpslowf', slow_mesh, SLOW_TEX, slow_texture, slow_spec),
    ('vinearrows', 'tpvine', vine_mesh, VINE_TEX, vine_texture, vine_spec),
    ('invisibility', 'tpinvis', invis_mesh, INVIS_TEX, invis_texture, invis_spec),
    ('flashmines', 'tpfmine', fmine_mesh, FMINE_TEX, fmine_texture, fmine_spec),
    ('flares', 'tphflare', hflare_mesh, HFLARE_TEX, hflare_texture, hflare_spec),
    ('scoutorb', 'tporb', orb_mesh, ORB_TEX, orb_texture, orb_spec),
    ('gravedust', 'tpgdust', gdust_mesh, GDUST_TEX, gdust_texture, gdust_spec),
    ('blessedoil', 'tpboil', boil_mesh, BOIL_TEX, boil_texture, boil_spec),
    ('votive', 'tpvotive', votive_mesh, VOTIVE_TEX, votive_texture, votive_spec),
]


def main():
    os.makedirs(WORK, exist_ok=True)
    shared_textures()
    only = sys.argv[1:]
    for pkg, name, build, texname, paint, spec in MODELS:
        if only and name not in only:
            continue
        m = build()
        objdir = os.path.join(SRC, pkg, 'obj')
        os.makedirs(os.path.join(objdir, 'txt16'), exist_ok=True)
        tex = paint()
        png = os.path.join(objdir, 'txt16', texname + '.png')
        Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8), 'RGB').save(png, optimize=True)
        sp = np.clip(spec(), 0, 255).astype(np.uint8)
        Image.fromarray(np.dstack([sp] * 3), 'RGB').save(os.path.join(objdir, 'txt16', texname + '_s.png'), optimize=True)
        shutil.copy2(os.path.join(objdir, 'txt16', texname + '_s.png'), os.path.join(WORK, texname + '_s.png'))
        write_material(os.path.join(objdir, 'txt16'), texname)
        info = darkbin.write_bin(os.path.join(objdir, name + '.bin'), name, m.__dict__)
        shutil.copy2(png, os.path.join(WORK, texname + '.png'))
        m.write_obj(os.path.join(WORK, name + '.obj'), os.path.join(WORK, name + '.mtl'), texname + '.png')
        back = darkbin.read(os.path.join(objdir, name + '.bin'))
        print('%-9s %s  (re-read: %d verts, %d pgons)' % (name, info, back.nverts, len(back.pgons)))


if __name__ == '__main__':
    main()
