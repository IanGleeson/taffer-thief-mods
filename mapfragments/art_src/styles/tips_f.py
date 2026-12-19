"""Two-pages pass (2026-12-18), Cragscleft: the mines page (page A, m3_mines.py) and what the barracks page
(page B, m3b_barracks.py) gets in place of the lightning posts that moved to it.
  docket       paper: the back of a printed ore tally from the mine office, the form showing through
               backwards, coal dust worked into it, folded in four for a coat pocket
  Carpenter    a pen: a flat carpenter's pencil (the line goes thick and thin with the way it runs, the corners
               run past) and a stick of red keel, the quarryman's marking chalk, both with the paper's tooth
  coil_towers  the Hammers' two coil towers with the spark between, quick carpenter's pencil, the spark in keel
  cage_section the lift shaft drawn on end: the headframe, the cage, a landing at each level, numbered
  pick_shovel  a crossed pick and shovel, the miners' mark, quick pencil
  crude_eye    Dikket's burnt-stick drawing of a periscope eye on its pole (barracks page)
Every drawing works at page px c, about s px from the middle to the edge, and returns its box (for lay.block)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import kit as S
import inkmap as K

W, H = S.W, S.H
K.FONT.update(jah=os.path.join(S.ART, 'fonts', 'JustAnotherHand-Regular.ttf'))   # the foreman's hand
GRAPH = (58, 58, 64)          # carpenter's pencil
KEEL = (166, 60, 42)          # red keel (marking chalk)


# ------------------------------------------------------------------------------------------- paper
def docket(seed=41):
    """The back of a printed ore tally: buff office paper, the form's rules and headings showing through
    backwards, coal dust rubbed in (worst at the edges and where it was held), folded in four."""
    rng = np.random.default_rng(seed)
    img = S._base((214, 204, 182), seed, var=0.10, scale=340, grain=0.03)
    back = Image.new('L', (W, H), 0); d = ImageDraw.Draw(back)
    big = ImageFont.truetype(os.path.join(S.ART, 'fonts', 'CARLETON_HEADLINE_FONT.ttf'), 74)
    small = ImageFont.truetype(os.path.join(S.ART, 'fonts', 'FOOTLIGHT_SUBHEADER_FONT.ttf'), 34)
    d.text((300, 150), 'TALLY  OF  ORE  RAISED', font=big, fill=255)
    heads = ['DAY', 'SHIFT', 'LEVEL', 'CARTS', 'WEIGHT', 'OVERMAN']
    xs = [240, 420, 640, 860, 1100, 1420, 1960]
    for i, h in enumerate(heads): d.text((xs[i] + 20, 290), h, font=small, fill=255)
    for x in xs: d.line([(x, 280), (x, H - 170)], fill=255, width=3)
    for y in range(345, H - 160, 46): d.line([(240, y), (1960, y)], fill=255, width=2)
    back = back.transpose(Image.Transpose.FLIP_LEFT_RIGHT).filter(ImageFilter.GaussianBlur(3.2))
    b = np.asarray(back).astype(np.float32) / 255 * 0.045
    img = img * (1 - b[..., None])
    # coal dust: blotchy grey, heavier toward the edges and the lower right (where it was held)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    edge = np.clip(1 - np.minimum.reduce([xx, yy, W - xx, H - yy]) / 260, 0, 1) ** 1.6
    held = np.exp(-(((xx - W * 0.86) / 360) ** 2 + ((yy - H * 0.82) / 260) ** 2))
    dust = np.clip(K.noise(H, W, 110, seed + 3) - 0.42, 0, 1) * (0.35 + 1.1 * edge + 0.9 * held)
    dust = cv2.GaussianBlur(dust.astype(np.float32), (0, 0), 6.0)
    img = img * (1 - 0.28 * np.clip(dust, 0, 1)[..., None])
    specks = (rng.random((H, W)) > 0.99998).astype(np.float32)       # a few grains of coal
    specks = cv2.GaussianBlur(cv2.dilate(specks, np.ones((3, 3), np.uint8)), (0, 0), 1.0)
    img *= (1 - 0.35 * np.clip(specks * 3, 0, 1))[..., None]
    for fx, fy in ((W // 2 + 14, None), (None, H // 2 - 10)):        # folded in four
        if fx: img *= (1 - 0.06 * np.exp(-((xx - fx) / 6) ** 2) + 0.03 * np.exp(-((xx - fx - 9) / 5) ** 2))[..., None]
        if fy: img *= (1 - 0.06 * np.exp(-((yy - fy) / 6) ** 2) + 0.03 * np.exp(-((yy - fy - 9) / 5) ** 2))[..., None]
    poly = S.torn(46, seed, lo=7, hi=3)
    return S._finish(np.clip(img, 0, 1), poly, edge_dark=0.32, edge_px=55)


# ------------------------------------------------------------------------------------------- pen
class Carpenter(S.Pen2):
    """A flat carpenter's pencil: broad and soft, thick across its flat and thin along its edge, so a line
    swells and thins with the way it runs; straight runs go past their corners. keel(): red marking chalk."""
    def __init__(self, col=GRAPH, width=5.0, lead=0.6):
        super().__init__('carpenter', col=col, width=width); self.lead = lead

    def _run(self, a, b, w, col, alpha, layer=None, flat=True):
        d = (layer or self.c).d
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        ww = w * (0.45 + 0.55 * abs(math.sin(ang - self.lead))) if flat else w * 0.8
        d.line([(a[0] * 2, a[1] * 2), (b[0] * 2, b[1] * 2)], fill=col + (alpha,), width=max(2, int(ww * 2)))
        r = ww * 0.8
        d.ellipse([b[0] * 2 - r, b[1] * 2 - r, b[0] * 2 + r, b[1] * 2 + r], fill=col + (alpha,))

    def line(self, pts, seed=0, closed=True, width=None, col=None, dashed=False, over=True, layer=None, flat=True):
        """A pencil line through pts: each run a little off, past its ends at corners, drawn twice over."""
        r = random.Random(seed); w = width or self.width; col = col or self.col
        P = [np.array(p, float) for p in pts]
        n = len(P); m = n if closed else n - 1
        for k in range(m):
            a, b = P[k], P[(k + 1) % n]
            L = np.linalg.norm(b - a)
            if L < 1.5: continue
            u = (b - a) / L
            for pas in range(2 if over and r.random() < 0.55 else 1):
                o = np.array([r.uniform(-0.7, 0.7), r.uniform(-0.7, 0.7)]) * (1 + pas)
                ext = r.uniform(1, 6) if L > 28 else 0.3
                p0, p1 = a - u * ext + o, b + u * ext * 0.6 + o
                if dashed:
                    nd = max(1, int(L / 16))
                    for j in range(0, nd, 2):
                        q0 = p0 + (p1 - p0) * j / nd; q1 = p0 + (p1 - p0) * min(1, (j + 1) / nd)
                        self._run(q0, q1, w * (0.8 if pas else 1), col, 150 if pas else 225, layer, flat)
                else:
                    self._run(p0, p1, w * (0.6 if pas else 1), col, 110 if pas else 245, layer, flat)

    def walls(self, mask, eps=2.2, min_area=120, seed=0, dashed=False, width=None, col=None):
        for i, c in enumerate(K.contours(mask, eps=eps, min_area=min_area)):
            self.line(c, seed + i * 7, True, width, col, dashed)

    def keel(self, pts, seed=0, closed=False, width=6.0, dashed=False):
        """Red keel: a chalky line on the notes layer (it goes over the pencil)."""
        self.line(pts, seed, closed, width, KEEL, dashed, over=False, layer=self.n, flat=False)

    def ticks(self, mask, spacing=16, length=16, seed=0, col=None, inward=False):
        """Short strokes off the edge of mask, outward (the faces of the cut) or inward."""
        out = cv2.dilate(mask, np.ones((3, 3), np.uint8)); r = random.Random(seed); col = col or self.col
        for c in K.contours(mask, eps=1.0, min_area=200):
            P = K.wobble(c, 0, 0, step=spacing)
            for k in range(len(P)):
                a, b = P[k], P[(k + 1) % len(P)]
                t = b - a; L = np.linalg.norm(t)
                if L < 1: continue
                nrm = np.array([-t[1], t[0]]) / L
                for sgn in (1, -1):
                    q = a + nrm * sgn * 4
                    inside = 0 <= int(q[1]) < H and 0 <= int(q[0]) < W and out[int(q[1]), int(q[0])]
                    if inside == inward and 0 <= int(q[1]) < H and 0 <= int(q[0]) < W:
                        e = a + nrm * sgn * length * r.uniform(0.55, 1.1) + t / L * r.uniform(-2, 2)
                        self._run(a, e, 2.6, col, 170)
                        break

    def compose(self, paper):
        """The finished page (use this, not kit.finish): graphite broken up by the paper's tooth with a faint
        smear round it, then the writing and marks, the keel chalkier still."""
        base = Image.fromarray((np.clip(paper, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
        lay = np.asarray(self.c.layer.resize((W, H), Image.LANCZOS)).astype(np.float32)
        tooth = np.random.default_rng(5).random((H, W)).astype(np.float32)
        lay[..., 3] *= np.clip(0.68 + 0.5 * K.noise(H, W, 2, 61, 2), 0, 1) * np.where(tooth < 0.1, 0.5, 1.0)
        smear = cv2.GaussianBlur(lay[..., 3], (0, 0), 5) * 0.12
        sm = np.zeros_like(lay); sm[..., :3] = self.col; sm[..., 3] = smear
        out = Image.alpha_composite(base, Image.fromarray(sm.clip(0, 255).astype(np.uint8)))
        out = Image.alpha_composite(out, Image.fromarray(lay.clip(0, 255).astype(np.uint8)))
        notes = np.asarray(self.n.layer.resize((W, H), Image.LANCZOS)).astype(np.float32)
        red = (notes[..., 0] > notes[..., 2] + 40)
        notes[..., 3] *= np.where(red, np.clip(0.55 + 0.6 * K.noise(H, W, 2, 63, 2), 0, 1) * np.where(tooth < 0.2, 0.5, 1.0),
                                  np.clip(0.7 + 0.4 * K.noise(H, W, 2, 67, 2), 0, 1))
        return Image.alpha_composite(out, Image.fromarray(notes.clip(0, 255).astype(np.uint8))).convert('RGB')


def write(pen, xy, s, size, col=GRAPH, seed=0, angle=0):
    """The foreman's hand: plain, upright, a little uneven."""
    S.hand_text(pen, xy, s, 'jah', size, col, 0.7, seed, angle)


