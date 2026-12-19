"""Style kit for map pages drawn by different hands (2026-12-16 mock-ups): papers, pens and marks.
Each style is a (paper, pen, hand) set chosen to suit who drew the page:
  ledger   - a servant's household account book: ruled lines, red margin, money columns; neat brown ink
  wrapping - a prisoner's scrap of grey-brown wrapping paper; a burnt stick (charcoal), smudged
  thin     - cheap thin paper with print showing through from the other side; graphite pencil
Pages are 2208x1440 like the others (frag.W, frag.H). Run with the ComfyUI python (cv2)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.path.insert(0, ART)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import frag as G
import inkmap as K

W, H = G.W, G.H
K.FONT.update(delphin=os.path.join(ART, 'fonts', 'Delphin-Two.otf'),
              symbol=r'C:\Windows\Fonts\seguisym.ttf')

BROWN_INK = (78, 46, 24)
GRAPHITE = (48, 48, 54)
CHAR = (26, 24, 22)


def _edge_mask(poly, soft=2.0):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array(poly, np.int32)], 255)
    return cv2.GaussianBlur(m, (0, 0), soft).astype(np.float32) / 255


def _finish(img, poly, shade=(10, 9, 8), edge_dark=0.25, edge_px=40, seed=0):
    """Cut the sheet to its outline on the map frame's black, darkening a little toward the edge."""
    m = _edge_mask(poly)
    dist = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    e = np.clip(1 - dist / edge_px, 0, 1) ** 2 * edge_dark
    img = img * (1 - e[..., None])
    bg = np.array(shade, np.float32) / 255
    return img * m[..., None] + bg * (1 - m[..., None])


def torn(margin, seed, lo=24, hi=5):
    """Sheet outline torn by hand: slow wander (lo px) plus a little fine raggedness (hi px)."""
    rng = np.random.default_rng(seed)
    pts = []
    corners = [(margin, margin), (W - margin, margin), (W - margin, H - margin), (margin, H - margin)]
    for i in range(4):
        a, b = np.array(corners[i], float), np.array(corners[(i + 1) % 4], float)
        L = np.linalg.norm(b - a); n = int(L / 6)
        nrm = np.array([-(b - a)[1], (b - a)[0]]) / L
        k = max(4, n // 40)
        slow = np.interp(np.linspace(0, k, n), np.arange(k + 1), rng.normal(0, 1, k + 1)) * lo
        fine = rng.normal(0, 1, n) * hi * 0.5 + np.interp(np.linspace(0, n // 6, n), np.arange(n // 6 + 1), rng.normal(0, 1, n // 6 + 1)) * hi
        for j in range(n):
            t = j / n
            pts.append(tuple(a + (b - a) * t + nrm * (slow[j] + fine[j]) * (np.sin(math.pi * t) ** 0.3)))
    return pts


# ---------------------------------------------------------------------------- papers
def ledger(seed=1):
    """A page from a household account book: cream, ruled pale blue, red margin and money columns,
    faded pencil sums in places, one fold across, cut edges (slightly worn)."""
    rng = np.random.default_rng(seed)
    img = np.ones((H, W, 3), np.float32) * (np.array([236, 226, 198], np.float32) / 255)
    img *= (0.94 + 0.08 * K.noise(H, W, 380, seed))[..., None]
    img += (rng.random((H, W, 1)).astype(np.float32) - 0.5) * 0.02
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for y in range(150, H - 60, 46):
        d.line([(60, y), (W - 60, y)], fill=(120, 150, 190, 70), width=2)
    for x, col in ((230, (180, 60, 50, 110)), (W - 330, (180, 60, 50, 90)), (W - 230, (180, 60, 50, 70)), (W - 130, (180, 60, 50, 90))):
        d.line([(x, 60), (x, H - 60)], fill=col, width=3)
    ft = ImageFont.truetype(K.FONT['hand'], 30)
    r = random.Random(seed)
    for y in range(196, H - 120, 46):          # faint old sums in the money columns
        if r.random() < 0.55:
            d.text((W - 320, y - 34), '%d . %02d' % (r.randint(1, 40), r.randint(0, 11)), font=ft, fill=(90, 80, 70, 55))
    lay = lay.filter(ImageFilter.GaussianBlur(0.6))
    a = np.asarray(lay).astype(np.float32) / 255
    img = img * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]
    # a fold across the middle: a soft shadow and a light ridge
    fy = H // 2 + 20
    yy = np.arange(H, dtype=np.float32)[:, None]
    img *= (1 - 0.07 * np.exp(-((yy - fy) / 9) ** 2) + 0.03 * np.exp(-((yy - fy + 12) / 6) ** 2))[..., None]
    poly = K.torn_polygon(W, H, 40, seed=seed, rough=2)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.18, edge_px=30)


def wrapping(seed=2):
    """Grey-brown wrapping paper: coarse fibres, creases, a stain, torn all round."""
    rng = np.random.default_rng(seed)
    base = np.array([150, 136, 116], np.float32) / 255
    img = np.ones((H, W, 3), np.float32) * base
    img *= (0.93 + 0.1 * K.noise(H, W, 420, seed))[..., None]
    fib = np.zeros((H, W), np.uint8)
    for _ in range(2600):                       # fibres
        x, y = rng.integers(0, W), rng.integers(0, H)
        a = rng.uniform(0, math.pi); L = rng.uniform(8, 40)
        cv2.line(fib, (int(x), int(y)), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), int(rng.integers(30, 90)), 1, cv2.LINE_AA)
    img *= (1 - fib.astype(np.float32)[..., None] / 255 * 0.25)
    img += (rng.random((H, W, 1)).astype(np.float32) - 0.5) * 0.05
    cr = np.zeros((H, W), np.float32)          # creases: a few long faint lines
    for _ in range(5):
        p0 = (int(rng.integers(0, W)), int(rng.integers(0, H))); a = rng.uniform(0, math.pi)
        p1 = (int(p0[0] + 3000 * math.cos(a)), int(p0[1] + 3000 * math.sin(a))); p0 = (int(p0[0] - 3000 * math.cos(a)), int(p0[1] - 3000 * math.sin(a)))
        L = np.linspace(0, 1, 60); wob = np.interp(L, np.linspace(0, 1, 7), rng.normal(0, 14, 7))
        pts = np.array([[p0[0] + (p1[0] - p0[0]) * t - math.sin(a) * o, p0[1] + (p1[1] - p0[1]) * t + math.cos(a) * o] for t, o in zip(L, wob)], np.int32)
        cv2.polylines(cr, [pts], False, 1.0, 3, cv2.LINE_AA)
    cr = cv2.GaussianBlur(cr, (0, 0), 3)
    img *= (1 - 0.12 * cr)[..., None]
    st = np.clip((K.noise(H, W, 220, seed + 5) - 0.62) * 4, 0, 1)   # a damp stain
    img *= (1 - 0.18 * st)[..., None]
    poly = torn(60, seed, lo=26, hi=6)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.35, edge_px=50)


def thin(seed=3, show='THE CITY WATCH GIVES NOTICE'):
    """Cheap thin paper, off-white, with the print on its other side showing through backwards."""
    rng = np.random.default_rng(seed)
    img = np.ones((H, W, 3), np.float32) * (np.array([226, 222, 208], np.float32) / 255)
    img *= (0.95 + 0.06 * K.noise(H, W, 300, seed))[..., None]
    img += (rng.random((H, W, 1)).astype(np.float32) - 0.5) * 0.025
    back = Image.new('L', (W, H), 0); d = ImageDraw.Draw(back)
    big = ImageFont.truetype(os.path.join(ART, 'fonts', 'CARLETON_HEADLINE_FONT.ttf'), 90)
    small = ImageFont.truetype(os.path.join(ART, 'fonts', 'FOOTLIGHT_SUBHEADER_FONT.ttf'), 40)
    d.text((260, 160), show, font=big, fill=255)
    r = random.Random(seed)
    words = 'by order of the baron all persons found abroad after the bells will be held and questioned at the watch house'.split()
    for y in range(380, H - 160, 62):
        d.text((260, y), ' '.join(r.choice(words) for _ in range(14)), font=small, fill=255)
    back = back.transpose(Image.Transpose.FLIP_LEFT_RIGHT).filter(ImageFilter.GaussianBlur(5))
    b = np.asarray(back).astype(np.float32) / 255 * 0.03
    img = img * (1 - b[..., None])
    poly = K.torn_polygon(W, H, 40, seed=seed, rough=6)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.15, edge_px=25)


