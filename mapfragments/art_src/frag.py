"""Shared fragment-page builder: area selection from level data, panel layout, styles.
Styles:
  burnt  - vanilla beige paper (inpainted from the mission's own page) + burnt-brown wobbly walls with a soft halo
           (Bafford, Cragscleft, Bonehoard, Assassins, Sword, Guild, Mage Towers, Song)
  painted- see m7_cathedral.py (Haunted Cathedral)
Page = 2208x1440 RGBA; written by mapfiles.write_page as PAGE000 (unlocked by map_min_page 0)."""
import sys, os, re, io, math
import numpy as np, cv2
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
SEC = os.path.join(os.path.dirname(HERE), 'sec')
sys.path.insert(0, SEC); sys.path.insert(0, HERE)
import floors as F, mbscan_lib as L, overlay as O
import inkmap as K
K.TEXT_SCALE = 1.3

W, H = 2208, 1440
BURNT = (62, 32, 14)
HALO = (120, 72, 36)
TEXT = (34, 22, 14)


class Mission:
    def __init__(self, n):
        self.n = n
        self.cells, self.rooms, self.names, self.par, self.lookup = F.load(n)
        self.fp = [p for p in F.floor_polys(n)]

    def objects(self, pattern, bbox=None):
        """[(x,y,z,yaw_deg, name)] of concrete objects whose name/archetype chain matches pattern."""
        if not hasattr(self, '_pos'):
            c, names, models, par, pos, scale = L.mission(self.n)
            self._pos, self._onames, self._opar = pos, names, par
        out = []
        for o, p in self._pos.items():
            if o <= 0: continue
            ch = [self._onames.get(o, '')] + L.chain(self._opar, self._onames, o)
            if not re.search(pattern, ' | '.join(ch), re.I): continue
            if bbox and not (bbox[0] <= p[0] <= bbox[1] and bbox[2] <= p[1] <= bbox[3]): continue
            out.append((p[0], p[1], p[2], p[3][2] * 360.0 / 65536, ch[0] or ch[1]))
        return out

    def chain(self, p):
        if p['room'] is None: return []
        return [self.names.get(p['room'], '')] + L.chain(self.par, self.names, p['room'])

    def select(self, rooms=None, exclude=None, bbox=None, z=None, outdoor=None, medium=1):
        """rooms/exclude: regexes matched against any name in the room's archetype chain."""
        out = []
        for p in self.fp:
            if medium is not None and p['medium'] != medium: continue
            ch = ' | '.join(self.chain(p))
            if rooms and not re.search(rooms, ch): continue
            if exclude and re.search(exclude, ch): continue
            if z and not (z[0] <= p['z'] <= z[1]): continue
            if outdoor is not None and p['out'] != outdoor: continue
            if bbox and not all(bbox[0] <= v[0] <= bbox[1] and bbox[2] <= v[1] <= bbox[3] for v in p['verts']): continue
            out.append(p)
        return out


class Panel:
    """World (x,y) -> page px inside rect (u0,v0,u1,v1); right = +y, down = +x (vanilla orientation).
    rot=90 turns the plan a quarter (for tall areas in wide panels), rot=270 a quarter the other way."""
    def __init__(self, polys, rect, pad=30, rot=0, world=None, trim=0):
        self.rect = rect; self.rot = rot
        xs = [v[0] for p in polys for v in p['verts']]; ys = [v[1] for p in polys for v in p['verts']]
        if world: x0, x1, y0, y1 = world
        elif trim: x0, x1, y0, y1 = (np.percentile(xs, trim), np.percentile(xs, 100 - trim), np.percentile(ys, trim), np.percentile(ys, 100 - trim))
        else: x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        self.wb = (x0, x1, y0, y1)
        u0, v0, u1, v1 = rect
        ww, wh = (y1 - y0, x1 - x0) if rot == 0 else (x1 - x0, y1 - y0)
        self.s = min((u1 - u0 - 2 * pad) / ww, (v1 - v0 - 2 * pad) / wh)
        self.ou = u0 + (u1 - u0 - ww * self.s) / 2
        self.ov = v0 + (v1 - v0 - wh * self.s) / 2

    def T(self, v):
        x0, x1, y0, y1 = self.wb
        if self.rot == 0: return (self.ou + (v[1] - y0) * self.s, self.ov + (v[0] - x0) * self.s)
        if self.rot == 270: return (self.ou + (v[0] - x0) * self.s, self.ov + (y1 - v[1]) * self.s)
        return (self.ou + (x1 - v[0]) * self.s, self.ov + (v[1] - y0) * self.s)

    def mask(self, polys, close=5, clip=True):
        m = np.zeros((H, W), np.uint8)
        if clip:   # keep only polygons inside the panel (trimmed outliers are dropped)
            u0, v0, u1, v1 = self.rect
            polys = [p for p in polys if all(u0 - 5 <= self.T(v)[0] <= u1 + 5 and v0 - 5 <= self.T(v)[1] <= v1 + 5 for v in p['verts'])]
        for p in polys:
            cv2.fillPoly(m, [np.array([self.T(v) for v in p['verts']], np.int32)], 255)
        if close: m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((close, close), np.uint8))
        return m


