"""Helpers for map pages 1-4 (worker A, third pass, 2026-12-16): bespoke landmark drawings in the
icons.py part language, pictures from the shots put on the page, and wear done to the finished page
(eraser rub, tea ring, fold crease, a glued scrap, a pinned clipping with a corner torn off)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import kit as S, icons as I, shotart as SA, inkmap as K
import frag as G

W, H = G.W, G.H


# ---------------------------------------------------------------------------- pictures
def entry(n):
    return next(e for e in SA.index() if e['n'] == n)


def shot(n, style, size, ink, **kw):
    return SA.shot_image(SA.path_of(entry(n)), style, size, ink=ink, **kw)


def put(pen, art, c, angle=0):
    """An RGBA picture (page px) into the writing layer, centred on c, turned by angle degrees."""
    if angle: art = art.rotate(angle, resample=Image.BICUBIC, expand=True)
    ss = pen.n.ss
    a = art.resize((art.width * ss, art.height * ss), Image.LANCZOS)
    pen.n.layer.alpha_composite(a, (int(c[0] * ss - a.width / 2), int(c[1] * ss - a.height / 2)))


def landmark(n, center, radius, only, eye, size, style, col, fov=45, look=None, walls=False, box=None, tint=(150, 120, 70)):
    """A landmark icon drawn from the thing's own model in the level (vignette.icon_image)."""
    import vignette as V
    sc = V.Scene(n, center, radius, walls=walls, only=only, box=box)
    if box is not None: sc = V.subject(sc)
    iv = sc.view(eye, look or center, fov=fov, size=(260, 260))
    return V.icon_image(iv, style, size, col, tint=tint)


def sketch_frame(pen, box, col, seed=0, width=2.2, over=10):
    """A box ruled by hand: each side drawn once, a little crooked, running past the corners."""
    r = random.Random(seed)
    x0, y0, x1, y1 = box
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.linalg.norm(b - a)
        p0 = a - u * r.uniform(2, over) + r.uniform(-2, 2); p1 = b + u * r.uniform(2, over) + r.uniform(-2, 2)
        pen.n.stroke([tuple(p0), tuple(p1)], width, col, amp=0.6, seed=seed + int(a[0]), closed=False)


# ---------------------------------------------------------------------------- bespoke drawings
def _circ(cx, cy, rx, ry=None, n=22, a0=0.0, a1=2 * math.pi):
    ry = rx if ry is None else ry
    return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(a0, a1, n)]