# ------------------------------------------------------------------------------------------- drawings
def _box(pts, pad=6):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)


def _xf(c, s):
    return lambda pts: [(c[0] + x * s, c[1] + y * s) for x, y in pts]


def _ln(pen, pts, w, col, seed, closed=False, amp=0.5):
    pen.n.stroke([tuple(map(float, p)) for p in pts], w, col, amp=amp, seed=seed, closed=closed, taper=not closed)


def coil_towers(pen, c, s, col=GRAPH, spark=KEEL, seed=0, w=2.6):
    """Two coil towers side on, a little apart: a stepped stone foot, the tapering column wound with rings,
    a ball on top, and the spark jumping between the balls in keel."""
    r = random.Random(seed); T = _xf(c, s)
    for k, cx in enumerate((-0.62, 0.62)):
        foot = [(cx - 0.26, 1.0), (cx - 0.26, 0.84), (cx - 0.19, 0.84), (cx - 0.19, 0.72), (cx + 0.19, 0.72), (cx + 0.19, 0.84),
                (cx + 0.26, 0.84), (cx + 0.26, 1.0)]
        _ln(pen, T(foot), w, col, seed + k, amp=0.4)
        _ln(pen, T([(cx - 0.15, 0.72), (cx - 0.07, -0.62)]), w, col, seed + 10 + k, amp=0.4)
        _ln(pen, T([(cx + 0.15, 0.72), (cx + 0.07, -0.62)]), w, col, seed + 20 + k, amp=0.4)
        for j in range(9):                                   # the windings
            y = 0.6 - j * 0.135; hw = 0.15 - (0.6 - y) / 1.34 * 0.08 + 0.03
            _ln(pen, T([(cx - hw, y + 0.02), (cx + hw, y - 0.02)]), w * 0.8, col, seed + 30 + j + 9 * k, amp=0.3)
        pts = [(cx + 0.13 * math.cos(a), -0.74 + 0.12 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16)]
        _ln(pen, T(pts), w, col, seed + 50 + k, closed=True, amp=0.2)
    zig, x = [], -0.48                                       # the spark
    while x < 0.48:
        zig.append((x, -0.78 + r.uniform(-0.1, 0.1))); x += r.uniform(0.07, 0.12)
    zig.append((0.48, -0.76))
    _ln(pen, T(zig), w * 1.6, spark, seed + 60, amp=0.2)
    for k in range(4):                                        # little sparks off it
        x0 = r.uniform(-0.4, 0.4); _ln(pen, T([(x0, -0.8), (x0 + r.uniform(-0.08, 0.08), -0.95 + r.uniform(-0.04, 0.04))]), w * 0.8, spark, seed + 70 + k, amp=0.1)
    return _box(T([(-0.95, -1.0), (0.95, -1.0), (0.95, 1.02), (-0.95, 1.02)]))


