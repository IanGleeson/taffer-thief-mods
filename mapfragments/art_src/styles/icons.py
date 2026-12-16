"""Small landmark icons for map pages, drawn the way the page's maker would draw them.
Each icon is a list of parts in unit space (x right, y down, about -1..1):
  ('l', pts)         an open line
  ('p', pts)         a closed outline (filled in the 'stamp' style)
  ('d', (x, y), r)   a dot, always filled
  ('o', pts)         a closed outline, never filled
  ('xl', pts)        a line: cut out of the silhouette in 'stamp', drawn as a line otherwise
  ('xd', (x, y), r)  a dot: cut out in 'stamp', a filled dot otherwise
  ('xo', (x, y), r)  a ring cut out round a dot in 'stamp' only
Styles:
  sketch - a quick freehand drawing in the pen's own line (explorers, thieves, servants)
  stamp  - a solid silhouette, as if cut from a block or inked in (printed plans, zealots)
  symbol - a neat small drawing inside a ring (architects, surveyors), the way a key would show it
icon(pen, kind, c, size, col, style, seed): c = page px centre, size = half-width in px."""
import math, random
import numpy as np


def _arc(cx, cy, rx, ry, a0, a1, n=14):
    return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(a0, a1, n)]


def _circle(cx, cy, r, n=18):
    return _arc(cx, cy, r, r, 0, 2 * math.pi * (n - 1) / n, n)


def _door():
    return [('p', [(-0.55, 1), (-0.55, -0.2)] + _arc(0, -0.2, 0.55, 0.75, math.pi, 2 * math.pi, 12)[1:-1] + [(0.55, -0.2), (0.55, 1)]),
            ('l', [(-0.85, 1), (0.85, 1)])]


def _portal():
    sp = [(0.05 + 0.42 * t * math.cos(t * 5.2), 0.2 + 0.5 * t * math.sin(t * 5.2)) for t in np.linspace(0.05, 1, 22)]
    return _door()[:1] + [('xl', sp), ('l', [(-0.85, 1), (0.85, 1)])]


def _flame():
    out = [(0, -1), (0.35, -0.45), (0.6, 0.1), (0.5, 0.6), (0.15, 0.9), (-0.25, 0.88), (-0.55, 0.55), (-0.55, 0.05), (-0.3, -0.25), (-0.2, 0.05)]
    return [('p', out), ('xl', [(0.05, 0.75), (-0.2, 0.45), (0.05, 0.05), (0.15, 0.45)])]


def _cocoon():
    body = _arc(0, 0.15, 0.42, 0.8, 0, 2 * math.pi * 17 / 18, 18)
    wraps = [('xl', [(-0.38, -0.25 + k * 0.32), (0.38, -0.05 + k * 0.32)]) for k in range(4)]
    return [('l', [(0, -0.65), (0.05, -1.05)]), ('p', body)] + wraps


def _spider():
    parts = [('p', _arc(0, 0.25, 0.32, 0.4, 0, 2 * math.pi * 13 / 14, 14)), ('d', (0, -0.3), 0.2)]
    for s in (-1, 1):
        for k, (a, b) in enumerate([(-0.55, -0.95), (-0.2, -0.55), (0.15, 0.05), (0.4, 0.6)]):
            parts.append(('l', [(s * 0.15, a * 0.4), (s * 0.6, b - 0.1), (s * 0.95, b + 0.35)]))
    return parts


def _tree():
    can = [(0.75 * math.cos(a) * (1 + 0.13 * math.sin(a * 7)), -0.35 + 0.6 * math.sin(a) * (1 + 0.13 * math.sin(a * 7))) for a in np.linspace(0, 2 * math.pi, 26)[:-1]]
    return [('p', can), ('l', [(-0.12, 0.2), (-0.15, 1)]), ('l', [(0.12, 0.2), (0.15, 1)]),
            ('l', [(-0.15, 0.95), (-0.45, 1.05)]), ('l', [(0.15, 0.95), (0.45, 1.05)])]


def _fruit():
    return [('p', _circle(0, 0.2, 0.62, 18)), ('l', [(0, -0.4), (0.08, -0.85)]),
            ('p', [(0.08, -0.7), (0.4, -0.95), (0.62, -0.8), (0.3, -0.62)])]


