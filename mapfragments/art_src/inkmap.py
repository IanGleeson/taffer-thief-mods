"""Hand-drawn map toolkit (remastered Thief map style): parchment scrap, fish-scale blotches,
wobbly ink strokes, dotted street edging, hand lettering. Works at 2x then downsamples."""
import math, os, random
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = {k: os.path.join(HERE, 'fonts', v) for k, v in dict(
    caps='MarcellusSC-Regular.ttf', brush='j.d.ttf', hand='Caveat-Regular.ttf', calli='Quintessential-Regular.ttf').items()}

TEXT_SCALE = 1.0      # scripts raise this so lettering stays legible inside the game's map frame
INK = (18, 12, 8)
BROWN = (96, 34, 12)
RED = (160, 24, 16)
CREAM = (244, 236, 210)


def noise(h, w, scale, seed, octaves=3):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        s = max(2, int(scale / (2 ** o)))
        small = rng.random((h // s + 2, w // s + 2)).astype(np.float32)
        out += amp * cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)[:h, :w]
        tot += amp; amp *= 0.5
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-6)


def torn_polygon(w, h, margin, seed, rough=14):
    rng = random.Random(seed)
    pts = []
    def edge(a, b, n):
        for i in range(n):
            t = i / n
            x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            j = rng.uniform(-rough, rough) + rng.choice([0, 0, 0, rng.uniform(-rough * 2.5, rough)])
            if a[1] == b[1]: y += j
            else: x += j
            pts.append((x, y))
    c = [(margin, margin), (w - margin, margin), (w - margin, h - margin), (margin, h - margin)]
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        edge(a, b, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 9))
    return pts


def parchment(W, H, seed=7, scrap=None):
    """RGB float array: yellow paper, burnt edges, fish-scale blotches with mottled cores."""
    base = np.array([232, 212, 138], np.float32) / 255
    img = np.ones((H, W, 3), np.float32) * base
    n1 = noise(H, W, 420, seed)[..., None]
    img *= 0.90 + 0.16 * n1
    img += (np.random.default_rng(seed).random((H, W, 1)).astype(np.float32) - 0.5) * 0.035   # grain
    # fish-scale pattern
    sc = np.zeros((H, W), np.uint8)
    r = 30
    for row, y in enumerate(range(-r, H + r, int(r * 0.85))):
        off = (row % 2) * r
        for x in range(-r * 2 + off, W + r * 2, r * 2):
            cv2.ellipse(sc, (x, y), (r, r), 0, 0, 180, 255, 5, cv2.LINE_AA)
    blot = noise(H, W, 300, seed + 1, 4)
    blot = np.clip((blot - 0.42) * 3.0, 0, 1)
    scales = (sc.astype(np.float32) / 255) * blot
    orange = np.array([206, 128, 48], np.float32) / 255
    img = img * (1 - 0.7 * scales[..., None]) + orange * 0.7 * scales[..., None]
    # orange wash + mottled dark spots in blotch cores
    img = img * (1 - 0.38 * blot[..., None]) + orange * 0.38 * blot[..., None]
    spots = noise(H, W, 18, seed + 2, 2)
    core = np.clip((blot - 0.45) * 2.5, 0, 1) * np.clip((spots - 0.5) * 4, 0, 1)
    dark = np.array([120, 60, 20], np.float32) / 255
    img = img * (1 - 0.55 * core[..., None]) + dark * 0.55 * core[..., None]
    if scrap is not None:
        mask = np.zeros((H, W), np.uint8)
        cv2.fillPoly(mask, [np.array(scrap, np.int32)], 255)
        dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
        burn = np.clip(1 - dist / 70, 0, 1) ** 1.6
        bn = noise(H, W, 60, seed + 3)
        burn = np.clip(burn * (0.7 + 0.6 * bn), 0, 1)
        img = img * (1 - 0.75 * burn[..., None]) + (np.array([90, 50, 18], np.float32) / 255) * 0.75 * burn[..., None]
        m = (mask.astype(np.float32) / 255)[..., None]
        bg = np.array([12, 10, 8], np.float32) / 255
        img = img * m + bg * (1 - m)
    return np.clip(img, 0, 1)