# ---------------------------------------------------------------------------- pens
class Pen:
    """Draws walls (contours of a floor mask) and notes in one hand, onto its own layer."""
    def __init__(self, kind):
        self.kind = kind
        self.c = K.Canvas(W, H)          # strokes
        self.n = K.Canvas(W, H)          # writing and marks

    def walls(self, mask, eps=1.6, min_area=120, seed=0, dashed=False):
        cs = K.contours(mask, eps=eps if self.kind != 'pencil' else 3.0, min_area=min_area)
        for i, c in enumerate(cs):
            s = seed + i * 7
            if self.kind == 'ink':
                self.c.stroke(c, 3.0 + 0.8 * random.Random(s).random(), BROWN_INK, amp=0.6, seed=s)
            elif self.kind == 'charcoal':
                self.charcoal_line(c, s)
            elif self.kind == 'pencil':
                self.pencil_poly(c, s, dashed)

    def charcoal_line(self, c, seed, width=9, closed=True):
        """One continuous wobbly line (the grain and smudge are added in compose)."""
        P = K.wobble(c, 2.2, seed, step=4, closed=closed)
        r = random.Random(seed)
        w = width * r.uniform(0.8, 1.15)
        pts = [tuple(p * 2) for p in P]
        self.c.d.line(pts, fill=CHAR + (255,), width=int(w * 2), joint='curve')

    def pencil_poly(self, c, seed, dashed=False):
        """Sketchy: each straight run drawn twice, a little off, running past the corners."""
        r = random.Random(seed)
        n = len(c)
        for k in range(n):
            a, b = np.array(c[k], float), np.array(c[(k + 1) % n], float)
            L = np.linalg.norm(b - a)
            if L < 2: continue
            u = (b - a) / L
            for pas in range(2):
                o = np.array([r.uniform(-1.6, 1.6), r.uniform(-1.6, 1.6)])
                ext = r.uniform(3, 12) if L > 30 else 0
                p0, p1 = a - u * ext + o, b + u * ext + o
                if dashed:
                    m = int(L // 18)
                    for j in range(0, max(1, m), 2):
                        q0 = p0 + (p1 - p0) * j / max(1, m); q1 = p0 + (p1 - p0) * min(1, (j + 1) / max(1, m))
                        self.c.d.line([tuple(q0 * 2), tuple(q1 * 2)], fill=GRAPHITE + (200,), width=6)
                else:
                    self.c.d.line([tuple(p0 * 2), tuple(p1 * 2)], fill=GRAPHITE + (150 if pas else 215,), width=5 if pas else 7)

    def blots(self, n, seed=0, box=(400, 200, 1700, 1300)):
        """A few small ink blots where the pen rested."""
        r = random.Random(seed)
        for _ in range(n):
            x, y = r.uniform(box[0], box[2]), r.uniform(box[1], box[3]); rr = r.uniform(2.5, 6)
            self.c.d.ellipse([(x - rr) * 2, (y - rr * 0.8) * 2, (x + rr) * 2, (y + rr * 0.8) * 2], fill=BROWN_INK + (200,))

    def water(self, mask, seed=0):
        """Water as the hand would show it."""
        if self.kind == 'ink':
            G.water_hatch(self.c, mask, spacing=18, amp=2, col=BROWN_INK, width=1.6, seed=seed)
        elif self.kind == 'charcoal':
            ys, xs = np.nonzero(cv2.erode(mask, np.ones((25, 25), np.uint8))[::24, ::24])
            r = random.Random(seed)
            for y, x in zip(ys * 24, xs * 24):        # scribbled zigzags
                if r.random() < 0.6:
                    pts = [(x - 12 + k * 6, y + (6 if k % 2 else -6)) for k in range(5)]
                    self.c.stroke(pts, 6, CHAR, amp=0.6, seed=r.randint(0, 999), closed=False)
        else:
            G.water_hatch(self.c, mask, spacing=24, amp=2, col=GRAPHITE, width=1.4, seed=seed)

    def compose(self, paper):
        """paper (float RGB 0..1) + strokes + writing, each pen with its own texture."""
        base = Image.fromarray((np.clip(paper, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
        lay = self.c.layer.resize((W, H), Image.LANCZOS)
        if self.kind == 'charcoal':
            a = np.asarray(lay).astype(np.float32)
            grain = K.noise(H, W, 3, 41, 2)
            tooth = np.random.default_rng(7).random((H, W)).astype(np.float32)
            a[..., 3] *= np.clip(0.45 + 0.7 * grain, 0, 1) * np.where(tooth < 0.18, 0.35, 1.0)   # the paper's tooth shows through
            smudge = cv2.GaussianBlur(np.asarray(lay)[..., 3].astype(np.float32), (0, 0), 9) * 0.28
            sm = np.zeros_like(a); sm[..., :3] = CHAR; sm[..., 3] = smudge
            base = Image.alpha_composite(base, Image.fromarray(sm.clip(0, 255).astype(np.uint8)))
            lay = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        elif self.kind == 'pencil':
            a = np.asarray(lay).astype(np.float32)
            a[..., 3] *= np.clip(0.6 + 0.5 * K.noise(H, W, 2, 43, 2), 0, 1)
            lay = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        out = Image.alpha_composite(base, lay)
        notes = self.n.layer.resize((W, H), Image.LANCZOS)
        if self.kind == 'charcoal':
            a = np.asarray(notes).astype(np.float32)
            a[..., 3] *= np.clip(0.6 + 0.55 * K.noise(H, W, 3, 47, 2), 0, 1)
            notes = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        elif self.kind == 'pencil':
            a = np.asarray(notes).astype(np.float32)
            a[..., 3] *= np.clip(0.65 + 0.45 * K.noise(H, W, 2, 49, 2), 0, 1)
            notes = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        return Image.alpha_composite(out, notes)


# ---------------------------------------------------------------------------- marks
def circled_number(pen, c, num, col=BROWN_INK, r=24):
    pen.n.circle(c, r, col, 3, seed=num * 3)
    pen.n.text(c, str(num), 'delphin', 34, col)


def scratched_x(pen, c, size=30, seed=0):
    r = random.Random(seed)
    for k in range(2):
        for s in (-1, 1):
            o = r.uniform(-3, 3)
            pen.n.stroke([(c[0] - size + o, c[1] - size * s), (c[0] + size + o, c[1] + size * s)], 7, CHAR, amp=1.0, seed=seed + k * 5 + s, closed=False)


def tally(pen, xy, n, seed=0, h=46):
    """Prisoner's tally: groups of four strokes with a fifth across."""
    x, y = xy
    r = random.Random(seed)
    for g in range(n // 5 + (1 if n % 5 else 0)):
        k = min(5, n - g * 5)
        for i in range(min(k, 4)):
            xx = x + i * 16 + r.uniform(-2, 2)
            pen.n.stroke([(xx, y), (xx + r.uniform(-3, 3), y + h)], 5, CHAR, amp=0.5, seed=seed + g * 10 + i, closed=False)
        if k == 5:
            pen.n.stroke([(x - 8, y + h * 0.75), (x + 62, y + h * 0.2)], 5, CHAR, amp=0.5, seed=seed + g * 10 + 9, closed=False)
        x += 100


def pointing_hand(pen, xy, size=64, col=GRAPHITE, angle=0):
    pen.n.text(xy, '\u261E', 'symbol', size, col, angle=angle)


def rough_text(pen, xy, s, size=52, col=CHAR, seed=0, font='brush'):
    """Crude capitals: each letter on its own, a little up or down and turned."""
    r = random.Random(seed)
    ft = ImageFont.truetype(K.FONT[font], int(size * K.TEXT_SCALE))
    widths = [ft.getlength(ch) for ch in s]
    x = xy[0] - sum(widths) / 2
    for ch, w in zip(s, widths):
        if ch != ' ':
            pen.n.text((x + w / 2, xy[1] + r.uniform(-5, 5)), ch, font, size * r.uniform(0.92, 1.1), col, angle=r.uniform(-7, 7))
        x += w * 1.02


# ============================================================================ more papers (2026-12-16, the other pages)
def _base(col, seed, var=0.08, scale=380, grain=0.025):
    rng = np.random.default_rng(seed)
    img = np.ones((H, W, 3), np.float32) * (np.array(col, np.float32) / 255)
    img *= (1 - var / 2 + var * K.noise(H, W, scale, seed))[..., None]
    img += (rng.random((H, W, 1)).astype(np.float32) - 0.5) * grain
    return img


def _overlay(img, lay, blur=0.6):
    lay = lay.filter(ImageFilter.GaussianBlur(blur)) if blur else lay
    a = np.asarray(lay).astype(np.float32) / 255
    return img * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]


def drillbook(seed=11):
    """A page torn out of a training drill book: printed numbered lines, ripped along the top."""
    img = _base((238, 234, 222), seed)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ft = ImageFont.truetype(os.path.join(ART, 'fonts', 'FOOTLIGHT_SUBHEADER_FONT.ttf'), 26)
    for i, y in enumerate(range(170, H - 60, 52)):
        d.line([(140, y), (W - 80, y)], fill=(110, 120, 150, 80), width=2)
        d.text((92, y - 34), str(i + 1), font=ft, fill=(110, 120, 150, 110))
    d.text((W - 640, 92), 'DRILL  .  FORM  .  REMARKS', font=ft, fill=(110, 120, 150, 120))
    img = _overlay(img, lay)
    poly = torn(44, seed, lo=6, hi=2)
    top = [p for p in poly if p[1] < 120]
    rr = np.random.default_rng(seed + 9)
    jag = np.interp(np.arange(W), np.arange(0, W + 40, 40), rr.normal(0, 9, W // 40 + 2)) + rr.normal(0, 3, W)
    poly = [(x, y + 14 + jag[int(min(W - 1, max(0, x)))] if y < 120 else y) for x, y in poly]   # ripped from the binding
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.12, edge_px=25)


def vellum(seed=12):
    """Old stained vellum: yellow-brown, uneven, big tide-marked stains, rubbed dark at the edges."""
    img = _base((206, 182, 132), seed, var=0.12, scale=420, grain=0.03)
    for k in range(5):
        st = K.noise(H, W, 260, seed + 20 + k)
        m = np.clip((st - 0.66) * 6, 0, 1)
        rim = np.clip(1 - np.abs(st - 0.66) * 30, 0, 1) * 0.5
        img *= (1 - 0.14 * m - 0.03 * rim)[..., None]
    veins = cv2.GaussianBlur((K.noise(H, W, 40, seed + 3) > 0.7).astype(np.float32), (0, 0), 3)
    img *= (1 - 0.05 * veins)[..., None]
    poly = torn(54, seed, lo=30, hi=8)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.55, edge_px=90)


def laid(seed=13):
    """Good writing paper: laid lines and chain lines in the sheet, folded in four, clean cut edges."""
    img = _base((240, 236, 224), seed, var=0.04)
    yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None, :]
    img *= (1 - 0.012 * (np.sin(yy * 2 * math.pi / 7) > 0.6))[..., None]
    img *= (1 - 0.03 * (np.abs(((xx + 30) % 110) - 55) < 1.5))[..., None]
    for fx in (W // 2,):
        img *= (1 - 0.06 * np.exp(-((xx - fx) / 7) ** 2) + 0.025 * np.exp(-((xx - fx - 10) / 5) ** 2))[..., None]
    fy = H // 2
    img *= (1 - 0.06 * np.exp(-((yy - fy) / 7) ** 2) + 0.025 * np.exp(-((yy - fy - 10) / 5) ** 2))[..., None]
    poly = torn(40, seed, lo=1.5, hi=0.6)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.10, edge_px=20)


def cheap(seed=14):
    """Cheap greyish paper with eraser smudges."""
    img = _base((222, 220, 212), seed, var=0.07)
    sm = np.clip((K.noise(H, W, 140, seed + 4) - 0.6) * 3, 0, 1)
    img *= (1 - 0.07 * sm)[..., None]
    poly = torn(42, seed, lo=8, hi=4)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.15, edge_px=30)


GLYPHS = 'circle dot spiral tri eye bars wave'.split()


def glyph_shape(d, kind, x, y, s, col, w=3):
    """A small made-up glyph (not any real script) at (x, y) size s, drawn on ImageDraw d."""
    if kind == 'circle': d.ellipse([x - s, y - s, x + s, y + s], outline=col, width=w)
    elif kind == 'dot': d.ellipse([x - s, y - s, x + s, y + s], outline=col, width=w); d.ellipse([x - s / 4, y - s / 4, x + s / 4, y + s / 4], fill=col)
    elif kind == 'spiral':
        pts = [(x + (s * t / 12) * math.cos(t), y + (s * t / 12) * math.sin(t)) for t in np.linspace(0, 12, 40)]; d.line(pts, fill=col, width=w)
    elif kind == 'tri': d.polygon([(x, y - s), (x + s, y + s), (x - s, y + s)], outline=col, width=w)
    elif kind == 'eye': d.ellipse([x - s, y - s / 2, x + s, y + s / 2], outline=col, width=w); d.ellipse([x - s / 4, y - s / 4, x + s / 4, y + s / 4], fill=col)
    elif kind == 'bars':
        for k in (-1, 0, 1): d.line([(x + k * s / 2, y - s), (x + k * s / 2, y + s)], fill=col, width=w)
    else: d.line([(x - s + i * s / 4, y + (s / 2 if i % 2 else -s / 2)) for i in range(9)], fill=col, width=w)


def glyphback(seed=15):
    """Old warm parchment, the back of a glyph map: rows of its glyphs show through faintly, backwards."""
    img = _base((214, 190, 146), seed, var=0.16, scale=320)
    back = Image.new('L', (W, H), 0); d = ImageDraw.Draw(back)
    r = random.Random(seed)
    for y in range(220, H - 150, 120):
        for x in range(200, W - 200, 90):
            if r.random() < 0.8: glyph_shape(d, r.choice(GLYPHS), x, y, 26, 255, 5)
    back = back.transpose(Image.Transpose.FLIP_LEFT_RIGHT).filter(ImageFilter.GaussianBlur(3.5))
    img *= (1 - np.asarray(back).astype(np.float32)[..., None] / 255 * 0.07)
    poly = torn(50, seed, lo=22, hi=6)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.4, edge_px=70)


def parchment(seed=16):
    """Monastery parchment: smooth warm cream, faint ruling with pricked holes down the side."""
    img = _base((236, 222, 188), seed, var=0.07)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pass                                             # (plain: no ruling)
    img = _overlay(img, lay, 0.4)
    poly = torn(44, seed, lo=4, hi=1.5)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.25, edge_px=50)