def _crystal():
    return [('p', [(-0.15, 1), (-0.35, -0.2), (-0.1, -1), (0.15, -0.2), (0.1, 1)]),
            ('p', [(0.15, 1), (0.35, 0.0), (0.7, -0.5), (0.65, 0.2), (0.4, 1)]),
            ('p', [(-0.2, 1), (-0.5, 0.1), (-0.8, -0.2), (-0.7, 0.5), (-0.45, 1)])]


def _eye():
    up = _arc(0, 0.45, 0.95, 0.85, math.pi * 1.15, math.pi * 1.85, 10)
    lo = _arc(0, -0.45, 0.95, 0.85, math.pi * 0.15, math.pi * 0.85, 10)
    return [('p', up + lo), ('xo', (0, 0), 0.4), ('d', (0, 0), 0.26)]


def _key():
    return [('p', _circle(-0.55, 0, 0.35, 14)), ('l', [(-0.2, 0), (0.95, 0)]),
            ('l', [(0.55, 0), (0.55, 0.35)]), ('l', [(0.8, 0), (0.8, 0.35)])]


def _chest():
    return [('p', [(-0.85, -0.1), (0.85, -0.1), (0.85, 0.75), (-0.85, 0.75)]),
            ('p', [(-0.85, -0.1)] + _arc(0, -0.1, 0.85, 0.55, math.pi, 2 * math.pi, 12)[1:-1] + [(0.85, -0.1)]),
            ('xl', [(-0.85, -0.1), (0.85, -0.1)]), ('xd', (0, 0.2), 0.12)]


def _coins():
    return [('p', _arc(0, 0.45, 0.75, 0.28, 0, 2 * math.pi * 15 / 16, 16)), ('l', [(-0.75, 0.45), (-0.75, 0.6)]),
            ('l', [(0.75, 0.45), (0.75, 0.6)]), ('p', _arc(0.05, -0.1, 0.7, 0.26, 0, 2 * math.pi * 15 / 16, 16)),
            ('p', _arc(-0.05, -0.6, 0.65, 0.24, 0, 2 * math.pi * 15 / 16, 16))]


def _bell():
    return [('p', [(-0.8, 0.6), (-0.55, 0.35), (-0.45, -0.4)] + _arc(0, -0.4, 0.45, 0.5, math.pi, 2 * math.pi, 10)[1:-1] + [(0.45, -0.4), (0.55, 0.35), (0.8, 0.6)]),
            ('d', (0, 0.8), 0.15), ('l', [(0, -0.9), (0, -1.05)])]


def _lever():
    return [('l', [(-0.8, 0.8), (0.8, 0.8)]), ('p', [(-0.3, 0.8), (-0.3, 0.55), (0.3, 0.55), (0.3, 0.8)]),
            ('l', [(0, 0.6), (0.55, -0.6)]), ('d', (0.6, -0.72), 0.16)]


def _guard():
    return [('d', (0, -0.55), 0.3), ('p', [(-0.6, 1)] + _arc(0, 0.25, 0.6, 0.55, math.pi, 2 * math.pi, 10)[1:-1] + [(0.6, 1)]),
            ('l', [(0.82, 1), (0.82, -1.0)]), ('l', [(0.7, -0.75), (0.82, -1.05), (0.94, -0.75)])]


def _book():
    return [('p', [(0, -0.45), (-0.9, -0.7), (-0.9, 0.55), (0, 0.8)]), ('p', [(0, -0.45), (0.9, -0.7), (0.9, 0.55), (0, 0.8)]),
            ('xl', [(0, -0.45), (0, 0.8)]), ('xl', [(-0.7, -0.35), (-0.15, -0.2)]), ('xl', [(-0.7, -0.05), (-0.15, 0.1)]),
            ('xl', [(0.15, -0.2), (0.7, -0.35)])]


def _gate():
    return [('o', [(-0.8, 1), (-0.8, -0.3)] + _arc(0, -0.3, 0.8, 0.7, math.pi, 2 * math.pi, 12)[1:-1] + [(0.8, -0.3), (0.8, 1)])] + \
           [('l', [(x, -0.9 + abs(x) * 0.55), (x, 1)]) for x in (-0.4, 0, 0.4)] + [('l', [(-0.8, 0.3), (0.8, 0.3)])]


