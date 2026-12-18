"""Small landmark drawings for the tips pass, missions 7, 9-12 (2026-12-18). Same part language as
helpers_c's small drawings (freehand strokes with a little wobble, solid ink where the maker would fill
in), drawn into the pen's writing layer at page px c, about 2*s across. Each returns the page box it
covers, for lay.block."""
import math, random
import numpy as np


def _st(pen, pts, w, col, seed, closed=False, amp=0.5):
    pen.n.stroke([tuple(map(float, p)) for p in pts], w, col, amp=amp, seed=seed, closed=closed)


def _fill(pen, pts, col, a=255):
    ss = pen.n.ss
    pen.n.d.polygon([(x * ss, y * ss) for x, y in pts], fill=col + (a,))


def _ell(pen, c, rx, ry, col, fill=True, w=2):
    ss, (x, y) = pen.n.ss, c
    box = [(x - rx) * ss, (y - ry) * ss, (x + rx) * ss, (y + ry) * ss]
    if fill: pen.n.d.ellipse(box, fill=col + (255,))
    else: pen.n.d.ellipse(box, outline=col + (255,), width=max(1, int(w * ss)))


def barber_pole(pen, c, s, col, stripe=None, seed=0, w=2.4):
    """A barber's pole on its wall bracket: a knob on top, the pole wound with slanting stripes, a cap at
    the foot. stripe: the stripes' colour (default col)."""
    x, y = c; stripe = stripe or col
    hw, top, bot = s * 0.2, y - s * 0.7, y + s * 0.7
    for k in range(5):                                    # the stripes, slanting up to the right
        y0 = top + s * 0.05 + k * s * 0.3
        q = [(x - hw, y0 + s * 0.16), (x + hw, y0), (x + hw, min(bot, y0 + s * 0.13)), (x - hw, min(bot, y0 + s * 0.29))]
        q = [(px, min(max(py, top), bot)) for px, py in q]
        _fill(pen, q, stripe)
    _st(pen, [(x - hw, top), (x + hw, top), (x + hw, bot), (x - hw, bot)], w, col, seed, closed=True, amp=0.3)
    _ell(pen, (x, top - s * 0.17), s * 0.17, s * 0.15, col)                                   # knob
    _st(pen, [(x - hw * 1.5, bot + s * 0.04), (x + hw * 1.5, bot + s * 0.04)], w * 1.3, col, seed + 1, amp=0.2)
    _st(pen, [(x - hw * 1.5, top - s * 0.02), (x + hw * 1.5, top - s * 0.02)], w * 1.1, col, seed + 2, amp=0.2)
    _st(pen, [(x - hw, top + s * 0.15), (x - s * 0.75, top + s * 0.15), (x - s * 0.75, top - s * 0.05)], w * 0.9, col, seed + 3, amp=0.2)
    _st(pen, [(x - hw, bot - s * 0.15), (x - s * 0.75, bot - s * 0.15), (x - s * 0.75, bot + s * 0.05)], w * 0.9, col, seed + 4, amp=0.2)
    return (x - s * 0.85, top - s * 0.35, x + s * 0.4, bot + s * 0.12)