def smeared(seed=17):
    """A dirty scrap: grime, a smeared dark-red handprint, torn across one corner."""
    img = _base((196, 188, 170), seed, var=0.2, scale=200, grain=0.04)
    grime = np.clip((K.noise(H, W, 90, seed + 7) - 0.5) * 2, 0, 1)
    img *= (1 - 0.22 * grime)[..., None]
    sm = np.zeros((H, W), np.float32)
    cx, cy = W - 380, 260
    for k in range(5):                              # a smeared hand: palm and dragged fingers
        cv2.line(sm, (cx + k * 34 - 60, cy - 120), (cx + k * 34 - 20, cy + 40), 1.0, 26)
    cv2.ellipse(sm, (cx, cy + 90), (120, 90), 15, 0, 360, 1.0, -1)
    sm = cv2.GaussianBlur(sm, (0, 0), 5) * np.clip(0.3 + 0.9 * K.noise(H, W, 8, seed + 9), 0, 1)
    # (the handprint read as a striped blob in the mock-up: left out; grime and the torn corner stay)
    poly = torn(50, seed, lo=28, hi=9)
    poly = [(x, y) if not (x < 600 and y > H - 500 and (600 - x) + (y - (H - 500)) > 420) else (x + 80, y - 80) for x, y in poly]
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.3, edge_px=60)


def survey(seed=18):
    """A surveyor's sheet: faint squared grid, ruled border, an empty title box."""
    img = _base((234, 232, 216), seed, var=0.05)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x in range(100, W - 90, 40): d.line([(x, 100), (x, H - 100)], fill=(90, 130, 120, 40 if (x - 100) % 200 else 75), width=1)
    for y in range(100, H - 90, 40): d.line([(100, y), (W - 100, y)], fill=(90, 130, 120, 40 if (y - 100) % 200 else 75), width=1)
    d.rectangle([90, 90, W - 90, H - 90], outline=(60, 70, 70, 160), width=3)
    img = _overlay(img, lay, 0.3)
    poly = torn(40, seed, lo=2, hi=0.8)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.12, edge_px=25)


def gardenplan(seed=19):
    """A garden designer's sheet: heavy cream paper, double ruled border."""
    img = _base((240, 232, 210), seed, var=0.05)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle([80, 80, W - 80, H - 80], outline=(70, 60, 40, 170), width=4)
    d.rectangle([96, 96, W - 96, H - 96], outline=(70, 60, 40, 120), width=2)
    img = _overlay(img, lay, 0.4)
    poly = torn(40, seed, lo=1.5, hi=0.6)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.12, edge_px=25)