def cage_section(pen, top, bottom, x, stops, col=GRAPH, seed=0, w=2.6, font_size=34):
    """The shaft on end: two walls from the headframe down, a landing stub at each stop (y px, label), the cage
    hanging at the first stop on its rope. Returns the box."""
    r = random.Random(seed); hw = 34
    _ln(pen, [(x - hw, top), (x - hw, bottom)], w, col, seed + 1, amp=0.6)
    _ln(pen, [(x + hw, top), (x + hw, bottom)], w, col, seed + 2, amp=0.6)
    _ln(pen, [(x - hw - 18, bottom), (x + hw + 18, bottom)], w, col, seed + 3, amp=0.6)
    _ln(pen, [(x - hw - 20, top - 70), (x, top - 104), (x + hw + 20, top - 70)], w, col, seed + 4, amp=0.4)       # headframe
    _ln(pen, [(x - hw - 20, top - 70), (x - hw, top)], w, col, seed + 5, amp=0.4)
    _ln(pen, [(x + hw + 20, top - 70), (x + hw, top)], w, col, seed + 6, amp=0.4)
    wheel = [(x + 13 * math.cos(a), top - 92 + 13 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14)]
    _ln(pen, wheel, w * 0.9, col, seed + 7, closed=True, amp=0.2)
    y0 = stops[0][0]
    _ln(pen, [(x, top - 92), (x, y0 - 40)], w * 0.7, col, seed + 8, amp=0.2)                                     # the rope
    cage = [(x - hw + 7, y0 - 40), (x + hw - 7, y0 - 40), (x + hw - 7, y0 + 2), (x - hw + 7, y0 + 2)]
    _ln(pen, cage, w, col, seed + 9, closed=True, amp=0.3)
    _ln(pen, [(x - hw + 7, y0 - 40), (x + hw - 7, y0 + 2)], w * 0.7, col, seed + 10, amp=0.2)
    _ln(pen, [(x + hw - 7, y0 - 40), (x - hw + 7, y0 + 2)], w * 0.7, col, seed + 11, amp=0.2)
    for k, y in enumerate(np.arange(y0 + 36, bottom - 10, 44)):          # the timber sets down the shaft
        _ln(pen, [(x - hw + 3, y), (x + hw - 3, y + r.uniform(-2, 2))], w * 0.55, col, seed + 40 + k, amp=0.3)
    boxes = []
    for i, (y, side) in enumerate(stops):
        sx = x + hw if side > 0 else x - hw
        _ln(pen, [(sx, y + 4), (sx + side * 70, y + 4 + r.uniform(-2, 2))], w, col, seed + 20 + i, amp=0.5)
        boxes.append((sx, y))
    return (x - hw - 24, top - 110, x + hw + 24, bottom + 8), boxes