def wobble(pts, amp, seed, step=6, closed=True):
    """Resample a polyline and push it sideways by smooth noise: hand-drawn wobble."""
    rng = np.random.default_rng(abs(int(seed)))
    P = np.array(pts, np.float32)
    if closed: P = np.vstack([P, P[:1]])
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    L = np.concatenate([[0], np.cumsum(seg)])
    if L[-1] < 1: return P
    n = max(4, int(L[-1] / step))
    t = np.linspace(0, L[-1], n)
    x = np.interp(t, L, P[:, 0]); y = np.interp(t, L, P[:, 1])
    k = max(3, n // 6)
    ctrl = rng.normal(0, 1, k + 3)
    off = np.interp(np.linspace(0, k, n), np.arange(k + 3), ctrl) * amp
    dx = np.gradient(x); dy = np.gradient(y); nl = np.hypot(dx, dy) + 1e-6
    return np.stack([x - dy / nl * off, y + dx / nl * off], 1)


class Canvas:
    def __init__(self, W, H, ss=2):
        self.W, self.H, self.ss = W, H, ss
        self.layer = Image.new('RGBA', (W * ss, H * ss), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.layer)

    def S(self, pts): return [(float(x) * self.ss, float(y) * self.ss) for x, y in pts]

    def stroke(self, pts, width, col=INK, amp=1.6, seed=0, closed=True, gloss=False, taper=True):
        P = wobble(pts, amp, seed, closed=closed)
        rng = random.Random(seed)
        n = len(P)
        for i in range(n - 1):
            w = width * (0.82 + 0.3 * math.sin(i * 0.21 + seed) * 0.5 + rng.uniform(-0.06, 0.06))
            if taper and not closed: w *= min(1, (i + 2) / 6, (n - i) / 6)
            a, b = P[i], P[i + 1]
            self.d.line(self.S([a, b]), fill=col + (255,), width=max(1, int(w * self.ss)))
            r = w * self.ss / 2
            self.d.ellipse([b[0] * self.ss - r, b[1] * self.ss - r, b[0] * self.ss + r, b[1] * self.ss + r], fill=col + (255,))
        if gloss and width >= 7:
            for i in range(0, n - 1, 9):
                if rng.random() < 0.35:
                    x, y = P[i]
                    rr = width * self.ss * 0.12
                    self.d.ellipse([x * self.ss - rr, y * self.ss - rr * 1.6, x * self.ss + rr, y * self.ss + rr * 1.6], fill=(255, 255, 255, 200))
        return P

    def dots(self, pts, spacing=13, r=3.2, col=BROWN, seed=0, closed=True):
        P = wobble(pts, 0.8, seed, step=2, closed=closed)
        acc = 0; rng = random.Random(seed)
        for i in range(1, len(P)):
            acc += math.hypot(*(P[i] - P[i - 1]))
            if acc >= spacing:
                acc = 0
                x, y = P[i]; rr = r * rng.uniform(0.8, 1.2) * self.ss
                self.d.ellipse([x * self.ss - rr, y * self.ss - rr, x * self.ss + rr, y * self.ss + rr], fill=col + (235,))

    def fill(self, pts, col, alpha=255):
        self.d.polygon(self.S(pts), fill=col + (alpha,))

    def text(self, xy, s, font='brush', size=40, col=INK, angle=0, stroke=0, anchor='mm'):
        size = size * TEXT_SCALE
        ft = ImageFont.truetype(FONT[font], int(size * self.ss))
        pad = int(size * self.ss * 0.6)
        bbox = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), s, font=ft, stroke_width=int(stroke * self.ss))
        tw, th = bbox[2] - bbox[0] + 2 * pad, bbox[3] - bbox[1] + 2 * pad
        t = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        ImageDraw.Draw(t).text((pad - bbox[0], pad - bbox[1]), s, font=ft, fill=col + (255,),
                               stroke_width=int(stroke * self.ss), stroke_fill=col + (255,))
        if angle: t = t.rotate(angle, resample=Image.BICUBIC, expand=True)
        x, y = xy[0] * self.ss, xy[1] * self.ss
        if anchor == 'mm': x -= t.size[0] / 2; y -= t.size[1] / 2
        elif anchor == 'lm': x -= pad; y -= t.size[1] / 2
        self.layer.alpha_composite(t, (int(x), int(y)))
        return (bbox[2] - bbox[0]) / self.ss

    def circle(self, c, r, col=RED, width=5, seed=0):
        pts = [(c[0] + r * math.cos(a) * (1 + 0.06 * math.sin(3 * a + seed)), c[1] + r * 0.82 * math.sin(a))
               for a in np.linspace(-0.3, 2 * math.pi + 0.5, 40)]
        self.stroke(pts, width, col, amp=1.2, seed=seed, closed=False)

    def arrow(self, a, b, col=INK, width=5, seed=0, bend=0.15):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        c = (mx - dy * bend, my + dx * bend)
        pts = [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]) for t in np.linspace(0, 1, 30)]
        self.stroke(pts, width, col, amp=0.8, seed=seed, closed=False)
        ang = math.atan2(b[1] - pts[-4][1], b[0] - pts[-4][0])
        for s in (-1, 1):
            h = (b[0] - 26 * math.cos(ang + s * 0.45), b[1] - 26 * math.sin(ang + s * 0.45))
            self.stroke([b, h], width, col, amp=0.3, seed=seed + s, closed=False)

    def composite(self, base_rgb):
        lay = self.layer.resize((self.W, self.H), Image.LANCZOS)
        base = Image.fromarray((base_rgb * 255).astype(np.uint8)).convert('RGBA')
        return Image.alpha_composite(base, lay)


def contours(mask, eps=1.5, min_area=40):
    cs, _ = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for c in cs:
        if cv2.contourArea(c) < min_area: continue
        a = cv2.approxPolyDP(c, eps, True)[:, 0, :]
        if len(a) >= 3: out.append([tuple(map(float, p)) for p in a])
    return out