def _well():
    return [('p', [(-0.7, -0.1), (0.7, -0.1), (0.7, 0.85), (-0.7, 0.85)]), ('l', [(-0.55, -0.1), (-0.55, -0.9)]),
            ('l', [(0.55, -0.1), (0.55, -0.9)]), ('l', [(-0.75, -0.9), (0.75, -0.9)]), ('l', [(0, -0.9), (0, -0.4)]),
            ('xl', [(-0.7, 0.35), (0.7, 0.35)])]


def _altar():
    return [('p', [(-0.9, -0.1), (0.9, -0.1), (0.9, 0.15), (-0.9, 0.15)]), ('l', [(-0.6, 0.15), (-0.6, 0.95)]),
            ('l', [(0.6, 0.15), (0.6, 0.95)]), ('l', [(-0.4, -0.1), (-0.4, -0.6)]), ('l', [(0.4, -0.1), (0.4, -0.6)]),
            ('d', (-0.4, -0.75), 0.1), ('d', (0.4, -0.75), 0.1)]


def _lava():
    return [('l', [(x, y + 0.12 * math.sin(x * 9)) for x in np.linspace(-0.9, 0.9, 14)]) for y in (-0.45, 0.05, 0.55)]


def _skull():
    dome = _arc(0, -0.15, 0.75, 0.7, math.pi * 0.85, math.pi * 2.15, 16)
    return [('p', dome + [(0.5, 0.45), (0.45, 0.85), (-0.45, 0.85), (-0.5, 0.45)]), ('xd', (-0.3, 0.05), 0.17), ('xd', (0.3, 0.05), 0.17),
            ('xl', [(-0.15, 0.85), (-0.15, 0.6)]), ('xl', [(0.15, 0.85), (0.15, 0.6)])]


def _beast():
    """A burrick: a heavy lizard side on, tail down, short legs."""
    body = [(-0.95, 0.15), (-0.7, -0.05), (-0.35, -0.3), (0.1, -0.38), (0.45, -0.3), (0.62, -0.5), (0.95, -0.42), (0.98, -0.25),
            (0.7, -0.12), (0.55, 0.12), (0.3, 0.2), (-0.2, 0.22), (-0.6, 0.25)]
    legs = [('l', [(-0.3, 0.2), (-0.38, 0.62), (-0.2, 0.62)]), ('l', [(0.3, 0.18), (0.25, 0.62), (0.42, 0.62)])]
    return [('p', body)] + legs + [('xd', (0.78, -0.36), 0.06)]


def _tent():
    return [('p', [(-1.0, 0.75), (0, -0.85), (1.0, 0.75)]), ('xl', [(0, -0.85), (0, 0.75)]),
            ('l', [(-1.15, 0.75), (1.15, 0.75)]), ('l', [(0, -0.85), (0.2, -1.1)])]


SHAPES = dict(beast=_beast, tent=_tent, door=_door, portal=_portal, flame=_flame, cocoon=_cocoon, spider=_spider, tree=_tree, fruit=_fruit,
              crystal=_crystal, eye=_eye, key=_key, chest=_chest, coins=_coins, bell=_bell, lever=_lever, guard=_guard,
              book=_book, gate=_gate, well=_well, altar=_altar, lava=_lava, skull=_skull)


STYLES = ('sketch', 'stamp', 'symbol', 'hatch', 'seal', 'shield', 'boxed', 'wash', 'double', 'shaded')
WAX = (150, 32, 26)


# each style draws from its own family of pictures (icon_families.py), so two hands never share a drawing
FAMILY = dict(sketch='A', stamp='C', symbol='D', hatch='B', seal='C', shield='B', boxed='D', wash='B', double='C', shaded='A')


def shape(kind, family='A'):
    import icon_families as IF
    if family == 'A': return SHAPES[kind]()
    if family == 'D' and kind in IF.D: return IF.D[kind]()
    fam = IF.B if family == 'B' else IF.C
    return fam[kind]() if kind in fam else SHAPES[kind]()


