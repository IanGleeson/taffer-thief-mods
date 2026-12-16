"""Helpers for worker B's pages (m5, m6, m10, m11), third pass 2026-12-16: an architect's section cut from
the level's own cells, pictures stuck on the sheet with their wear (tape, pins, rings, creases, scorch,
glue), and small drawn landmarks."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import kit as S, floors as F, inkmap as K

W, H = S.W, S.H


# ---------------------------------------------------------------- a section through the level
def section_air(n, axis, at, lo, hi, zlo, zhi, media=(1, 2)):
    """The open space (air or water) of the level cut by a vertical plane (axis 'y': the plane y = at,
    running along x; axis 'x': x = at, running along y), as convex polygons in (u, z) with u the
    position along the cut, limited to lo..hi and zlo..zhi. Returns [(medium, [(u, z)...])]."""
    cells = F.load(n)[0]
    k = 1 if axis == 'y' else 0
    j = 0 if axis == 'y' else 1
    out = []
    for cl in cells:
        if cl['medium'] not in media: continue
        c = cl['center']
        if abs(c[k] - at) > cl['radius'] + 1: continue
        if not (lo - cl['radius'] <= c[j] <= hi + cl['radius']): continue
        if not (zlo - cl['radius'] <= c[2] <= zhi + cl['radius']): continue
        pts = []
        for p in cl['polys']:
            vs = p['verts']
            for a, b in zip(vs, vs[1:] + vs[:1]):
                da, db = a[k] - at, b[k] - at
                if da == 0: pts.append((a[j], a[2]))
                if (da < 0 < db) or (db < 0 < da):
                    t = da / (da - db)
                    pts.append((a[j] + (b[j] - a[j]) * t, a[2] + (b[2] - a[2]) * t))
        if len(pts) < 3: continue
        hull = cv2.convexHull(np.array(pts, np.float32))[:, 0, :]
        if cv2.contourArea(hull) < 0.5: continue
        out.append((cl['medium'], [tuple(q) for q in hull]))
    return out


def section_masks(polys, rect, lo, hi, zlo, zhi, scale=None):
    """Air and water masks on the page for a section drawn in rect (u0, v0, u1, v1), u to the right and
    z up. Returns (air, water, T) with T(u, z) -> page px."""
    u0, v0, u1, v1 = rect
    s = scale or min((u1 - u0) / (hi - lo), (v1 - v0) / (zhi - zlo))
    ox = u0 + ((u1 - u0) - (hi - lo) * s) / 2
    oy = v1 - ((v1 - v0) - (zhi - zlo) * s) / 2
    T = lambda u, z: (ox + (u - lo) * s, oy - (z - zlo) * s)
    air = np.zeros((H, W), np.uint8); wat = np.zeros((H, W), np.uint8)
    for med, poly in polys:
        q = np.array([T(u, z) for u, z in poly], np.float32)
        cv2.fillPoly(air, [np.round(q * 4).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=2)
        if med == 2: cv2.fillPoly(wat, [np.round(q * 4).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=2)
    air = cv2.morphologyEx(air, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    clip = np.zeros((H, W), np.uint8)
    a, b = T(lo, zhi), T(hi, zlo)
    cv2.rectangle(clip, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), 255, -1)
    return cv2.bitwise_and(air, clip), cv2.bitwise_and(wat, clip), T, s


# ---------------------------------------------------------------- pictures on the sheet, with their wear
def _rgba(img):
    return img if img.mode == 'RGBA' else img.convert('RGBA')


def print_card(art, paper_col=(238, 232, 214), border=14, seed=0, edge='cut'):
    """A drawing on its own small card/scrap (opaque), the art inside a margin. edge: cut | torn."""
    art = _rgba(art)
    w, h = art.size[0] + 2 * border, art.size[1] + 2 * border
    rng = np.random.default_rng(seed)
    base = np.ones((h, w, 3), np.float32) * np.array(paper_col, np.float32)
    base *= (0.95 + 0.06 * K.noise(h, w, 60, seed))[..., None]
    card = Image.fromarray(base.clip(0, 255).astype(np.uint8)).convert('RGBA')
    card.alpha_composite(art, (border, border))
    m = np.full((h, w), 255, np.uint8)
    if edge == 'torn':
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
        n = K.noise(h, w, 9, seed + 1) * 7 + K.noise(h, w, 3, seed + 2) * 3
        m = ((d - n) > 0).astype(np.uint8) * 255
    a = np.asarray(card).copy(); a[..., 3] = m
    return Image.fromarray(a)


def tear_corner(card, corner='br', size=0.22, seed=0):
    """Tear a corner off a card (the piece gone)."""
    a = np.asarray(card).copy(); h, w = a.shape[:2]
    r = random.Random(seed)
    sx, sy = int(w * size), int(h * size * 1.2)
    cx = w if 'r' in corner else 0; cy = h if 'b' in corner else 0
    dx = -1 if 'r' in corner else 1; dy = -1 if 'b' in corner else 1
    pts = [(cx, cy)]
    for k in range(25):
        t = k / 24
        pts.append((cx + dx * sx * t + r.uniform(-4, 4), cy + dy * sy * (1 - t) + r.uniform(-4, 4)))
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    a[..., 3] = np.where(m > 0, 0, a[..., 3])
    return Image.fromarray(a)


def ring_stain(card, c=None, r=None, col=(120, 80, 40), strength=0.35, seed=0):
    """A cup ring: a thin uneven brown circle with a faint fill, partly off the card."""
    a = np.asarray(card).astype(np.float32); h, w = a.shape[:2]
    rr = random.Random(seed)
    c = c or (w * rr.uniform(0.55, 0.85), h * rr.uniform(0.2, 0.7)); r = r or min(w, h) * 0.32
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ang = np.arctan2(yy - c[1], xx - c[0])
    d = np.hypot(xx - c[0], yy - c[1]) - r * (1 + 0.03 * np.sin(ang * 3 + seed))
    rim = np.exp(-(d / 2.2) ** 2) * (0.55 + 0.45 * np.cos(ang * 2 + seed) ** 2)
    fill = (d < 0) * 0.18
    s = np.clip((rim + fill) * strength, 0, 0.6)[..., None]
    a[..., :3] = a[..., :3] * (1 - s) + np.array(col, np.float32) * s
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def crease(card, frac=0.5, vertical=True, strength=0.12):
    """A fold through the card: a dark line with a light ridge beside it."""
    a = np.asarray(card).astype(np.float32); h, w = a.shape[:2]
    if vertical:
        x = np.arange(w, dtype=np.float32)[None, :]; f = w * frac
        g = 1 - strength * np.exp(-((x - f) / 3) ** 2) + strength * 0.5 * np.exp(-((x - f - 6) / 4) ** 2)
    else:
        y = np.arange(h, dtype=np.float32)[:, None]; f = h * frac
        g = 1 - strength * np.exp(-((y - f) / 3) ** 2) + strength * 0.5 * np.exp(-((y - f - 6) / 4) ** 2)
    a[..., :3] *= g[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def sun_fade(card, amount=0.35, side='l'):
    """One side bleached by light (the ink paler toward it)."""
    a = np.asarray(card).astype(np.float32); h, w = a.shape[:2]
    t = np.linspace(1, 0, w)[None, :] if side == 'l' else np.linspace(0, 1, w)[None, :]
    if side in ('t', 'b'):
        t = (np.linspace(1, 0, h) if side == 't' else np.linspace(0, 1, h))[:, None]
    lift = (t * amount)[..., None]
    a[..., :3] = a[..., :3] * (1 - lift) + 245 * lift
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def scorch(card, side='r', depth=40, seed=0):
    """A charred edge: brown going black toward one side, the edge itself eaten ragged."""
    a = np.asarray(card).astype(np.float32); h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = {'r': w - 1 - xx, 'l': xx, 't': yy, 'b': h - 1 - yy}[side]
    n = K.noise(h, w, 14, seed) * depth * 0.8 + K.noise(h, w, 4, seed + 1) * depth * 0.25
    e = d - n
    a[..., 3] = np.where(e < 2, 0, a[..., 3])
    t = np.clip(1 - e / depth, 0, 1)
    brown = np.array([110, 70, 30], np.float32); black = np.array([30, 20, 12], np.float32)
    col = brown * (1 - t[..., None] ** 2) + black * t[..., None] ** 2
    k = (t ** 1.3 * 0.9)[..., None]
    a[..., :3] = a[..., :3] * (1 - k) + col * k
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def place_card(pen, card, c, angle=0, shadow=True, layer='n'):
    """Stick a card on the sheet at centre c (page px), turned by angle degrees, with a soft shadow."""
    cv = pen.n if layer == 'n' else pen.c
    ss = cv.ss
    card = card.rotate(angle, resample=Image.BICUBIC, expand=True)
    big = card.resize((card.size[0] * ss, card.size[1] * ss), Image.LANCZOS)
    x, y = int((c[0] - card.size[0] / 2) * ss), int((c[1] - card.size[1] / 2) * ss)
    if shadow:
        a = np.asarray(big)[..., 3].astype(np.float32)
        sh = cv2.GaussianBlur(a, (0, 0), 6 * ss) * 0.35
        L = np.zeros(a.shape + (4,), np.uint8); L[..., 3] = sh.clip(0, 255).astype(np.uint8)
        cv.layer.alpha_composite(Image.fromarray(L), (x + 5 * ss, y + 7 * ss))
    cv.layer.alpha_composite(big, (x, y))
    cv.d = ImageDraw.Draw(cv.layer)
    return card.size


def tape(pen, c, length=110, angle=20, col=(226, 214, 170), alpha=150, seed=0):
    """A strip of old paper tape, a little see-through, with torn ends."""
    r = random.Random(seed)
    w, h = length, 34
    t = np.zeros((h, w, 4), np.uint8)
    t[..., :3] = col
    a = np.full((h, w), alpha, np.float32) * (0.85 + 0.2 * K.noise(h, w, 10, seed))
    for x0 in (0, w):                                 # torn ends
        for y in range(h):
            k = int(abs(r.gauss(0, 3)) + 2 * math.sin(y * 0.9 + seed))
            if x0 == 0: a[y, :max(0, k)] = 0
            else: a[y, w - max(0, k):] = 0
    t[..., 3] = a.clip(0, 255).astype(np.uint8)
    im = Image.fromarray(t).rotate(angle, resample=Image.BICUBIC, expand=True)
    ss = pen.n.ss
    big = im.resize((im.size[0] * ss, im.size[1] * ss), Image.LANCZOS)
    pen.n.layer.alpha_composite(big, (int((c[0] - im.size[0] / 2) * ss), int((c[1] - im.size[1] / 2) * ss)))
    pen.n.d = ImageDraw.Draw(pen.n.layer)


def drawing_pin(pen, c, col=(170, 150, 90)):
    """A brass drawing pin with its shadow."""
    d = pen.n.d; x, y = c
    d.ellipse([(x - 12 + 5) * 2, (y - 12 + 6) * 2, (x + 12 + 5) * 2, (y + 12 + 6) * 2], fill=(0, 0, 0, 80))
    d.ellipse([(x - 12) * 2, (y - 12) * 2, (x + 12) * 2, (y + 12) * 2], fill=col + (255,))
    d.ellipse([(x - 12) * 2, (y - 12) * 2, (x + 12) * 2, (y + 12) * 2], outline=tuple(int(v * 0.6) for v in col) + (255,), width=3)
    d.ellipse([(x - 6) * 2, (y - 7) * 2, (x - 1) * 2, (y - 2) * 2], fill=(255, 245, 210, 200))


def glue_marks(pen, box, col=(200, 180, 120), seed=0):
    """Dried glue showing past a pasted scrap: a faint yellow wash, darker at blobs."""
    x0, y0, x1, y1 = box
    m = np.zeros((H, W), np.uint8)
    r = random.Random(seed)
    for _ in range(6):
        cx, cy = r.uniform(x0, x1), r.choice([y0, y1]) + r.uniform(-6, 6)
        cv2.ellipse(m, (int(cx), int(cy)), (int(r.uniform(14, 30)), int(r.uniform(5, 10))), 0, 0, 360, 255, -1)
    m = cv2.GaussianBlur(m, (0, 0), 3)
    S.fill_mask(pen, m, col, 90, layer='c')


# ---------------------------------------------------------------- plans at one scale, labels in rooms
def panel_at(polys, xy, s, pad=20, rot=0):
    """A Panel at a fixed scale s (px per ft) with its top-left corner at xy."""
    import frag as G
    xs = [v[0] for p in polys for v in p['verts']]; ys = [v[1] for p in polys for v in p['verts']]
    ww, wh = (max(ys) - min(ys), max(xs) - min(xs)) if rot == 0 else (max(xs) - min(xs), max(ys) - min(ys))
    return G.Panel(polys, (xy[0], xy[1], xy[0] + ww * s + 2 * pad + 0.5, xy[1] + wh * s + 2 * pad + 0.5), pad=pad, rot=rot)


def label_room(lay, room, txt, font, size, col, min_scale=0.7, leader=True, reach=220, angle_ok=False, jitter=0.0, seed=0):
    """Write a room's name on its own clear floor (at its widest spot; smaller if need be); if it can't
    fit, on bare paper close beside it with a short leader ending in a dot. Returns (cx, cy)."""
    m = (room > 0).astype(np.uint8)
    if not m.any(): return None
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    cands = []
    d2 = dt.copy()
    for _ in range(6):                                   # a few wide spots, best first
        cy, cx = np.unravel_index(d2.argmax(), d2.shape)
        if d2[cy, cx] <= 1: break
        cands.append((cx, cy)); cv2.circle(d2, (int(cx), int(cy)), int(max(20, dt[cy, cx] * 1.5)), 0, -1)
    sc = 1.0
    while sc >= min_scale - 1e-6:
        sz = size * sc
        w, h = S.text_size(txt, font, sz)
        for cx, cy in cands:
            for dx, dy in ((0, 0), (-12, 0), (12, 0), (0, -10), (0, 10), (-24, 0), (24, 0)):
                x, y = cx + dx, cy + dy
                box = m[int(y - h / 2):int(y + h / 2) + 1, int(x - w / 2):int(x + w / 2) + 1]
                if box.size == 0 or box.mean() < 0.97: continue
                if lay._cost(x, y, w + 8, h + 6) == 0:
                    lay.place((x, y), txt, font, sz, col, search=0, jitter=jitter, seed=seed); return (x, y)
        sc -= 0.1
    if not leader: return None
    # beside it, on bare paper
    t = cands[0]
    w, h = S.text_size(txt, font, size)
    best = None
    for r in range(20, reach, 8):
        for k in range(32):
            a = 2 * math.pi * k / 32
            x, y = t[0] + (r + w / 2) * math.cos(a), t[1] + (r + h / 2) * math.sin(a)
            c = lay._cost(x, y, w + 10, h + 8, outside=True)
            if c is None: continue
            if c == 0: best = (x, y); break
        if best: break
    if not best: return None
    x, y = best
    lay.place((x, y), txt, font, size, col, search=0, jitter=jitter, seed=seed)
    ex = min(max(t[0], x - w / 2 - 6), x + w / 2 + 6); ey = min(max(t[1], y - h / 2 - 4), y + h / 2 + 4)
    lay.pen.n.d.line([(ex * 2, ey * 2), (t[0] * 2, t[1] * 2)], fill=col + (255,), width=3)
    lay.pen.n.d.ellipse([(t[0] - 4) * 2, (t[1] - 4) * 2, (t[0] + 4) * 2, (t[1] + 4) * 2], fill=col + (255,))
    return (x, y)


def poche_band(pen, air, band, col, hatch=8, outline=3, rect=None):
    """An architect's section: solid cut near the open space (within band px of it) hatched, edged by a
    ruled line. open_top: a mask of open air that is just sky (no hatching against it, line only)."""
    solid = cv2.bitwise_not(air)
    near = cv2.dilate(air, np.ones((band, band), np.uint8))
    walls = cv2.bitwise_and(solid, near)
    lay = np.zeros((H, W), np.uint8)
    for k in range(-H, W, hatch):
        cv2.line(lay, (k, 0), (k + H, H), 255, 1, cv2.LINE_AA)
    if rect is not None:                              # the cut ends at the drawing's edge: no hatch past it
        x0, y0, x1, y1 = [int(v) for v in rect]
        keep = np.zeros((H, W), np.uint8); keep[y0:y1, x0:x1] = 255; walls = cv2.bitwise_and(walls, keep)
    a = (np.minimum(lay, walls).astype(np.float32) * 0.9 + walls * 0.2).clip(0, 255)
    big = cv2.resize(a, (W * 2, H * 2))
    L = np.zeros((H * 2, W * 2, 4), np.uint8); L[..., :3] = col; L[..., 3] = big.astype(np.uint8)
    pen.c.layer = Image.alpha_composite(pen.c.layer, Image.fromarray(L)); pen.c.d = ImageDraw.Draw(pen.c.layer)
    def inside(q):
        return rect is None or (rect[0] + 3 < q[0] < rect[2] - 3 and rect[1] + 3 < q[1] < rect[3] - 3)
    for c in K.contours(air, eps=1.2, min_area=30):
        c = list(c) + [c[0]]
        for p0, p1 in zip(c, c[1:]):
            if inside(p0) or inside(p1):
                if not (inside(p0) and inside(p1)) and rect is not None:
                    continue
                pen.c.d.line([(p0[0] * 2, p0[1] * 2), (p1[0] * 2, p1[1] * 2)], fill=col + (255,), width=outline)
    return walls


def cut_line(pen, a, b, letter, col, font='arch', size=30, look=(1, 0)):
    """A section cut marked on a plan: a long-dash-dot line from a to b, heavy ends, arrows at both
    ends showing which way the section looks, the letter by each arrow."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a); u = (b - a) / L
    d = pen.n.d
    pos, pat = 0.0, [(26, True), (8, False), (4, True), (8, False)]
    i = 0
    while pos < L:
        ln, on = pat[i % 4]
        if on:
            p0, p1 = a + u * pos, a + u * min(L, pos + ln)
            d.line([tuple(p0 * 2), tuple(p1 * 2)], fill=col + (255,), width=3)
        pos += ln; i += 1
    lk = np.array(look, float); lk /= np.linalg.norm(lk)
    for p in (a, b):
        d.line([tuple((p) * 2), tuple((p + u * (18 if p is a else -18)) * 2)], fill=col + (255,), width=7)
        tip = p + lk * 30
        d.line([tuple(p * 2), tuple(tip * 2)], fill=col + (255,), width=3)
        nrm = np.array([-lk[1], lk[0]])
        d.polygon([tuple(tip * 2), tuple((tip - lk * 12 + nrm * 6) * 2), tuple((tip - lk * 12 - nrm * 6) * 2)], fill=col + (255,))
        q = p - u * (22 if p is a else -22) + lk * 6
        pen.n.text((q[0], q[1]), letter, font, size, col)


