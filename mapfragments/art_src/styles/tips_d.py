"""Lore/doodle pass (2026-12-18): the little drawings a maker does in the margin beside a lore line, each
in the hand of the page that uses it (freehand strokes as in tips_c: pen.n.stroke, small fills).
Every function draws at page px c, about s px from the middle to the edge, and returns the (x0, y0, x1, y1)
box it covers (for lay.block).
  footprints      a row of heel-and-toe boot prints, quick pencil (1: the novice's drill)
  loaf_ladle      a small loaf and a ladle, neat ink (2: Hettie)
  crude_hammer    a hammer scratched in with a burnt stick, lumpy and gone over twice (3: Dikket)
  dagger          a small dagger, red pencil (5: the buyer's notes)
  novice          a little hooded novice, hands in his sleeves, quick pen (10: the ex-novice)
  first_hammer    the Hammer mark with short strokes round it like a saint's light (11: St. Tennor's floor)
  hand_over_foot  a scrawled open hand drawn over a bare foot, the Downwinders' sign, quick pencil (15)
  watering_can    a watering can and a sprig, neat ink (16: the garden designer)
  survey_chain    a surveyor's chain sagging between two pins, neat ink (17)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np


def _st(pen, pts, w, col, seed, closed=False, amp=0.5, taper=True):
    pen.n.stroke([tuple(map(float, p)) for p in pts], w, col, amp=amp, seed=seed, closed=closed, taper=taper)


def _line(pen, pts, w, col, closed=False, smooth=0, r=None, j=0.0):
    """A small line drawn as given (pen.n.stroke resamples at 6 px and turns small rings into triangles):
    optionally rounded off (Chaikin, smooth = passes), each point off by up to j px if r is given."""
    P = [(float(x), float(y)) for x, y in pts]
    if r is not None: P = [(x + r.uniform(-j, j), y + r.uniform(-j, j)) for x, y in P]
    if closed: P = P + P[:1]
    for _ in range(smooth):
        Q = [P[0]] if not closed else []
        for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
            Q += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        if closed: Q.append(Q[0])
        else: Q.append(P[-1])
        P = Q
    ss = pen.n.ss; ww = max(1, int(round(w * ss)))
    pen.n.d.line([(x * ss, y * ss) for x, y in P], fill=col + (255,), width=ww, joint='curve')
    rr = w * ss / 2
    for x, y in (P[0], P[-1]):
        pen.n.d.ellipse([x * ss - rr, y * ss - rr, x * ss + rr, y * ss + rr], fill=col + (255,))


def _fill(pen, pts, col, alpha=255):
    ss = pen.n.ss
    pen.n.d.polygon([(float(x) * ss, float(y) * ss) for x, y in pts], fill=col + (alpha,))


def _ell(cx, cy, rx, ry, rot=0.0, n=18, a0=0.0, a1=2 * math.pi):
    ca, sa = math.cos(rot), math.sin(rot)
    return [(cx + rx * math.cos(a) * ca - ry * math.sin(a) * sa, cy + rx * math.cos(a) * sa + ry * math.sin(a) * ca)
            for a in np.linspace(a0, a1, n)]


def _xf(c, s, rot=0.0, r=None, j=0.0):
    """unit space -> page px: scaled by s, turned by rot, each point off by up to j (unit) if r is given."""
    ca, sa = math.cos(rot), math.sin(rot)
    def T(pts):
        out = []
        for x, y in pts:
            if r is not None: x += r.uniform(-j, j); y += r.uniform(-j, j)
            out.append((c[0] + (x * ca - y * sa) * s, c[1] + (x * sa + y * ca) * s))
        return out
    return T


def _box(pts, pad=4):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)


# ---------------------------------------------------------------------------------------------- 1
def footprints(pen, c, s, col, n=5, angle=-90, seed=0, w=1.8):
    """A row of boot prints set heel to toe along a straight line through c (angle: the way he walks,
    degrees, -90 = up the page), left and right a hair apart, each print a sole and a separate heel.
    s = the length of one print. Quick pencil: a little off, ends running past."""
    r = random.Random(seed)
    a = math.radians(angle)
    ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
    step = s * 1.08
    allp = []
    for k in range(n):
        side = 1 if k % 2 else -1
        t = (k - (n - 1) / 2) * step
        cx_, cy_ = c[0] + ux * t - vx * side * s * 0.13, c[1] + uy * t - vy * side * s * 0.13
        out = side * 0.12                                # toes turned out a little
        fx, fy = ux * math.cos(out) - uy * math.sin(out), ux * math.sin(out) + uy * math.cos(out)
        gx, gy = -fy, fx
        def P(px, py):                         # px along the foot (heel -0.5 .. toe 0.5), py across (inner side +)
            px += r.uniform(-0.02, 0.02); py += r.uniform(-0.02, 0.02)
            py *= side * 1.15
            return (cx_ + (fx * px + gx * py) * s, cy_ + (fy * px + gy * py) * s)
        sole = [P(-0.06, -0.12), P(0.15, -0.19), P(0.35, -0.2), P(0.47, -0.14), P(0.53, -0.02), P(0.5, 0.11),
                P(0.4, 0.2), P(0.24, 0.21), P(0.12, 0.08), P(0.02, 0.0), P(-0.06, -0.02)]
        heel = [P(-0.22, -0.13), P(-0.42, -0.14), P(-0.52, -0.05), P(-0.51, 0.07), P(-0.42, 0.13), P(-0.22, 0.11)]
        _fill(pen, sole, col, 70); _fill(pen, heel, col, 70)       # rubbed in soft, then gone round
        _line(pen, sole, w, col, closed=True, smooth=2)
        _line(pen, heel, w, col, closed=True, smooth=2)
        allp += sole + heel
    return _box(allp)


# ---------------------------------------------------------------------------------------------- 2
def loaf_ladle(pen, c, s, col, seed=0, w=2.0):
    """A small round loaf with three slashes across its crust, a little shading down its side, and a
    ladle stood beside it (its bowl on the ground line, the handle up to a ring). Neat ink, drawn once."""
    T = _xf(c, s)
    top = [(-1.0, 0.36), (-1.02, 0.18)] + [(-0.45 + 0.58 * math.cos(t), 0.14 - 0.5 * math.sin(t)) for t in np.linspace(math.pi, 0, 18)] + [(0.12, 0.36)]
    _line(pen, T(top), w, col, smooth=1)
    _line(pen, T([(-1.04, 0.42), (-0.96, 0.36), (0.08, 0.36), (0.16, 0.42)]), w, col)                     # the foot, the crust turned under
    for k, x in enumerate((-0.74, -0.46, -0.18)):                                                       # slashes across the crust
        y0 = 0.02 + 0.6 * (x + 0.45) ** 2
        _line(pen, T([(x - 0.13, y0 + 0.02), (x - 0.02, y0 - 0.12), (x + 0.12, y0 - 0.17)]), w * 0.9, col, smooth=1)
    for k in range(4):                                                                                  # shading on the far side
        x = -0.04 + k * 0.035
        _line(pen, T([(x, 0.3 - k * 0.02), (x + 0.07, 0.1 - k * 0.05)]), w * 0.5, col)
    # the ladle, stood on its bowl to the right, the handle leaning back
    bowl = [(0.44 + 0.24 * math.cos(t), 0.22 + 0.2 * math.sin(t)) for t in np.linspace(0, math.pi, 14)]
    _line(pen, T(bowl + [bowl[0]]), w, col)
    _line(pen, T([(0.66, 0.2), (0.86, -0.72)]), w, col)                                                  # the handle
    _line(pen, T(_ell(0.88, -0.82, 0.07, 0.09, n=12)[:-1]), w * 0.8, col, closed=True)                   # the ring to hang it by
    return _box(T([(-1.06, -0.4), (1.0, -0.95), (1.0, 0.46), (-1.06, 0.46)]))


# ---------------------------------------------------------------------------------------------- 3
def crude_hammer(pen, c, s, col, seed=0, w=5.0, rot=-0.35):
    """A hammer scratched in with a burnt stick: a lumpy block for the head, a thick crooked handle, each
    line gone over a second time a little off the first, a few hard strokes filling the head."""
    r = random.Random(seed)
    for g in range(2):                                    # drawn twice over, a little off
        T = _xf(c, s, rot, r, 0.05)
        head = [(-0.62, -0.92), (0.66, -0.86), (0.7, -0.4), (-0.6, -0.46)]
        _st(pen, T(head), w * (1 if g == 0 else 0.7), col, seed + 10 * g, closed=True, amp=1.2)
        for dx in ((-0.05, 0.05) if g == 0 else (0.0,)):     # the handle: thick, two strokes side by side the first time
            _st(pen, T([(0.02 + dx, -0.44), (-0.04 + dx, 0.2), (0.06 + dx, 0.62), (0.0 + dx, 1.0)]), w * (1.1 if g == 0 else 0.8), col, seed + 10 * g + 1 + int(dx * 100), amp=1.0)
    T = _xf(c, s, rot, r, 0.03)
    for k in range(4):                                    # the head blacked in with a few hard strokes
        y = -0.82 + k * 0.11
        _st(pen, T([(-0.5, y), (0.56, y + 0.04)]), w * 0.8, col, seed + 30 + k, amp=1.0)
    _st(pen, T([(-0.18, 1.04), (0.2, 0.98)]), w * 0.8, col, seed + 40, amp=0.8)            # the end of the handle
    return _box(_xf(c, s, rot)([(-0.75, -1.0), (0.8, -1.0), (0.8, 1.1), (-0.75, 1.1)]), pad=8)


# ---------------------------------------------------------------------------------------------- 5
def dagger(pen, c, s, col, seed=0, w=2.0, rot=-0.6):
    """A small dagger in red pencil, the point down and to one side (rot, radians from upright): a slim
    blade with its middle line, a crossguard bent a little, a bound grip, a round pommel."""
    r = random.Random(seed)
    T = _xf(c, s, rot, r, 0.02)
    _st(pen, T([(-0.13, -0.12), (-0.11, 0.55), (0.0, 1.0), (0.11, 0.55), (0.13, -0.12)]), w, col, seed, amp=0.3)     # the blade
    _st(pen, T([(0.0, -0.08), (0.0, 0.72)]), w * 0.6, col, seed + 1, amp=0.2)                                         # its middle line
    _st(pen, T([(-0.42, -0.24), (-0.2, -0.13), (0.2, -0.13), (0.42, -0.24)]), w * 1.1, col, seed + 2, amp=0.3)       # crossguard
    _st(pen, T([(-0.07, -0.16), (-0.07, -0.6), (0.07, -0.6), (0.07, -0.16)]), w * 0.9, col, seed + 3, amp=0.2)       # grip
    for k in range(3):
        y = -0.26 - k * 0.12
        _st(pen, T([(-0.08, y), (0.08, y - 0.06)]), w * 0.6, col, seed + 4 + k, amp=0.1)                              # its binding
    _line(pen, T(_ell(0, -0.7, 0.1, 0.1, n=12)[:-1]), w * 0.9, col, closed=True)                                     # pommel
    return _box(_xf(c, s, rot)([(-0.45, -0.82), (0.45, -0.82), (0.45, 1.02), (-0.45, 1.02)]))


# ---------------------------------------------------------------------------------------------- 6
def novice(pen, c, s, col, seed=0, w=2.2):
    """A little hooded novice, front on, drawn quick in pen: the pointed hood with his face in its shadow,
    the robe widening to the hem, the sleeves joined in front with his hands hidden in them, a rope belt."""
    r = random.Random(seed)
    T = _xf(c, s, 0, r, 0.02)
    hood = [(-0.3, -0.42), (-0.32, -0.7), (-0.2, -0.9), (0.0, -1.02), (0.2, -0.9), (0.32, -0.7), (0.3, -0.42)]
    _st(pen, T(hood), w, col, seed, amp=0.3)
    face = T(_ell(0.0, -0.66, 0.15, 0.19, n=14))
    _fill(pen, face, col, 235)                                                     # his face in the hood's shadow
    robe_l = [(-0.3, -0.42), (-0.38, -0.1), (-0.46, 0.4), (-0.52, 0.94)]
    robe_r = [(-x, y) for x, y in robe_l]
    _st(pen, T(robe_l), w, col, seed + 1, amp=0.3)
    _st(pen, T(robe_r), w, col, seed + 2, amp=0.3)
    _st(pen, T([(-0.54, 0.94), (-0.2, 0.98), (0.2, 0.97), (0.54, 0.94)]), w, col, seed + 3, amp=0.3)       # hem
    _st(pen, T([(-0.36, -0.2), (-0.2, 0.08), (0.0, 0.14), (0.2, 0.08), (0.36, -0.2)]), w * 0.85, col, seed + 4, amp=0.3)   # the sleeves, met in front
    _st(pen, T([(-0.1, 0.13), (-0.08, 0.02), (0.08, 0.02), (0.1, 0.13)]), w * 0.7, col, seed + 5, amp=0.2)  # the cuffs
    _st(pen, T([(-0.42, 0.34), (0.0, 0.38), (0.42, 0.34)]), w * 0.7, col, seed + 6, amp=0.3)                # rope belt
    _st(pen, T([(0.06, 0.38), (0.1, 0.62)]), w * 0.6, col, seed + 7, amp=0.2)
    _st(pen, T([(-0.12, 0.42), (-0.18, 0.9)]), w * 0.5, col, seed + 8, amp=0.3)                             # a fold of the robe
    _st(pen, T([(0.24, 0.44), (0.3, 0.88)]), w * 0.5, col, seed + 9, amp=0.3)
    return _box(_xf(c, s)([(-0.58, -1.06), (0.58, -1.06), (0.58, 1.02), (-0.58, 1.02)]))


# ---------------------------------------------------------------------------------------------- 7
def first_hammer(pen, c, s, col, seed=0, w=2.0):
    """The Hammer as the brothers mark it, small and solid (a broad head, a long handle), with short
    strokes round it like the light drawn round a saint."""
    x, y = c; ss = pen.n.ss
    _st(pen, [(x, y - s * 0.45), (x, y + s * 1.1)], max(2.0, s * 0.2), col, seed, amp=0.05, taper=False)
    pen.n.d.rounded_rectangle([(x - s * 0.8) * ss, (y - s * 0.95) * ss, (x + s * 0.8) * ss, (y - s * 0.4) * ss], radius=int(s * 0.45), fill=col + (255,))
    for k in range(9):                                     # the light round it, open at the foot
        a = math.radians(-90 + (k - 4) * 30)
        cx_, cy_ = x, y - s * 0.3
        _st(pen, [(cx_ + math.cos(a) * s * 1.25, cy_ + math.sin(a) * s * 1.25), (cx_ + math.cos(a) * s * 1.6, cy_ + math.sin(a) * s * 1.6)],
            w, col, seed + 1 + k, amp=0.05, taper=False)
    return (x - s * 1.7, y - s * 1.95, x + s * 1.7, y + s * 1.2)


# ---------------------------------------------------------------------------------------------- 8
def hand_over_foot(pen, c, s, col, seed=0, w=1.8):
    """The Downwinders' sign, scrawled quick in pencil: a bare foot, sole on, toes up, and an open hand
    with its fingers spread drawn over it (on the foot's sole, the fingertips up among the toes)."""
    r = random.Random(seed)
    T = _xf(c, s, 0.1)
    foot = [(-0.02, 1.0), (0.22, 0.94), (0.32, 0.6), (0.38, 0.2), (0.44, -0.2), (0.4, -0.46), (0.18, -0.6), (-0.12, -0.58),
            (-0.32, -0.42), (-0.3, -0.1), (-0.2, 0.2), (-0.24, 0.56), (-0.24, 0.84)]
    _line(pen, T(foot), w, col, closed=True, smooth=2, r=r, j=s * 0.02)
    for k, (tx, ty, tr) in enumerate([(-0.24, -0.74, 0.1), (-0.04, -0.8, 0.08), (0.13, -0.77, 0.07), (0.28, -0.69, 0.06), (0.4, -0.58, 0.05)]):
        _line(pen, T(_ell(tx, ty, tr, tr * 1.2, n=12)[:-1]), w * 0.8, col, closed=True, smooth=1, r=r, j=s * 0.012)
    # the hand, on the sole: the heel of the palm low on the foot, the fingers spread up to the ball
    T2 = _xf((c[0] + s * 0.06, c[1] + s * 0.1), s * 0.74, 0.0)
    hand = [(-0.22, 0.86), (-0.28, 0.3), (-0.64, 0.02), (-0.7, -0.1), (-0.58, -0.14), (-0.3, 0.0),                # wrist, thumb
            (-0.34, -0.5), (-0.38, -0.84), (-0.28, -0.88), (-0.18, -0.52),                                        # first finger
            (-0.1, -0.98), (0.0, -1.0), (0.02, -0.54),                                                           # middle
            (0.14, -0.9), (0.24, -0.86), (0.16, -0.44),                                                          # ring
            (0.34, -0.66), (0.42, -0.6), (0.3, -0.18), (0.26, 0.3), (0.2, 0.86)]                                  # little finger, the palm's edge
    _line(pen, T2(hand), w * 1.15, col, smooth=1, r=r, j=s * 0.02)
    _line(pen, T2([(-0.16, 0.1), (0.12, -0.02)]), w * 0.6, col, r=r, j=s * 0.01)                                 # a crease in the palm
    return _box(_xf(c, s)([(-0.5, -0.95), (0.55, -0.95), (0.55, 1.06), (-0.5, 1.06)]))


# ---------------------------------------------------------------------------------------------- 9
def watering_can(pen, c, s, col, seed=0, w=1.8):
    """A watering can, side on, and a sprig beside it: the body a little wider at the foot, the long spout
    from low on the front rising to its rose, the handle arched over the top; the sprig a stem with paired
    leaves. Neat ink."""
    T = _xf(c, s)
    body = [(-0.62, -0.24), (-0.66, 0.5), (0.02, 0.5), (-0.02, -0.24)]
    _st(pen, T(body), w, col, seed, closed=True, amp=0.08, taper=False)
    _st(pen, T(_ell(-0.32, -0.24, 0.3, 0.06, n=14)), w * 0.7, col, seed + 1, closed=True, amp=0.05, taper=False)    # the top
    _st(pen, T([(-0.62, 0.28), (0.0, 0.28)]), w * 0.6, col, seed + 2, amp=0.05, taper=False)                        # a seam
    _st(pen, T([(-0.03, 0.3), (0.38, -0.32), (0.44, -0.44)]), w, col, seed + 3, amp=0.08, taper=False)             # spout, upper edge
    _st(pen, T([(-0.01, 0.42), (0.44, -0.26), (0.5, -0.36)]), w, col, seed + 4, amp=0.08, taper=False)             # and lower
    _st(pen, T([(0.4, -0.5), (0.6, -0.36), (0.58, -0.28), (0.4, -0.44)]), w, col, seed + 5, closed=True, amp=0.05, taper=False)   # the rose
    _st(pen, T([(-0.6, -0.12)] + _ell(-0.32, -0.3, 0.3, 0.3, a0=math.pi * 1.0, a1=math.pi * 2.0, n=14)[1:-1] + [(-0.06, -0.12)]),
        w, col, seed + 6, amp=0.08, taper=False)                                                                    # handle over the top
    _st(pen, T([(-0.66, 0.0), (-0.84, 0.05), (-0.86, 0.3), (-0.66, 0.36)]), w * 0.9, col, seed + 7, amp=0.08, taper=False)   # back handle
    # the sprig
    sx = 0.86
    _st(pen, T([(sx, 0.5), (sx - 0.02, 0.1), (sx + 0.02, -0.3), (sx + 0.06, -0.52)]), w * 0.8, col, seed + 8, amp=0.1)
    for k, y in enumerate((0.26, 0.0, -0.26)):
        for sd in (-1, 1):
            leaf = [(sx, y), (sx + sd * 0.12, y - 0.1), (sx + sd * 0.24, y - 0.08), (sx + sd * 0.12, y + 0.01), (sx, y)]
            _line(pen, T(leaf), w * 0.7, col, smooth=1)
    _line(pen, T(_ell(sx + 0.07, -0.58, 0.05, 0.08, n=10)[:-1]), w * 0.7, col, closed=True)                        # its bud
    return _box(T([(-0.9, -0.7), (1.15, -0.7), (1.15, 0.54), (-0.9, 0.54)]))


# ---------------------------------------------------------------------------------------------- 10
def survey_chain(pen, a, b, col, seed=0, w=1.4, sag=0.12, link=11):
    """A surveyor's chain lying slack between two pins: the links small open ovals end to end along a
    shallow sag from a to b (page px), each pin a spike with a ring at its head standing at either end.
    Neat ink. Returns its box."""
    ax, ay = a; bx, by = b
    L = math.hypot(bx - ax, by - ay); n = max(4, int(L / link))
    ux, uy = (bx - ax) / L, (by - ay) / L
    def P(t): return (ax + (bx - ax) * t, ay + (by - ay) * t + sag * L * 4 * t * (1 - t))
    pts = []
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        p0, p1 = P(t0 + 0.08 / n), P(t1 - 0.08 / n)
        cx_, cy_ = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        rot = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        lr = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 2 + 1.2
        ry = 2.6 if k % 2 == 0 else 1.6                       # every other link seen edge-on
        _line(pen, _ell(cx_, cy_, lr, ry, rot=rot, n=14)[:-1], w, col, closed=True)
        pts += [p0, p1]
    for k, (px, py) in enumerate((a, b)):                       # the pins, driven in at each end
        top, foot = (px, py - 9), (px, py + 20)
        _line(pen, [top, (px, foot[1] - 4)], w * 1.2, col)
        _line(pen, [(px, foot[1] - 4), foot], w * 0.6, col)                                # its point, in the ground
        _line(pen, [(px - 9, foot[1] - 6), (px + 9, foot[1] - 5)], w * 0.8, col)            # the ground line
        _line(pen, _ell(px, py - 13, 4.2, 4.2, n=14)[:-1], w, col, closed=True)
        pts += [(px - 10, py - 19), (px + 10, foot[1] + 2)]
    return _box(pts)


def bootprints(pen, c, s, col, seed=0, w=2.0, gap=0.42, angle=-90):
    """A left and a right boot print side by side, each one joined outline (broad toe, narrow waist, heel),
    lightly rubbed in: a novice copying how to set his feet. s = the length of one print."""
    r = random.Random(seed)
    a = math.radians(angle); ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
    allp = []
    for side, lead in ((-1, 0.0), (1, 0.38)):                    # the right foot a half step ahead
        cx_, cy_ = c[0] + vx * side * s * gap / 2 + ux * lead * s, c[1] + vy * side * s * gap / 2 + uy * lead * s
        def P(px, py):
            px += r.uniform(-0.015, 0.015); py = (py + r.uniform(-0.015, 0.015)) * side
            return (cx_ + (ux * px + vx * py) * s, cy_ + (uy * px + vy * py) * s)
        # outline from the heel round the outer side to the toe and back down the inner side
        pts = [P(-0.5, 0.0), P(-0.48, 0.1), P(-0.36, 0.13), P(-0.18, 0.1), P(0.0, 0.12), P(0.2, 0.17), P(0.38, 0.17),
               P(0.5, 0.08), P(0.52, -0.02), P(0.46, -0.11), P(0.3, -0.14), P(0.1, -0.1), P(-0.05, -0.06), P(-0.2, -0.09),
               P(-0.38, -0.12), P(-0.48, -0.08)]
        _fill(pen, pts, col, 45)
        _line(pen, pts, w, col, closed=True, smooth=2)
        _line(pen, [P(-0.22, -0.09), P(-0.2, 0.1)], w * 0.7, col)        # the heel's edge
        allp += pts
    return _box(allp)