def vanilla_paper(n, page, bh_thresh=25, grow=13, extra_mask=None, border=70, kernel=41, flip=False):
    """The mission's own map page with its drawing removed (inpainted) -> RGB float array WxH."""
    im = O.page_image(n, page).resize((W, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    lum = cv2.GaussianBlur(a.mean(2) * 255, (0, 0), 2.5).astype(np.uint8)
    # black-hat = thin dark features only (ink lines, lettering); broad shading/light shafts survive
    bh = cv2.morphologyEx(lum, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel, kernel)))
    m = (bh > bh_thresh).astype(np.uint8) * 255
    if extra_mask is not None: m |= extra_mask
    m = cv2.dilate(m, np.ones((grow, grow), np.uint8))
    m[:border, :] = 0; m[-border:, :] = 0; m[:, :border] = 0; m[:, -border:] = 0   # keep the page frame
    small = cv2.resize((a * 255).astype(np.uint8), (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    ms = cv2.resize(m, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST)
    fixed = cv2.inpaint(cv2.cvtColor(small, cv2.COLOR_RGB2BGR), ms, 9, cv2.INPAINT_TELEA)
    fixed = cv2.cvtColor(fixed, cv2.COLOR_BGR2RGB)
    up = cv2.resize(fixed, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    mf = cv2.GaussianBlur(m, (0, 0), 3).astype(np.float32)[..., None] / 255
    # keep the original paper grain outside the mask
    out = np.clip(a * (1 - mf) + up * mf, 0, 1)
    return out[::-1, ::-1].copy() if flip else out


def warp(mask, amp=3.0, scale=90, seed=0):
    """Smooth random displacement: makes ruler-straight geometry look hand-drawn."""
    h, w = mask.shape
    dx = (K.noise(h, w, scale, seed) - 0.5) * 2 * amp
    dy = (K.noise(h, w, scale, seed + 99) - 0.5) * 2 * amp
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(mask, gx + dx, gy + dy, cv2.INTER_LINEAR)


class Burnt:
    """Two canvases: halo (blurred, brown) under core (dark burnt line), plus raster wall strips."""
    def __init__(self):
        self.halo = K.Canvas(W, H); self.core = K.Canvas(W, H); self.notes = K.Canvas(W, H)
        self.rcore = np.zeros((H, W), np.float32)

    def plan(self, floor, wall_px=16, width=6, seed=0, outer=True, min_area=150):
        """Single-stroke walls: gaps between rooms (closing - floor) filled as ink strips,
        plus the outer outline of the closed shape."""
        k = np.ones((wall_px, wall_px), np.uint8)
        closed = cv2.morphologyEx(floor, cv2.MORPH_CLOSE, k)
        strips = cv2.subtract(closed, floor)
        strips = cv2.morphologyEx(strips, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        strips = warp(strips, 2.5, 80, seed)
        # thin very fat strips (solid blocks) down to an outline so big solids don't become black blobs
        fat = cv2.erode(strips, np.ones((wall_px + 6, wall_px + 6), np.uint8))
        strips = cv2.subtract(strips, fat)
        self.rcore = np.maximum(self.rcore, strips.astype(np.float32) / 255)
        if outer:
            for i, c in enumerate(K.contours(closed, eps=1.6, min_area=min_area)):
                self.line(c, width, True, seed + i * 7)

    def line(self, pts, width=6, closed=True, seed=0, amp=1.6):
        P = K.wobble(pts, amp, seed, closed=closed)
        self.halo.stroke([tuple(q) for q in P], width * 3.2, HALO, amp=0.3, seed=seed, closed=False, taper=False)
        self.core.stroke([tuple(q) for q in P], width, BURNT, amp=0.4, seed=seed + 1, closed=False, taper=not closed)

    def walls(self, mask, width=6, eps=1.6, min_area=120, seed=0):
        for i, c in enumerate(K.contours(mask, eps=eps, min_area=min_area)):
            self.line(c, width, True, seed + i * 7)

    def compose(self, paper):
        rc = cv2.GaussianBlur(self.rcore, (0, 0), 0.9)
        halo_r = cv2.GaussianBlur(cv2.dilate(self.rcore, np.ones((9, 9), np.uint8)), (0, 0), 7) * 0.35
        hcol = np.array(HALO, np.float32) / 255; ccol = np.array(BURNT, np.float32) / 255
        paper = paper * (1 - halo_r[..., None]) + hcol * halo_r[..., None]
        paper = paper * (1 - rc[..., None]) + ccol * rc[..., None]
        base = Image.fromarray((np.clip(paper, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
        hl = self.halo.layer.resize((W, H), Image.LANCZOS)
        r, g, b, a = hl.split()
        a = a.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.35))
        hl = Image.merge('RGBA', (r, g, b, a))
        out = Image.alpha_composite(base, hl)
        core = self.core.layer.resize((W, H), Image.LANCZOS)
        cr, cg, cb, ca = core.split()
        core_soft = Image.merge('RGBA', (cr, cg, cb, ca.filter(ImageFilter.GaussianBlur(0.8))))
        out = Image.alpha_composite(out, core_soft)
        out = Image.alpha_composite(out, self.notes.layer.resize((W, H), Image.LANCZOS))
        return out


def save(img, name):
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    img = img.convert('RGB')
    img.save(os.path.join(HERE, 'out', name + '.png'))
    img.resize((1104, 720), Image.LANCZOS).save(os.path.join(HERE, 'out', name + '_half.png'))
    return img


def tint_mask(n, page, thresh=18):
    """Pixels of a vanilla page that are bluish (the 'you are here' style wash) -> uint8 mask."""
    im = O.page_image(n, page).resize((W, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.int16)
    return (((a[..., 2] - a[..., 0]) > thresh).astype(np.uint8) * 255)


class Drafted:
    """'map prepared by RS' style (Undercover, Strange Bedfellows): thin clean brown room outlines."""
    COL = (112, 72, 44)

    def __init__(self):
        self.core = K.Canvas(W, H); self.notes = K.Canvas(W, H)

    def rooms(self, mask, width=3.0, seed=0, min_area=60):
        for i, c in enumerate(K.contours(mask, eps=1.2, min_area=min_area)):
            self.core.stroke(c, width, self.COL, amp=0.35, seed=seed + i, closed=True, taper=False)

    def box(self, c, w, h, width=2.2, seed=0):
        x, y = c
        self.core.stroke([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)],
                         width, self.COL, amp=0.2, seed=seed, closed=True, taper=False)

    def compose(self, paper):
        base = Image.fromarray((paper * 255).astype(np.uint8)).convert('RGBA')
        core = self.core.layer.resize((W, H), Image.LANCZOS)
        r, g, b, a = core.split()
        core = Image.merge('RGBA', (r, g, b, a.filter(ImageFilter.GaussianBlur(0.7))))
        out = Image.alpha_composite(base, core)
        return Image.alpha_composite(out, self.notes.layer.resize((W, H), Image.LANCZOS))


def water_hatch(canvas, mask, spacing=26, amp=4, col=(90, 60, 40), width=2.2, seed=0):
    """Wavy horizontal lines clipped to a water mask (hand-drawn water)."""
    import random
    rng = random.Random(seed)
    ys, xs = np.nonzero(mask)
    if not len(ys): return
    for y in range(int(ys.min()) + spacing // 2, int(ys.max()), spacing):
        row = mask[y]
        x = 0
        while x < W:
            if row[x]:
                x0 = x
                while x < W and row[x]: x += 1
                if x - x0 > 24:
                    pts = [(xx, y + amp * math.sin((xx + rng.random() * 40) / 9.0)) for xx in range(x0 + 6, x - 6, 6)]
                    if len(pts) > 2: canvas.stroke(pts, width, col, amp=0.2, seed=rng.randrange(999), closed=False)
            x += 1


def text_width(s, font='brush', size=38):
    from PIL import ImageFont, ImageDraw
    ft = ImageFont.truetype(K.FONT[font], int(size * K.TEXT_SCALE))
    b = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), s, font=ft)
    return b[2] - b[0]


def callout(notes, target, txt, at, col=TEXT, size=38, bend=0.15, font='brush', seed=0):
    """Label at `at` (centre) with an arrow from the label's nearer side to `target` (page px)."""
    notes.text(at, txt, font, size, col)
    w = text_width(txt, font, size)
    side = -1 if target[0] < at[0] else 1
    start = (at[0] + side * (w / 2 + 14), at[1] + 4)
    notes.arrow(start, target, col, 4, seed=seed or int(abs(target[0] + target[1])), bend=bend)