def level_mark(pen, xy, txt, col, font='arch', size=18, left=True):
    """A level datum: a small triangle on the line with its height written beside it."""
    x, y = xy
    d = pen.n.d
    d.polygon([(x * 2, y * 2), ((x - 8) * 2, (y - 12) * 2), ((x + 8) * 2, (y - 12) * 2)], outline=col + (255,), width=3)
    d.line([((x - 8) * 2, (y - 12) * 2), ((x + 8) * 2, (y - 12) * 2)], fill=col + (255,), width=3)
    w, h = S.text_size(txt, font, size)
    pen.n.text((x - 14 - w / 2 if left else x + 14 + w / 2, y - 10), txt, font, size, col)


def room_region(pen, floor, c, door=11, reach=30):
    """The single room around page point c: the floor minus the drawn walls, pinched shut at doorways
    (opened by door px), the piece at (or nearest) c, grown back. Returns a mask (may be empty)."""
    walls = np.asarray(pen.c.layer.resize((W, H)))[..., 3] > 60
    f = ((floor > 0) & ~walls).astype(np.uint8)
    e = cv2.erode(f, np.ones((door, door), np.uint8))
    n, labs = cv2.connectedComponents(e)
    x, y = int(c[0]), int(c[1])
    win = labs[max(0, y - reach):y + reach, max(0, x - reach):x + reach]
    if not win.any(): return np.zeros_like(floor)
    ys, xs = np.nonzero(win)
    d = (xs - min(x, reach)) ** 2 + (ys - min(y, reach)) ** 2
    l = win[ys[d.argmin()], xs[d.argmin()]]
    piece = (labs == l).astype(np.uint8)
    return (cv2.dilate(piece, np.ones((door, door), np.uint8)) & f) * 255


