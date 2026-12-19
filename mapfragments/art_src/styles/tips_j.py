"""Two-pages pass (2026-12-18), worker J: Undercover's page A (m10_gate.py, the glazier), Return's page A
(m11_yard.py, the candle-seller) and Bedfellows' page B (m13b_chapel.py, the vigil novice).
  fonts       patrick (Patrick Hand, the glazier), cedar (Cedarville Cursive, the candle-seller), shadows
              (Shadows Into Light, the vigil novice)
  cartoon     paper: the back of a glazier's cartoon, heavy white paper with the faint red lead lines and colour
              letters of an old window on it, pin holes at the corners, a smear of putty
  Glazier     a pen: a round lead pencil run along a rule (straight runs, a little past the corners), a red
              crayon for the marks
  candlewrap  paper: the soft yellowish paper a candle-seller wraps her candles in, grease-spotted, a few drips
              of wax on it, creased from the bundle
  vigil_roll  paper: a leaf of the great chapel's vigil roll, ruled for the hours, the last nights' names entered
              by the brothers at the top in brown ink, the rest of it empty when he took it
  inverted_hammer, stone_brother, candle, ladder_down, open_altar: small drawings
Every drawing works at page px c, about s px from the middle to the edge, and returns its box (for lay.block)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import kit as S
import inkmap as K
import tips_f as TF

W, H = S.W, S.H
_F = os.path.join(S.ART, 'fonts')
K.FONT.update(patrick=os.path.join(_F, 'PatrickHand-Regular.ttf'), cedar=os.path.join(_F, 'Cedarville-Cursive.ttf'),
              shadows=os.path.join(_F, 'ShadowsIntoLight.ttf'))
LEAD = (66, 66, 72)           # the glazier's lead pencil
CRAYON = (172, 52, 40)        # his red crayon
SANGUINE = (150, 70, 52)      # the old cartoon's red chalk


def _box(pts, pad=6):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)


def _st(pen, pts, w, col, seed, closed=False, amp=0.4, layer=None):
    (layer or pen.n).stroke([tuple(map(float, p)) for p in pts], w, col, amp=amp, seed=seed, closed=closed, taper=not closed)


# ------------------------------------------------------------------------------------------- papers
def cartoon(seed=61):
    """The back of a glazier's cartoon: heavy white paper gone a little grey, the faint red-chalk lead lines and
    colour letters of an old two-light window on part of it (half rubbed off), pin holes at the corners where it
    was pinned to the bench, a smear of linseed putty, cut edges a little worn."""
    rng = np.random.default_rng(seed)
    img = S._base((230, 226, 214), seed, var=0.08, scale=420, grain=0.022)
    lay = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lay)
    ft = ImageFont.truetype(K.FONT['patrick'], 30)
    # the old window: two lights side by side, low on the sheet, running off its foot
    for k, (x0, y0, w, h) in enumerate(((1460, 560, 250, 1000), (1760, 600, 250, 1000))):
        r = w * 0.8                                # the pointed head: two arcs meeting over the middle
        cxl, cxr, cy = x0 + r, x0 + w - r, y0 + r * 0.95
        left = [(cxl + r * math.cos(a), cy - r * math.sin(a)) for a in np.linspace(math.pi, math.acos((x0 + w / 2 - cxl) / r), 16)]
        right = [(cxr + r * math.cos(a), cy - r * math.sin(a)) for a in np.linspace(math.acos((x0 + w / 2 - cxr) / r), 0, 16)]
        outline = [(x0, y0 + h)] + left + right + [(x0 + w, y0 + h)]
        d.line(outline, fill=255, width=4)
        # the quarries: a diamond lattice clipped to the light
        msk = Image.new('L', (W, H), 0); ImageDraw.Draw(msk).polygon(outline, fill=255)
        lat = Image.new('L', (W, H), 0); dl = ImageDraw.Draw(lat)
        for j in range(-30, 30):
            q = x0 + j * 52
            dl.line([(q, y0 - 60), (q + 1200 * 0.55, y0 + 1200)], fill=255, width=3)
            dl.line([(q, y0 - 60), (q - 1200 * 0.55, y0 + 1200)], fill=255, width=3)
        lay.paste(255, (0, 0), Image.fromarray(np.minimum(np.asarray(lat), np.asarray(msk))))
        for i in range(9):                         # his colour letters in the panes
            qx = x0 + rng.uniform(0.2, 0.8) * w; qy = y0 + r * 0.9 + rng.uniform(0.05, 0.9) * (h - r)
            d.text((qx, qy), 'rbywg'[rng.integers(0, 5)], font=ft, fill=255, anchor='mm')
    lay = lay.filter(ImageFilter.GaussianBlur(1.0))
    a = np.asarray(lay).astype(np.float32) / 255
    rub = np.clip(K.noise(H, W, 160, seed + 5) * 2.4 - 0.95, 0, 1)            # half of it rubbed off
    a *= 0.2 * rub
    col = np.array(SANGUINE, np.float32) / 255
    img = img * (1 - a[..., None]) + col * a[..., None]
    # pin holes at the corners, each with a little rust round it
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for (px, py) in ((96, 92), (W - 98, 96), (W - 94, H - 92), (100, H - 96)):
        px += rng.normal(0, 4); py += rng.normal(0, 4)
        dd = np.hypot(xx - px, yy - py)
        img *= (1 - 0.55 * (dd < 3.2))[..., None]
        halo = np.exp(-(dd / 9) ** 2) * 0.12
        img = img * (1 - halo[..., None]) + np.array([0.55, 0.36, 0.2]) * halo[..., None]
    # a smear of linseed putty: an oily, faintly yellow patch, darker at its edge, and a thumb's drag off it
    sm = np.zeros((H, W), np.float32)
    cv2.ellipse(sm, (420, 1210), (120, 64), -18, 0, 360, 1.0, -1)
    cv2.line(sm, (480, 1190), (660, 1140), 1.0, 30)
    sm = cv2.GaussianBlur(sm, (0, 0), 14) * np.clip(0.4 + 0.8 * K.noise(H, W, 30, seed + 9), 0, 1)
    sm = np.clip(sm, 0, 1)
    rim = np.clip(sm - cv2.GaussianBlur(sm, (0, 0), 5), 0, 1) * 2
    img = img * (1 - (0.12 * sm + 0.08 * rim)[..., None]) + np.array([0.07, 0.06, 0.0]) * sm[..., None]
    grime = np.clip(1 - np.minimum.reduce([xx, yy, W - xx, H - yy]) / 220, 0, 1) ** 2 * np.clip(K.noise(H, W, 80, seed + 11) + 0.2, 0, 1)
    img *= (1 - 0.10 * grime)[..., None]                                     # the bench's grime at the edges
    poly = S.torn(42, seed, lo=2.0, hi=1.0)
    return S._finish(np.clip(img, 0, 1), poly, edge_dark=0.12, edge_px=28)


def candlewrap(seed=71):
    """The paper a candle-seller wraps her candles in: soft, yellowish, a little furry; grease spots gone
    see-through, a few drips of wax lying on it, creased across from being tied round a bundle."""
    rng = np.random.default_rng(seed)
    img = S._base((226, 212, 172), seed, var=0.10, scale=300, grain=0.035)
    fib = cv2.GaussianBlur((rng.random((H, W)) > 0.996).astype(np.float32), (0, 0), 1.2)     # fibres in the pulp
    img *= (1 - 0.18 * np.clip(fib * 4, 0, 1))[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # grease: translucent, darker and a little brown, with a soft edge (tallow soaked in)
    gr = np.zeros((H, W), np.float32)
    for _ in range(9):
        cx, cy = rng.uniform(150, W - 150), rng.uniform(150, H - 150)
        rx, ry = rng.uniform(30, 110), rng.uniform(20, 80)
        cv2.ellipse(gr, (int(cx), int(cy)), (int(rx), int(ry)), rng.uniform(0, 180), 0, 360, rng.uniform(0.5, 1.0), -1)
    gr = cv2.GaussianBlur(gr, (0, 0), 16) * np.clip(0.5 + 0.7 * K.noise(H, W, 40, seed + 2), 0, 1.2)
    gr = np.clip(gr, 0, 1)
    img = img * (1 - 0.05 * gr[..., None]) * (1 - np.array([0.0, 0.03, 0.10]) * gr[..., None])
    # drips of wax: small pale raised blobs with a darker rim and a little shine
    for _ in range(14):
        cx, cy = rng.uniform(140, W - 140), rng.uniform(140, H - 140)
        r = rng.uniform(4, 13)
        dd = np.hypot(xx - cx, (yy - cy) * rng.uniform(0.8, 1.3)) / r
        body = np.clip((1 - dd) / 0.25, 0, 1)
        rim = np.clip(1 - np.abs(dd - 1) / 0.25, 0, 1)
        img = img * (1 - 0.10 * rim[..., None]) + (np.array([0.97, 0.95, 0.86]) - img) * (0.35 * body)[..., None]
        sx, sy = cx - r * 0.3, cy - r * 0.3
        img += (np.exp(-(np.hypot(xx - sx, yy - sy) / (r * 0.25)) ** 2) * 0.06)[..., None]
    # creased where the string went round the bundle
    for fy in (H * 0.36, H * 0.71):
        img *= (1 - 0.05 * np.exp(-((yy - fy - (xx - W / 2) * 0.012) / 6) ** 2) + 0.02 * np.exp(-((yy - fy - 8 - (xx - W / 2) * 0.012) / 5) ** 2))[..., None]
    img *= (1 - 0.05 * np.exp(-((xx - W * 0.52) / 6) ** 2) + 0.02 * np.exp(-((xx - W * 0.52 - 8) / 5) ** 2))[..., None]
    poly = S.torn(46, seed, lo=14, hi=4)
    return S._finish(np.clip(img, 0, 1), poly, edge_dark=0.25, edge_px=50)


VIGIL_ENTRIES = [('the first hour', 'Br. Edmund', 'Nov. Tobit'), ('the second hour', 'Br. Hale', 'Nov. Corwin'),
                 ('the third hour', 'Br. Osric', 'Nov. Tobit'), ('the first hour', 'Br. Martus', 'Nov. Edric'),
                 ('the second hour', 'Br. Edmund', 'Nov. Corwin'), ('the third hour', 'Br. Hale', '')]


def vigil_roll(seed=81, rows=6):
    """A leaf of the great chapel's vigil roll: cream temple paper ruled in faint red for the hours, a printed
    head, and the last nights' names entered at the top by the brothers in brown ink. The rest of the leaf was
    empty when he took it; the lower edge is torn where he pulled it from the roll."""
    img = S._base((232, 222, 196), seed, var=0.06, scale=360, grain=0.022)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    hd = ImageFont.truetype(K.FONT['marcellus'], 40)
    cap = ImageFont.truetype(K.FONT['marcellus'], 24)
    hand = ImageFont.truetype(K.FONT['calli'], 34)
    RULE = (170, 70, 60, 70)
    d.text((W / 2, 128), 'THE VIGIL OF THE GREAT CHAPEL', font=hd, fill=(120, 50, 40, 150), anchor='mm')
    cols = [180, 600, 1180, 1760, W - 170]
    for i, c in enumerate(('THE HOUR', 'THE BROTHER', 'THE NOVICE', 'KEPT')):
        d.text(((cols[i] + cols[i + 1]) / 2, 182), c, font=cap, fill=(120, 50, 40, 130), anchor='mm')
    y0, step = 204, 44
    for k in range(29):                            # the ruling runs down the whole leaf
        y = y0 + k * step
        d.line([(cols[0], y), (cols[-1], y)], fill=RULE, width=2)
    for x in cols:
        d.line([(x, y0 - 40), (x, y0 + 28 * step)], fill=RULE, width=2)
    rng = random.Random(seed)
    for k, (hr, br, nv) in enumerate(VIGIL_ENTRIES[:rows]):
        y = y0 + k * step + step / 2 + 1
        ink = (78, 50, 30, 200 + rng.randint(-20, 20))
        for i, t in enumerate((hr, br, nv)):
            if t: d.text((cols[i] + 24, y), t, font=hand, fill=ink, anchor='lm')
        if nv: d.text((cols[3] + 30, y), 'kept', font=hand, fill=ink, anchor='lm')
    img = S._overlay(img, lay, 0.5)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img *= (1 - 0.05 * np.exp(-((yy - H // 2) / 7) ** 2) + 0.02 * np.exp(-((yy - H // 2 - 9) / 5) ** 2))[..., None]   # folded once
    soil = np.clip((K.noise(H, W, 300, seed + 4) - 0.5) * 2.0, 0, 1)                                                  # handled
    img *= (1 - 0.04 * soil)[..., None]
    poly = S.torn(44, seed, lo=3, hi=1.2)
    rr = np.random.default_rng(seed + 9)
    jag = np.interp(np.arange(W), np.arange(0, W + 40, 40), rr.normal(0, 10, W // 40 + 2)) + rr.normal(0, 3, W)
    poly = [(x, y - 20 - jag[int(min(W - 1, max(0, x)))]) if y > H - 120 else (x, y) for x, y in poly]   # pulled off the roll
    return S._finish(np.clip(img, 0, 1), poly, edge_dark=0.18, edge_px=40)


# ------------------------------------------------------------------------------------------- pen
class Glazier(TF.Carpenter):
    """A round lead pencil run along a rule: straight runs a hair past their corners, even in width; a red
    crayon for the marks (red())."""
    def __init__(self, col=LEAD, width=3.2):
        super().__init__(col=col, width=width)

    def line(self, pts, seed=0, closed=True, width=None, col=None, dashed=False, over=True, layer=None, flat=False):
        return super().line(pts, seed, closed, width, col, dashed, over, layer, flat=False)

    def red(self, pts, seed=0, closed=False, width=4.0, dashed=False):
        super().line(pts, seed, closed, width, CRAYON, dashed, over=False, layer=self.n, flat=False)


# ------------------------------------------------------------------------------------------- drawings
def inverted_hammer(pen, c, s, col=CRAYON, seed=0, w=3.4):
    """The sign the brothers put on doors nobody else may pass: a hammer hung head down, drawn quick in red."""
    x, y = c
    pts_h = [(x, y - s), (x, y + s * 0.35)]
    pen.red(pts_h, seed=seed, width=w) if hasattr(pen, 'red') else _st(pen, pts_h, w, col, seed)
    head = [(x - s * 0.62, y + s * 0.35), (x + s * 0.62, y + s * 0.35), (x + s * 0.62, y + s * 0.95), (x - s * 0.62, y + s * 0.95)]
    pen.red(head, seed=seed + 1, closed=True, width=w) if hasattr(pen, 'red') else _st(pen, head, w, col, seed + 1, closed=True)
    return (x - s * 0.7, y - s * 1.05, x + s * 0.7, y + s * 1.05)


def stone_brother(pen, c, r, col=LEAD, seed=0, w=2.4):
    """A statue on its round pedestal, seen from above as a plan shows it: the pedestal's ring, the figure's
    hood a small ring inside it, shaded."""
    x, y = c
    ring = [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24)[:-1]]
    pen.line(ring, seed=seed, closed=True, width=w, layer=pen.n)
    hood = [(x + r * 0.45 * math.cos(a), y + r * 0.45 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16)[:-1]]
    pen.line(hood, seed=seed + 1, closed=True, width=w * 0.9, layer=pen.n)
    for k in range(-2, 3):                         # pencil shading across the hood
        pen.line([(x - r * 0.32, y + k * r * 0.14 - r * 0.1), (x + r * 0.32, y + k * r * 0.14 + r * 0.1)], seed=seed + 5 + k, closed=False,
                 width=1.2, layer=pen.n, over=False)
    return (x - r - 4, y - r - 4, x + r + 4, y + r + 4)


def candle(pen, c, s, col, seed=0, w=2.0):
    """A taper candle, lit: the shaft, a run of wax down one side, the flame."""
    x, y = c
    _st(pen, [(x - s * 0.12, y + s), (x - s * 0.12, y - s * 0.4)], w, col, seed, amp=0.2)
    _st(pen, [(x + s * 0.12, y + s), (x + s * 0.12, y - s * 0.4)], w, col, seed + 1, amp=0.2)
    _st(pen, [(x - s * 0.12, y - s * 0.4), (x + s * 0.12, y - s * 0.4)], w * 0.8, col, seed + 2, amp=0.2)
    _st(pen, [(x + s * 0.12, y - s * 0.38), (x + s * 0.2, y - s * 0.1), (x + s * 0.17, y + s * 0.15)], w * 0.8, col, seed + 3, amp=0.2)
    _st(pen, [(x, y - s * 0.42), (x, y - s * 0.55)], w * 0.7, col, seed + 4, amp=0.1)
    fl = [(x, y - s * 1.05), (x + s * 0.13, y - s * 0.78), (x, y - s * 0.58), (x - s * 0.13, y - s * 0.78)]
    _st(pen, fl, w * 0.9, col, seed + 5, closed=True, amp=0.2)
    _st(pen, [(x - s * 0.35, y + s), (x + s * 0.35, y + s)], w, col, seed + 6, amp=0.2)          # the stick it stands in
    return (x - s * 0.4, y - s * 1.1, x + s * 0.4, y + s * 1.05)


def ladder_down(pen, c, s, col, seed=0, w=2.2, rungs=6, fade=True):
    """A ladder going down a shaft, drawn as he looked down it: the rails closing in toward the bottom, the
    rungs shorter and fainter as they go, the dark below them scribbled."""
    x, y = c
    for k in range(rungs + 1):
        t = k / rungs
        half = s * (0.45 - 0.22 * t); yy = y - s + t * s * 1.6
        al = 1 - 0.65 * t if fade else 1
        colk = tuple(int(255 - (255 - v) * al) for v in col)
        if k < rungs: _st(pen, [(x - half, yy), (x + half, yy)], w * (1 - 0.4 * t), colk, seed + k, amp=0.2)
    _st(pen, [(x - s * 0.45, y - s), (x - s * 0.23, y + s * 0.6)], w, col, seed + 20, amp=0.25)
    _st(pen, [(x + s * 0.45, y - s), (x + s * 0.23, y + s * 0.6)], w, col, seed + 21, amp=0.25)
    r = random.Random(seed)
    for k in range(14):                                     # the dark at the bottom
        yy = y + s * 0.62 + k * s * 0.03
        _st(pen, [(x - s * 0.24 + r.uniform(-2, 2), yy), (x + s * 0.24 + r.uniform(-2, 2), yy + r.uniform(-2, 2))], w * 0.6, col, seed + 40 + k, amp=0.3)
    return (x - s * 0.5, y - s * 1.05, x + s * 0.5, y + s * 1.05)


def open_altar(pen, c, s, col, seed=0, w=2.4):
    """The great chapel's altar as he saw it after: the block slid aside on its runners, the hole under it,
    a ladder's top rungs showing in the hole. Side on, quick."""
    x, y = c
    top = [(x - s, y - s * 0.3), (x + s * 0.2, y - s * 0.3), (x + s * 0.2, y + s * 0.5), (x - s, y + s * 0.5)]        # the block, slid left
    _st(pen, top, w, col, seed, closed=True, amp=0.3)
    _st(pen, [(x - s, y - s * 0.3), (x - s * 0.8, y - s * 0.48), (x + s * 0.4, y - s * 0.48), (x + s * 0.2, y - s * 0.3)], w, col, seed + 1, amp=0.3)
    _st(pen, [(x + s * 0.4, y - s * 0.48), (x + s * 0.4, y + s * 0.32), (x + s * 0.2, y + s * 0.5)], w, col, seed + 2, amp=0.3)
    hole = [(x + s * 0.32, y + s * 0.62), (x + s * 1.1, y + s * 0.62), (x + s * 1.22, y + s * 0.82), (x + s * 0.44, y + s * 0.82)]
    _st(pen, hole, w, col, seed + 3, closed=True, amp=0.3)
    for k in range(7):
        t = k / 6
        _st(pen, [(x + s * (0.4 + 0.06 * t), y + s * (0.66 + 0.13 * t)), (x + s * (1.14 + 0.06 * t), y + s * (0.66 + 0.13 * t))], w * 0.6, col, seed + 5 + k, amp=0.2)
    for k in (0, 1):                                          # the ladder's top in the hole
        _st(pen, [(x + s * (0.62 + 0.3 * k), y + s * 0.5), (x + s * (0.66 + 0.3 * k), y + s * 0.82)], w * 0.9, col, seed + 15 + k, amp=0.2)
    _st(pen, [(x + s * 0.62, y + s * 0.6), (x + s * 0.92, y + s * 0.6)], w * 0.8, col, seed + 18, amp=0.2)
    _st(pen, [(x - s * 1.3, y + s * 0.5), (x + s * 1.4, y + s * 0.5)], w * 0.8, col, seed + 19, amp=0.3)               # the floor
    return (x - s * 1.35, y - s * 0.55, x + s * 1.45, y + s * 0.9)