def pick_shovel(pen, c, s, col=GRAPH, seed=0, w=2.4):
    """A crossed pick and shovel: the miners' mark."""
    T = _xf(c, s)
    _ln(pen, T([(-0.86, 0.86), (0.5, -0.5)]), w, col, seed + 1, amp=0.3)                                # pick handle
    head = [(-0.12, -1.0), (0.2, -0.8), (0.5, -0.5), (0.8, -0.2), (1.0, 0.12)]                          # its head, curved, both ends pointed
    _ln(pen, T(head), w * 1.5, col, seed + 2, amp=0.15)
    _ln(pen, T([(0.86, 0.86), (-0.42, -0.42)]), w, col, seed + 3, amp=0.3)                              # shovel shaft
    blade = [(-0.42, -0.42), (-0.3, -0.62), (-0.52, -0.96), (-0.96, -0.52), (-0.62, -0.3)]
    _ln(pen, T(blade), w, col, seed + 4, closed=True, amp=0.3)
    _ln(pen, T([(0.72, 1.0), (1.0, 0.72)]), w, col, seed + 5, amp=0.2)                                   # the grip
    return _box(T([(-1, -1), (1, -1), (1, 1), (-1, 1)]))


def crude_eye(pen, c, s, col=S.CHAR, seed=0, w=5.0):
    """Dikket's eye on a pole: a thick post on a lumpy foot, a round head with a black eye in it, a hood over
    it, and three hard strokes for the light it throws, everything gone over twice."""
    r = random.Random(seed)
    for g in range(2):
        j = lambda pts: [(x + r.uniform(-0.03, 0.03), y + r.uniform(-0.03, 0.03)) for x, y in pts]
        T = _xf(c, s); k = 1 if g == 0 else 0.7
        _ln(pen, T(j([(-0.05, 1.0), (0.03, 0.55), (-0.04, 0.1), (0.0, -0.32)])), w * 1.1 * k, col, seed + g, amp=1.6)
        _ln(pen, T(j([(-0.4, 1.02), (-0.22, 0.86), (0.18, 0.88), (0.38, 1.0)])), w * k, col, seed + 2 + g, amp=1.6)
        head = [(0.02 + 0.31 * math.cos(a) * (1 + 0.08 * math.sin(3 * a + seed)), -0.6 + 0.28 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)]
        _ln(pen, T(j(head)), w * k, col, seed + 4 + g, closed=True, amp=1.4)
        _ln(pen, T(j([(-0.4, -0.68), (-0.14, -1.0), (0.28, -0.95), (0.42, -0.66)])), w * 0.9 * k, col, seed + 6 + g, amp=1.4)
    T = _xf(c, s)
    eye = [(0.08 + 0.12 * math.cos(a), -0.6 + 0.12 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 10)]
    pen.n.fill(T(eye), col, 230)
    for k, (dy, L) in enumerate(((-0.2, 0.62), (0.0, 0.75), (0.2, 0.6))):     # the light it throws
        _ln(pen, T([(0.42, -0.6 + dy * 0.4), (0.42 + L, -0.6 + dy * 1.9)]), w * 0.75, col, seed + 20 + k, amp=1.4)
    return _box(T([(-0.45, -1.02), (1.2, -1.02), (1.2, 1.05), (-0.45, 1.05)]), pad=8)