def place_clear(lay, xy, txt, font, sizes, col, search=60, angle=0, jitter=0.0, seed=0, outside=False):
    """Write txt at the nearest spot to xy where it touches nothing (no wall, no other writing), trying
    each size in turn; if nowhere is clear, the least-bad spot at the smallest size. Returns (cx, cy)."""
    least = None
    for sz in sizes:
        w, h = S.text_size(txt, font, sz)
        if angle and abs(abs(angle) - 90) < 5: w, h = h, w
        for r in range(0, search + 1, 3):
            n = max(1, int(2 * math.pi * r / 6))
            for k in range(n):
                a = 2 * math.pi * k / n
                x, y = xy[0] + r * math.cos(a), xy[1] + r * math.sin(a)
                c = lay._cost(x, y, w + 6, h + 4, outside)
                if c is None: continue
                if c == 0:
                    lay.place((x, y), txt, font, sz, col, angle=angle, search=0, jitter=jitter, seed=seed); return (x, y)
                if least is None or (c + r) < least[0]: least = (c + r, x, y, sz)
    if least:
        lay.place((least[1], least[2]), txt, font, least[3], col, angle=angle, search=0, jitter=jitter, seed=seed)
        return (least[1], least[2])


def note(lay, target, txt, near, font, sizes, col, search=160, jitter=0.0, seed=0, width=2.6, bend=0.2, outside=False, arrow=True):
    """A note written on clear paper (no walls, no writing under it) as near to `near` as can be, with an
    arrow from its nearer end to target."""
    pos = place_clear(lay, near, txt, font, sizes, col, search=search, jitter=jitter, seed=seed, outside=outside)
    if not (arrow and pos and target): return pos
    w, h = S.text_size(txt, font, sizes[-1])
    sx = pos[0] - w / 2 - 8 if target[0] < pos[0] - w / 2 else pos[0] + w / 2 + 8 if target[0] > pos[0] + w / 2 else pos[0]
    sy = pos[1] if sx != pos[0] else (pos[1] - h / 2 - 6 if target[1] < pos[1] else pos[1] + h / 2 + 6)
    lay.pen.n.arrow((sx, sy), target, col, width, seed=seed, bend=bend)
    return pos
