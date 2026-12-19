"""Two-pages pass (2026-12-18), worker H: Lost City (9), Escape! (12), the Maw (14), Mage Towers (16).
  stain_sheet  years in a damp pack: tide-marked blotches, drips, foxing, greasy smears (the Maw's journal,
               moved here from m14_maw.py so both leaves use it)
  burn_sheet   a sheet burnt through in places: holes to the frame's black, charred rims, scorch, soot
               streaked upward, sooty thumbprints, ash (the Maw's later leaf; moved from m14_maw.py)
  arch         a picture cut to a round-headed tunnel mouth (the Maw's passage of fire; moved from m14_maw.py)
  slab_stack   the Maw's places as slabs seen from above at a slant, drawn bottom up; drop: the dashed fall
               between two of them
  oiled        paper: the cistern keeper's oiled sheet (Mage Towers' Water Tower), amber, see-through in
               patches where the oil soaked in, wet rings and greasy thumbs, a fold
  coursing     stone courses ruled across a cut wall (a mason's section, not an architect's hatching)
  ripples      water in a section: short wavy strokes across it, a pale wash under them
  notice_back  paper: the back of a City Watch notice torn off a wall in the Old Quarter (Lost City page A): the
               print through backwards, dried paste in brush strokes, scraps of the older bill under it
  Crayon       a pen: a stub of blue-black grease crayon (even width, waxy, broken by the paper's grain); red():
               the red crayon for what to keep away from
  crayon_art   a picture redrawn in the crayon: a cut-out drawing thickened, coloured and broken by the grain
  daybook      paper: a leaf from the kitchen day-book of Constantine's house (Escape! page B): faint blue rules,
               a red margin, the money columns, a pot ring, grease spots and flour
Every drawing works at page px c, about s px from the middle to the edge, and returns its box (for lay.block)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import kit as S, frag as G
import inkmap as K

W, H = S.W, S.H


# ------------------------------------------------------------------------------------------- the Maw: the journal's wear
def arch(img, seed=0):
    """Cut a view to the mouth of the tunnel it shows: a rough round-headed arch, ragged at the edge."""
    a = np.asarray(img).copy(); h, w = a.shape[:2]
    m = np.zeros((h, w), np.uint8)
    r = w * 0.46; cy = int(h * 0.42)
    cv2.ellipse(m, (w // 2, cy), (int(r), int(cy * 0.95)), 0, 180, 360, 255, -1)
    cv2.rectangle(m, (int(w / 2 - r), cy), (int(w / 2 + r), h), 255, -1)
    rng = np.random.default_rng(seed)
    nz = cv2.resize(rng.random((h // 12 + 2, w // 12 + 2)).astype(np.float32), (w, h))
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    k = np.clip((d - 6 + (nz - 0.5) * 18) / 10, 0, 1)
    a[..., 3] = (a[..., 3] * k).astype(np.uint8)
    return Image.fromarray(a)


def burn_sheet(page, blobs, seed=0):
    yy, xx = np.mgrid[0:G.H, 0:G.W].astype(np.float32)
    n1 = S.K.noise(G.H, G.W, 70, seed + 1); n2 = S.K.noise(G.H, G.W, 14, seed + 2); n3 = S.K.noise(G.H, G.W, 4, seed + 3)
    jag = (n1 - 0.5) * 90 + (n2 - 0.5) * 34 + (n3 - 0.5) * 12      # in pixels: small holes are as ragged as big burns
    f = np.zeros((G.H, G.W), np.float32)
    for b in blobs:
        cx, cy, rx, ry = b[:4]; js = b[4] if len(b) > 4 else 1.0
        d = np.hypot((xx - cx), (yy - cy) * rx / ry)                 # distance, in units of rx
        f = np.maximum(f, 0.5 + 0.5 * (1 - (d + jag * js) / rx))      # 0.5 exactly at the (ragged) edge of the hole
    hole = np.clip((f - 0.50) / 0.01, 0, 1)
    rim = np.clip(1 - np.abs(f - 0.485) / 0.022, 0, 1) * (1 - hole)
    scorch = np.clip((f - 0.30) / 0.19, 0, 1) ** 1.4 * (1 - hole)
    img = np.asarray(page.convert('RGB')).astype(np.float32)
    brown = np.array([96, 56, 26], np.float32)
    img = img * (1 - 0.7 * scorch[..., None]) + brown * 0.7 * scorch[..., None]
    img = img * (1 - rim[..., None]) + np.array([28, 16, 8], np.float32) * rim[..., None]
    # soot: grey-black, smoke-stained up and around each burn (heat rises: streaked upward), patchy
    near = np.clip((f - 0.12) / 0.36, 0, 1) * (1 - hole)
    k = np.zeros((61, 9), np.float32); k[21:, 4] = 1; k /= k.sum()             # each pixel takes soot from below it: stains rise from the burn
    streak = cv2.GaussianBlur(cv2.filter2D(near, -1, k, anchor=(4, 15)), (0, 0), 7)
    soot = np.clip(np.maximum(near ** 2.2, streak * 0.8) * (0.35 + 0.9 * S.K.noise(G.H, G.W, 22, seed + 4)), 0, 1) * 0.55 * (1 - hole)
    img = img * (1 - soot[..., None]) + np.array([34, 32, 30], np.float32) * soot[..., None]
    # sooty thumbprints where it was picked up after
    rng = np.random.default_rng(seed + 5)
    for (tx, ty, ang) in [(1990, 520, 20), (1160, 1350, -15), (2040, 1080, 70)]:
        ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        u = (xx - tx) * ca + (yy - ty) * sa; v = -(xx - tx) * sa + (yy - ty) * ca
        r = np.hypot(u / 30, v / 42)
        warp = (S.K.noise(G.H, G.W, 9, seed + 7 + tx) - 0.5) * 0.35       # ridges wander, break and blur
        ridges = 0.5 + 0.5 * np.sin((r + warp) * 30 + u / 18 + rng.uniform(0, 6))
        smudge = np.clip(1 - r, 0, 1) ** 0.8
        fp = cv2.GaussianBlur((smudge * (0.35 + 0.65 * ridges) * (0.3 + 0.7 * S.K.noise(G.H, G.W, 5, seed + 9 + tx))).astype(np.float32), (0, 0), 1.1) * 0.32 * (1 - hole)
        img = img * (1 - fp[..., None]) + np.array([40, 38, 36], np.float32) * fp[..., None]
    img = img * (1 - hole[..., None]) + np.array([12, 10, 8], np.float32) * hole[..., None]   # burnt through: the frame shows
    out = S.Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    # ash: pale grey flakes and dark cinders lying about the burns
    from PIL import ImageDraw
    d = ImageDraw.Draw(out)
    ys, xs = np.nonzero((near > 0.05) & (near < 0.7))
    for _ in range(120):
        i = rng.integers(len(xs)); x, y = xs[i] + rng.normal(0, 14), ys[i] + rng.normal(0, 14)
        if not (0 <= int(y) < G.H and 0 <= int(x) < G.W) or hole[int(y), int(x)] > 0.1: continue
        if rng.random() < 0.55:                                               # a flake of ash
            sz = rng.uniform(2.5, 8); n_ = int(rng.integers(5, 9))
            pts = [(x + sz * rng.uniform(0.35, 1.5) * np.cos(t), y + sz * rng.uniform(0.35, 1.5) * np.sin(t)) for t in np.linspace(0, 6.28, n_ + 1)[:-1]]
            g = int(rng.uniform(95, 165)); d.polygon(pts, fill=(g, g - 3, g - 7), outline=(30, 26, 22))   # grey, curled, edges blackened
        else:                                                                 # a cinder
            sz = rng.uniform(0.8, 2.6); d.ellipse([x - sz, y - sz, x + sz, y + sz], fill=(24, 20, 18))
    return out
def stain_sheet(page, seed=0):
    """Years in a damp pack: brown tide-marked blotches where water dried, drips run down from one, foxing
    spots, a grey greasy smear or two. Laid over everything (the ink too), darkening like a real stain."""
    yy, xx = np.mgrid[0:G.H, 0:G.W].astype(np.float32)
    rng = np.random.default_rng(seed)
    img = np.asarray(page.convert('RGB')).astype(np.float32) / 255
    def lay_on(a, col):
        nonlocal img
        img = img * (1 - a[..., None] * (1 - np.array(col, np.float32) / 255))
    for i, (cx, cy, r, k) in enumerate([(380, 300, 260, 0.9), (1180, 420, 190, 0.6), (300, 1180, 300, 1.0), (1500, 1250, 220, 0.8),
                                         (850, 760, 330, 0.55), (2000, 300, 180, 0.7), (1720, 860, 150, 0.6), (120, 620, 160, 0.8)]):
        nz = S.K.noise(G.H, G.W, max(20, int(r / 4)), seed + 10 + i) - 0.5
        fld = 1 - np.hypot(xx - cx, (yy - cy) * 1.25) / r + nz * 0.7
        inside = np.clip(fld / 0.08, 0, 1)
        tide = np.exp(-(fld / 0.035) ** 2) * (fld > -0.06)
        tint = (0.10 + 0.10 * S.K.noise(G.H, G.W, 30, seed + 30 + i)) * inside
        lay_on(np.clip((tint + tide * 0.24) * k, 0, 1), (150, 108, 58))
    # drips run down from the top-left blotch
    for j in range(5):
        x0 = 300 + rng.uniform(-150, 160); y0 = 340 + rng.uniform(0, 80); L = rng.uniform(140, 420); w = rng.uniform(5, 11)
        xs_ = x0 + np.sin((yy - y0) / rng.uniform(40, 90)) * 4
        a = np.exp(-((xx - xs_) / w) ** 2) * ((yy > y0) & (yy < y0 + L)) * np.clip((y0 + L - yy) / 60, 0, 1)
        head = np.exp(-(np.hypot(xx - x0 - np.sin(L / 60) * 4, yy - y0 - L) / (w * 1.3)) ** 2)
        lay_on(np.clip((a * 0.18 + head * 0.3), 0, 1), (140, 100, 54))
    # foxing
    for _ in range(140):
        x, y, r = rng.uniform(0, G.W), rng.uniform(0, G.H), rng.uniform(1.5, 7)
        x0_, x1_, y0_, y1_ = int(max(0, x - 3 * r)), int(min(G.W, x + 3 * r)), int(max(0, y - 3 * r)), int(min(G.H, y + 3 * r))
        if x1_ <= x0_ or y1_ <= y0_: continue
        sub = np.exp(-((xx[y0_:y1_, x0_:x1_] - x) ** 2 + (yy[y0_:y1_, x0_:x1_] - y) ** 2) / (r * r))
        a = np.zeros((G.H, G.W), np.float32); a[y0_:y1_, x0_:x1_] = sub * rng.uniform(0.2, 0.5)
        lay_on(a, (128, 84, 40))
    # greasy grey smears where hands held it
    for (cx, cy, ang, L) in [(140, 300, 75, 220), (640, 90, 10, 260)]:
        ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        u = (xx - cx) * ca + (yy - cy) * sa; v = -(xx - cx) * sa + (yy - cy) * ca
        a = np.exp(-(u / L) ** 2 - (v / 38) ** 2) * (0.5 + 0.6 * S.K.noise(G.H, G.W, 12, seed + 90)) * 0.22
        lay_on(np.clip(a, 0, 1), (90, 86, 80))
    return S.Image.fromarray(np.clip(img * 255, 0, 255).astype(np.uint8))


# ------------------------------------------------------------------------------------------- the Maw: the stack
def slab_stack(pen, P, PS, order, paper, edge, seed=30, thick=16):
    """Each place a slab seen from above at a slant (its Oblique panel in P, its floors in PS), drawn from the
    bottom of the leaf up so each covers what lies under it; stray bits under 15% of the biggest piece are
    left off. Returns ({key: floor mask}, the union of them)."""
    masks = {}
    for k in order:
        m = P[k].mask(PS[k])
        n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((11, 11), np.uint8)))
        if n > 2:
            big = st[1:, cv2.CC_STAT_AREA].max()
            m = (np.isin(lab, [j for j in range(1, n) if st[j, cv2.CC_STAT_AREA] >= 0.15 * big]) & (m > 0)).astype(np.uint8) * 255
        masks[k] = m
    for i, k in reversed(list(enumerate(order))):
        m = masks[k]
        side = cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, thick]]), (W, H))
        slab = cv2.bitwise_or(m, side)
        S.fill_mask(pen, slab, edge, 255)
        S.fill_mask(pen, m, paper, 255)
        pen.walls(slab, seed=seed + 40 + i * 13)
        pen.walls(m, seed=seed + i * 11)
    S.bleed(pen, 2.2, 0.28)
    plan = np.zeros((H, W), np.uint8)
    for m in masks.values(): plan = cv2.bitwise_or(plan, m)
    return masks, plan


def drop(pen, pa, pb, col, top_ring=True, bottom_ring=True):
    """A drop from one place to the next: a dashed line, a ring where it leaves and where it lands, an arrow
    down onto the lower one."""
    pts = [(pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t) for t in np.linspace(0, 1, 60)]
    for j in range(0, len(pts) - 2, 4):
        pen.n.stroke(pts[j:j + 2], 2.4, col, amp=0.2, seed=j, closed=False, taper=False)
    for q, on in ((pa, top_ring), (pb, bottom_ring)):
        if on: pen.n.d.ellipse([(q[0] - 7) * 2, (q[1] - 4) * 2, (q[0] + 7) * 2, (q[1] + 4) * 2], outline=col + (255,), width=4)
    pen.n.arrow((pb[0], pb[1] - 30), (pb[0], pb[1] - 8), col, 2.5, seed=int(pb[0]), bend=0)


# ------------------------------------------------------------------------------------------- Mage Towers: the Water Tower
def oiled(seed=61):
    """The cistern keeper's sheet: stout paper rubbed with linseed oil against the wet, gone amber and see-
    through in patches where it soaked in, rings where wet jars stood on it, greasy thumbs at the corners
    he holds, folded once across."""
    rng = np.random.default_rng(seed)
    img = S._base((226, 214, 178), seed, var=0.07, scale=300, grain=0.02)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    soak = np.clip((K.noise(H, W, 260, seed + 1) - 0.45) * 2.4, 0, 1)
    soak = cv2.GaussianBlur(soak.astype(np.float32), (0, 0), 14)
    img = img * (1 - 0.10 * soak[..., None]) + np.array([0.62, 0.50, 0.26]) * 0.10 * soak[..., None]
    for cx, cy, r in ((1720, 1160, 95), (1880, 260, 70)):           # rings from wet jars
        d = np.hypot(xx - cx, yy - cy) + (K.noise(H, W, 30, seed + cx) - 0.5) * 10
        ring = np.exp(-((d - r) / 3.0) ** 2) * (0.5 + 0.5 * K.noise(H, W, 12, seed + cy))
        img *= (1 - 0.10 * ring)[..., None]
    for cx, cy, a in ((150, 1290, 40), (2060, 1290, -30), (150, 150, -20)):   # greasy thumbs
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        u = (xx - cx) * ca + (yy - cy) * sa; v = -(xx - cx) * sa + (yy - cy) * ca
        g = np.exp(-(u / 60) ** 2 - (v / 44) ** 2) * (0.6 + 0.4 * K.noise(H, W, 8, seed + cx))
        img = img * (1 - 0.12 * g[..., None]) + np.array([0.45, 0.38, 0.24]) * 0.12 * g[..., None]
    fx = W // 2 - 30                                                 # folded once across
    img *= (1 - 0.07 * np.exp(-((xx - fx) / 5) ** 2) + 0.035 * np.exp(-((xx - fx - 8) / 4) ** 2))[..., None]
    poly = S.torn(42, seed, lo=4, hi=2)
    return S._finish(np.clip(img, 0, 1), poly, edge_dark=0.22, edge_px=45)


def coursing(pen, mask, col, course=13, joint=34, seed=0, alpha=150, width=1.4):
    """Stone courses across a cut wall: level bed joints every course px, the upright joints staggered
    course by course, only inside mask; a pale wash under them for the stone."""
    r = random.Random(seed)
    pen.wash(mask, (150, 150, 160), 0.30, seed=seed)
    lay = np.zeros((H, W), np.uint8)
    for k, y in enumerate(range(0, H, course)):
        cv2.line(lay, (0, y), (W, y), 255, 1, cv2.LINE_AA)
        off = (k % 2) * joint // 2 + r.randint(-3, 3)
        for x in range(off, W, joint):
            cv2.line(lay, (x, y), (x, min(H - 1, y + course)), 255, 1, cv2.LINE_AA)
    a = np.minimum(lay, mask).astype(np.float32) / 255 * alpha
    big = cv2.resize(a, (W * 2, H * 2))
    L = np.zeros((H * 2, W * 2, 4), np.uint8); L[..., :3] = col; L[..., 3] = big.astype(np.uint8)
    pen.c.layer = Image.alpha_composite(pen.c.layer, Image.fromarray(L)); pen.c.d = ImageDraw.Draw(pen.c.layer)


def ripples(pen, mask, col, wash=(70, 110, 170), spacing=22, step=46, seed=0, width=1.6):
    """Water cut by the section: a pale blue wash and short wavy strokes in rows across it."""
    pen.wash(mask, wash, 0.40, seed=seed)
    r = random.Random(seed)
    ys, xs = np.nonzero(mask)
    if not len(ys): return
    for y in range(int(ys.min()) + spacing // 2, int(ys.max()), spacing):
        x0 = int(xs.min()) + r.randint(0, step)
        for x in range(x0, int(xs.max()), step):
            pts = [(x + t, y + 2.6 * math.sin(t / 5.0)) for t in range(0, 26, 3)]
            if all(0 <= int(q[1]) < H and 0 <= int(q[0]) < W and mask[int(q[1]), int(q[0])] for q in pts):
                pen.c.stroke(pts, width, col, amp=0.2, seed=x + y, closed=False, taper=True)


# ------------------------------------------------------------------------------------------- Lost City: the scavenger's sheet
import tips_f as TF
CRAYON = (38, 44, 74)          # blue-black grease crayon
RED_CRAYON = (164, 46, 36)


def notice_back(seed=91):
    """The back of a City Watch notice torn down from a wall in the Old Quarter: thin grey-buff bill paper,
    the notice showing through backwards, dried paste brushed across it in streaks, scraps of an older bill
    still stuck to it, torn off the wall all round."""
    rng = np.random.default_rng(seed)
    img = S._base((214, 206, 186), seed, var=0.08, scale=280, grain=0.03)
    back = Image.new('L', (W, H), 0); d = ImageDraw.Draw(back)
    big = ImageFont.truetype(os.path.join(S.ART, 'fonts', 'CARLETON_HEADLINE_FONT.ttf'), 112)
    mid = ImageFont.truetype(os.path.join(S.ART, 'fonts', 'CARLETON_HEADLINE_FONT.ttf'), 64)
    small = ImageFont.truetype(os.path.join(S.ART, 'fonts', 'FOOTLIGHT_SUBHEADER_FONT.ttf'), 40)
    d.text((300, 150), 'NOTICE', font=big, fill=255)
    d.text((300, 300), 'THE OLD QUARTER IS CLOSED', font=mid, fill=255)
    r = random.Random(seed)
    words = ('by order of the baron and the city watch no person shall enter the streets beyond the barricade '
             'since the earthquake on pain of a fine or the stocks for the ground is unsafe').split()
    for y in range(430, H - 220, 60):
        d.text((300, y), ' '.join(r.choice(words) for _ in range(13)), font=small, fill=255)
    back = back.transpose(Image.Transpose.FLIP_LEFT_RIGHT).filter(ImageFilter.GaussianBlur(4))
    b = np.asarray(back).astype(np.float32) / 255 * 0.045
    img = img * (1 - b[..., None])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    paste = np.zeros((H, W), np.float32)                              # dried paste: wide brush strokes, glossy and yellowed
    for k in range(9):
        y0 = rng.uniform(100, H - 100); a = rng.uniform(-0.12, 0.12); wdt = rng.uniform(40, 90)
        band = np.exp(-(((yy - y0 - (xx - W / 2) * a)) / wdt) ** 2)
        streak = 0.6 + 0.4 * np.sin(yy * 0.9 + K.noise(H, W, 6, seed + k) * 9)
        paste = np.maximum(paste, band * streak * np.clip(K.noise(H, W, 120, seed + 20 + k) * 1.6 - 0.3, 0, 1))
    paste = cv2.GaussianBlur(paste, (0, 0), 2)
    img = img * (1 - 0.13 * paste[..., None]) + np.array([0.72, 0.62, 0.36]) * 0.13 * paste[..., None]
    for (cx, cy, w, h, ang) in ((2010, 150, 240, 160, 8), (200, 1262, 190, 140, -5)):   # scraps of the bill under it
        m = np.zeros((H, W), np.uint8)
        pts = cv2.boxPoints(((cx, cy), (w, h), ang)).astype(np.float32)
        pts += rng.normal(0, 9, pts.shape).astype(np.float32)
        cv2.fillPoly(m, [pts.astype(np.int32)], 255)
        m = cv2.GaussianBlur(m, (0, 0), 1.5).astype(np.float32) / 255
        img = img * (1 - 0.7 * m[..., None]) + np.array([0.80, 0.74, 0.64]) * 0.7 * m[..., None]
        lay = Image.new('L', (W, H), 0); dl = ImageDraw.Draw(lay)
        for j, ln in enumerate(('REWARD', 'for news of', 'the man known', 'as the')):
            dl.text((cx - w / 2 + 18, cy - h / 2 + 14 + j * 38), ln, font=small if j else mid, fill=255)
        t = np.asarray(lay.filter(ImageFilter.GaussianBlur(1.3))).astype(np.float32) / 255 * m * 0.22
        img = img * (1 - t[..., None]) + np.array([0.55, 0.18, 0.14]) * t[..., None]
    poly = S.torn(46, seed, lo=20, hi=7)
    return S._finish(np.clip(img, 0, 1), poly, edge_dark=0.25, edge_px=40)


class Crayon(TF.Carpenter):
    """A stub of grease crayon: an even, waxy line (it does not swell like a flat pencil), skipping over the
    paper's grain; red() for the red crayon."""
    def __init__(self, col=CRAYON, width=4.6):
        super().__init__(col=col, width=width)

    def _run(self, a, b, w, col, alpha, layer=None, flat=True):
        d = (layer or self.c).d
        d.line([(a[0] * 2, a[1] * 2), (b[0] * 2, b[1] * 2)], fill=col + (alpha,), width=max(2, int(w * 1.6)))
        r = w * 0.8
        d.ellipse([b[0] * 2 - r, b[1] * 2 - r, b[0] * 2 + r, b[1] * 2 + r], fill=col + (alpha,))

    def red(self, pts, seed=0, closed=False, width=5.0):
        self.line(pts, seed, closed, width, RED_CRAYON, False, over=False, layer=self.n)

    def compose(self, paper):
        base = Image.fromarray((np.clip(paper, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
        tooth = cv2.GaussianBlur(np.random.default_rng(9).random((H, W)).astype(np.float32), (0, 0), 0.9)
        grain = np.clip((tooth - 0.22) * 2.6, 0.38, 1.0)
        out = base
        for layer, k in ((self.c.layer, 1.0), (self.n.layer, 1.0)):
            lay = np.asarray(layer.resize((W, H), Image.LANCZOS)).astype(np.float32)
            lay[..., 3] *= grain * np.clip(0.75 + 0.4 * K.noise(H, W, 3, 71, 2), 0, 1) * k
            out = Image.alpha_composite(out, Image.fromarray(lay.clip(0, 255).astype(np.uint8)))
        return out.convert('RGB')


def crayon_art(art, col=CRAYON, grow=2, strength=1.0):
    """A cut-out drawing gone over in the crayon: its strokes thickened and run together, in the crayon's
    colour (the grain breaks it up when the page is composed)."""
    a = np.asarray(art).copy(); al = a[..., 3].astype(np.float32)
    al = cv2.dilate(al, np.ones((grow, grow), np.uint8)); al = cv2.GaussianBlur(al, (0, 0), 0.9)
    al = np.clip((al - 50) * 1.5 * strength, 0, 255)
    a[..., :3] = col; a[..., 3] = al.astype(np.uint8)
    return Image.fromarray(a)


# ------------------------------------------------------------------------------------------- Escape!: the cook's day-book
def daybook(seed=121):
    """A leaf torn from the kitchen day-book: cream paper ruled in faint blue with a red margin and the
    money columns at the right (headed in print), the ring of a pot set down on it, grease spots that went
    see-through, a dusting of flour, torn out along the stitching on the left."""
    rng = np.random.default_rng(seed)
    img = S._base((234, 226, 206), seed, var=0.06, scale=320, grain=0.02)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for y in range(190, H - 110, 52): d.line([(110, y), (W - 100, y)], fill=(110, 140, 190, 70), width=2)
    d.line([(250, 100), (250, H - 100)], fill=(190, 70, 70, 90), width=3)
    d.line([(258, 100), (258, H - 100)], fill=(190, 70, 70, 60), width=2)
    for x in (W - 330, W - 230, W - 150): d.line([(x, 120), (x, H - 100)], fill=(110, 140, 190, 80), width=2)
    hf = ImageFont.truetype(os.path.join(S.ART, 'fonts', 'IMFeENrm28P.ttf'), 30)
    for x, t in ((W - 300, 'l.'), (W - 205, 's.'), (W - 125, 'd.')): d.text((x, 140), t, font=hf, fill=(90, 110, 150, 130))
    img = S._overlay(img, lay, 0.4)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy, r = 1560, 1080, 120                                     # a pot set down on it
    dd = np.hypot(xx - cx, yy - cy) + (K.noise(H, W, 30, seed + 1) - 0.5) * 12
    ring = np.exp(-((dd - r) / 4.0) ** 2) * (0.6 + 0.4 * K.noise(H, W, 10, seed + 2)) + np.exp(-((dd - r + 7) / 2.5) ** 2) * 0.4
    img = img * (1 - 0.16 * ring[..., None]) + np.array([0.42, 0.30, 0.18]) * 0.16 * ring[..., None]
    for _ in range(14):                                             # grease: see-through, darker, soft
        gx, gy, gr = rng.uniform(150, W - 150), rng.uniform(150, H - 150), rng.uniform(8, 34)
        g = np.exp(-((xx - gx) ** 2 + (yy - gy) ** 2) / (gr * gr)) * rng.uniform(0.3, 0.7)
        img = img * (1 - 0.14 * g[..., None]) + np.array([0.62, 0.52, 0.32]) * 0.14 * g[..., None]
    flour = np.clip((K.noise(H, W, 90, seed + 5) - 0.6) * 3, 0, 1) * (rng.random((H, W)) < 0.25)
    flour = cv2.GaussianBlur(flour.astype(np.float32), (0, 0), 1.2)
    img = img + 0.10 * flour[..., None]
    poly = S.torn(46, seed, lo=6, hi=3)
    poly = [(max(x, 70) if x < 180 else x, y) for x, y in poly]      # torn out along the stitching: a straighter left edge
    return S._finish(np.clip(img, 0, 1), poly, edge_dark=0.2, edge_px=40)