def SHAPE(kind):
    """Bespoke drawings, unit space (-1..1, y down)."""
    if kind == 'target':          # a straw butt on a three-legged stand, rings painted on
        return [('o', _circ(0, -0.25, 0.62, n=26)), ('o', _circ(0, -0.25, 0.4, n=22)), ('d', (0, -0.25), 0.14),
                ('l', [(-0.3, 0.3), (-0.6, 1.0)]), ('l', [(0.3, 0.3), (0.6, 1.0)]), ('l', [(0, 0.38), (0.05, 0.9)])]
    if kind == 'tree':            # a round-headed little tree, scribbled crown
        crown = [(0.62 * math.cos(a) * (1 + 0.16 * math.sin(a * 6)), -0.3 + 0.58 * math.sin(a) * (1 + 0.16 * math.sin(a * 6))) for a in np.linspace(0, 2 * math.pi, 30)]
        return [('l', crown), ('l', [(-0.05, 0.25), (-0.08, 1.0)]), ('l', [(0.08, 0.25), (0.1, 1.0)]),
                ('l', [(-0.3, -0.35), (0.1, -0.55), (0.35, -0.2)])]
    if kind == 'portcullis':      # a gate of bars with spikes at the foot
        out = [('o', [(-0.8, -0.9), (0.8, -0.9), (0.8, 0.7), (-0.8, 0.7)])]
        for x in (-0.48, -0.16, 0.16, 0.48):
            out.append(('l', [(x, -0.9), (x, 0.95)]))
        for y in (-0.35, 0.2):
            out.append(('l', [(-0.8, y), (0.8, y)]))
        return out
    if kind == 'bunk':            # a two-high bunk seen from the end
        return [('l', [(-0.7, 1.0), (-0.7, -0.9)]), ('l', [(0.7, 1.0), (0.7, -0.9)]),
                ('o', [(-0.7, -0.35), (0.7, -0.35), (0.7, -0.15), (-0.7, -0.15)]),
                ('o', [(-0.7, 0.5), (0.7, 0.5), (0.7, 0.7), (-0.7, 0.7)])]
    if kind == 'banner':          # a long banner on a pole, a hammer on it
        cloth = [(-0.5, -0.8), (0.5, -0.8), (0.5, 0.75), (0, 0.45), (-0.5, 0.75)]
        return [('l', [(-0.75, -0.85), (0.75, -0.85)]), ('o', cloth),
                ('l', [(0, -0.5), (0, 0.3)]), ('p', [(-0.28, -0.6), (0.28, -0.6), (0.28, -0.38), (-0.28, -0.38)])]
    if kind == 'table':           # a long table and its benches, from above
        return [('o', [(-0.9, -0.3), (0.9, -0.3), (0.9, 0.3), (-0.9, 0.3)]),
                ('l', [(-0.8, -0.6), (0.8, -0.6)]), ('l', [(-0.8, 0.6), (0.8, 0.6)])]
    if kind == 'hammer':          # the Builder's hammer, standing on the altar
        return [('p', [(-0.6, -0.85), (0.6, -0.85), (0.6, -0.35), (-0.6, -0.35)]), ('l', [(0, -0.35), (0, 0.65)]),
                ('l', [(-0.75, 0.65), (0.75, 0.65)]), ('l', [(-0.6, 0.65), (-0.6, 0.95), (0.6, 0.95), (0.6, 0.65)])]
    if kind == 'keyboard':        # a board on the wall with a key hung on a peg
        return [('o', [(-0.75, -0.9), (0.75, -0.9), (0.75, 0.9), (-0.75, 0.9)]),
                ('o', _circ(0, -0.42, 0.2, n=14)), ('l', [(0, -0.22), (0, 0.6)]), ('l', [(0, 0.38), (0.25, 0.38)]),
                ('l', [(0, 0.55), (0.2, 0.55)]), ('d', (0, -0.72), 0.06)]
    if kind == 'barrels':         # three barrels, ends showing
        out = []
        for cx, cy in ((-0.5, 0.3), (0.5, 0.3), (0, -0.45)):
            out += [('o', _circ(cx, cy, 0.42, n=18)), ('o', _circ(cx, cy, 0.15, n=10))]
        return out
    if kind == 'arrows':          # a bundle of arrows, flame at the heads
        out = []
        for k in (-1, 0, 1):
            out.append(('l', [(-0.9, 0.55 + k * 0.12), (0.55, -0.35 + k * 0.12)]))
            out.append(('l', [(-0.9, 0.55 + k * 0.12), (-0.75, 0.68 + k * 0.12)]))
        out.append(('o', [(0.55, -0.55), (0.75, -0.95), (0.85, -0.5), (1.0, -0.6), (0.9, -0.2), (0.6, -0.15)]))
        return out
    if kind == 'burrick':         # a burrick's skull in profile: domed crest, deep eye, long jaw hanging open, teeth
        skull = [(-1.0, -0.05), (-0.85, -0.45), (-0.45, -0.72), (0.0, -0.62), (0.45, -0.42), (0.9, -0.2), (1.0, 0.0),
                 (0.55, 0.05), (0.0, 0.08), (-0.55, 0.15), (-1.0, -0.05)]
        jaw = [(-0.75, 0.2), (-0.3, 0.55), (0.35, 0.62), (0.85, 0.48), (0.9, 0.38), (0.3, 0.38), (-0.35, 0.3)]
        out = [('o', skull), ('o', jaw), ('d', (-0.42, -0.25), 0.16), ('d', (0.78, -0.12), 0.05),
               ('l', [(-0.55, -0.62), (-0.35, -0.95), (-0.15, -0.66)]), ('l', [(0.05, -0.62), (0.25, -0.88), (0.38, -0.46)])]
        for x in np.linspace(-0.1, 0.8, 5):
            out.append(('l', [(x, 0.07), (x + 0.07, 0.22)]))
            out.append(('l', [(x - 0.05, 0.4), (x + 0.02, 0.27)]))
        return out
    raise ValueError(kind)


def draw(pen, kind, c, size, col, seed=0, width=None, mode='sketch'):
    """A bespoke drawing at c, about 2*size across, in the pen's own line (mode sketch or neat)."""
    I._draw(pen, SHAPE(kind), c[0], c[1], size, col, mode, seed, width or max(2.0, size / 9))


# ---------------------------------------------------------------------------- wear on the finished page
def _arr(img):
    return np.asarray(img.convert('RGB')).astype(np.float32) / 255


