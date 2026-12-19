"""Small landmark drawings for the tips pass on pages 2-6 (2026-12-18), in the icons.py part language
('l', 'p', 'o', 'd', 'xl', 'xd') so each is drawn in the page's own line by icons._draw (mode 'neat'
for the careful hands, 'sketch' for the quick ones).

draw(pen, kind, c, size, col, mode='neat', seed=0, width=None) -> the (x0, y0, x1, y1) box it covers.
Kinds: skull_cask (a cask standing, a skull painted on its belly, a second cask behind it),
statue_ring (nine little standing saints in a ring, seen from above at an angle),
lit_glyph (a carved triangle sign with short strokes round it where it lights up).
note(lay, pen, target, lines, at, ...): a few lines placed together with a plain leader to target."""
import math
import numpy as np
import icons as I
from icons import _arc, _circle


def _cask(cx, cy, s, skull=True):
    """A cask standing, about s across (unit space offset by cx, cy)."""
    def P(pts): return [(cx + x * s, cy + y * s) for x, y in pts]
    side_l = [(-0.48, -0.85), (-0.6, -0.4), (-0.64, 0), (-0.6, 0.4), (-0.48, 0.85)]
    side_r = [(-x, y) for x, y in side_l]
    out = [('l', P(side_l)), ('l', P(side_r)),
           ('o', P(_arc(0, -0.85, 0.48, 0.13, 0, 2 * math.pi * 15 / 16, 16))),           # the head of the cask
           ('l', P(_arc(0, 0.85, 0.48, 0.13, 0, math.pi, 10))),                          # the foot, front half
           ('l', P(_arc(0, -0.52, 0.58, 0.1, 0.1, math.pi - 0.1, 10))),                  # hoops
           ('l', P(_arc(0, 0.55, 0.58, 0.1, 0.1, math.pi - 0.1, 10)))]
    if skull:                                                                            # the painted skull
        dome = _arc(0, -0.04, 0.27, 0.24, math.pi * 0.9, math.pi * 2.1, 12)
        out += [('l', P(dome + [(0.17, 0.2), (0.15, 0.3), (-0.15, 0.3), (-0.17, 0.2), dome[0]])),
                ('d', (cx - 0.1 * s, cy - 0.02 * s), 0.065 * s), ('d', (cx + 0.1 * s, cy - 0.02 * s), 0.065 * s),
                ('l', P([(-0.06, 0.24), (-0.06, 0.3)])), ('l', P([(0.06, 0.24), (0.06, 0.3)]))]
    return out


def _skull_cask():
    """The front cask with its skull, and the right-hand edge of a second cask standing behind it."""
    front = _cask(-0.22, 0.08, 1.0)
    edge = 0.36                                                     # the front cask's right side
    back = []
    for t, pts in [(p[0], p[1]) for p in _cask(0.5, -0.2, 0.8, skull=False)]:
        if t == 'o':                                                # start the ring at its left end so the kept part is one run
            k = min(range(len(pts)), key=lambda i: pts[i][0]); pts = pts[k:] + pts[:k + 1]
        seg = [q for q in pts if q[0] > edge + 0.04]
        if len(seg) > 1: back.append(('l', seg))
    return back + front


def _figure(x, y, h):
    """A little standing statue seen a bit from above: a head, shoulders, a robe to a plinth."""
    return [('d', (x, y - h * 0.62), h * 0.17),
            ('l', [(x - h * 0.22, y + h * 0.35), (x - h * 0.18, y - h * 0.3), (x, y - h * 0.42), (x + h * 0.18, y - h * 0.3), (x + h * 0.22, y + h * 0.35)]),
            ('l', [(x - h * 0.3, y + h * 0.38), (x + h * 0.3, y + h * 0.38)])]


def _statue_ring(n=9):
    out = []
    for k in range(n):
        a = -math.pi / 2 + 2 * math.pi * k / n
        out += _figure(0.78 * math.cos(a), 0.62 * math.sin(a) + 0.1, 0.42)
    return out


def _lit_glyph():
    tri = [(0, -0.62), (0.55, 0.38), (-0.55, 0.38)]
    out = [('o', tri), ('o', _circle(0, 0.05, 0.13, 10)), ('l', [(0, -0.3), (0, -0.12)])]
    for a in np.linspace(0, 2 * math.pi, 9)[:-1] + math.pi / 8:                           # the light round it
        out.append(('l', [(0.78 * math.cos(a), 0.05 + 0.78 * math.sin(a)), (1.0 * math.cos(a), 0.05 + 1.0 * math.sin(a))]))
    return out


SHAPES = dict(skull_cask=_skull_cask, statue_ring=_statue_ring, lit_glyph=_lit_glyph)


def draw(pen, kind, c, size, col, mode='neat', seed=0, width=None):
    """Draw kind at page px c, about 2*size across, in the pen's writing layer. Returns its box."""
    parts = SHAPES[kind]()
    I._draw(pen, parts, c[0], c[1], size, col, mode, seed, width or max(1.6, size / 11))
    return (c[0] - size * 1.1, c[1] - size * 1.1, c[0] + size * 1.1, c[1] + size * 1.1)


def note(lay, pen, target, lines, at, font, size, col, lead_w=2.2, stop=6, search=80, jitter=0.0, seed=0,
         spacing=1.2, outside=True, align='c', dot=False):
    """A few lines of writing near `at`, kept together (lay.place_lines), with a plain leader from the
    nearest edge of the block to `target` (stopping `stop` px short of it). Returns (cx, cy, w, h)."""
    cx, cy, w, h = lay.place_lines(at, lines, font, size, col, spacing=spacing, jitter=jitter, seed=seed,
                                   outside=outside, search=search, align=align)
    if target is not None:
        ex = min(max(target[0], cx - w / 2 - 6), cx + w / 2 + 6); ey = min(max(target[1], cy - h / 2 - 2), cy + h / 2 + 2)
        d = math.hypot(target[0] - ex, target[1] - ey)
        if d > stop + 8:
            k = (d - stop) / d
            end = (ex + (target[0] - ex) * k, ey + (target[1] - ey) * k)
            pen.n.stroke([(ex, ey), end], lead_w, col, amp=0.4, seed=seed or int(cx), closed=False)
            if dot: pen.n.d.ellipse([(end[0] - 3.5) * 2, (end[1] - 3.5) * 2, (end[0] + 3.5) * 2, (end[1] + 3.5) * 2], fill=col + (255,))
    return cx, cy, w, h
