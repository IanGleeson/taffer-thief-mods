"""Worker C helpers (third pass, 2026-12-16): labels beside their places, pictures pasted on the page,
wear done to the finished page (a sooty thumbprint, fold creases, rain spots, tape), and small drawings
of particular things (ape-beasts, spiders, tree huts, a ring of fires, banners...) in a maker's hand."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import kit as S, inkmap as K

W, H = S.W, S.H


# ---------------------------------------------------------------------------- writing beside a place
def label_near(lay, pen, t, lines, font, size, col, own=None, reach=300, jitter=1.0, seed=0, lead=True,
               width=2.2, prefer=None, dot=True, stop=0, strict=True):
    """Put a note ON its place (own: that place's floor mask, the words must sit on it) if it fits clear,
    else on the nearest clear spot (off the plan if it can) with a short line to t. lines: str or list.
    prefer: (dx, dy) first spot to try. Returns (cx, cy, w, h)."""
    if isinstance(lines, str): lines = [lines]
    dims = [S.text_size(l, font, size) for l in lines]
    lh = max(d[1] for d in dims) * 1.25 + 4
    w = max(d[0] for d in dims) + 10; h = lh * len(lines) + 12
    def draw(cx, cy):
        top = cy - lh * len(lines) / 2 + lh / 2
        for i, ln in enumerate(lines):
            if jitter: S.hand_text(pen, (cx, top + i * lh), ln, font, size, col, jitter, seed + i)
            else: pen.n.text((cx, top + i * lh), ln, font, size, col)
        lay.block((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    if own is not None:
        for dx, dy in ((0, 0), (-30, 0), (30, 0), (0, -25), (0, 25), (-60, 0), (60, 0)):
            x, y = t[0] + dx, t[1] + dy
            box = own[int(max(0, y - h / 4)):int(y + h / 4), int(max(0, x - w / 2)):int(x + w / 2)]
            if box.size == 0 or box.mean() < 0.6 * 255: continue
            if lay._cost(x, y, w, h) == 0:
                draw(x, y); return x, y, w, h
    best, least = None, None
    cands = []
    if prefer: cands.append((t[0] + prefer[0], t[1] + prefer[1]))
    for r in range(20, max(reach, 900 if strict else reach), 10):
        for k in range(24):
            a = 2 * np.pi * k / 24
            cands.append((t[0] + (r + w / 2) * np.cos(a), t[1] + (r + h / 2) * np.sin(a) * 0.8))
    for cx, cy in cands:
        c = lay._cost(cx, cy, w, h, outside=True)
        if c is None: continue
        if c == 0: best = (cx, cy); break
        if least is None or c < least[0]: least = (c, cx, cy)
    if not best:
        if least is None: best = t
        else: best = least[1:]
    cx, cy = best
    draw(cx, cy)
    ex = min(max(t[0], cx - w / 2 + 2), cx + w / 2 - 2); ey = min(max(t[1], cy - h / 2 + 4), cy + h / 2 - 4)
    L = np.hypot(ex - t[0], ey - t[1])
    if lead and L > 14 + stop:
        k = stop / L; tt = (t[0] + (ex - t[0]) * k, t[1] + (ey - t[1]) * k)
        pen.n.stroke([(ex, ey), tt], width, col, amp=0.4, seed=int(cx), closed=False)
        if dot and not stop: pen.n.d.ellipse([(t[0] - 4) * 2, (t[1] - 4) * 2, (t[0] + 4) * 2, (t[1] + 4) * 2], fill=col + (255,))
    return cx, cy, w, h


def free_box(lay, w, h, near, outside=True, step=20, avoid=()):
    """The clear w x h box nearest to near (page px), or None."""
    best = None
    s = lay.safe
    for cy in range(int(s[1] + h / 2), int(s[3] - h / 2), step):
        for cx in range(int(s[0] + w / 2), int(s[2] - w / 2), step):
            if any(abs(px - cx) < w / 2 + 30 and abs(py - cy) < h / 2 + 30 for px, py in avoid): continue
            if lay._cost(cx, cy, w, h, outside=outside) == 0:
                d = math.hypot(cx - near[0], cy - near[1])
                if best is None or d < best[0]: best = (d, cx, cy)
    return None if best is None else best[1:]


def paste(pen, art, c, size=None):
    """An RGBA picture onto the writing layer, centred at c (page px), size (w, h) in page px."""
    w, h = size or art.size
    pen.n.layer.alpha_composite(art.resize((int(w * pen.n.ss), int(h * pen.n.ss)), Image.LANCZOS),
                                (int((c[0] - w / 2) * pen.n.ss), int((c[1] - h / 2) * pen.n.ss)))


# ---------------------------------------------------------------------------- wear on the finished page
def _arr(img): return np.asarray(img.convert('RGB')).astype(np.float32) / 255
def _img(a): return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def thumbprint(img, c, size=46, col=(40, 30, 24), angle=20, seed=0, alpha=0.55):
    """A dirty thumb pressed on the page: ridges in loops, heavier at the middle, broken at the edge."""
    a = _arr(img)
    r = random.Random(seed)
    S2 = int(size * 2.6)
    yy, xx = np.mgrid[-S2:S2, -S2:S2].astype(np.float32)
    th = math.radians(angle)
    u = xx * math.cos(th) + yy * math.sin(th); v = -xx * math.sin(th) + yy * math.cos(th)
    rr = np.hypot(u / size, v / (size * 1.35))
    core = np.hypot(u / size - 0.12, (v / (size * 1.35)) + 0.15)
    warp = K.noise(2 * S2, 2 * S2, 30, seed, 2) - 0.5
    ang = np.arctan2(v, u)
    field = core * (1 + 0.18 * np.sin(ang * 2 + 1.0)) + warp * 0.12 + np.clip(v / (size * 1.35), 0, None) * 0.25
    ridges = np.clip((np.sin(field * 58 + r.random() * 6) - 0.1) * 2.5, 0, 1)
    breaks = (K.noise(2 * S2, 2 * S2, 4, seed + 2) > 0.3).astype(np.float32)
    shape = np.clip((1 - rr) * 4, 0, 1) * np.clip(0.2 + 1.1 * K.noise(2 * S2, 2 * S2, 26, seed + 1), 0, 1)
    smear = cv2.GaussianBlur(shape, (0, 0), size * 0.15) * 0.25
    m = (cv2.GaussianBlur(ridges * breaks * shape, (0, 0), 0.8) * 0.85 + smear) * alpha
    x0, y0 = int(c[0] - S2), int(c[1] - S2)
    sub = a[max(0, y0):y0 + 2 * S2, max(0, x0):x0 + 2 * S2]
    mm = m[max(0, -y0):max(0, -y0) + sub.shape[0], max(0, -x0):max(0, -x0) + sub.shape[1]][..., None]
    a[max(0, y0):y0 + 2 * S2, max(0, x0):x0 + 2 * S2] = sub * (1 - mm) + np.array(col, np.float32) / 255 * mm
    return _img(a)


def crease(img, p0, p1, strength=1.0, seed=0, paper=None):
    """A fold right across the sheet from p0 to p1 (page px, may run off it): a soft shadow on one side,
    a bright ridge on the other, and the ink a little rubbed off along the line."""
    a = _arr(img)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy)
    d = ((xx - p0[0]) * dy - (yy - p0[1]) * dx) / L                      # signed distance to the fold
    wob = (K.noise(H, W, 200, seed) - 0.5) * 3.0
    d = d + wob
    shadow = np.exp(-np.clip(d, 0, None) ** 2 / (2 * 9.0 ** 2)) * (d >= 0) * 0.10 * strength
    ridge = np.exp(-np.clip(-d, 0, None) ** 2 / (2 * 3.0 ** 2)) * (d < 0) * 0.07 * strength
    line = np.exp(-d ** 2 / (2 * 0.9 ** 2)) * 0.22 * strength
    if paper is not None:                                                # rubbed: ink lifts along the fold
        rub = (np.exp(-d ** 2 / (2 * 2.5 ** 2)) * 0.55 * strength * (0.5 + 0.5 * K.noise(H, W, 6, seed + 1)))[..., None]
        a = a * (1 - rub) + np.clip(paper, 0, 1) * rub
    a = a * (1 - shadow[..., None]) + ridge[..., None] * (1 - a) * 0.6
    a = a * (1 - line[..., None]) + np.array([0.35, 0.3, 0.25]) * line[..., None]
    return _img(a)


def rain_spots(img, paper, area, n=14, seed=0, rmin=10, rmax=30):
    """Rain on the page: round wet spots where the paper puckered, the drawing under them blurred and
    paler, each ringed by a faint tide line. area: (x0, y0, x1, y1)."""
    a = _arr(img); p = np.clip(paper, 0, 1)
    rng = np.random.default_rng(seed)
    blur = cv2.GaussianBlur(a, (0, 0), 3.5)
    for _ in range(n):
        x = rng.uniform(area[0], area[2]); y = rng.uniform(area[1], area[3]); r = rng.uniform(rmin, rmax)
        x0, x1, y0, y1 = int(max(0, x - r - 6)), int(min(W, x + r + 6)), int(max(0, y - r - 6)), int(min(H, y + r + 6))
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        ang = np.arctan2(yy - y, xx - x)
        rr = np.hypot(xx - x, yy - y) / (r * (1 + 0.05 * np.sin(ang * 2 + rng.uniform(0, 6)) + 0.02 * np.sin(ang * 5)))
        inside = np.clip((1 - rr) * 6, 0, 1)[..., None]
        ring = np.exp(-((rr - 1) ** 2) / (2 * 0.045 ** 2))[..., None]
        sub = a[y0:y1, x0:x1]
        wet = blur[y0:y1, x0:x1] * 0.55 + p[y0:y1, x0:x1] * 0.45
        sub = sub * (1 - inside * 0.85) + wet * inside * 0.85
        sub = sub * (1 - ring * 0.09 - inside * 0.025) + np.array([0.42, 0.36, 0.28]) * ring * 0.09
        a[y0:y1, x0:x1] = sub
    return _img(a)


def tape(img, c, w, h, angle=0, seed=0, col=(222, 206, 150), alpha=0.42):
    """A strip of old yellowed tape: see-through, ragged at its torn ends, a little darker at its edges."""
    rng = np.random.default_rng(seed)
    S2 = int(max(w, h) * 1.5)
    m = np.zeros((S2, S2), np.float32)
    jag = lambda n: rng.normal(0, 2.2, n)
    pts = []
    for t in np.linspace(-h / 2, h / 2, 10): pts.append((-w / 2 + jag(1)[0] * 1.6, t))
    for t in np.linspace(-h / 2, h / 2, 10)[::-1]: pts.append((w / 2 + jag(1)[0] * 1.6, t))
    pts = pts[:10] + pts[10:]
    poly = [(S2 / 2 + x * math.cos(math.radians(angle)) - y * math.sin(math.radians(angle)),
             S2 / 2 + x * math.sin(math.radians(angle)) + y * math.cos(math.radians(angle))) for x, y in
            [pts[i] for i in range(10)] + [pts[i] for i in range(10, 20)]]
    poly = [poly[i] for i in range(10)] + [poly[i] for i in range(10, 20)]
    cv2.fillPoly(m, [np.array(poly[:10] + poly[10:], np.int32)], 1.0)
    m = cv2.GaussianBlur(m, (0, 0), 0.8)
    edge = np.clip(m - cv2.erode(m, np.ones((5, 5), np.uint8)), 0, 1)
    a = _arr(img)
    x0, y0 = int(c[0] - S2 / 2), int(c[1] - S2 / 2)
    sub = a[y0:y0 + S2, x0:x0 + S2]
    mm = (m * alpha + edge * 0.12)[:sub.shape[0], :sub.shape[1], None]
    tc = np.array(col, np.float32) / 255
    a[y0:y0 + S2, x0:x0 + S2] = sub * (1 - mm) + sub * tc * mm * 1.02
    return _img(a)


# ---------------------------------------------------------------------------- a scrap of paper pasted on
def scrap_paper(w, h, col=(214, 204, 178), seed=0, torn_edges='lb'):
    """A small piece of a different paper as an RGBA image (w x h page px): one or two edges torn."""
    rng = np.random.default_rng(seed)
    img = np.ones((h, w, 3), np.float32) * np.array(col, np.float32) / 255
    img *= (0.95 + 0.07 * K.noise(h, w, 60, seed))[..., None]
    img += (rng.random((h, w, 1)).astype(np.float32) - 0.5) * 0.03
    m = np.zeros((h, w), np.uint8)
    def edge(n, amp): return np.interp(np.linspace(0, n // 12, n), np.arange(n // 12 + 1), rng.normal(0, amp, n // 12 + 1)) + rng.normal(0, amp * 0.3, n)
    top = 6 + (np.abs(edge(w, 5)) if 't' in torn_edges else np.zeros(w))
    bot = h - 6 - (np.abs(edge(w, 5)) if 'b' in torn_edges else np.zeros(w))
    lft = 6 + (np.abs(edge(h, 5)) if 'l' in torn_edges else np.zeros(h))
    rgt = w - 6 - (np.abs(edge(h, 5)) if 'r' in torn_edges else np.zeros(h))
    yy, xx = np.mgrid[0:h, 0:w]
    m = ((yy >= top[xx]) & (yy <= bot[xx]) & (xx >= lft[yy]) & (xx <= rgt[yy])).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 0.7)
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = (np.clip(img, 0, 1) * 255).astype(np.uint8); out[..., 3] = (m * 255).astype(np.uint8)
    return Image.fromarray(out)


def shadow_under(pen, art, c, size, off=(5, 6), blur=5, alpha=0.35):
    """A soft shadow on the page where a pasted piece stands a little proud of it."""
    w, h = size
    a = np.asarray(art.resize((int(w), int(h))))[..., 3].astype(np.float32) / 255
    pad = 20
    sh = np.zeros((int(h) + 2 * pad, int(w) + 2 * pad), np.float32); sh[pad:pad + int(h), pad:pad + int(w)] = a
    sh = cv2.GaussianBlur(sh, (0, 0), blur) * alpha
    im = np.zeros(sh.shape + (4,), np.uint8); im[..., :3] = (30, 24, 18); im[..., 3] = (sh * 255).astype(np.uint8)
    paste(pen, Image.fromarray(im), (c[0] + off[0], c[1] + off[1]), (w + 2 * pad, h + 2 * pad))


# ---------------------------------------------------------------------------- small drawings of real things
def _st(pen, pts, w, col, seed, closed=False, amp=0.5):
    pen.n.stroke([tuple(map(float, p)) for p in pts], w, col, amp=amp, seed=seed, closed=closed)


def draw_ape(pen, c, s, col, seed=0, w=2.6, flip=False):
    """An ape-beast in silhouette, inked solid: hunched back, jutting head, long arms down to the ground."""
    x, y = c; f = -1 if flip else 1; r = random.Random(seed)
    sil = [(-0.75, 0.95), (-0.62, 0.35), (-0.55, -0.15), (-0.3, -0.55), (0.1, -0.78), (0.42, -0.72), (0.55, -0.95),
           (0.82, -0.98), (0.98, -0.78), (0.92, -0.55), (0.72, -0.45), (0.72, 0.1), (0.85, 0.95), (0.62, 0.95),
           (0.5, 0.25), (0.38, 0.05), (0.32, 0.95), (0.12, 0.95), (0.12, 0.3), (-0.1, 0.4), (-0.25, 0.95)]
    pts = [(x + f * (px + r.uniform(-0.03, 0.03)) * s, y + (py + r.uniform(-0.03, 0.03)) * s) for px, py in sil]
    pen.n.d.polygon([(px * 2, py * 2) for px, py in pts], fill=col + (235,))
    pen.n.stroke(pts, w * 0.8, col, amp=0.5, seed=seed, closed=True)
    ex = x + f * 0.8 * s; ey = y - 0.8 * s
    pen.n.d.ellipse([(ex - s * 0.05) * 2, (ey - s * 0.05) * 2, (ex + s * 0.05) * 2, (ey + s * 0.05) * 2], fill=(235, 225, 205, 255))


def draw_spider(pen, c, s, col, seed=0, w=2.4):
    """A big spider seen from above: round body and head, eight bent legs."""
    x, y = c; r = random.Random(seed)
    pen.n.d.ellipse([(x - s * 0.32) * 2, (y - s * 0.05) * 2, (x + s * 0.32) * 2, (y + s * 0.6) * 2], fill=col + (255,))
    pen.n.d.ellipse([(x - s * 0.2) * 2, (y - s * 0.32) * 2, (x + s * 0.2) * 2, (y + s * 0.02) * 2], fill=col + (255,))
    for side in (-1, 1):
        for k in range(4):
            a0 = math.radians(-60 + k * 38) ; j = r.uniform(-0.08, 0.08)
            kx, ky = x + side * s * (0.55 + 0.1 * k) , y - s * 0.15 + s * (k - 1.5) * 0.32
            ex, ey = x + side * s * (1.0 + j), y - s * 0.55 + s * k * 0.45
            _st(pen, [(x + side * s * 0.15, y - s * 0.12 + k * s * 0.06), (kx, ky - s * 0.25), (ex, ey)], w * 0.8, col, seed + k + side * 10, amp=0.3)


def draw_hut(pen, c, s, col, seed=0, w=2.6):
    """A hut up a tree: a trunk, a platform across it, a little hut with a sloped roof on top."""
    x, y = c
    _st(pen, [(x - s * 0.12, y + s), (x - s * 0.08, y + s * 0.1)], w, col, seed)
    _st(pen, [(x + s * 0.12, y + s), (x + s * 0.09, y + s * 0.1)], w, col, seed + 1)
    for sx in (-1, 1):
        _st(pen, [(x + sx * s * 0.12, y + s * 0.95), (x + sx * s * 0.35, y + s * 1.05)], w * 0.7, col, seed + 2 + sx)   # roots
    _st(pen, [(x - s * 0.8, y + s * 0.1), (x + s * 0.8, y + s * 0.1)], w * 1.1, col, seed + 4)                     # platform
    _st(pen, [(x - s * 0.5, y + s * 0.1), (x - s * 0.5, y - s * 0.4), (x + s * 0.5, y - s * 0.4), (x + s * 0.5, y + s * 0.1)], w, col, seed + 5)
    _st(pen, [(x - s * 0.65, y - s * 0.35), (x, y - s * 0.85), (x + s * 0.65, y - s * 0.35)], w, col, seed + 6)  # roof
    _st(pen, [(x - s * 0.12, y + s * 0.1), (x - s * 0.12, y - s * 0.2), (x + s * 0.12, y - s * 0.2), (x + s * 0.12, y + s * 0.1)], w * 0.8, col, seed + 7)
    for k in range(3):                                                                                          # rope ladder
        _st(pen, [(x + s * 0.55, y + s * (0.25 + k * 0.25)), (x + s * 0.75, y + s * (0.25 + k * 0.25))], w * 0.6, col, seed + 9 + k)
    _st(pen, [(x + s * 0.55, y + s * 0.1), (x + s * 0.55, y + s * 0.95)], w * 0.6, col, seed + 13)
    _st(pen, [(x + s * 0.75, y + s * 0.1), (x + s * 0.75, y + s * 0.95)], w * 0.6, col, seed + 14)


def draw_flame(pen, c, s, col, seed=0, w=2.4):
    """A flame: a teardrop that licks up into two tongues, inked solid with a pale heart."""
    x, y = c; r = random.Random(seed)
    sh = [(0, 0.45), (-0.38, 0.2), (-0.42, -0.15), (-0.2, -0.45), (-0.22, -0.75), (-0.02, -0.55), (0.08, -1.0),
          (0.25, -0.5), (0.38, -0.2), (0.4, 0.15)]
    pts = [(x + (px + r.uniform(-0.03, 0.03)) * s, y + py * s) for px, py in sh]
    pen.n.d.polygon([(px * 2, py * 2) for px, py in pts], fill=col + (240,))
    pen.n.stroke(pts, w * 0.6, col, amp=0.3, seed=seed, closed=True)
    heart = [(x + px * s * 0.45, y + s * 0.12 + py * s * 0.45) for px, py in sh]
    pen.n.d.polygon([(px * 2, py * 2) for px, py in heart], fill=(236, 226, 206, 255))


def draw_fire_ring(pen, c, s, col, seed=0, w=2.4):
    """Four fires in a ring round a burning figure (the fire elemental's pit)."""
    x, y = c
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        draw_flame(pen, (x + math.cos(a) * s, y + math.sin(a) * s), s * 0.35, col, seed + k, w * 0.9)
    pen.n.stroke([(x + math.cos(a) * s * 0.75, y + math.sin(a) * s * 0.75) for a in np.linspace(0, 2 * math.pi, 26)], w * 0.6, col, amp=0.5, seed=seed + 9, closed=True)
    draw_flame(pen, (x, y + s * 0.15), s * 0.5, col, seed + 7, w)


def draw_bird_idol(pen, c, s, col, seed=0, w=2.4):
    """The Trickster's bird idol on its plinth: a squat bird with a hooked beak and folded wings."""
    x, y = c
    _st(pen, [(x - s * 0.55, y + s), (x - s * 0.55, y + s * 0.6), (x + s * 0.55, y + s * 0.6), (x + s * 0.55, y + s)], w, col, seed, closed=True)
    _st(pen, [(x - s * 0.35, y + s * 0.6), (x - s * 0.45, y), (x - s * 0.25, y - s * 0.45), (x + s * 0.05, y - s * 0.55),
              (x + s * 0.3, y - s * 0.3), (x + s * 0.4, y + s * 0.1), (x + s * 0.3, y + s * 0.6)], w, col, seed + 1)
    _st(pen, [(x - s * 0.25, y - s * 0.45), (x - s * 0.1, y - s * 0.85), (x + s * 0.15, y - s * 0.8), (x + s * 0.2, y - s * 0.55)], w, col, seed + 2)
    _st(pen, [(x + s * 0.15, y - s * 0.78), (x + s * 0.45, y - s * 0.7), (x + s * 0.3, y - s * 0.55)], w, col, seed + 3)   # beak
    pen.n.d.ellipse([(x + s * 0.02) * 2, (y - s * 0.75) * 2, (x + s * 0.1) * 2, (y - s * 0.67) * 2], fill=col + (255,))
    _st(pen, [(x - s * 0.2, y - s * 0.2), (x - s * 0.05, y + s * 0.3), (x + s * 0.1, y + s * 0.5)], w * 0.7, col, seed + 4)   # wing


def draw_banner(pen, c, s, col, seed=0, w=2.0, mark='hammer'):
    """A hanging banner on its pole: swallow-tailed foot, a device on it."""
    x, y = c
    _st(pen, [(x - s * 0.6, y - s), (x + s * 0.6, y - s)], w * 1.2, col, seed)
    _st(pen, [(x - s * 0.45, y - s), (x - s * 0.45, y + s * 0.8), (x, y + s * 0.5), (x + s * 0.45, y + s * 0.8), (x + s * 0.45, y - s)], w, col, seed + 1)
    if mark == 'hammer':
        _st(pen, [(x, y - s * 0.55), (x, y + s * 0.2)], w * 0.9, col, seed + 2)
        _st(pen, [(x - s * 0.22, y - s * 0.55), (x + s * 0.22, y - s * 0.55)], w * 2.0, col, seed + 3, amp=0.2)
    else:
        pen.n.stroke([(x + math.cos(a) * s * 0.2, y - s * 0.25 + math.sin(a) * s * 0.2) for a in np.linspace(0, 2 * math.pi, 14)], w * 0.8, col, amp=0.3, seed=seed + 4, closed=True)


def draw_gravestone(pen, c, s, col, seed=0, w=2.4):
    x, y = c
    _st(pen, [(x - s * 0.5, y + s * 0.8), (x - s * 0.5, y - s * 0.3)] + [(x + math.cos(a) * s * 0.5, y - s * 0.3 + math.sin(a) * s * 0.5) for a in np.linspace(math.pi, 2 * math.pi, 9)] + [(x + s * 0.5, y + s * 0.8)], w, col, seed)
    _st(pen, [(x - s * 0.75, y + s * 0.8), (x + s * 0.75, y + s * 0.8)], w, col, seed + 1)
    _st(pen, [(x, y - s * 0.45), (x, y + s * 0.25)], w * 0.7, col, seed + 2)
    _st(pen, [(x - s * 0.2, y - s * 0.4), (x + s * 0.2, y - s * 0.4)], w * 1.4, col, seed + 3, amp=0.2)


def draw_bones(pen, c, s, col, seed=0, w=2.2):
    """A skull with two crossed bones under it."""
    S.drawn_skull(pen, (c[0], c[1] - s * 0.3), s * 0.55, col, seed)
    for sg in (-1, 1):
        _st(pen, [(c[0] - s * 0.7, c[1] + s * 0.35 * sg + s * 0.55), (c[0] + s * 0.7, c[1] - s * 0.35 * sg + s * 0.55)], w, col, seed + 3 + sg, amp=0.2)


def draw_frog(pen, c, s, col, seed=0, w=2.4):
    """A frog-beast squatting: wide flat head, bulging eyes, folded legs."""
    x, y = c
    pen.n.stroke([(x + math.cos(a) * s * 0.8, y + math.sin(a) * s * 0.45) for a in np.linspace(0, 2 * math.pi, 22)], w, col, amp=0.5, seed=seed, closed=True)
    for sg in (-1, 1):
        pen.n.d.ellipse([(x + sg * s * 0.45 - s * 0.14) * 2, (y - s * 0.55) * 2, (x + sg * s * 0.45 + s * 0.14) * 2, (y - s * 0.27) * 2], outline=col + (255,), width=int(w * 2))
        _st(pen, [(x + sg * s * 0.7, y + s * 0.1), (x + sg * s * 1.05, y + s * 0.5), (x + sg * s * 0.6, y + s * 0.6)], w, col, seed + 2 + sg)
    _st(pen, [(x - s * 0.4, y + s * 0.05), (x + s * 0.4, y + s * 0.05)], w * 0.7, col, seed + 5)


def draw_lamp(pen, c, s, col, seed=0, w=2.2):
    """A street lamp: a post, a cross-bar, a glass lantern."""
    x, y = c
    _st(pen, [(x, y + s), (x, y - s * 0.5)], w, col, seed)
    _st(pen, [(x - s * 0.3, y + s), (x + s * 0.3, y + s)], w, col, seed + 1)
    _st(pen, [(x - s * 0.22, y - s * 0.5), (x - s * 0.28, y - s * 0.95), (x + s * 0.28, y - s * 0.95), (x + s * 0.22, y - s * 0.5)], w, col, seed + 2, closed=True)
    for k in range(5):
        a = math.radians(-160 + k * 35)
        _st(pen, [(x + math.cos(a) * s * 0.42, y - s * 0.72 + math.sin(a) * s * 0.42), (x + math.cos(a) * s * 0.6, y - s * 0.72 + math.sin(a) * s * 0.6)], w * 0.6, col, seed + 4 + k, amp=0.1)


def draw_window_eye(pen, c, s, col, seed=0, w=2.0):
    """A watcher's mark: an eye in a window frame (seen from here)."""
    x, y = c
    _st(pen, [(x - s, y - s * 0.7), (x + s, y - s * 0.7), (x + s, y + s * 0.7), (x - s, y + s * 0.7)], w, col, seed, closed=True)
    _st(pen, [(x, y - s * 0.7), (x, y + s * 0.7)], w * 0.6, col, seed + 1)
    _st(pen, [(x - s, y), (x + s, y)], w * 0.6, col, seed + 2)


# ---------------------------------------------------------------------------- papers built on kit's
def scriptorium(seed=16):
    """Temple parchment from the scriptorium: kit's parchment, dry-point ruled faintly across, the pricking
    holes that guided the ruling down both edges."""
    img = S.parchment(seed).astype(np.float32)
    lay = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lay)
    for y in range(200, H - 150, 46):
        d.line([(170, y), (W - 170, y)], fill=255, width=2)
    lay = np.asarray(lay.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255
    img = img * (1 - 0.045 * lay[..., None])
    rng = np.random.default_rng(seed)
    for y in range(200, H - 150, 46):
        for x in (120, W - 120):
            xx = int(x + rng.normal(0, 2)); yy = int(y + rng.normal(0, 1.5))
            cv2.ellipse(img, (xx, yy), (3, 2), 0, 0, 360, (0.3, 0.24, 0.18), -1, cv2.LINE_AA)
            cv2.ellipse(img, (xx + 1, yy + 2), (3, 1), 0, 0, 180, (0.85, 0.8, 0.68), 1, cv2.LINE_AA)
    return np.clip(img, 0, 1)


def ruled_frame(pen, box, col, seed=0, w=2.2, gap=9):
    """A scribe's double-ruled frame round a picture."""
    x0, y0, x1, y1 = box
    for k, ww in ((0, w), (1, w * 0.6)):
        o = -k * gap
        pen.n.stroke([(x0 + o, y0 + o), (x1 - o, y0 + o), (x1 - o, y1 - o), (x0 + o, y1 - o)], ww, col, amp=0.25, seed=seed + k, closed=True, taper=False)


def clear_spot(lay, xy, w, h, reach=700, outside=True):
    """The nearest centre to xy where a w x h block touches nothing (no wall, writing, picture, nor the
    plan's floor when outside). None if there is none within reach."""
    for r in range(0, reach, 8):
        n = max(1, int(2 * math.pi * r / 16))
        for k in range(n):
            a = 2 * math.pi * k / n
            cx, cy = xy[0] + r * math.cos(a), xy[1] + r * math.sin(a)
            if lay._cost(cx, cy, w, h, outside=outside) == 0: return cx, cy
    return None


def write_note(lay, pen, xy, lines, font, size, col, jitter=1.0, seed=0, target=None, stop=10, width=2.0, reach=700, outside=True):
    """A note of one or more lines on the clear spot nearest xy, with a short line to target if given."""
    if isinstance(lines, str): lines = [lines]
    dims = [S.text_size(l, font, size) for l in lines]
    lh = max(d[1] for d in dims) * 1.25 + 4
    w = max(d[0] for d in dims) + 12; h = lh * len(lines) + 14
    c = clear_spot(lay, xy, w, h, reach, outside) or xy
    top = c[1] - lh * len(lines) / 2 + lh / 2
    for i, ln in enumerate(lines):
        if jitter: S.hand_text(pen, (c[0], top + i * lh), ln, font, size, col, jitter, seed + i)
        else: pen.n.text((c[0], top + i * lh), ln, font, size, col)
    lay.block((c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2))
    if target is not None:
        t = target
        ex = min(max(t[0], c[0] - w / 2 + 4), c[0] + w / 2 - 4); ey = min(max(t[1], c[1] - h / 2 + 6), c[1] + h / 2 - 6)
        L = math.hypot(ex - t[0], ey - t[1])
        if L > stop + 10:
            k = stop / L
            pen.n.stroke([(ex, ey), (t[0] + (ex - t[0]) * k, t[1] + (ey - t[1]) * k)], width, col, amp=0.4, seed=seed, closed=False)
    return c[0], c[1], w, h