# ============================================================================ more pens
class Pen2(Pen):
    """Further hands. kind: shaky (pencil, wobbly), scratch (thin ink, jagged, retouched), neat (even ink),
    brush (thick tapered ink), scrawl (fast, blotchy, gaps), survey (fine ink + hachures outward)."""
    def __init__(self, kind, col=(30, 22, 16), width=3.0):
        super().__init__(kind); self.col = col; self.width = width

    def walls(self, mask, eps=1.6, min_area=120, seed=0, dashed=False):
        if self.kind in ('ink', 'charcoal', 'pencil'):
            return super().walls(mask, eps, min_area, seed, dashed)
        cs = K.contours(mask, eps=eps, min_area=min_area)
        for i, c in enumerate(cs):
            s = seed + i * 7; r = random.Random(s)
            if dashed:
                Pp = K.wobble(c, 0.8, s, step=4)
                for j in range(0, len(Pp) - 5, 9):
                    self.c.stroke([tuple(q) for q in Pp[j:j + 5]], self.width * 0.9, self.col, amp=0.2, seed=j, closed=False, taper=False)
                continue
            if self.kind == 'shaky':
                self.c.stroke(c, self.width, self.col, amp=2.6, seed=s)
            elif self.kind == 'scratch':
                self.c.stroke(c, self.width, self.col, amp=1.4, seed=s)
                if len(c) > 6:                       # the pen went over part of it again
                    k = r.randrange(len(c)); part = [c[(k + j) % len(c)] for j in range(min(len(c), 6))]
                    self.c.stroke([(x + r.uniform(-2, 2), y + r.uniform(-2, 2)) for x, y in part], self.width * 0.8, self.col, amp=1.6, seed=s + 1, closed=False)
            elif self.kind == 'neat':
                self.c.stroke(c, self.width, self.col, amp=0.35, seed=s)
            elif self.kind == 'brush':
                self.c.stroke(c, self.width, self.col, amp=1.2, seed=s, gloss=False)
            elif self.kind == 'scrawl':
                Pp = K.wobble(c, 2.0, s, step=5)
                j = 0
                while j < len(Pp) - 3:
                    L = r.randint(6, 20)
                    self.c.stroke([tuple(q) for q in Pp[j:j + L]], self.width * r.uniform(0.7, 1.3), self.col, amp=0.6, seed=s + j, closed=False)
                    j += L - 1 + (1 if r.random() < 0.15 else 0)
            elif self.kind == 'survey':
                self.c.stroke(c, self.width, self.col, amp=0.4, seed=s)

    def hachures(self, mask, spacing=11, length=12, seed=0):
        """Cave-survey hachures: short strokes outward from the passage walls."""
        out = cv2.dilate(mask, np.ones((3, 3), np.uint8))
        r = random.Random(seed)
        for c in K.contours(mask, eps=1.0, min_area=120):
            P = K.wobble(c, 0, 0, step=spacing)
            n = len(P)
            for k in range(n):
                a, b = P[k], P[(k + 1) % n]
                t = b - a; L = np.linalg.norm(t)
                if L < 1: continue
                nrm = np.array([-t[1], t[0]]) / L
                for sgn in (1, -1):              # outward = the side not in the floor
                    q = a + nrm * sgn * 4
                    if 0 <= int(q[1]) < H and 0 <= int(q[0]) < W and not out[int(q[1]), int(q[0])]:
                        e = a + nrm * sgn * length * r.uniform(0.6, 1.1)
                        self.c.d.line([tuple(a * 2), tuple(e * 2)], fill=self.col + (170,), width=3)
                        break

    def wash(self, mask, col, alpha=0.35, seed=0):
        """A watercolour wash over the floor: uneven, darker at its edges."""
        m = cv2.GaussianBlur(mask, (0, 0), 2).astype(np.float32) / 255
        edge = np.clip(m - cv2.erode(m, np.ones((9, 9), np.uint8)), 0, 1)
        v = np.clip(0.75 + 0.5 * K.noise(H, W, 60, seed), 0, 1.2)
        a = np.clip((m * v + edge * 0.6) * alpha, 0, 1)
        lay = np.zeros((H * 2, W * 2, 4), np.uint8)
        a2 = cv2.resize(a, (W * 2, H * 2))
        lay[..., :3] = col; lay[..., 3] = (a2 * 255).astype(np.uint8)
        self.c.layer = Image.alpha_composite(Image.fromarray(lay), self.c.layer)
        self.c.d = ImageDraw.Draw(self.c.layer)

    def compose(self, paper):
        out = super().compose(paper) if self.kind in ('ink', 'charcoal', 'pencil') else None
        if out is not None: return out
        base = Image.fromarray((np.clip(paper, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
        lay = self.c.layer.resize((W, H), Image.LANCZOS)
        if self.kind == 'shaky':
            a = np.asarray(lay).astype(np.float32); a[..., 3] *= np.clip(0.6 + 0.5 * K.noise(H, W, 2, 53, 2), 0, 1)
            lay = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        out = Image.alpha_composite(base, lay)
        return Image.alpha_composite(out, self.n.layer.resize((W, H), Image.LANCZOS))


# ============================================================================ more marks
def underline(pen, xy, w, col, n=1, seed=0, width=3.5):
    for k in range(n):
        y = xy[1] + k * 10
        pen.n.stroke([(xy[0] - w / 2, y), (xy[0] + w / 2, y + random.Random(seed + k).uniform(-4, 4))], width, col, amp=1.0, seed=seed + k, closed=False)


def skull(pen, xy, size=56, col=(40, 28, 20)):
    pen.n.text(xy, '☠', 'symbol', size, col)


def small_cross(pen, c, col, size=12, seed=0):
    pen.n.stroke([(c[0] - size, c[1] - size), (c[0] + size, c[1] + size)], 3, col, amp=0.3, seed=seed, closed=False)
    pen.n.stroke([(c[0] - size, c[1] + size), (c[0] + size, c[1] - size)], 3, col, amp=0.3, seed=seed + 1, closed=False)


def glyph(pen, c, kind, col=(30, 22, 16), s=22):
    d = pen.n.d; ss = pen.n.ss
    glyph_shape(d, kind, c[0] * ss, c[1] * ss, s * ss, col + (255,), int(3 * ss))


def hammer(pen, c, col=(30, 22, 16), s=22):
    """The Hammer: a head across the top of a handle."""
    x, y = c
    pen.n.stroke([(x, y - s * 0.6), (x, y + s)], 4, col, amp=0.2, seed=1, closed=False, taper=False)
    pen.n.d.rectangle([(x - s * 0.7) * 2, (y - s * 0.95) * 2, (x + s * 0.7) * 2, (y - s * 0.45) * 2], fill=col + (255,))


def station(pen, c, label, col=(40, 40, 40)):
    """Survey station: small triangle with its number."""
    x, y = c
    pen.n.d.polygon([((x) * 2, (y - 10) * 2), ((x + 9) * 2, (y + 6) * 2), ((x - 9) * 2, (y + 6) * 2)], outline=col + (255,), width=4)
    pen.n.text((x + 26, y - 14), label, 'hand', 26, col)


def pin(img_rgba, c, col=(150, 40, 30)):
    """A pin pushed through the paper, with its shadow."""
    d = ImageDraw.Draw(img_rgba)
    x, y = c
    d.ellipse([x - 9 + 6, y - 9 + 7, x + 9 + 6, y + 9 + 7], fill=(0, 0, 0, 90))
    d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=col + (255,))
    d.ellipse([x - 4, y - 5, x, y - 1], fill=(255, 220, 210, 200))


# ============================================================================ hands, placement, level changes (pass 2)
_F = os.path.join(ART, 'fonts')
K.FONT.update(gochi=os.path.join(_F, 'GochiHand-Regular.ttf'), rocksalt=os.path.join(_F, 'RockSalt-Regular.ttf'),
              apple=os.path.join(_F, 'HomemadeApple-Regular.ttf'), arch=os.path.join(_F, 'ArchitectsDaughter-Regular.ttf'),
              zeyada=os.path.join(_F, 'Zeyada.ttf'), fraktur=os.path.join(_F, 'UnifrakturMaguntia-Book.ttf'),
              fell=os.path.join(_F, 'IMFeENrm28P.ttf'), reenie=os.path.join(_F, 'ReenieBeanie.ttf'),
              nothing=os.path.join(_F, 'NothingYouCouldDo.ttf'), marcellus=os.path.join(_F, 'Marcellus-Regular.ttf'),
              footlight=os.path.join(_F, 'FOOTLIGHT_SUBHEADER_FONT.ttf'), carleton=os.path.join(_F, 'CARLETON_HEADLINE_FONT.ttf'))

SAFE = (135, 125, W - 135, H - 125)          # writing stays inside this (paper edge + ~90 px)


def text_size(s, font, size):
    ft = ImageFont.truetype(K.FONT[font], int(size * K.TEXT_SCALE))
    b = ft.getbbox(s)
    return b[2] - b[0], b[3] - b[1]


class Layout:
    """Where writing may go on a page: not on walls (the pen's strokes so far), not on other writing,
    inside the safe box. place() finds the nearest free spot to the one asked for."""
    def __init__(self, pen, safe=None, pad=6, plan=None):
        self.pen, self.safe, self.pad = pen, (safe or SAFE), pad
        # the plan's floor: notes (place(..., outside=True)) keep off it, room labels may sit on it
        self.plan = None if plan is None else cv2.dilate((plan > 0).astype(np.uint8), np.ones((15, 15), np.uint8))
        self.pi = None if plan is None else cv2.integral(self.plan)
        a = np.asarray(pen.c.layer.resize((W, H), Image.BILINEAR))[..., 3]
        self.occ = cv2.dilate((a > 40).astype(np.uint8), np.ones((5, 5), np.uint8))
        self.ii = None

    def block(self, box):
        x0, y0, x1, y1 = [int(v) for v in box]
        self.occ[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = 25; self.ii = None     # writing over writing: far worse than over a wall

    def _cost(self, cx, cy, w, h, outside=False):
        if self.ii is None: self.ii = cv2.integral(self.occ)
        x0, y0 = int(cx - w / 2 - self.pad), int(cy - h / 2 - self.pad)
        x1, y1 = int(cx + w / 2 + self.pad), int(cy + h / 2 + self.pad)
        s = self.safe
        if x0 < s[0] or y0 < s[1] or x1 > s[2] or y1 > s[3]: return None
        ii = self.ii
        c = ii[y1, x1] - ii[y0, x1] - ii[y1, x0] + ii[y0, x0]
        if outside and self.pi is not None:
            pi = self.pi
            c += 4 * (pi[y1, x1] - pi[y0, x1] - pi[y1, x0] + pi[y0, x0])
        return c

    def place(self, xy, s, font, size, col, angle=0, search=140, jitter=0.0, seed=0, draw=True, outside=False):
        w, h = text_size(s, font, size)
        if angle: w, h = (h, w) if abs(abs(angle) - 90) < 5 else (w, h)
        best = None
        for r in range(0, search + 1, 8):
            for k in range(max(1, r // 4)):
                a = 2 * math.pi * k / max(1, r // 4)
                cx, cy = xy[0] + r * math.cos(a), xy[1] + r * 0.6 * math.sin(a)
                c = self._cost(cx, cy, w, h, outside)
                if c is None: continue
                score = c + r * 0.6
                if best is None or score < best[0]: best = (score, cx, cy, c)
            if best is not None and best[3] == 0 and r >= 16: break
        if (best is None or best[3] >= 25 * 40) and search < 600:   # nothing fits, or only over other writing: look further out
            return self.place(xy, s, font, size, col, angle, search * 2 + 40, jitter, seed, draw, outside)
        if best is None:                                   # nothing fits: clamp into the safe box
            cx = min(max(xy[0], self.safe[0] + w / 2), self.safe[2] - w / 2); cy = min(max(xy[1], self.safe[1] + h / 2), self.safe[3] - h / 2)
        else:
            cx, cy = best[1], best[2]
        if draw:
            if jitter: hand_text(self.pen, (cx, cy), s, font, size, col, jitter, seed, angle)
            else: self.pen.n.text((cx, cy), s, font, size, col, angle=angle)
        self.block((cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4))
        return cx, cy, w, h

    def spot(self, xy, w, h, search=140, outside=False):
        """The free centre nearest xy for a w x h block (widening the search if need be)."""
        best = None
        for r in range(0, search + 1, 8):
            for k in range(max(1, r // 4)):
                a = 2 * math.pi * k / max(1, r // 4)
                cx, cy = xy[0] + r * math.cos(a), xy[1] + r * 0.6 * math.sin(a)
                c = self._cost(cx, cy, w, h, outside)
                if c is None: continue
                score = c + r * 0.6
                if best is None or score < best[0]: best = (score, cx, cy, c)
            if best is not None and best[3] == 0 and r >= 16: break
        if (best is None or best[3] >= 25 * 40) and search < 600:
            return self.spot(xy, w, h, search * 2 + 40, outside)
        if best is None:
            return (min(max(xy[0], self.safe[0] + w / 2), self.safe[2] - w / 2), min(max(xy[1], self.safe[1] + h / 2), self.safe[3] - h / 2))
        return best[1], best[2]

    def place_lines(self, xy, lines, font, size, col, spacing=1.25, jitter=0.0, seed=0, outside=True, search=160, align='c'):
        """A note of several lines, kept together and in order. Returns (cx, cy, w, h) of the block."""
        dims = [text_size(l, font, size) for l in lines]
        lh = max(d[1] for d in dims) * spacing + 4
        w = max(d[0] for d in dims); h = lh * len(lines)
        cx, cy = self.spot(xy, w, h, search, outside)
        top = cy - h / 2 + lh / 2
        for i, (ln, d) in enumerate(zip(lines, dims)):
            x = cx if align == 'c' else cx - w / 2 + d[0] / 2
            if jitter: hand_text(self.pen, (x, top + i * lh), ln, font, size, col, jitter, seed + i)
            else: self.pen.n.text((x, top + i * lh), ln, font, size, col)
        self.block((cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4))
        return cx, cy, w, h

    def callout(self, target, s, at, font, size, col, bend=0.15, jitter=0.0, seed=0, width=3, outside=True):
        cx, cy, w, h = self.place(at, s, font, size, col, jitter=jitter, seed=seed, outside=outside)
        side = -1 if target[0] < cx else 1
        start = (cx + side * (w / 2 + 14), cy + 4)
        self.pen.n.arrow(start, target, col, width, seed=seed or int(abs(target[0] + target[1])), bend=bend)
        return cx, cy


def hand_text(pen, xy, s, font, size, col, jitter=1.0, seed=0, angle=0):
    """Writing that isn't typeset: each letter a little up or down, a little turned, a little bigger or
    smaller (jitter 1 = a plain hand, 2 = shaky)."""
    if angle:
        pen.n.text(xy, s, font, size, col, angle=angle); return
    r = random.Random(seed or hash(s) & 0xffff)
    ft = ImageFont.truetype(K.FONT[font], int(size * K.TEXT_SCALE))
    widths = [ft.getlength(ch) for ch in s]
    x = xy[0] - sum(widths) / 2
    for ch, w in zip(s, widths):
        if ch != ' ':
            pen.n.text((x + w / 2, xy[1] + r.uniform(-1.5, 1.5) * jitter), ch, font, size * (1 + r.uniform(-0.04, 0.04) * jitter), col,
                       angle=r.uniform(-3, 3) * jitter)
        x += w


# ---- stairs, ladders and lifts, drawn as each hand would
def level_changes(n, panel_polys, M, wb=None):
    """This page panel's stairs (from its own floors) and the ladders/lifts standing on them."""
    import levels as LV
    st = LV.stairs(panel_polys)
    xs = [v[0] for p in panel_polys for v in p['verts']]; ys = [v[1] for p in panel_polys for v in p['verts']]
    zs = [p['z'] for p in panel_polys]
    box = (min(xs), max(xs), min(ys), max(ys), min(zs) - 2, max(zs) + 9)
    ob = [o for o in LV.objects(M) if box[0] <= o['pts'][0][0] <= box[1] and box[2] <= o['pts'][0][1] <= box[3] and box[4] <= o['z'][0] <= box[5]]
    def on_floor(o):                     # only ladders and lifts standing on (or by) a floor this panel draws
        x, y = o['pts'][0]; z = o['z'][0]
        for p in panel_polys:
            if not (p['z'] - 2 <= z <= p['z'] + 14): continue
            q = np.array([[v[0], v[1]] for v in p['verts']], np.float32)
            if cv2.pointPolygonTest(q, (float(x), float(y)), True) >= -3: return True
        return False
    return st, [o for o in ob if on_floor(o)]


def draw_levels(pen, P, st, ob, care, col, font, size=26, lay=None, up_word='up', ladder_word='ladder', lift_word='lift', min_rise=None):
    """care 3: every tread, an arrow up the flight, the word; 2: a few treads and an arrow; 1: an arrow and the
    word, crude; 0: nothing. Ladders and lifts: 3 drawn with their word, 2 drawn, 1 the word only."""
    if care <= 0: return
    if min_rise is None: min_rise = 8 if care == 1 else 0     # a rough hand only marks the big flights
    for s in st:
        if s['z'][1] - s['z'][0] < min_rise: continue
        polys = sorted(s['polys'], key=lambda p: p['z'])
        cs = [np.mean([P.T(v) for v in p['verts']], 0) for p in polys]
        # the walking line: tread centres from the bottom up, thinned to steps a few px apart
        path = [cs[0]]
        for c in cs[1:]:
            if np.linalg.norm(c - path[-1]) > 6: path.append(c)
        if len(path) < 2: continue
        if care >= 3:
            for p in polys:
                pen.c.stroke([P.T(v) for v in p['verts']], 1.4, col, amp=0.2, seed=int(p['z'] * 7))
        elif care == 2:
            for p in polys[::max(1, len(polys) // 5)]:
                pen.c.stroke([P.T(v) for v in p['verts']], 1.6, col, amp=0.6, seed=int(p['z'] * 7))
        if care >= 2:
            pen.n.arrow(tuple(path[0]), tuple(path[-1]), col, 2.2, seed=len(path), bend=0.0 if len(path) < 4 else 0.1)
        else:
            a, b = path[0], path[-1]
            if np.linalg.norm(b - a) < 25: b = a + (b - a) / (np.linalg.norm(b - a) + 1e-6) * 25
            pen.n.arrow(tuple(a), tuple(b), col, 4, seed=len(path), bend=0.15)
        if lay is not None:
            lay.place((path[0][0], path[0][1] + 22), up_word, font, size, col, search=60)
        else:
            pen.n.text((path[0][0], path[0][1] + 22), up_word, font, size, col)
    for o in ob:
        c = P.T(o['pts'][0])
        word = ladder_word if o['kind'] == 'ladder' else lift_word
        if care >= 2 and o['kind'] == 'ladder':
            a = math.radians(o.get('yaw', 0) or 0)
            dx, dy = math.cos(a) * 10, math.sin(a) * 10
            for sgn in (-1, 1):
                pen.c.stroke([(c[0] - 14, c[1] + sgn * 6), (c[0] + 14, c[1] + sgn * 6)], 1.6, col, amp=0.2, seed=3, closed=False, taper=False)
            for k in range(-2, 3):
                pen.c.stroke([(c[0] + k * 6, c[1] - 6), (c[0] + k * 6, c[1] + 6)], 1.4, col, amp=0.1, seed=k, closed=False, taper=False)
        elif care >= 2:
            pen.c.stroke([(c[0] - 14, c[1] - 14), (c[0] + 14, c[1] - 14), (c[0] + 14, c[1] + 14), (c[0] - 14, c[1] + 14)], 1.8, col, amp=0.3, seed=5)
            pen.c.stroke([(c[0] - 14, c[1] - 14), (c[0] + 14, c[1] + 14)], 1.4, col, amp=0.2, seed=6, closed=False, taper=False)
            pen.c.stroke([(c[0] + 14, c[1] - 14), (c[0] - 14, c[1] + 14)], 1.4, col, amp=0.2, seed=7, closed=False, taper=False)
        if care == 1 or care >= 3 or o['kind'] == 'lift':
            if lay is not None: lay.place((c[0], c[1] + 26), word, font, size, col, search=60)
            else: pen.n.text((c[0], c[1] + 26), word, font, size, col)


def linen(seed=30):
    """Drafting linen: smooth off-white with a faint cloth weave, cut edges."""
    img = _base((236, 236, 228), seed, var=0.04)
    yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None, :]
    weave = 0.012 * (np.sin(xx * 2 * math.pi / 3.2) * np.sin(yy * 2 * math.pi / 3.2))
    img *= (1 + weave)[..., None]
    poly = torn(40, seed, lo=1.2, hi=0.5)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.08, edge_px=20)


def poche(pen, mask, wall_px, col, hatch=9, seed=0):
    """Architect's walls: the band around the floor filled with a diagonal hatch, edged by ruled lines."""
    walls = cv2.subtract(cv2.dilate(mask, np.ones((wall_px, wall_px), np.uint8)), mask)
    walls = cv2.morphologyEx(walls, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    lay = np.zeros((H, W), np.uint8)
    for k in range(-H, W, hatch):
        cv2.line(lay, (k, 0), (k + H, H), 255, 1, cv2.LINE_AA)
    a = (np.minimum(lay, walls).astype(np.float32) * 0.85 + walls * 0.25).clip(0, 255)
    big = cv2.resize(a, (W * 2, H * 2))
    L = np.zeros((H * 2, W * 2, 4), np.uint8); L[..., :3] = col; L[..., 3] = big.astype(np.uint8)
    pen.c.layer = Image.alpha_composite(pen.c.layer, Image.fromarray(L)); pen.c.d = ImageDraw.Draw(pen.c.layer)
    for c in K.contours(cv2.dilate(mask, np.ones((wall_px, wall_px), np.uint8)), eps=2.0, min_area=200) + K.contours(mask, eps=2.0, min_area=120):
        pen.c.d.line([(x * 2, y * 2) for x, y in c] + [(c[0][0] * 2, c[0][1] * 2)], fill=col + (255,), width=3)


def dimension(pen, a, b, label, col, font='arch', size=22, off=(0, 0)):
    """A dimension line from a to b with end ticks and its length written at the middle."""
    a = (a[0] + off[0], a[1] + off[1]); b = (b[0] + off[0], b[1] + off[1])
    d = pen.n.d
    d.line([(a[0] * 2, a[1] * 2), (b[0] * 2, b[1] * 2)], fill=col + (255,), width=2)
    t = np.array(b, float) - np.array(a, float); t /= (np.linalg.norm(t) + 1e-9); nrm = np.array([-t[1], t[0]])
    for p in (a, b):
        q0 = np.array(p) - nrm * 9 - t * 5; q1 = np.array(p) + nrm * 9 + t * 5
        d.line([tuple(q0 * 2), tuple(q1 * 2)], fill=col + (255,), width=3)
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    ang = -math.degrees(math.atan2(t[1], t[0]))
    pen.n.text((m[0] - nrm[0] * 18, m[1] - nrm[1] * 18), label, font, size, col, angle=ang if abs(ang) > 1 else 0)


def north_arrow(pen, c, col, r=40):
    x, y = c
    pen.n.d.polygon([(x * 2, (y - r) * 2), ((x + r * 0.35) * 2, (y + r * 0.5) * 2), (x * 2, (y + r * 0.2) * 2), ((x - r * 0.35) * 2, (y + r * 0.5) * 2)], outline=col + (255,), width=3)
    pen.n.d.polygon([(x * 2, (y - r) * 2), (x * 2, (y + r * 0.2) * 2), ((x - r * 0.35) * 2, (y + r * 0.5) * 2)], fill=col + (255,))
    pen.n.text((x, y - r - 26), 'N', 'arch', 30, col)


def scale_bar(pen, P, xy, feet, col, step=10, label_every=None):
    x, y = xy
    px = feet * P.s
    d = pen.n.d
    for k in range(0, feet, step):
        x0 = x + k * P.s; x1 = x + (k + step) * P.s
        if (k // step) % 2 == 0: d.rectangle([x0 * 2, (y - 5) * 2, x1 * 2, (y + 5) * 2], fill=col + (255,))
        else: d.rectangle([x0 * 2, (y - 5) * 2, x1 * 2, (y + 5) * 2], outline=col + (255,), width=2)
    for k in range(0, feet + 1, label_every or step):
        pen.n.text((x + k * P.s, y + 26), str(k), 'arch', 20, col)
    pen.n.text((x + px / 2, y - 28), 'SCALE OF FEET', 'arch', 22, col)


def sugar(seed=31):
    """Blue-grey sugar paper: soft, fibrous, with darker flecks."""
    rng = np.random.default_rng(seed)
    img = _base((172, 182, 192), seed, var=0.08, scale=300, grain=0.03)
    fib = np.zeros((H, W), np.uint8)                     # coloured fibres, not dots
    for _ in range(1800):
        x, y = rng.integers(0, W), rng.integers(0, H); a = rng.uniform(0, math.pi); L = rng.uniform(6, 22)
        cv2.line(fib, (int(x), int(y)), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), int(rng.integers(60, 160)), 1, cv2.LINE_AA)
    img *= (1 - fib.astype(np.float32)[..., None] / 255 * 0.22)
    poly = torn(42, seed, lo=10, hi=4)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.18, edge_px=35)


def bookpage(seed=32):
    """A page torn out of a printed book: two columns of small type, a running head and page number,
    yellowed and dirty, torn across."""
    img = _base((226, 218, 196), seed, var=0.12, scale=260, grain=0.03)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ft = ImageFont.truetype(K.FONT['fell'], 30); hd = ImageFont.truetype(K.FONT['fell'], 34)
    r = random.Random(seed)
    words = ('the of and to in that it was he his with as for on by at had not but from this be which they all '
             'were there when more an one their said would into some what out them then so up its night city watch '
             'baron hammer brothers street wall gate lamp shadow keeper old quarter').split()
    d.text((W // 2 - 260, 110), 'OF  THE  CITY  AND  ITS  WARDS', font=hd, fill=(60, 50, 40, 170))
    d.text((W - 240, 110), str(r.randint(100, 300)), font=hd, fill=(60, 50, 40, 170))
    for col_x in (170, W // 2 + 60):
        y = 190
        while y < H - 140:
            line, w = [], 0
            while w < 880:
                wd = r.choice(words); line.append(wd); w += ft.getlength(wd + ' ')
            d.text((col_x, y), ' '.join(line), font=ft, fill=(70, 60, 50, 34))
            y += 40
    img = _overlay(img, lay, 1.4)
    grime = np.clip((K.noise(H, W, 90, seed + 7) - 0.5) * 2, 0, 1)
    img *= (1 - 0.07 * grime)[..., None]
    poly = torn(50, seed, lo=30, hi=9)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.3, edge_px=60)


def papyrus(seed=33, glyphs=True):
    """Papyrus: straw-coloured, strips of fibre crossing at right angles; the glyphs of its other side
    showing through faintly, backwards (little figures, not the marks used on the front)."""
    rng = np.random.default_rng(seed)
    img = _base((214, 196, 150), seed, var=0.1, scale=300)
    yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None, :]
    hs = np.repeat(K.noise(H, 1, 6, seed + 1, 2), W, 1); vs = np.repeat(K.noise(1, W, 6, seed + 2, 2), H, 0)
    img *= (0.94 + 0.06 * hs + 0.05 * vs)[..., None]
    strips_h = np.repeat(K.noise(H, 1, 30, seed + 4, 2), W, 1); strips_v = np.repeat(K.noise(1, W, 34, seed + 5, 2), H, 0)
    img *= (0.96 + 0.05 * strips_h + 0.04 * strips_v)[..., None]          # strips of fibre, uneven (not a grid)
    if glyphs:
        back = Image.new('L', (W, H), 0); d = ImageDraw.Draw(back); r = random.Random(seed)
        for y in range(240, H - 180, 150):
            for x in range(230, W - 230, 110):
                if r.random() < 0.7:                         # little stick figures, birds, reeds
                    k = r.randrange(3)
                    if k == 0: d.line([(x, y - 30), (x, y + 10), (x - 15, y + 35), (x, y + 10), (x + 15, y + 35)], fill=255, width=5); d.ellipse([x - 9, y - 48, x + 9, y - 30], outline=255, width=5)
                    elif k == 1: d.arc([x - 30, y - 20, x + 30, y + 20], 200, 340, fill=255, width=5); d.line([(x + 20, y - 8), (x + 34, y - 18)], fill=255, width=5)
                    else:
                        for j in range(3): d.line([(x - 18 + j * 18, y + 30), (x - 12 + j * 18, y - 30)], fill=255, width=4)
        back = back.transpose(Image.Transpose.FLIP_LEFT_RIGHT).filter(ImageFilter.GaussianBlur(2.5))
        img *= (1 - np.asarray(back).astype(np.float32)[..., None] / 255 * 0.13)
    poly = torn(48, seed, lo=16, hi=7)
    return _finish(np.clip(img, 0, 1), poly, edge_dark=0.25, edge_px=50)


def drawn_skull(pen, c, s, col, seed=0):
    """A small hand-drawn skull: dome, two eye holes, a nose, a jaw with teeth."""
    x, y = c
    r = random.Random(seed)
    pen.n.stroke([(x + s * math.cos(a), y - s * 0.2 + s * 0.9 * math.sin(a)) for a in np.linspace(math.pi * 0.85, math.pi * 2.15, 18)], 3, col, amp=0.4, seed=seed, closed=False)
    pen.n.stroke([(x - s * 0.8, y + s * 0.35), (x - s * 0.55, y + s * 0.95), (x + s * 0.55, y + s * 0.95), (x + s * 0.8, y + s * 0.35)], 3, col, amp=0.4, seed=seed + 1, closed=False)
    for ex in (-0.38, 0.38):
        pen.n.d.ellipse([(x + ex * s - s * 0.22) * 2, (y - s * 0.05) * 2, (x + ex * s + s * 0.22) * 2, (y + s * 0.35) * 2], fill=col + (255,))
    pen.n.d.polygon([(x * 2, (y + s * 0.4) * 2), ((x - s * 0.1) * 2, (y + s * 0.6) * 2), ((x + s * 0.1) * 2, (y + s * 0.6) * 2)], fill=col + (255,))
    for k in range(-2, 3):
        pen.n.stroke([(x + k * s * 0.2, y + s * 0.7), (x + k * s * 0.2, y + s * 0.95)], 2, col, amp=0.1, seed=seed + 5 + k, closed=False, taper=False)


def drawn_hand(pen, tip, col, size=1.0, flip=False, seed=0):
    """A pencil manicule: a fist with the index finger pointing at tip (from the left; flip: from the right)."""
    sg = -1 if flip else 1
    x, y = tip
    s = 26 * size
    def P(px, py): return (x - sg * px * s, y + py * s)
    pen.n.stroke([P(0, 0), P(2.2, -0.25), P(2.4, -0.55), P(2.2, -0.75), P(0.1, -0.55)], 2.6, col, amp=0.3, seed=seed, closed=False)   # finger
    pen.n.stroke([P(2.2, -0.75), P(3.6, -0.9), P(4.4, -0.4), P(4.4, 0.7), P(3.4, 1.1), P(2.4, 0.9), P(2.2, 0.25), P(2.2, -0.25)], 2.6, col, amp=0.4, seed=seed + 1)  # fist
    for k in range(3):
        pen.n.stroke([P(2.4, 0.25 + k * 0.28), P(3.3, 0.25 + k * 0.28)], 2, col, amp=0.2, seed=seed + 2 + k, closed=False)          # folded fingers
    pen.n.stroke([P(4.4, -0.6), P(5.4, -0.6), P(5.4, 0.9), P(4.4, 0.9)], 2.6, col, amp=0.3, seed=seed + 6, closed=False)           # cuff


def hammer2(pen, c, col=(30, 22, 16), s=20):
    """The Hammer, clearer: a broad head with a rounded striking face, a long handle."""
    x, y = c
    pen.n.stroke([(x, y - s * 0.5), (x, y + s * 1.2)], 5, col, amp=0.1, seed=1, closed=False, taper=False)
    pen.n.d.rounded_rectangle([(x - s * 0.9) * 2, (y - s * 1.0) * 2, (x + s * 0.9) * 2, (y - s * 0.4) * 2], radius=int(s * 0.5), fill=col + (255,))


# ============================================================================ the parts a maker didn't know (or hid)
def region(P, world, r_ft):
    """A round region on the page around a world spot (radius in feet), as a mask."""
    m = np.zeros((H, W), np.uint8)
    c = P.T(world); cv2.circle(m, (int(c[0]), int(c[1])), int(r_ft * P.s), 255, -1)
    return m


def _soft(mask, feather):
    m = (mask > 0).astype(np.uint8)
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    return np.clip(d / max(1, feather), 0, 1)


def obscure(final, paper, mask, kind, seed=0, ink=(30, 22, 16), label=None):
    """final: the drawn page (PIL), paper: the bare sheet (float RGB 0..1), mask: where. kind:
    fade (the lines give out), scribble (scribbled over), blood (a smear), wash (water damage: ink run,
    tide line), smudge (rubbed with a hand), redact (left out of the plan, hatched), torn (torn away),
    burn (a burn hole), scrape (the ink scraped off parchment). label: (text, font, size, col, (x, y))."""
    rng = np.random.default_rng(seed)
    RAMP = 110
    if kind.startswith('unknown') and ':' in kind:             # 'unknown:60' = a shorter give-out
        kind, r_ = kind.split(':'); RAMP = int(r_)
    if kind in ('unknown', 'unknown_smudge'):
        # a place the maker never saw (user 2026-12-18: the old fade left its walls readable): nothing of
        # it is drawn, and the passages leading in give out over their last stretch (ragged, ~RAMP px);
        # the maker's own mark for it ('?', a note) is in the writing layer, laid on afterwards.
        # unknown_smudge: the same, with a rubbed charcoal smear where the room would be.
        core = cv2.dilate((mask > 0).astype(np.uint8), np.ones((13, 13), np.uint8))
        d = cv2.distanceTransform(1 - core, cv2.DIST_L2, 5)
        n = K.noise(H, W, 26, seed + 1) * 0.7 + K.noise(H, W, 7, seed + 2) * 0.3
        a = np.clip(1 - d / (RAMP * (0.55 + 0.9 * n)), 0, 1) ** 0.7
        f = np.asarray(final.convert('RGB')).astype(np.float32) / 255
        p = np.clip(paper, 0, 1).astype(np.float32)
        f = f * (1 - a[..., None]) + p * a[..., None]
        if kind == 'unknown_smudge':
            blot = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 22)
            k = np.zeros((71, 71), np.float32); cv2.line(k, (0, 50), (70, 18), 1, 5); k /= k.sum()
            blot = cv2.filter2D(blot, -1, k) * np.clip(K.noise(H, W, 30, seed + 7) * 0.8 + 0.4, 0, 1)
            s = np.clip(blot * 0.45, 0, 0.45)[..., None]
            f = f * (1 - s) + np.array([0.22, 0.2, 0.18]) * s
        out = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
        if label:
            txt, font, size, col, xy = label
            ft = ImageFont.truetype(K.FONT[font], int(size * K.TEXT_SCALE))
            ImageDraw.Draw(out).text(xy, txt, font=ft, fill=col, anchor='mm')
        return out
    if kind not in ('redact', 'scribble', 'torn'):            # reach past the area's own walls
        mask = cv2.dilate(mask, np.ones((61, 61), np.uint8))
    f = np.asarray(final.convert('RGB')).astype(np.float32) / 255
    p = np.clip(paper, 0, 1).astype(np.float32)
    n = K.noise(H, W, 40, seed + 1)
    wob = (mask > 0).astype(np.float32)
    if kind in ('fade', 'scrape', 'wash', 'smudge', 'blood'):   # a ragged, not round, edge
        wob = cv2.GaussianBlur(wob, (0, 0), 25)
        wob = (wob * (0.75 + 0.5 * n) > 0.5).astype(np.uint8)
    elif kind in ('torn', 'burn'):                                # much more ragged
        n2 = K.noise(H, W, 18, seed + 2) * 0.6 + K.noise(H, W, 5, seed + 3) * 0.4
        wob = cv2.GaussianBlur(wob, (0, 0), 30)
        wob = (wob * (0.35 + 1.3 * n2) > 0.5).astype(np.uint8)
    else:
        wob = wob.astype(np.uint8)
    t = _soft(wob, 90)
    if kind == 'fade':
        a = (t ** 0.8 * 0.95)[..., None]; f = f * (1 - a) + p * a
    elif kind == 'scrape':
        a = (t ** 0.6 * 0.85)[..., None]
        scraped = p * (1.06 + 0.06 * K.noise(H, W, 6, seed + 3)[..., None])
        f = f * (1 - a) + np.clip(scraped, 0, 1) * a
    elif kind == 'wash':
        a = (t ** 0.7 * 0.8)[..., None]
        bled = cv2.GaussianBlur(f, (0, 0), 6)
        f = f * (1 - a) + (bled * 0.4 + p * 0.6) * a
        rim = np.clip(1 - np.abs(cv2.distanceTransform(wob, cv2.DIST_L2, 5) - 6) / 5, 0, 1) * (wob > 0)
        f = f * (1 - 0.35 * rim[..., None]) + np.array([0.45, 0.33, 0.2]) * 0.35 * rim[..., None]
    elif kind == 'smudge':
        a = (t ** 0.6)[..., None]
        k = np.zeros((71, 71), np.float32); cv2.line(k, (0, 50), (70, 18), 1, 5); k /= k.sum()
        sm = cv2.filter2D(f, -1, k)
        grime = np.clip(K.noise(H, W, 30, seed + 7) * 0.5 + 0.35, 0, 1)[..., None]
        f = f * (1 - a) + (sm * 0.6 + np.array([0.24, 0.22, 0.2]) * 0.4 * grime + p * 0.4 * (1 - grime)) * a
    elif kind == 'blood':
        st = np.clip((K.noise(H, W, 70, seed + 5) - 0.35) * 3, 0, 1) * (cv2.GaussianBlur(wob.astype(np.float32), (0, 0), 20))
        for _ in range(14):                                 # spatter
            ys, xs = np.nonzero(wob)
            if len(xs) == 0: break
            i = rng.integers(len(xs)); r = rng.uniform(3, 11)
            cv2.circle(st, (int(xs[i] + rng.normal(0, 60)), int(ys[i] + rng.normal(0, 60))), int(r), 0.9, -1)
        st = np.clip(cv2.GaussianBlur(st, (0, 0), 1.5), 0, 0.85)[..., None]
        f = f * (1 - st) + f * np.array([0.42, 0.1, 0.07]) * st
    elif kind == 'redact':
        a = (wob > 0).astype(np.float32)
        f = f * (1 - a[..., None] * 0.92) + p * a[..., None] * 0.92
        lay = np.zeros((H, W), np.uint8)
        for k in range(-H, W, 14): cv2.line(lay, (k, 0), (k + H, H), 255, 2, cv2.LINE_AA)
        hat = (np.minimum(lay, (wob > 0).astype(np.uint8) * 255).astype(np.float32) / 255 * 0.55)[..., None]
        f = f * (1 - hat) + np.array(ink, np.float32) / 255 * hat
        edge = cv2.morphologyEx((wob > 0).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)).astype(np.float32)[..., None]
        f = f * (1 - edge) + np.array(ink, np.float32) / 255 * edge
    elif kind in ('torn', 'burn'):
        hole = (wob > 0).astype(np.float32)
        hole = cv2.GaussianBlur(hole, (0, 0), 1.2)
        ring = np.clip(cv2.GaussianBlur((wob > 0).astype(np.float32), (0, 0), 22 if kind == 'burn' else 6) - hole, 0, 1)
        dark = np.array([0.25, 0.14, 0.06]) if kind == 'burn' else np.array([0.35, 0.3, 0.25])
        f = f * (1 - ring[..., None] * (0.95 if kind == 'burn' else 0.4)) + dark * ring[..., None] * (0.95 if kind == 'burn' else 0.4)
        f = f * (1 - hole[..., None]) + np.array([0.047, 0.04, 0.03]) * hole[..., None]
    elif kind == 'scribble':
        pass                                                  # drawn below, on top of the page
    out = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
    if kind == 'scribble':
        d = ImageDraw.Draw(out)
        ys, xs = np.nonzero(mask)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        r = random.Random(seed)
        pts, y = [], y0
        while y < y1:
            pts += [(r.uniform(x0, x0 + 20), y), (r.uniform(x1 - 20, x1), y + r.uniform(4, 9))]
            y += r.uniform(8, 14)
        clip = Image.new('L', out.size, 0); ImageDraw.Draw(clip).line(pts, fill=255, width=5, joint='curve')
        clip = Image.fromarray(np.minimum(np.asarray(clip), cv2.dilate(mask, np.ones((9, 9), np.uint8))))
        out.paste(Image.new('RGB', out.size, ink), (0, 0), clip)
    if label:
        txt, font, size, col, xy = label
        ft = ImageFont.truetype(K.FONT[font], int(size * K.TEXT_SCALE))
        ImageDraw.Draw(out).text(xy, txt, font=ft, fill=col, anchor='mm')
    return out


# ---- stairs, pass 3: one clean symbol per flight
def _merge_flights(P, st, min_rise):
    """Flights worth drawing, as page masks with their walking line; overlapping ones merged."""
    out = []
    for s in st:
        if s['z'][1] - s['z'][0] < min_rise: continue
        m = np.zeros((H, W), np.uint8)
        for p in s['polys']: cv2.fillPoly(m, [np.array([P.T(v) for v in p['verts']], np.int32)], 255)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        polys = sorted(s['polys'], key=lambda p: p['z'])
        path = [np.mean([P.T(v) for v in p['verts']], 0) for p in polys]
        for o in out:
            if (np.minimum(o['m'], m) > 0).sum() > 0.3 * min((o['m'] > 0).sum(), (m > 0).sum()):
                o['m'] |= m; o['n'] += len(polys)
                if s['z'][1] - s['z'][0] > o['rise']: o['path'], o['rise'] = path, s['z'][1] - s['z'][0]
                break
        else:
            out.append(dict(m=m, path=path, rise=s['z'][1] - s['z'][0], n=len(polys)))
    return out


def stairs_clean(pen, P, st, care, col, font, size=24, lay=None, up_word='up', min_rise=None, max_labels=99):
    """care 3: outline, treads across the flight, a thin arrow, 'up' off the bottom step; 2: outline + arrow +
    'up'; 1: a crude arrow + word (big flights only)."""
    if care <= 0: return
    if min_rise is None: min_rise = {1: 10, 2: 6, 3: 4}.get(care, 4)
    labels = 0
    for f in sorted(_merge_flights(P, st, min_rise), key=lambda f: -f['rise']):
        path = [f['path'][0]]
        for c in f['path'][1:]:
            if np.linalg.norm(c - path[-1]) > 8: path.append(c)
        if len(path) < 2: continue
        L = sum(np.linalg.norm(path[i + 1] - path[i]) for i in range(len(path) - 1))
        if L < 14: continue
        if care >= 2:
            for c in K.contours(f['m'], eps=1.5, min_area=20):
                pen.c.stroke(c, 1.6, col, amp=0.25 if care == 3 else 0.6, seed=int(L))
        if care == 3:                                       # treads: short lines across the walking line
            half = max(4.0, float(cv2.distanceTransform((f['m'] > 0).astype(np.uint8), cv2.DIST_L2, 3).max()) * 0.9)
            pts = np.array(path); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
            for d in np.arange(6, seg[-1] - 3, 7):
                i = min(len(pts) - 2, int(np.searchsorted(seg, d)) - 1); i = max(0, i)
                t = (d - seg[i]) / max(1e-6, seg[i + 1] - seg[i]); c = pts[i] + (pts[i + 1] - pts[i]) * t
                u = (pts[i + 1] - pts[i]); u = u / (np.linalg.norm(u) + 1e-9); nrm = np.array([-u[1], u[0]])
                pen.c.d.line([tuple((c - nrm * half) * 2), tuple((c + nrm * half) * 2)], fill=col + (230,), width=2)
        if care >= 2:
            pen.c.d.line([tuple(q * 2) for q in path], fill=col + (255,), width=3)
            u = path[-1] - path[-2]; u = u / (np.linalg.norm(u) + 1e-9); nrm = np.array([-u[1], u[0]])
            tip = path[-1]
            pen.c.d.polygon([tuple(tip * 2), tuple((tip - u * 9 + nrm * 5) * 2), tuple((tip - u * 9 - nrm * 5) * 2)], fill=col + (255,))
        else:
            a, b = path[0], path[-1]
            if np.linalg.norm(b - a) < 30: b = a + (b - a) / (np.linalg.norm(b - a) + 1e-6) * 30
            pen.n.arrow(tuple(a), tuple(b), col, 4, seed=len(path), bend=0.12)
        if labels < max_labels:
            u = path[1] - path[0]; u = u / (np.linalg.norm(u) + 1e-9)
            at = path[0] - u * 26
            if lay is not None:
                lay.block((min(q[0] for q in path) - 4, min(q[1] for q in path) - 4, max(q[0] for q in path) + 4, max(q[1] for q in path) + 4))
                lay.place((at[0], at[1]), up_word, font, size, col, search=50)
            else: pen.n.text(tuple(at), up_word, font, size, col)
            labels += 1


def ladders_lifts(pen, P, ob, care, col, font, size=24, lay=None, ladder_word='ladder', lift_word='lift'):
    """care >= 2: a small ladder (rails + rungs) or a lift (box with a cross); the word only at care 3 for
    ladders, always for lifts. care 1: the word."""
    if care <= 0: return
    done = []
    for o in ob:
        c = P.T(o['pts'][0])
        if any(np.hypot(c[0] - q[0], c[1] - q[1]) < 30 for q in done): continue
        done.append(c)
        if care >= 2 and o['kind'] == 'ladder':
            for sgn in (-1, 1): pen.c.d.line([((c[0] - 16) * 2, (c[1] + sgn * 7) * 2), ((c[0] + 16) * 2, (c[1] + sgn * 7) * 2)], fill=col + (255,), width=3)
            for k in range(-2, 3): pen.c.d.line([((c[0] + k * 7) * 2, (c[1] - 7) * 2), ((c[0] + k * 7) * 2, (c[1] + 7) * 2)], fill=col + (255,), width=2)
        elif care >= 2:
            pen.c.d.rectangle([(c[0] - 15) * 2, (c[1] - 15) * 2, (c[0] + 15) * 2, (c[1] + 15) * 2], outline=col + (255,), width=3)
            pen.c.d.line([((c[0] - 15) * 2, (c[1] - 15) * 2), ((c[0] + 15) * 2, (c[1] + 15) * 2)], fill=col + (255,), width=2)
            pen.c.d.line([((c[0] + 15) * 2, (c[1] - 15) * 2), ((c[0] - 15) * 2, (c[1] + 15) * 2)], fill=col + (255,), width=2)
        if lay is not None: lay.block((c[0] - 18, c[1] - 18, c[0] + 18, c[1] + 18))
        word = None
        if o['kind'] == 'lift': word = lift_word
        elif care == 1 or care >= 3: word = ladder_word
        if word:
            if lay is not None: lay.place((c[0], c[1] + 30), word, font, size, col, search=60)
            else: pen.n.text((c[0], c[1] + 30), word, font, size, col)


def levels(pen, P, n, ps, M, care, col, font, size=24, lay=None, **kw):
    """Stairs, ladders and lifts on this panel, as the hand would mark them."""
    st, ob = level_changes(n, ps, M)
    stairs_clean(pen, P, st, care, col, font, size, lay, up_word=kw.get('up_word', 'up'), min_rise=kw.get('min_rise'), max_labels=kw.get('max_labels', 99))
    ladders_lifts(pen, P, ob, care, col, font, size, lay, kw.get('ladder_word', 'ladder'), kw.get('lift_word', 'lift'))


# ---- paper tweaks (review 2): calmer stains, papyrus not a grid, stronger show-through, sugar fibres
SAFE = (150, 150, W - 150, H - 140)


def finish(pen, paper, ops=()):
    """The page: paper + walls, then each unknown-area op (mask, kind, seed), then the writing on top
    (so notes and marks are never smudged away with the area)."""
    notes = pen.n.layer
    pen.n.layer = Image.new('RGBA', notes.size, (0, 0, 0, 0))
    img = pen.compose(paper)
    pen.n.layer = notes
    for mask, kind, seed in ops:
        img = obscure(img, paper, mask, kind, seed=seed, ink=getattr(pen, 'col', (30, 22, 16)))
    lay = notes.resize((W, H), Image.LANCZOS)
    if pen.kind in ('charcoal', 'pencil', 'shaky'):
        a = np.asarray(lay).astype(np.float32); a[..., 3] *= np.clip(0.62 + 0.5 * K.noise(H, W, 2, 57, 2), 0, 1)
        lay = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    return Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')


def edge_tear(corner, size, seed=0):
    """A piece torn off the sheet at a corner ('br', 'tr', 'bl', 'tl'), as a mask, with a jagged line."""
    rng = np.random.default_rng(seed)
    cx = W if corner[1] == 'r' else 0; cy = H if corner[0] == 'b' else 0
    sx = -1 if corner[1] == 'r' else 1; sy = -1 if corner[0] == 'b' else 1
    pts = [(cx, cy)]
    n = 40
    for k in range(n + 1):
        t = k / n
        a = (cx + sx * size[0] * t, cy + sy * size[1] * (1 - t))
        j = rng.normal(0, 14) + 25 * math.sin(t * 7 + seed)
        pts.append((a[0] + sx * j * 0.5, a[1] + sy * j * 0.5))
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    return m


def room_mask(P, M, rx, grow=11, **sel):
    m = P.mask(M.select(rooms=rx, **sel))
    return cv2.dilate(m, np.ones((grow, grow), np.uint8)) if m.any() else m


# ============================================================================ pass 4
def journal_damp(seed=40):
    """A leaf cut from a bound journal that has been carried somewhere wet: cream paper, cockled, the
    stitching holes down its left edge, grey-green mildew in spots and a brown tide line."""
    rng = np.random.default_rng(seed)
    img = _base((232, 223, 196), seed, var=0.07, scale=320, grain=0.02)
    cock = K.noise(H, W, 220, seed + 1, 2)                          # the sheet dried unevenly
    gy, gx = np.gradient(cv2.GaussianBlur(cock, (0, 0), 25))
    img *= np.clip(1 + (gx - gy) * 35, 0.97, 1.02)[..., None]
    for k in range(3):                                              # mildew: clusters of fine spots
        zone = np.clip((K.noise(H, W, 300, seed + 10 + k) - 0.82) * 8, 0, 1)
        spots = (rng.random((H, W)) < 0.006 * zone).astype(np.float32)
        spots = cv2.GaussianBlur(cv2.dilate(spots, np.ones((3, 3), np.uint8)), (0, 0), 1.4)
        haze = cv2.GaussianBlur(zone, (0, 0), 30) * 0.03
        img = img * (1 - (np.clip(spots * 0.9, 0, 0.6) + haze)[..., None]) + np.array([0.36, 0.40, 0.33]) * (np.clip(spots * 0.9, 0, 0.6) + haze)[..., None]
    st = cv2.GaussianBlur(K.noise(H, W, 260, seed + 20), (0, 0), 6)       # a water stain from the lower right
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    reach = np.clip(1.2 - np.hypot((xx - W) / 900, (yy - H) / 620), 0, 1)
    wet = (st * 0.5 + reach) > 0.95
    d = cv2.distanceTransform(wet.astype(np.uint8), cv2.DIST_L2, 5)
    rim = np.clip(1 - np.abs(d - 4) / 4, 0, 1) * wet
    img *= (1 - 0.05 * wet - 0.22 * cv2.GaussianBlur(rim.astype(np.float32), (0, 0), 1.5))[..., None]
    img += np.array([0.02, 0.005, -0.03]) * wet[..., None]
    poly = torn(46, seed, lo=7, hi=3)
    poly = [(max(x, 62) if x < 160 else x, y) for x, y in poly]      # the cut edge at the binding is straight
    img = np.clip(img, 0, 1)
    for y in range(140, H - 100, 96):                               # stitching holes, each a little torn
        cv2.ellipse(img, (88, y), (5, 7), 0, 0, 360, (0.25, 0.2, 0.15), -1, cv2.LINE_AA)
        cv2.line(img, (88, y + 6), (88 + int(rng.integers(-3, 4)), y + 14), (0.55, 0.5, 0.42), 2, cv2.LINE_AA)
    return _finish(img, poly, edge_dark=0.2, edge_px=40)


def bleed(pen, px=3.0, alpha=0.35):
    """Ink that ran into damp paper: a soft halo under every wall line."""
    a = np.asarray(pen.c.layer).astype(np.float32)
    halo = cv2.GaussianBlur(a[..., 3], (0, 0), px * pen.c.ss) * alpha
    lay = np.zeros_like(a); lay[..., :3] = a[..., :3].max(axis=(0, 1)) * 0 + np.array(pen.col, np.float32); lay[..., 3] = halo
    pen.c.layer = Image.alpha_composite(Image.fromarray(lay.clip(0, 255).astype(np.uint8)), pen.c.layer)
    pen.c.d = ImageDraw.Draw(pen.c.layer)


def bezier(a, b, bend=0.25, n=40):
    """Points on a gentle curve from a to b (bend: sideways pull, as a part of the length)."""
    a, b = np.array(a, float), np.array(b, float)
    m = (a + b) / 2; t = b - a; nrm = np.array([-t[1], t[0]])
    c = m + nrm * bend
    return [tuple((1 - u) ** 2 * a + 2 * (1 - u) * u * c + u ** 2 * b) for u in np.linspace(0, 1, n)]


class Oblique(G.Panel):
    """A plan seen from above at an angle: turned by theta, squashed to squash in depth, lifted to its own
    level (origin = page px of the plan's centre point). Same T() and mask() as a Panel, so the 'you are
    here' pieces follow it."""
    def __init__(self, center, s, theta, squash, origin):
        self.rect = (0, 0, W, H); self.rot = 0
        self.c = center; self.s = s; self.th = math.radians(theta); self.sq = squash; self.o = origin
        self.wb = (-1e9, 1e9, -1e9, 1e9)

    def T(self, v):
        X, Y = v[0] - self.c[0], v[1] - self.c[1]
        u = Y * math.cos(self.th) - X * math.sin(self.th); w = Y * math.sin(self.th) + X * math.cos(self.th)
        return (self.o[0] + u * self.s, self.o[1] + w * self.s * self.sq)


def fill_mask(pen, mask, col, alpha=255, layer='c'):
    """Paint a mask's area in one colour onto the pen's wall layer (covering what was drawn under it)."""
    cv = pen.c if layer == 'c' else pen.n
    m = cv2.resize(mask, (W * cv.ss, H * cv.ss), interpolation=cv2.INTER_LINEAR)
    lay = np.zeros((H * cv.ss, W * cv.ss, 4), np.uint8); lay[..., :3] = col; lay[..., 3] = (m.astype(np.float32) / 255 * alpha).astype(np.uint8)
    cv.layer = Image.alpha_composite(cv.layer, Image.fromarray(lay)); cv.d = ImageDraw.Draw(cv.layer)


# ============================================================================ pass 5: pictures from the fly-through shots
def add_shots(pen, lay, panels, miss, style, ink, caption=None, max_n=1, sizes=((520, 330), (430, 275), (350, 225)),
              font='hand', tsize=26, kinds=('vista', 'closeup'), mark=True, numerals='123', seed=0, tint=(160, 120, 80),
              shape='ragged', pick=None, panel_of=None):
    """Put up to max_n of this mission's screenshots on the page, drawn in the maker's style, each on bare
    paper near where it was taken, with the spot it was seen from marked on the plan (a dot and the view's
    two edges) and the same numeral by both. panels: [Panel]; caption(i, entry) -> text or None.
    pick: list of shot numbers (index.json 'n') to use instead of choosing."""
    import shotart as SA
    plan = lay.plan if lay.plan is not None else None
    cands = []
    for e in SA.index():
        if e.get('miss') != miss or e.get('in_wall'): continue
        if pick is not None and e['n'] not in pick: continue
        if pick is None and e['kind'] not in kinds: continue
        for P in ([panel_of(e)] if panel_of else panels):
            x, y = P.T(e['pos'])
            if not (0 <= x < W and 0 <= y < H): continue
            u0, v0, u1, v1 = P.rect
            if not (u0 - 10 <= x <= u1 + 10 and v0 - 10 <= y <= v1 + 10): continue
            if pick is None and plan is not None and not plan[int(y), int(x)]: continue
            cands.append((0 if e['kind'] == 'vista' else 1, e, P, (x, y)))
            break
    if pick is not None:
        cands.sort(key=lambda c: pick.index(c[1]['n']))
    else:
        cands.sort(key=lambda c: (c[0], c[1]['n']))
    done = []
    pts = [c[3] for c in cands]                     # no picture may cover a spot it or another was seen from
    for kind, e, P, (x, y) in cands:
        if len(done) >= max_n: break
        if any(np.hypot(x - d[0], y - d[1]) < 200 for d in done): continue
        spot = None
        for (w, h) in sizes:
            best = None
            for cy in range(int(lay.safe[1] + h / 2), int(lay.safe[3] - h / 2), 24):
                for cx in range(int(lay.safe[0] + w / 2), int(lay.safe[2] - w / 2), 24):
                    c = lay._cost(cx, cy, w + 20, h + 20, outside=True)
                    if c == 0 and not any(abs(px - cx) < w / 2 + 50 and abs(py - cy) < h / 2 + 50 for px, py in pts):
                        dd = np.hypot(cx - x, cy - y)
                        if best is None or dd < best[0]: best = (dd, cx, cy)
            if best: spot = (best[1], best[2], w, h); break
        if not spot: continue
        cx, cy, w, h = spot
        art = SA.shot_image(SA.path_of(e), style, (w, h), ink=ink, seed=seed + e['n'], tint=tint, shape=shape)
        pen.n.layer.alpha_composite(art.resize((w * pen.n.ss, h * pen.n.ss), Image.LANCZOS),
                                    (int((cx - w / 2) * pen.n.ss), int((cy - h / 2) * pen.n.ss)))
        lay.block((cx - w / 2 - 10, cy - h / 2 - 10, cx + w / 2 + 10, cy + h / 2 + 10))
        num = numerals[len(done)] if numerals else None
        if mark:
            import shotart as SA2
            SA2.sight_mark(pen, P, e, ink, length=46, spread=26, seed=seed + e['n'])
            if num:
                lay.place((x + 22, y - 22), num, font, tsize, ink, search=40)
        txt = caption(len(done), e) if caption else None
        if num and mark: txt = (num + '  ' + txt) if txt else num
        if txt:
            lay.place((cx, cy + h / 2 + tsize * 0.9), txt, font, tsize, ink, search=60, outside=True)
        done.append((x, y))
    return len(done)