def _img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def eraser(img, paper, box, seed=0, strength=0.88, grey_amt=0.25):
    """A patch rubbed with a crumb of bread: the drawing lifted most of the way back to the paper, a grey
    smear of graphite left behind, the rubbing's edge ragged."""
    f = _arr(img); p = np.clip(paper, 0, 1).astype(np.float32)
    m = np.zeros((H, W), np.float32)
    x0, y0, x1, y1 = [int(v) for v in box]
    cv2.ellipse(m, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), -8, 0, 360, 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 14) * (0.7 + 0.5 * K.noise(H, W, 30, seed))
    m = np.clip(m * 1.4, 0, 1)
    k = np.zeros((41, 41), np.float32); cv2.line(k, (0, 28), (40, 12), 1, 3); k /= k.sum()
    smear = cv2.filter2D(f, -1, k)
    grey = np.array([0.6, 0.6, 0.62])
    out = f * (1 - m[..., None] * strength) + (p * (0.87 - grey_amt) + smear * 0.13 + grey * grey_amt) * m[..., None] * strength
    return _img(out)


def ring_stain(img, c, r, seed=0, col=(0.48, 0.33, 0.18), alpha=0.5, gap=None):
    """A ring left by a wet cup: a dark tide line, a faint tint inside; gap = (a0, a1) radians left open."""
    f = _arr(img)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ang = np.arctan2(yy - c[1], xx - c[0])
    wob = r * (1 + 0.025 * np.sin(ang * 3 + seed) + 0.015 * np.sin(ang * 7 + seed * 2))
    d = np.hypot(xx - c[0], yy - c[1]) - wob
    rim = np.exp(-(d / 3.2) ** 2) * (0.6 + 0.5 * K.noise(H, W, 20, seed))
    inside = np.clip(-d / 25, 0, 1) * 0.12 * (0.6 + 0.6 * K.noise(H, W, 60, seed + 1))
    a = np.clip(rim + inside, 0, 1)
    if gap is not None:
        a0, a1 = gap
        g = ((ang - a0) % (2 * math.pi)) < ((a1 - a0) % (2 * math.pi))
        a = a * np.where(g, 0.15, 1.0)
    a = (a * alpha)[..., None]
    return _img(f * (1 - a) + f * np.array(col) * a * 1.2)


def crease(img, p0, p1, strength=0.09, width=7):
    """A fold through the page: a soft shadow along the line and a light ridge beside it."""
    f = _arr(img)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a, b = np.array(p0, float), np.array(p1, float); t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]])
    d = (xx - a[0]) * n[0] + (yy - a[1]) * n[1]
    shade = 1 - strength * np.exp(-(d / width) ** 2) + strength * 0.45 * np.exp(-((d - width * 1.6) / (width * 0.7)) ** 2)
    return _img(f * shade[..., None])


def scrap_sheet(size, base, seed=0, torn_edges=True, fibres=True):
    """A small piece of paper (RGBA, size w x h + a margin): base colour, a little grain, torn or cut edges."""
    w, h = size
    rng = np.random.default_rng(seed)
    M = 24
    a = np.ones((h + 2 * M, w + 2 * M, 3), np.float32) * (np.array(base, np.float32) / 255)
    a *= (0.95 + 0.08 * K.noise(h + 2 * M, w + 2 * M, 80, seed))[..., None]
    a += (rng.random((h + 2 * M, w + 2 * M, 1)).astype(np.float32) - 0.5) * 0.04
    if fibres:
        fib = np.zeros(a.shape[:2], np.uint8)
        for _ in range(int(w * h / 600)):
            x, y = rng.integers(0, w + 2 * M), rng.integers(0, h + 2 * M); an = rng.uniform(0, math.pi); L = rng.uniform(6, 22)
            cv2.line(fib, (int(x), int(y)), (int(x + L * math.cos(an)), int(y + L * math.sin(an))), int(rng.integers(30, 80)), 1, cv2.LINE_AA)
        a *= (1 - fib.astype(np.float32)[..., None] / 255 * 0.2)
    m = np.zeros(a.shape[:2], np.uint8)
    if torn_edges:
        pts = []
        for (x0, y0), (x1, y1) in (((M, M), (M + w, M)), ((M + w, M), (M + w, M + h)), ((M + w, M + h), (M, M + h)), ((M, M + h), (M, M))):
            L = math.hypot(x1 - x0, y1 - y0); k = int(L / 5)
            nx, ny = -(y1 - y0) / L, (x1 - x0) / L
            slow = np.interp(np.linspace(0, 8, k), np.arange(9), rng.normal(0, 1, 9)) * 7
            for j in range(k):
                t = j / k; o = slow[j] + rng.normal(0, 1.6)
                pts.append((x0 + (x1 - x0) * t + nx * o, y0 + (y1 - y0) * t + ny * o))
        cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    else:
        m[M:M + h, M:M + w] = 255
    alpha = cv2.GaussianBlur(m, (0, 0), 0.8)
    out = np.dstack([(np.clip(a, 0, 1) * 255).astype(np.uint8), alpha])
    return Image.fromarray(out, 'RGBA'), M