def broken_cart(pen, c, s, col, seed=0, w=2.4):
    """A broken wagon side on: the bed down on its nose where a wheel has come off, one wheel still on,
    the shafts up in the air, the lost wheel lying flat beside it."""
    x, y = c; a = math.radians(-14)
    def R(px, py): return (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
    _st(pen, [R(-0.85, -0.05), R(0.6, -0.05), R(0.6, 0.25), R(-0.85, 0.25)], w, col, seed, closed=True, amp=0.3)   # the bed
    for px in (-0.45, -0.05, 0.3):
        _st(pen, [R(px, -0.05), R(px, 0.25)], w * 0.6, col, seed + 1 + int(px * 10), amp=0.2)               # its boards
    _st(pen, [R(0.6, 0.0), R(1.15, -0.25)], w, col, seed + 5, amp=0.3)                                     # shafts
    _st(pen, [R(0.6, 0.18), R(1.1, -0.1)], w * 0.8, col, seed + 6, amp=0.3)
    hub = R(0.25, 0.4)
    _st(pen, [(hub[0] + math.cos(t) * s * 0.32, hub[1] + math.sin(t) * s * 0.32) for t in np.linspace(0, 2 * math.pi, 20)[:-1]],
        w, col, seed + 7, closed=True, amp=0.3)
    for k in range(4):
        t = k * math.pi / 4
        _st(pen, [(hub[0] - math.cos(t) * s * 0.3, hub[1] - math.sin(t) * s * 0.3), (hub[0] + math.cos(t) * s * 0.3, hub[1] + math.sin(t) * s * 0.3)],
            w * 0.5, col, seed + 8 + k, amp=0.1)
    lx, ly = x - s * 0.75, y + s * 0.72                                                                   # the lost wheel, flat
    _st(pen, [(lx + math.cos(t) * s * 0.34, ly + math.sin(t) * s * 0.12) for t in np.linspace(0, 2 * math.pi, 18)[:-1]],
        w * 0.8, col, seed + 12, closed=True, amp=0.3)
    return (x - s * 1.15, y - s * 0.6, x + s * 1.2, y + s * 0.9)


def gear(pen, c, r, col, teeth=8):
    """A printed gear sign, solid, with a hole through the middle (crisp: it is part of the plate)."""
    x, y = c
    pts = []
    for k in range(teeth * 4):
        t = 2 * math.pi * k / (teeth * 4)
        rr = r if (k % 4) in (1, 2) else r * 0.74
        pts.append((x + rr * math.cos(t), y + rr * math.sin(t)))
    _fill(pen, pts, col)
    ss = pen.n.ss                                                              # the hole: bare paper
    pen.n.d.ellipse([(x - r * 0.3) * ss, (y - r * 0.3) * ss, (x + r * 0.3) * ss, (y + r * 0.3) * ss], fill=(0, 0, 0, 0))
    return (x - r, y - r, x + r, y + r)


def skull_barrel(pen, c, s, col, seed=0, w=2.2):
    """A small barrel standing up, a skull daubed on its side."""
    x, y = c
    hw, hh = s * 0.55, s * 0.8
    left = [(x - hw + s * 0.12 * (t / hh) ** 2, y + t) for t in np.linspace(-hh, hh, 7)]
    right = [(x + hw - s * 0.12 * (t / hh) ** 2, y + t) for t in np.linspace(-hh, hh, 7)]
    _st(pen, left, w, col, seed, amp=0.3); _st(pen, right, w, col, seed + 1, amp=0.3)
    _st(pen, [left[0], right[0]], w, col, seed + 2, amp=0.2); _st(pen, [left[-1], right[-1]], w, col, seed + 3, amp=0.2)
    for f in (-0.55, 0.55):                                                     # hoops
        _st(pen, [(x - hw + s * 0.05, y + f * hh), (x + hw - s * 0.05, y + f * hh)], w * 0.6, col, seed + 4 + int(f * 10), amp=0.2)
    sk = s * 0.24                                                               # the skull
    _ell(pen, (x, y - sk * 0.2), sk, sk * 0.85, col)
    _fill(pen, [(x - sk * 0.6, y + sk * 0.3), (x + sk * 0.6, y + sk * 0.3), (x + sk * 0.45, y + sk * 0.9), (x - sk * 0.45, y + sk * 0.9)], col)
    ss = pen.n.ss
    for ex in (-0.38, 0.38):
        pen.n.d.ellipse([(x + ex * sk - sk * 0.22) * ss, (y - sk * 0.25) * ss, (x + ex * sk + sk * 0.22) * ss, (y + sk * 0.15) * ss], fill=(0, 0, 0, 0))
    return (x - hw - 2, y - hh - 2, x + hw + 2, y + hh + 2)


def skeleton(pen, c, s, col, seed=0, w=2.0, angle=0):
    """A skeleton lying on its back, head to the left (angle in degrees turns it): skull, spine with ribs,
    pelvis, the legs out straight, one arm flung up."""
    x, y = c; a = math.radians(angle)
    def R(px, py): return (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
    r = random.Random(seed)
    hx, hy = R(-0.95, 0)
    _st(pen, [(hx + math.cos(t) * s * 0.2, hy + math.sin(t) * s * 0.17) for t in np.linspace(0, 2 * math.pi, 14)[:-1]], w, col, seed, closed=True, amp=0.2)
    _ell(pen, R(-0.92, -0.06), s * 0.05, s * 0.05, col); _ell(pen, R(-0.92, 0.07), s * 0.05, s * 0.05, col)
    _st(pen, [R(-0.72, 0), R(0.15, 0)], w, col, seed + 1, amp=0.2)                                        # spine
    for k in range(4):                                                                                    # ribs
        px = -0.62 + k * 0.14
        _st(pen, [R(px + 0.04, -0.26 + k * 0.02), R(px, 0), R(px + 0.04, 0.26 - k * 0.02)], w * 0.7, col, seed + 2 + k, amp=0.2)
    _st(pen, [R(0.12, -0.18), R(0.3, -0.14), R(0.3, 0.14), R(0.12, 0.18)], w * 0.9, col, seed + 7, amp=0.2)   # pelvis
    _st(pen, [R(0.3, -0.1), R(0.68, -0.14 + r.uniform(-0.03, 0.03)), R(1.05, -0.16)], w * 0.8, col, seed + 8, amp=0.2)
    _st(pen, [R(0.3, 0.1), R(0.68, 0.16), R(1.05, 0.2 + r.uniform(-0.03, 0.03))], w * 0.8, col, seed + 9, amp=0.2)
    _st(pen, [R(-0.62, -0.28), R(-0.85, -0.55), R(-1.1, -0.62)], w * 0.7, col, seed + 10, amp=0.2)          # arm flung up
    _st(pen, [R(-0.62, 0.28), R(-0.3, 0.42), R(0.0, 0.36)], w * 0.7, col, seed + 11, amp=0.2)               # arm by its side
    pts = [R(px, py) for px, py in ((-1.2, -0.7), (1.1, -0.7), (1.1, 0.5), (-1.2, 0.5))]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def _small_skull(pen, c, k, col, seed):
    x, y = c
    _ell(pen, (x, y), k, k * 0.85, col)
    _fill(pen, [(x - k * 0.55, y + k * 0.45), (x + k * 0.55, y + k * 0.45), (x + k * 0.4, y + k * 1.0), (x - k * 0.4, y + k * 1.0)], col)
    ss = pen.n.ss
    for ex in (-0.38, 0.38):
        pen.n.d.ellipse([(x + ex * k - k * 0.22) * ss, (y - k * 0.05) * ss, (x + ex * k + k * 0.22) * ss, (y + k * 0.35) * ss], fill=(0, 0, 0, 0))


def bone_pile(pen, c, s, col, seed=0, w=2.0):
    """A heap of bones with skulls on it: a low mound of crossed long bones, three skulls."""
    x, y = c; r = random.Random(seed)
    for k in range(7):                                                      # long bones, every way
        t = r.uniform(0, math.pi); L = s * r.uniform(0.45, 0.7)
        bx, by = x + r.uniform(-0.55, 0.55) * s, y + r.uniform(0.05, 0.45) * s
        p, q = (bx - math.cos(t) * L / 2, by - math.sin(t) * L / 2 * 0.5), (bx + math.cos(t) * L / 2, by + math.sin(t) * L / 2 * 0.5)
        _st(pen, [p, q], w, col, seed + k, amp=0.2)
        for e in (p, q): _ell(pen, e, w * 0.9, w * 0.9, col)
    for k, (px, py, kk) in enumerate(((-0.42, 0.05, 0.2), (0.38, 0.12, 0.18), (0.0, -0.22, 0.24))):
        _small_skull(pen, (x + px * s, y + py * s), kk * s, col, seed + 20 + k)
    return (x - s * 0.95, y - s * 0.5, x + s * 0.95, y + s * 0.75)


def tree_table(pen, c, s, col, seed=0, w=2.4):
    """A big tree with no hut in it, a small table and a stool at its foot."""
    x, y = c; r = random.Random(seed)
    _st(pen, [(x - s * 0.12, y + s * 0.9), (x - s * 0.1, y - s * 0.05)], w, col, seed)                     # trunk
    _st(pen, [(x + s * 0.12, y + s * 0.9), (x + s * 0.09, y - s * 0.05)], w, col, seed + 1)
    for sg in (-1, 1):
        _st(pen, [(x + sg * s * 0.12, y + s * 0.85), (x + sg * s * 0.36, y + s * 0.97)], w * 0.7, col, seed + 2 + sg)   # roots
        _st(pen, [(x + sg * s * 0.05, y + s * 0.05), (x + sg * s * 0.4, y - s * 0.3)], w * 0.7, col, seed + 5 + sg)      # boughs
    can = [(x + s * 0.72 * math.cos(t) * (1 + 0.14 * math.sin(t * 7 + r.random())), y - s * 0.45 + s * 0.48 * math.sin(t) * (1 + 0.14 * math.sin(t * 7)))
           for t in np.linspace(0, 2 * math.pi, 28)[:-1]]
    _st(pen, can, w, col, seed + 9, closed=True, amp=0.6)
    tx, ty = x + s * 0.62, y + s * 0.62                                                                   # the table
    _st(pen, [(tx - s * 0.28, ty), (tx + s * 0.28, ty)], w * 1.1, col, seed + 11, amp=0.2)
    _st(pen, [(tx - s * 0.22, ty), (tx - s * 0.22, ty + s * 0.3)], w * 0.8, col, seed + 12, amp=0.1)
    _st(pen, [(tx + s * 0.22, ty), (tx + s * 0.22, ty + s * 0.3)], w * 0.8, col, seed + 13, amp=0.1)
    _st(pen, [(tx + s * 0.42, ty + s * 0.14), (tx + s * 0.58, ty + s * 0.14)], w * 0.9, col, seed + 14, amp=0.1)   # stool
    _st(pen, [(tx + s * 0.45, ty + s * 0.14), (tx + s * 0.45, ty + s * 0.3)], w * 0.6, col, seed + 15, amp=0.1)
    _st(pen, [(tx + s * 0.55, ty + s * 0.14), (tx + s * 0.55, ty + s * 0.3)], w * 0.6, col, seed + 16, amp=0.1)
    return (x - s * 0.85, y - s * 1.0, x + s * 1.05, y + s * 1.0)


def molds(pen, c, s, col, seed=0, w=2.0):
    """Casting moulds on the foundry floor: three open boxes in a row, each with a hammer head hollowed
    in it, and a ladle laid by them."""
    x, y = c
    for k in range(3):
        bx = x + (k - 1) * s * 0.62
        _st(pen, [(bx - s * 0.26, y - s * 0.36), (bx + s * 0.26, y - s * 0.36), (bx + s * 0.26, y + s * 0.36), (bx - s * 0.26, y + s * 0.36)],
            w, col, seed + k, closed=True, amp=0.2)
        _fill(pen, [(bx - s * 0.16, y - s * 0.24), (bx + s * 0.16, y - s * 0.24), (bx + s * 0.16, y - s * 0.1), (bx - s * 0.16, y - s * 0.1)], col)
        _st(pen, [(bx, y - s * 0.1), (bx, y + s * 0.26)], w * 0.8, col, seed + 5 + k, amp=0.1)
    lx, ly = x - s * 0.2, y + s * 0.62                                                                    # ladle
    _ell(pen, (lx - s * 0.45, ly), s * 0.13, s * 0.1, col, fill=False, w=w * 0.8)
    _st(pen, [(lx - s * 0.32, ly), (lx + s * 0.6, ly - s * 0.08)], w * 0.8, col, seed + 9, amp=0.1)
    return (x - s * 0.95, y - s * 0.45, x + s * 0.95, y + s * 0.8)
