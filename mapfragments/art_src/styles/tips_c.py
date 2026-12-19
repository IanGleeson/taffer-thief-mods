"""Worker C, tips pass (2026-12-18): small drawings for the landmark and creature marks added on pages
13-17, each in the part language of the page that uses it (helpers_c: freehand strokes, solid inked
silhouettes with a pale detail left in).
  draw_bugbeast     the bug-woman, side on, inked solid (13: the red beast marks)
  draw_caged_spider a big spider in a barred cage, side on, quick pencil (15: Reuben's cellar)
  draw_gaming_wheel a gaming wheel on its post, side on, quick pencil (15: Reuben's upstairs)
  draw_lockbox      the box beside a tower door, in plan: a small square with a keyhole (16)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np


def _st(pen, pts, w, col, seed, closed=False, amp=0.5):
    pen.n.stroke([tuple(map(float, p)) for p in pts], w, col, amp=amp, seed=seed, closed=closed)


def _ell(cx, cy, rx, ry, rot=0.0, n=20, a0=0.0, a1=2 * math.pi):
    ca, sa = math.cos(rot), math.sin(rot)
    return [(cx + rx * math.cos(a) * ca - ry * math.sin(a) * sa, cy + rx * math.cos(a) * sa + ry * math.sin(a) * ca)
            for a in np.linspace(a0, a1, n)]


def draw_bugbeast(pen, c, s, col, seed=0, w=2.4, flip=False):
    """A bugbeast side on, inked solid like the ape-beast mark: upright and hunched, a great domed shell on
    its back (the split of the wing-cases left pale), a small head thrust forward with feelers, a thin
    clawed arm reaching out, two thin legs bent back at the knee."""
    x, y = c; f = -1 if flip else 1; r = random.Random(seed)
    j = lambda v: v + r.uniform(-0.03, 0.03)
    T = lambda pts: [(x + f * j(px) * s, y + j(py) * s) for px, py in pts]
    ss = pen.n.ss
    shell = T(_ell(-0.16, -0.12, 0.44, 0.8, rot=-0.28, n=24))
    pen.n.d.polygon([(px * ss, py * ss) for px, py in shell], fill=col + (235,))
    pen.n.stroke(shell, w * 0.8, col, amp=0.4, seed=seed, closed=True)
    head = T(_ell(0.42, -0.84, 0.18, 0.15, rot=0.3, n=14))
    pen.n.d.polygon([(px * ss, py * ss) for px, py in head], fill=col + (240,))
    _st(pen, T([(0.12, -0.68), (0.3, -0.78)]), w * 1.6, col, seed + 1, amp=0.2)                      # neck
    _st(pen, T([(0.55, -0.94), (0.7, -1.12), (0.9, -1.16)]), w * 0.6, col, seed + 2, amp=0.2)        # feelers
    _st(pen, T([(0.48, -0.98), (0.56, -1.18), (0.72, -1.28)]), w * 0.6, col, seed + 3, amp=0.2)
    _st(pen, T([(0.57, -0.76), (0.7, -0.7)]), w * 0.8, col, seed + 4, amp=0.2)                       # mandible
    _st(pen, T([(0.16, -0.46), (0.52, -0.26), (0.86, -0.42)]), w * 0.95, col, seed + 5, amp=0.3)     # the reaching arm
    _st(pen, T([(0.86, -0.42), (0.98, -0.54)]), w * 0.7, col, seed + 6, amp=0.2)                     # its claws
    _st(pen, T([(0.86, -0.42), (1.0, -0.34)]), w * 0.7, col, seed + 7, amp=0.2)
    _st(pen, T([(0.1, -0.3), (0.3, 0.02), (0.48, -0.04)]), w * 0.8, col, seed + 8, amp=0.3)           # the other arm
    _st(pen, T([(0.02, 0.56), (0.24, 0.78), (0.1, 1.0), (0.26, 1.02)]), w * 0.95, col, seed + 9, amp=0.3)     # legs
    _st(pen, T([(-0.22, 0.6), (-0.06, 0.8), (-0.28, 1.0), (-0.12, 1.02)]), w * 0.95, col, seed + 10, amp=0.3)
    seam = T([(0.0, -0.84), (-0.14, -0.14), (-0.24, 0.56)])                                        # the wing-cases' split
    pen.n.stroke(seam, max(1.2, w * 0.45), (235, 225, 205), amp=0.2, seed=seed + 11, closed=False, taper=False)


def draw_caged_spider(pen, c, s, col, seed=0, w=1.8):
    """A big spider in a barred cage, side on, the way the thief jots what he saw through the glass: the
    cage a box of bars with a ring on top, the spider a dark body with its legs bent out against the bars."""
    x, y = c; r = random.Random(seed)
    jt = lambda v: v + r.uniform(-0.04, 0.04) * s
    x0, x1, y0, y1 = x - s, x + s, y - s * 0.7, y + s * 0.75
    _st(pen, [(jt(x0), jt(y1)), (jt(x1), jt(y1))], w * 1.2, col, seed)                   # floor of the cage
    _st(pen, [(jt(x0 - s * 0.06), jt(y0)), (jt(x1 + s * 0.06), jt(y0))], w * 1.2, col, seed + 1)   # its top
    for k in range(6):                                                                     # the bars
        bx = x0 + (x1 - x0) * k / 5
        _st(pen, [(jt(bx), y0), (jt(bx), y1)], w * 0.8, col, seed + 2 + k, amp=0.4)
    pen.n.stroke([(x + math.cos(a) * s * 0.14, y0 - s * 0.16 + math.sin(a) * s * 0.12) for a in np.linspace(0, 2 * math.pi, 10)],
                 w * 0.7, col, amp=0.3, seed=seed + 9, closed=True)                        # ring to hang it by
    ss = pen.n.ss; by = y + s * 0.22
    pen.n.d.ellipse([(x - s * 0.34) * ss, (by - s * 0.2) * ss, (x + s * 0.18) * ss, (by + s * 0.22) * ss], fill=col + (230,))
    pen.n.d.ellipse([(x + s * 0.1) * ss, (by - s * 0.14) * ss, (x + s * 0.36) * ss, (by + s * 0.1) * ss], fill=col + (230,))
    for sd in (-1, 1):
        for k in range(4):
            kx = x + sd * s * (0.42 + 0.06 * k); ky = by - s * (0.38 - 0.06 * k)
            ex = x + sd * s * (0.62 + 0.1 * k); ey = y1 - s * 0.02
            _st(pen, [(x + sd * s * 0.05, by), (kx, ky), (min(x1 - 2, max(x0 + 2, ex)), ey)], w * 0.6, col, seed + 20 + k + 10 * sd, amp=0.25)


def draw_gaming_wheel(pen, c, s, col, seed=0, w=1.8):
    """A gaming wheel on its post, side on, quick pencil: the rim, spokes from the hub, a pointer at the top,
    the post and its feet."""
    x, y = c; cy = y - s * 0.25; R = s * 0.72
    pen.n.stroke([(x + R * math.cos(a), cy + R * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24)], w, col, amp=0.5, seed=seed, closed=True)
    pen.n.stroke([(x + R * 0.82 * math.cos(a), cy + R * 0.82 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20)], w * 0.6, col, amp=0.4, seed=seed + 1, closed=True)
    for k in range(8):
        a = math.pi * k / 4 + 0.2
        _st(pen, [(x, cy), (x + R * 0.82 * math.cos(a), cy + R * 0.82 * math.sin(a))], w * 0.6, col, seed + 2 + k, amp=0.2)
    ss = pen.n.ss
    pen.n.d.ellipse([(x - s * 0.09) * ss, (cy - s * 0.09) * ss, (x + s * 0.09) * ss, (cy + s * 0.09) * ss], fill=col + (255,))
    _st(pen, [(x - s * 0.12, cy - R - s * 0.2), (x, cy - R + s * 0.04), (x + s * 0.12, cy - R - s * 0.2)], w * 0.8, col, seed + 11, amp=0.2)
    _st(pen, [(x, cy + R), (x, y + s)], w, col, seed + 12, amp=0.3)
    _st(pen, [(x - s * 0.4, y + s), (x + s * 0.4, y + s)], w, col, seed + 13, amp=0.3)


def draw_lockbox(pen, c, s, col, tint=None, seed=0, w=1.6):
    """The box beside a tower door, as a plan shows a fitting: a small square (washed in the tower's colour
    if tint is given) with a keyhole drawn in it. Neat ink."""
    x, y = c; ss = pen.n.ss
    if tint is not None:
        pen.n.d.rectangle([(x - s) * ss, (y - s) * ss, (x + s) * ss, (y + s) * ss], fill=tint + (170,))
    pen.n.stroke([(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s)], w, col, amp=0.1, seed=seed, closed=True, taper=False)
    pen.n.d.ellipse([(x - s * 0.3) * ss, (y - s * 0.5) * ss, (x + s * 0.3) * ss, (y + s * 0.1) * ss], fill=col + (255,))
    pen.n.d.polygon([((x - s * 0.18) * ss, (y - s * 0.1) * ss), ((x + s * 0.18) * ss, (y - s * 0.1) * ss), ((x + s * 0.28) * ss, (y + s * 0.6) * ss),
                     ((x - s * 0.28) * ss, (y + s * 0.6) * ss)], fill=col + (255,))