def glue(img, sheet, c, angle=0, shadow=(10, 12), dark=0.45, blur=7):
    """Lay a piece of paper (RGBA) on the page at centre c, turned by angle, with its shadow."""
    sh = sheet.rotate(angle, resample=Image.BICUBIC, expand=True)
    base = img.convert('RGBA')
    sa = np.asarray(sh)[..., 3].astype(np.float32) / 255
    shad = Image.fromarray((cv2.GaussianBlur(sa, (0, 0), blur) * 255 * dark).astype(np.uint8))
    blk = Image.new('RGBA', sh.size, (0, 0, 0, 255)); blk.putalpha(shad)
    x, y = int(c[0] - sh.width / 2), int(c[1] - sh.height / 2)
    base.alpha_composite(blk, (x + shadow[0], y + shadow[1]))
    base.alpha_composite(sh, (x, y))
    return base.convert('RGB')


def tear_corner(sheet, corner, size, seed=0):
    """Tear a corner off a piece of paper (RGBA): corner in 'tl','tr','bl','br', size px along each edge."""
    a = np.asarray(sheet).copy()
    h, w = a.shape[:2]
    rng = np.random.default_rng(seed)
    cx = w if corner[1] == 'r' else 0; cy = h if corner[0] == 'b' else 0
    sx = -1 if corner[1] == 'r' else 1; sy = -1 if corner[0] == 'b' else 1
    pts = [(cx, cy)]
    for k in range(31):
        t = k / 30; j = rng.normal(0, 3) + 6 * math.sin(t * 9 + seed)
        pts.append((cx + sx * (size * t + j * 0.5), cy + sy * (size * (1 - t) + j * 0.5)))
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    edge = cv2.dilate(m, np.ones((5, 5), np.uint8)) - m           # a pale fibrous edge where it tore
    a[..., 3] = np.where(m > 0, 0, a[..., 3])
    a[..., :3] = np.where(edge[..., None] > 0, np.minimum(255, a[..., :3].astype(np.int32) + 28), a[..., :3]).astype(np.uint8)
    return Image.fromarray(a, 'RGBA')


def pin(img, c, col=(150, 40, 30)):
    base = img.convert('RGBA'); S.pin(base, c, col); return base.convert('RGB')


def tape(img, c, w, h, angle, alpha=0.38):
    """A strip of old yellowed tape."""
    t = Image.new('RGBA', (w, h), (222, 205, 150, int(255 * alpha)))
    d = ImageDraw.Draw(t)
    for x in range(0, w, 3): d.line([(x, 0), (x, 1 + (x * 7) % 3)], fill=(0, 0, 0, 0))
    t = t.rotate(angle, resample=Image.BICUBIC, expand=True)
    base = img.convert('RGBA'); base.alpha_composite(t, (int(c[0] - t.width / 2), int(c[1] - t.height / 2)))
    return base.convert('RGB')


def thumb(img, c, col=(0.2, 0.19, 0.18), alpha=0.22, seed=0, size=34, angle=30):
    """A dirty fingerprint: an oval of fine ridges."""
    f = _arr(img)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    u = (xx - c[0]) * ca + (yy - c[1]) * sa; v = -(xx - c[0]) * sa + (yy - c[1]) * ca
    r = np.hypot(u / size, v / (size * 1.35))
    ridges = 0.5 + 0.5 * np.sin(np.hypot(u * 1.1, v * 0.8 + 9) * 0.9 + 6 * K.noise(H, W, 7, seed))
    body = np.clip(1 - r, 0, 1) ** 0.5 * (r < 1)
    a = body * (0.45 + 0.55 * ridges) * (0.5 + 0.7 * K.noise(H, W, 10, seed + 1)) * alpha
    a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 0.8)
    return _img(f * (1 - a[..., None]) + np.array(col) * a[..., None])


def print_text(sheet, xy, s, font, size, col, anchor='mm'):
    d = ImageDraw.Draw(sheet)
    d.text(xy, s, font=ImageFont.truetype(K.FONT[font], int(size)), fill=tuple(col) + (255,), anchor=anchor)
    return sheet