def icon(pen, kind, c, size, col, style='sketch', seed=0, width=None, tint=(150, 120, 70), family=None):
    """Draw icon kind at page px c, about 2*size across, into the pen's writing layer. Styles beyond the
    first three: hatch (woodcut: filled with ruled lines), seal (pressed into a blob of red wax), shield
    (in a heraldic shield), boxed (in a printed double-ruled square), wash (a watercolour tint behind a
    sketch; tint = its colour), double (engraved: every line hollow), shaded (a pencil sketch with its
    right side hatched in shadow)."""
    cx, cy = c
    parts = shape(kind, family or FAMILY[style])
    w = width or max(2.0, size / 9)
    neat = lambda sz=size: _draw(pen, parts, cx, cy, sz, col, 'neat', seed, w)
    if style in ('sketch', 'stamp'):
        _draw(pen, parts, cx, cy, size, col, style, seed, w)
    elif style == 'symbol':                   # a ring round a smaller, neater drawing
        pen.n.stroke(_P(_circle(0, 0, 1.25, 32), cx, cy, size), w * 0.8, col, amp=0.15, seed=seed, closed=True, taper=False)
        neat(size * 0.72)
    elif style == 'shield':
        sh = [(-1.0, -1.1), (1.0, -1.1), (1.0, 0.1)] + _arc(0, 0.1, 1.0, 1.25, 0, math.pi / 2, 8)[1:] + _arc(0, 0.1, 1.0, 1.25, math.pi / 2, math.pi, 8)[1:]
        pen.n.stroke(_P(sh, cx, cy, size * 1.1), w * 0.9, col, amp=0.1, seed=seed, closed=True, taper=False)
        _draw(pen, parts, cx, cy - size * 0.1, size * 0.62, col, 'neat', seed, w * 0.8)
    elif style == 'boxed':
        for k, (rr, ww) in enumerate(((1.3, w * 1.1), (1.15, w * 0.5))):
            q = [(-rr, -rr), (rr, -rr), (rr, rr), (-rr, rr)]
            pen.n.stroke(_P(q, cx, cy, size), ww, col, amp=0.0, seed=seed + k, closed=True, taper=False)
        neat(size * 0.75)
    elif style == 'seal':                     # a blob of wax, the drawing pressed into it a shade lighter
        rnd = random.Random(seed)
        blob = [(1.35 * (1 + 0.07 * math.sin(a * 5 + rnd.random() * 6)) * math.cos(a), 1.35 * (1 + 0.07 * math.sin(a * 5 + rnd.random() * 6)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)[:-1]]
        dark = tuple(int(v * 0.7) for v in WAX)
        pen.n.d.polygon([(x * pen.n.ss, y * pen.n.ss) for x, y in _P(blob, cx + size * 0.06, cy + size * 0.08, size)], fill=dark + (255,))
        pen.n.d.polygon([(x * pen.n.ss, y * pen.n.ss) for x, y in _P(blob, cx, cy, size)], fill=WAX + (255,))
        pen.n.stroke(_P(_circle(0, 0, 1.08, 30), cx, cy, size), w * 0.6, dark, amp=0.05, seed=seed, closed=True, taper=False)
        _draw(pen, parts, cx, cy, size * 0.68, tuple(min(255, int(v * 1.45 + 20)) for v in WAX), 'stamp', seed, w * 0.8, cut=dark)
    elif style == 'hatch':                    # woodcut: the shapes filled with close ruled lines
        _fill(pen, parts, cx, cy, size, col, spacing=size / 6, angle=-45)
        neat()
    elif style == 'shaded':
        _draw(pen, parts, cx, cy, size, col, 'sketch', seed, w * 0.8)
        _fill(pen, parts, cx, cy, size, col, spacing=size / 7, angle=45, half=True, alpha=170)
    elif style == 'wash':
        _wash(pen, parts, cx, cy, size, tint, seed)
        _draw(pen, parts, cx, cy, size, col, 'sketch', seed, w * 0.8)
    elif style == 'double':
        _draw(pen, parts, cx, cy, size, col, 'neat', seed, w * 2.4)
        _draw(pen, parts, cx, cy, size, (0, 0, 0), 'cutline', seed, w * 0.9)
    else:
        raise ValueError(style)


def _draw(pen, parts, cx, cy, size, col, mode, seed, w, cut=None):
    """mode: sketch, stamp, neat, or cutline (every line cut back out of the layer, for 'double')."""
    r = random.Random(seed)
    d, ss = pen.n.d, pen.n.ss
    CUT = cut + (255,) if cut else (0, 0, 0, 0)         # cutting out of the writing layer leaves bare paper
    for p in parts:
        t = p[0]
        if t in ('d', 'xd', 'xo'):
            if mode == 'cutline' or (t == 'xo' and mode != 'stamp'): continue
            (x, y), rr = p[1], p[2] * size
            x, y = cx + x * size, cy + y * size
            d.ellipse([(x - rr) * ss, (y - rr) * ss, (x + rr) * ss, (y + rr) * ss], fill=CUT if (mode == 'stamp' and t != 'd') else col + (255,))
            continue
        pts = _P(p[1], cx, cy, size)
        closed = t in ('p', 'o')
        if mode == 'cutline':
            seq = pts + pts[:1] if closed else pts
            d.line([(x * ss, y * ss) for x, y in seq], fill=(0, 0, 0, 0), width=max(1, int(w * ss)), joint='curve')
            continue
        if t == 'xl' and mode == 'stamp':
            d.line([(x * ss, y * ss) for x, y in pts], fill=CUT, width=int(w * 1.1 * ss), joint='curve')
            continue
        if mode == 'stamp' and t == 'p':
            d.polygon([(x * ss, y * ss) for x, y in pts], fill=col + (255,))
            continue
        if mode == 'sketch':                  # freehand: a little off, ends running past
            j = size * 0.04
            pts = [(x + r.uniform(-j, j), y + r.uniform(-j, j)) for x, y in pts]
            pen.n.stroke(pts, w, col, amp=0.5, seed=seed + len(pts), closed=closed)
        else:
            pen.n.stroke(pts, w * (1.3 if mode == 'stamp' else 0.8), col, amp=0.1, seed=seed, closed=closed, taper=False)


def _shape_mask(parts, cx, cy, size, ss):
    """The icon's filled shapes as an L image over its own box (box = page px left, top)."""
    from PIL import Image, ImageDraw
    R = size * 1.6
    box = (cx - R, cy - R)
    m = Image.new('L', (int(2 * R * ss), int(2 * R * ss)), 0); dm = ImageDraw.Draw(m)
    for p in parts:
        if p[0] == 'p':
            dm.polygon([((x - box[0]) * ss, (y - box[1]) * ss) for x, y in _P(p[1], cx, cy, size)], fill=255)
    return m, box


def _fill(pen, parts, cx, cy, size, col, spacing, angle, half=False, alpha=255):
    from PIL import Image, ImageDraw, ImageChops
    ss = pen.n.ss
    m, box = _shape_mask(parts, cx, cy, size, ss)
    L = Image.new('L', m.size, 0); dl = ImageDraw.Draw(L); n = m.size[0]
    st = max(3, int(spacing * ss)); sgn = 1 if angle > 0 else -1
    for k in range(-n, 2 * n, st):
        dl.line([(k, 0), (k + sgn * n, n)], fill=alpha, width=max(1, int(ss * 1.2)))
    if half: ImageDraw.Draw(m).rectangle([0, 0, int((cx - box[0]) * ss), n], fill=0)
    L = ImageChops.multiply(L, m)
    pen.n.layer.paste(Image.new('RGBA', m.size, col + (255,)), (int(box[0] * ss), int(box[1] * ss)), L)


def _wash(pen, parts, cx, cy, size, tint, seed):
    from PIL import Image, ImageFilter
    ss = pen.n.ss
    m, box = _shape_mask(parts, cx + size * 0.08, cy + size * 0.06, size * 1.08, ss)
    m = m.filter(ImageFilter.MaxFilter(int(size * 0.25) * 2 + 1)).filter(ImageFilter.GaussianBlur(size * 0.18 * ss))
    a = np.asarray(m).astype(np.float32) * 0.5
    rng = np.random.default_rng(seed)
    a *= 0.75 + 0.5 * rng.random((1, 1))                  # each wash a little stronger or weaker
    lay = np.zeros(a.shape + (4,), np.uint8); lay[..., :3] = tint; lay[..., 3] = a.clip(0, 255).astype(np.uint8)
    x0, y0 = int(box[0] * ss), int(box[1] * ss)
    sub = pen.n.layer.crop((x0, y0, x0 + a.shape[1], y0 + a.shape[0]))
    pen.n.layer.paste(Image.alpha_composite(Image.fromarray(lay), sub), (x0, y0))
    from PIL import ImageDraw
    pen.n.d = ImageDraw.Draw(pen.n.layer)


def _P(pts, cx, cy, s):
    return [(cx + x * s, cy + y * s) for x, y in pts]