# ---------------------------------------------------------------------------- labels that keep off walls
def label(lay, pen, t, txt, font, size, col, reach=320, shrink=(1.0, 0.82), angles=(0,), jitter=0.0, seed=0,
          lead_w=2.2, dot=True, tight=1.5):
    """Name a place at t: on clear floor right there if the words fit (full size, a little smaller, or
    turned to run along a narrow room); otherwise on the nearest clear paper with a short line to t.
    Returns (cx, cy, w, h)."""
    for f in shrink:
        sz = size * f
        for ang in angles:
            w, h = S.text_size(txt, font, sz)
            if ang: w, h = h, w
            hh = h * tight + 10
            for dx, dy in ((0, 0), (-24, 0), (24, 0), (0, -20), (0, 20), (-40, -20), (40, 20)):
                x, y = t[0] + dx, t[1] + dy
                if lay._cost(x, y, w + 16, hh) == 0:
                    return lay.place((x, y), txt, font, sz, col, angle=ang, search=0, jitter=jitter, seed=seed)
    w, h = S.text_size(txt, font, shrink[0] * size); hh = h * tight + 10
    best, least = None, None
    for r in range(20, reach, 10):
        for k in range(32):
            a = 2 * math.pi * k / 32
            cx, cy = t[0] + (r + w / 2) * math.cos(a), t[1] + (r + hh / 2) * math.sin(a) * 0.8
            c = lay._cost(cx, cy, w + 16, hh)
            if c is None: continue
            if c == 0: best = (cx, cy); break
            if least is None or c < least[0]: least = (c, cx, cy)
        if best: break
    if not best: best = least[1:]
    cx, cy = best
    out = lay.place((cx, cy), txt, font, shrink[0] * size, col, search=0, jitter=jitter, seed=seed)
    ex = min(max(t[0], cx - w / 2 - 4), cx + w / 2 + 4); ey = min(max(t[1], cy - h / 2 - 2), cy + h / 2 + 2)
    if math.hypot(ex - t[0], ey - t[1]) > 12:
        pen.n.stroke([(ex, ey), t], lead_w, col, amp=0.4, seed=int(cx), closed=False)
        if dot: pen.n.d.ellipse([(t[0] - 3.5) * 2, (t[1] - 3.5) * 2, (t[0] + 3.5) * 2, (t[1] + 3.5) * 2], fill=col + (255,))
    return out


def open_spot(mask, box):
    """The point inside box (x0, y0, x1, y1, page px) farthest from any wall of the floor mask."""
    x0, y0, x1, y1 = [int(v) for v in box]
    sub = (mask[y0:y1, x0:x1] > 0).astype(np.uint8)
    dt = cv2.distanceTransform(sub, cv2.DIST_L2, 5)
    yy, xx = np.unravel_index(dt.argmax(), dt.shape)
    return (x0 + xx, y0 + yy)


def stain(img, c, r, col=(0.62, 0.52, 0.3), alpha=0.35, seed=0):
    """A greasy blot (tallow, lamp oil): soft, uneven, darker at its rim."""
    f = _arr(img)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ang = np.arctan2(yy - c[1], xx - c[0])
    rr = r * (1 + 0.18 * np.sin(ang * 3 + seed) + 0.1 * np.sin(ang * 5 + 2 * seed))
    d = np.hypot(xx - c[0], yy - c[1]) / rr
    a = np.clip(1 - d, 0, 1) ** 0.3 * (0.75 + 0.4 * K.noise(H, W, 14, seed)) + np.exp(-((d - 1) / 0.06) ** 2) * 0.5
    a = np.clip(a, 0, 1)[..., None] * alpha
    return _img(f * (1 - a) + f * np.array(col) * a * 1.3)


def write(lay, pen, at, lines, font, size, col, spacing=1.15, align='c'):
    """Lines of writing exactly at at (no searching), blocked in the layout. Returns (cx, cy, w, h)."""
    dims = [S.text_size(l, font, size) for l in lines]
    lh = max(d[1] for d in dims) * spacing + 2
    w = max(d[0] for d in dims); h = lh * len(lines)
    top = at[1] - h / 2 + lh / 2
    for i, (ln, d) in enumerate(zip(lines, dims)):
        x = at[0] if align == 'c' else at[0] - w / 2 + d[0] / 2
        pen.n.text((x, top + i * lh), ln, font, size, col)
    lay.block((at[0] - w / 2 - 4, at[1] - h / 2 - 4, at[0] + w / 2 + 4, at[1] + h / 2 + 4))
    return at[0], at[1], w, h
