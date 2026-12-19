"""Two-pages pass (2026-12-18), worker G: helpers for Bafford (2), Bonehoard (4), The Sword (6) and De Perrin (7).
The Sword's thief (both sheets, m6_sword.py and m6b_upstairs.py):
  under_tone   the floors shaded in along the inside of the walls, fading to the middle of each room
  clean        drop the faint wash a drawing's own paper leaves (on blue paper it shows as a pale box)
  dashed_box   a small dashed box (something overhead)
  loop_track   his dotted wandering track with two loops and an arrow
  tree_scribble a quick round scribble for a tree seen from above
Drawings work at page px c and return their box (for lay.block) where that makes sense."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import kit as S
import inkmap as K

W, H = S.W, S.H


# ------------------------------------------------------------------------------------------- the Sword's thief
def under_tone(pen, floor, col, depth=16, alpha=0.5, seed=6):
    """An RGBA tone under the ink lines: the floors shaded along the inside of their walls, fading inward."""
    d_ = cv2.distanceTransform((floor > 0).astype(np.uint8), cv2.DIST_L2, 5)
    a = np.clip(1 - d_ / depth, 0, 1) ** 1.4 * (floor > 0) * alpha * (0.8 + 0.3 * K.noise(H, W, 20, seed))
    lay_ = np.zeros((H * 2, W * 2, 4), np.uint8); lay_[..., :3] = col
    lay_[..., 3] = (cv2.resize(np.clip(a, 0, 1).astype(np.float32), (W * 2, H * 2)) * 255).astype(np.uint8)
    pen.c.layer = Image.alpha_composite(Image.fromarray(lay_), pen.c.layer); pen.c.d = ImageDraw.Draw(pen.c.layer)


def clean(im, lo=40):
    """Drop the faint wash a drawing's own paper leaves (on blue paper it shows as a pale box)."""
    a = np.asarray(im).copy(); al = a[..., 3].astype(np.float32)
    a[..., 3] = np.clip((al - lo) * 255 / (255 - lo), 0, 255).astype(np.uint8); return Image.fromarray(a)


def dashed_box(pen, c, w, h, col, seed=0, width=2.4, n=4):
    """A small dashed box, drawn quick (something overhead, not on this floor)."""
    x0, y0, x1, y1 = c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2
    for (a0, b0, a1, b1) in [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]:
        for k in range(n):
            t0, t1 = k / n, (k + 0.55) / n
            pen.n.stroke([(a0 + (a1 - a0) * t0, b0 + (b1 - b0) * t0), (a0 + (a1 - a0) * t1, b0 + (b1 - b0) * t1)], width, col,
                         amp=0.3, seed=seed + k, closed=False)
    return (x0 - 4, y0 - 4, x1 + 4, y1 + 4)


def loop_track(pen, c, half, amp, col, seed=0, width=3.0):
    """His dotted track, going round twice in loops, an arrow at its end. half: half its length in px."""
    pts = []
    for t in np.linspace(0, 1, 160):
        a = t * 4 * math.pi
        env = math.sin(math.pi * t) ** 0.6
        pts.append((c[0] - half + 2 * half * t + amp * math.sin(a) * env, c[1] - amp * math.cos(a) * env + amp * env))
    for j in range(0, len(pts) - 2, 3):
        pen.n.stroke(pts[j:j + 2], width, col, amp=0.2, seed=seed + j, closed=False, taper=False)
    pen.n.arrow(pts[-5], pts[-1], col, width, seed=seed, bend=0)
    return (c[0] - half - 10, c[1] - amp - 10, c[0] + half + 10, c[1] + amp * 2 + 10)


def tree_scribble(pen, c, r, col, seed=0, width=2.0):
    """A tree from above as a quick hand draws it: a lumpy loop gone round twice, a dot for the trunk."""
    rr = random.Random(seed)
    pts = []
    k0 = rr.uniform(0, 6.28)
    for i in range(0, 46):
        a = k0 + i / 20 * 2 * math.pi
        q = r * (0.8 + 0.22 * math.sin(a * 5 + seed) + rr.uniform(-0.05, 0.05))
        pts.append((c[0] + q * math.cos(a), c[1] + q * math.sin(a)))
    pen.n.stroke(pts, width, col, amp=0.3, seed=seed, closed=False)
    pen.n.d.ellipse([(c[0] - 2) * 2, (c[1] - 2) * 2, (c[0] + 2) * 2, (c[1] + 2) * 2], fill=tuple(col) + (255,))
    return (c[0] - r - 3, c[1] - r - 3, c[0] + r + 3, c[1] + r + 3)


def dotted_edge(pen, c, col, seed=0, width=2.2, step=9, dash=0.55):
    """The edge of ground he only walked round: a light broken pen line along contour c (closed)."""
    P = K.wobble(c, 0.8, seed, step=3)
    n = len(P); k = max(2, int(step / 3)); on = max(1, int(k * dash))
    for j in range(0, n, k):
        seg = [tuple(P[(j + t) % n]) for t in range(on + 1)]
        pen.c.stroke(seg, width, col, amp=0.2, seed=seed + j, closed=False, taper=False)


# ------------------------------------------------------------------------------------------- the Census Bureau
# De Perrin Street (m7_deperrin.py, sheet 14, page A) and the canal side (m7b_canal.py, sheet 15, page B): the City
# Census Bureau's printed plans of the Fourth Ward, the same plate style on both sheets (moved here from
# m7_deperrin.py when the page was split, 2026-12-18).
PR = (40, 30, 22)                                       # the Bureau's printing ink
WATER = (44, 62, 92)                                    # its second plate: the water, in blue


def census_floors(M, rooms, world, z=(-80, 0), exclude=None):
    """(ground, upper): the floors of rooms inside world (x0, x1, y0, y1), sorted as the Bureau draws them: a floor
    with another 6 ft or more under it is an upper floor (upper keeps indoor floors only)."""
    allp = M.select(rooms=rooms, z=z, exclude=exclude)
    X0, X1, Y0, Y1 = world
    allp = [p for p in allp if X0 - 2 <= min(v[0] for v in p['verts']) and max(v[0] for v in p['verts']) <= X1 + 2
            and Y0 - 2 <= min(v[1] for v in p['verts']) and max(v[1] for v in p['verts']) <= Y1 + 2]
    gw, gh = int(Y1 - Y0) + 1, int(X1 - X0) + 1
    def gpoly(p): return np.array([[(v[1] - Y0), (v[0] - X0)] for v in p['verts']], np.int32)
    zmin = np.full((gh, gw), 1e9, np.float32)
    for p in allp:
        m = np.zeros((gh, gw), np.uint8); cv2.fillPoly(m, [gpoly(p)], 1)
        zmin[m > 0] = np.minimum(zmin[m > 0], p['z'])
    def lowest(p):
        m = np.zeros((gh, gw), np.uint8); cv2.fillPoly(m, [gpoly(p)], 1)
        under = zmin[m > 0]
        return under.size == 0 or p['z'] - np.median(under) < 6.0
    ground = [p for p in allp if lowest(p)]
    upper = [p for p in allp if not lowest(p) and not p['out']]
    return ground, upper


def census_paper(m_in, m_wat, seed=27):
    """White printing paper trimmed straight, a plate mark pressed round the print, the houses (m_in) hatched
    and the water (m_wat) in engraved wave lines in the blue plate. Returns (paper, plate-mark box)."""
    rng = np.random.default_rng(seed)
    img = np.ones((H, W, 3), np.float32) * (np.array((241, 237, 226), np.float32) / 255)
    img *= (0.97 + 0.04 * K.noise(H, W, 260, seed))[..., None]
    img += (rng.random((H, W, 1)).astype(np.float32) - 0.5) * 0.018
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    edge = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy))
    img *= (1 - 0.10 * np.clip(1 - edge / 120, 0, 1) ** 2 * (0.6 + 0.8 * K.noise(H, W, 80, seed + 1)))[..., None]   # yellowed at the edges
    PM = (70, 60, W - 70, H - 60)                                             # the plate mark: a pressed rim
    pm = np.zeros((H, W), np.float32); cv2.rectangle(pm, (PM[0], PM[1]), (PM[2], PM[3]), 1.0, 3)
    img *= (1 - 0.06 * cv2.GaussianBlur(pm, (0, 0), 2.5))[..., None]
    img = np.clip(img, 0, 1)
    hat = np.zeros((H, W), np.uint8)
    for k in range(-H, W, 9): cv2.line(hat, (k, 0), (k + H, H), 255, 1, cv2.LINE_AA)
    hm = (np.minimum(hat, m_in).astype(np.float32) / 255 * 0.45)[..., None]
    img = img * (1 - hm) + (np.array(PR, np.float32) / 255) * hm
    wav = np.zeros((H, W), np.uint8)
    for yk in range(0, H, 7):
        pts = np.array([[x, yk + 2.0 * math.sin(x / 13.0 + yk)] for x in range(0, W, 6)], np.int32)
        cv2.polylines(wav, [pts], False, 255, 1, cv2.LINE_AA)
    wm = (np.minimum(wav, m_wat).astype(np.float32) / 255 * 0.75)[..., None]
    img = img * (1 - wm) + (np.array(WATER, np.float32) / 255) * wm
    poly = [(PM[0] - 34, PM[1] - 30), (PM[2] + 34, PM[1] - 30), (PM[2] + 34, PM[3] + 30), (PM[0] - 34, PM[3] + 30)]
    return S._finish(img, poly, edge_dark=0.08, edge_px=20), PM


def census_print(pen, m_out, m_in, m_up, m_wat):
    """The plan's printed lines: street edges fine, the water's edge in blue, house walls crisp, upper floors dashed."""
    for i, c in enumerate(K.contours(m_out, eps=1.5, min_area=300)):
        pen.c.stroke(c, 1.8, PR, amp=0.1, seed=i, taper=False)
    for i, c in enumerate(K.contours(m_wat, eps=1.5, min_area=200)):
        pen.c.stroke(c, 2.4, WATER, amp=0.1, seed=500 + i, taper=False)
    for i, c in enumerate(K.contours(m_in, eps=1.2, min_area=120)):
        pen.c.stroke(c, 3.4, PR, amp=0.05, seed=900 + i, taper=False)
    for i, c in enumerate(K.contours(m_up, eps=1.5, min_area=150)):
        Q = K.wobble(c, 0, 0, step=3)
        for j in range(0, len(Q) - 4, 8):
            pen.c.stroke([tuple(q) for q in Q[j:j + 4]], 2.0, PR, amp=0.0, seed=j, closed=False, taper=False)


def census_street(pen, lay, P, w, txt, size, angle=0, col=PR):
    u, v = P.T(w); pen.n.text((u, v), txt, 'marcellus', size, col, angle=angle)
    tw, th = S.text_size(txt, 'marcellus', size)
    if angle: tw, th = th, tw
    lay.block((u - tw / 2 - 4, v - th / 2 - 4, u + tw / 2 + 4, v + th / 2 + 4))


def census_numbers(pen, lay, m_in, start=1, skip=None):
    """The Bureau counts by the house: each ground-floor house gets its number, in its widest room.
    skip: a mask of houses already numbered on the other sheet. Returns the next number."""
    ink_a = np.asarray(pen.c.layer.resize((W, H)))[..., 3] > 30
    inked = cv2.dilate(ink_a.astype(np.uint8), np.ones((5, 5), np.uint8))
    n_, lab, st, cen = cv2.connectedComponentsWithStats((m_in > 0).astype(np.uint8))
    order = sorted([j for j in range(1, n_) if st[j, cv2.CC_STAT_AREA] > 2500], key=lambda j: (cen[j][1] // 180, cen[j][0]))
    k = start
    for j in order:
        if skip is not None and (skip[lab == j] > 0).mean() > 0.5: continue
        comp = ((lab == j) & (inked == 0)).astype(np.uint8)
        dt = cv2.distanceTransform(comp, cv2.DIST_L2, 5)
        cy, cx = np.unravel_index(dt.argmax(), dt.shape)
        if dt.max() < 12: continue
        w_, h_ = S.text_size('%d' % k, 'fell', 22)
        if lay._cost(cx, cy, w_ + 4, h_ + 4) >= 25 * 4: continue          # (only text counts heavily here)
        pen.n.text((cx, cy), '%d' % k, 'fell', 22, PR); k += 1
        lay.block((cx - w_ / 2 - 3, cy - h_ / 2 - 3, cx + w_ / 2 + 3, cy + h_ / 2 + 3))
    return k


def census_cartouche(pen, lay, c, head, title, sub, legend=True, gear=None):
    """The Bureau's title cartouche (double ruled box) with its legend; gear(pen, c, r, col) draws the station mark."""
    TX, TY = c
    pen.n.d.rectangle([(TX - 230) * 2, (TY - 105) * 2, (TX + 230) * 2, (TY + 125) * 2], outline=PR + (255,), width=5)
    pen.n.d.rectangle([(TX - 220) * 2, (TY - 95) * 2, (TX + 220) * 2, (TY + 115) * 2], outline=PR + (255,), width=2)
    pen.n.text((TX, TY - 64), head, 'marcellus', 22, PR)
    pen.n.text((TX, TY - 22), title, 'marcellus', 40 if len(title) < 18 else 34, PR)
    pen.n.text((TX, TY + 24), sub, 'fell', 24, PR)
    lay.block((TX - 240, TY - 115, TX + 240, TY + 135))
    if not legend: return
    LX, LY = TX - 150, TY + 62
    pen.n.d.rectangle([(LX - 44) * 2, (LY - 10) * 2, (LX - 14) * 2, (LY + 10) * 2], outline=PR + (255,), width=3)
    for k in range(5): pen.n.d.line([((LX - 44 + k * 6) * 2, (LY + 10) * 2), ((LX - 34 + k * 6) * 2, (LY - 10) * 2)], fill=PR + (200,), width=2)
    pen.n.text((LX - 4, LY), 'houses', 'fell', 22, PR, anchor='lm')
    for k in range(3): pen.n.d.line([((LX + 110 + k * 16) * 2, LY * 2), ((LX + 120 + k * 16) * 2, LY * 2)], fill=PR + (255,), width=5)
    pen.n.text((LX + 166, LY), 'upper floors', 'fell', 22, PR, anchor='lm')
    if gear:
        gear(pen, (LX - 29, LY + 34), 11, PR)
        pen.n.text((LX - 4, LY + 34), 'Public Works station', 'fell', 22, PR, anchor='lm')


def census_scale(pen, lay, P, sx0, sy0, nx, ny):
    """Scale of feet and north point, printed at the foot of the sheet."""
    ft = P.s
    for k in range(4):
        pen.n.d.rectangle([(sx0 + k * 12.5 * ft) * 2, (sy0 - 5) * 2, (sx0 + (k + 1) * 12.5 * ft) * 2, (sy0 + 5) * 2],
                          fill=(PR + (255,)) if k % 2 == 0 else None, outline=PR + (255,), width=2)
    for k, t in enumerate(('0', '25', '50 ft')):
        pen.n.text((sx0 + k * 25 * ft, sy0 + 24), t, 'fell', 18, PR)
    pen.n.d.polygon([(nx * 2, (ny - 34) * 2), ((nx - 12) * 2, (ny + 16) * 2), (nx * 2, (ny + 6) * 2)], fill=PR + (255,))
    pen.n.d.polygon([(nx * 2, (ny - 34) * 2), ((nx + 12) * 2, (ny + 16) * 2), (nx * 2, (ny + 6) * 2)], outline=PR + (255,), width=3)
    pen.n.text((nx, ny - 52), 'N', 'marcellus', 22, PR)
    lay.block((min(sx0, nx) - 20, min(sy0, ny) - 60, max(sx0 + 50 * ft, nx) + 50, max(sy0, ny) + 50))


def census_stamp(pen, c, r, ang, col=(96, 52, 118), seed=71):
    """The Bureau's filing stamp, struck crooked in violet ink, half dry."""
    from PIL import ImageFont
    lay_ = Image.new('RGBA', (int(r * 2.6), int(r * 2.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay_)
    o = r * 1.3
    d.ellipse([o - r, o - r, o + r, o + r], outline=col + (255,), width=6)
    d.ellipse([o - r * 0.74, o - r * 0.74, o + r * 0.74, o + r * 0.74], outline=col + (255,), width=3)
    f1 = ImageFont.truetype(K.FONT['marcellus'], int(r * 0.2)); f2 = ImageFont.truetype(K.FONT['marcellus'], int(r * 0.3))
    for i, ch in enumerate('CENSUS BUREAU · FILED ·'):
        a_ = -math.pi * 0.95 + i * (math.pi * 1.9 / 22)
        g = Image.new('RGBA', (int(r * 0.3), int(r * 0.3)), (0, 0, 0, 0)); ImageDraw.Draw(g).text((r * 0.15, r * 0.15), ch, font=f1, fill=col + (255,), anchor='mm')
        g = g.rotate(-math.degrees(a_) - 90, resample=Image.BICUBIC)
        lay_.alpha_composite(g, (int(o + r * 0.87 * math.cos(a_) - r * 0.15), int(o + r * 0.87 * math.sin(a_) - r * 0.15)))
    d.text((o, o), 'IV', font=f2, fill=col + (255,), anchor='mm')
    a = np.asarray(lay_.rotate(ang, resample=Image.BICUBIC)).astype(np.float32)
    a[..., 3] *= np.clip(0.35 + 0.8 * K.noise(a.shape[0], a.shape[1], 9, seed), 0, 1)       # uneven: the pad was drying
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((a.shape[1] * 2, a.shape[0] * 2))
    pen.n.layer.alpha_composite(im, (int((c[0] - a.shape[1] / 2) * 2), int((c[1] - a.shape[0] / 2) * 2)))


def thief_note(pen, lay, lines, at, size=36, col=K.BROWN, angle=-2, font='hand'):
    """The thief's writing over the print: lines from at (centre of the first line) down."""
    w = max(S.text_size(l, font, size)[0] for l in lines); lh = S.text_size('Ag', font, size)[1] * 1.25 + 4
    for i, l in enumerate(lines): pen.n.text((at[0], at[1] + i * lh), l, font, size, col, angle=angle)
    lay.block((at[0] - w / 2 - 6, at[1] - lh / 2 - 4, at[0] + w / 2 + 6, at[1] + lh * (len(lines) - 0.5) + 4))
    return w, lh


def put_art(pen, art, c, angle=0):
    """A drawing set straight onto the sheet (notes layer) at page px c; returns the (turned) art."""
    if angle: art = art.rotate(angle, resample=Image.BICUBIC, expand=True)
    big = art.resize((art.width * 2, art.height * 2), Image.LANCZOS)
    pen.n.layer.alpha_composite(big, (int(c[0] * 2 - big.width / 2), int(c[1] * 2 - big.height / 2)))
    return art


# ------------------------------------------------------------------------------------------- Bafford's rat-catcher
# m2_streets.py (page A): the street round Lord Bafford's manor and the drains under it, drawn by a rat-catcher who
# works the drains of that quarter, on the back of one of his own handbills, with a stub of grease pencil and the
# raddle he marks the bait holes with.
K.FONT.update(grace=os.path.join(S.ART, 'fonts', 'CoveredByYourGrace.ttf'))     # the rat-catcher's hand
GREASE = (44, 38, 34)         # black grease pencil
RADDLE = (150, 54, 38)        # red raddle (marking chalk)


def handbill(seed=61):
    """The back of a rat-catcher's printed handbill: cheap grey-white paper, the bill's big type and its woodcut
    rat showing through backwards, a grease spot or two, a crease, the edges soft and torn at one corner."""
    rng = np.random.default_rng(seed)
    img = S._base((224, 219, 204), seed, var=0.09, scale=300, grain=0.03)
    from PIL import ImageFont
    back = Image.new('L', (W, H), 0); d = ImageDraw.Draw(back)
    big = ImageFont.truetype(os.path.join(S.ART, 'fonts', 'CARLETON_HEADLINE_FONT.ttf'), 120)
    mid = ImageFont.truetype(os.path.join(S.ART, 'fonts', 'CARLETON_HEADLINE_FONT.ttf'), 70)
    small = ImageFont.truetype(os.path.join(S.ART, 'fonts', 'FOOTLIGHT_SUBHEADER_FONT.ttf'), 44)
    d.text((W // 2, 230), 'RATS  MICE  MOLES', font=big, fill=255, anchor='mm')
    d.text((W // 2, 360), 'TAKEN  BY  THE  DOZEN', font=mid, fill=255, anchor='mm')
    for i, ln in enumerate(['cellars, drains, stables and granaries cleared', 'holes stopped, no cure no fee',
                            'ask at the sign of the ferret, Old Quarter']):
        d.text((W // 2, 1060 + i * 62), ln, font=small, fill=255, anchor='mm')
    # the woodcut rat in the middle of the bill
    cx, cy, s = W // 2, 720, 210
    d.ellipse([cx - s, cy - s * 0.55, cx + s * 0.9, cy + s * 0.55], fill=255)
    d.ellipse([cx + s * 0.6, cy - s * 0.38, cx + s * 1.35, cy + s * 0.25], fill=255)
    d.ellipse([cx + s * 0.75, cy - s * 0.62, cx + s * 1.0, cy - s * 0.3], fill=255)
    d.line([(cx - s * 0.95, cy + s * 0.1), (cx - s * 1.6, cy + s * 0.45), (cx - s * 2.1, cy + s * 0.2)], fill=255, width=16)
    for k in (-1, 1):
        d.line([(cx - s * 0.5 + k * 40, cy + s * 0.5), (cx - s * 0.6 + k * 40, cy + s * 0.75)], fill=255, width=14)
        d.line([(cx + s * 0.45 + k * 30, cy + s * 0.5), (cx + s * 0.4 + k * 30, cy + s * 0.75)], fill=255, width=14)
    back = back.transpose(Image.Transpose.FLIP_LEFT_RIGHT).filter(ImageFilter.GaussianBlur(4.5))
    b = np.asarray(back).astype(np.float32) / 255 * 0.05
    img = img * (1 - b[..., None])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for (gx, gy, gr) in ((W * 0.83, H * 0.2, 120), (W * 0.12, H * 0.78, 90)):          # grease spots: darker, a ring round them
        dd = np.hypot(xx - gx, yy - gy) / gr * (0.85 + 0.3 * K.noise(H, W, 60, seed + int(gx)))
        img *= (1 - 0.06 * np.clip(1 - dd, 0, 1) - 0.04 * np.exp(-((dd - 1) / 0.06) ** 2))[..., None]
    fy = H // 2 + 30                                                                  # folded once
    img *= (1 - 0.06 * np.exp(-((yy - fy) / 6) ** 2) + 0.03 * np.exp(-((yy - fy - 9) / 5) ** 2))[..., None]
    img += (rng.random((H, W, 1)).astype(np.float32) - 0.5) * 0.02
    poly = S.torn(48, seed, lo=10, hi=4)
    poly = [(x, y) if not (x > W - 360 and y > H - 300 and (x - (W - 360)) + (y - (H - 300)) > 300) else (x - 60, y - 60) for x, y in poly]
    return S._finish(np.clip(img, 0, 1), poly, edge_dark=0.25, edge_px=40)


class Grease(S.Pen2):
    """A stub of black grease pencil: an even, waxy line broken by the paper's tooth, a little heavier where it
    pressed, with a faint smear; raddle() in red. Uses tips_f.Carpenter's drawing with an even width."""
    def __init__(self, col=GREASE, width=4.4):
        import tips_f as TF
        super().__init__('grease', col=col, width=width)
        self._cp = TF.Carpenter(col=col, width=width)
        self._cp.c, self._cp.n = self.c, self.n

    def line(self, pts, seed=0, closed=True, width=None, col=None, dashed=False, over=True, layer=None):
        self._cp.line(pts, seed, closed, width or self.width, col or self.col, dashed, over, layer, flat=False)

    def walls(self, mask, eps=2.0, min_area=120, seed=0, dashed=False, width=None, col=None):
        for i, c in enumerate(K.contours(mask, eps=eps, min_area=min_area)):
            self.line(c, seed + i * 7, True, width, col, dashed)

    def raddle(self, pts, seed=0, closed=False, width=5.0, dashed=False):
        self.line(pts, seed, closed, width, RADDLE, dashed, over=False, layer=self.n)

    def compose(self, paper):
        self._cp.c, self._cp.n = self.c, self.n
        return self._cp.compose(paper)


def manhole(pen, c, r, col=RADDLE, seed=0):
    """An iron drain lid as he marks it: a ring with a cross through it, in raddle."""
    pts = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 22)]
    pen.line(pts, seed, closed=False, width=4.0, col=col, over=False, layer=pen.n)
    pen.line([(c[0] - r * 0.7, c[1] - r * 0.7), (c[0] + r * 0.7, c[1] + r * 0.7)], seed + 1, closed=False, width=3.4, col=col, over=False, layer=pen.n)
    pen.line([(c[0] + r * 0.7, c[1] - r * 0.7), (c[0] - r * 0.7, c[1] + r * 0.7)], seed + 2, closed=False, width=3.4, col=col, over=False, layer=pen.n)
    return (c[0] - r - 4, c[1] - r - 4, c[0] + r + 4, c[1] + r + 4)


def rat(pen, c, s, col=GREASE, seed=0, width=3.0, flip=False):
    """His mark: a quick rat side-on, nose to the right (flip: to the left)."""
    sg = -1 if flip else 1
    def P(x, y): return (c[0] + sg * x * s, c[1] + y * s)
    body = [P(-0.9 + 1.8 * t, -0.42 * math.sin(math.pi * t) ** 0.8) for t in np.linspace(0, 1, 14)]
    belly = [P(0.9 - 1.8 * t, 0.12 + 0.1 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 10)]
    pen.line(body + belly, seed, closed=True, width=width, col=col, over=False, layer=pen.n)
    pen.line([P(0.62, -0.22), P(0.72, -0.48), P(0.8, -0.2)], seed + 1, closed=False, width=width * 0.8, col=col, over=False, layer=pen.n)   # ear
    pen.line([P(-0.9, 0.05), P(-1.4, 0.3), P(-1.9, 0.1), P(-2.2, 0.25)], seed + 2, closed=False, width=width * 0.8, col=col, over=False, layer=pen.n)   # tail
    for x in (-0.5, 0.45):
        pen.line([P(x, 0.18), P(x - 0.08, 0.4)], seed + 3, closed=False, width=width * 0.8, col=col, over=False, layer=pen.n)
    for k in (-1, 1):
        pen.line([P(0.9, 0.0), P(1.25, 0.0 + k * 0.09)], seed + 4 + k, closed=False, width=1.6, col=col, over=False, layer=pen.n)   # whiskers
    xs = [c[0] - 2.3 * s, c[0] + 1.3 * s]
    return (min(xs), c[1] - 0.6 * s, max(xs), c[1] + 0.5 * s)


# ------------------------------------------------------------------------------------------- the Hammer builders
# m4_vaults.py (page A): the Hammer masons' survey of the upper vaults and the gate of the Halls of Echoing Repose,
# made when the halls were built (long before the burricks dug under them), lettered in square capitals.
K.FONT.update(cinzel=os.path.join(S.ART, 'fonts', 'Cinzel-wght.ttf'))           # the masons' capitals
IRON = (54, 38, 32)           # iron-gall ink, gone brown
OCHRE = (168, 92, 58)         # the red ochre wash the masons lay on stone floors


def survey_sheet(seed=44):
    """Heavy parchment from the masons' lodge: warm cream, darker at the edges, a ruled double border, faint
    pricked construction lines (a square grid every 40 px, pricks where they cross), folded once long ago."""
    rng = np.random.default_rng(seed)
    img = S._base((232, 216, 180), seed, var=0.10, scale=360, grain=0.025)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x in range(130, W - 120, 80): d.line([(x, 120), (x, H - 120)], fill=(120, 90, 60, 26), width=1)
    for y in range(120, H - 110, 80): d.line([(130, y), (W - 130, y)], fill=(120, 90, 60, 26), width=1)
    for x in range(130, W - 120, 80):
        for y in range(120, H - 110, 80): d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(90, 64, 44, 70))
    d.rectangle([96, 92, W - 96, H - 92], outline=IRON + (190,), width=5)
    d.rectangle([110, 106, W - 110, H - 106], outline=IRON + (150,), width=2)
    img = S._overlay(img, lay, 0.5)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    fx = W // 2 - 20
    img *= (1 - 0.05 * np.exp(-((xx - fx) / 7) ** 2) + 0.02 * np.exp(-((xx - fx - 10) / 5) ** 2))[..., None]
    for k in range(3):                                                        # old damp: soft tide marks
        st = K.noise(H, W, 300, seed + 10 + k)
        img *= (1 - 0.06 * np.clip((st - 0.7) * 6, 0, 1) - 0.03 * np.clip(1 - np.abs(st - 0.7) * 40, 0, 1))[..., None]
    img += (rng.random((H, W, 1)).astype(np.float32) - 0.5) * 0.015
    poly = S.torn(44, seed, lo=6, hi=2.5)
    return S._finish(np.clip(img, 0, 1), poly, edge_dark=0.35, edge_px=70)


def caps(pen, c, s, size, col=IRON, angle=0, spacing=0.08):
    """Square capitals set out letter by letter with a little air between (the masons' lettering)."""
    from PIL import ImageFont
    if angle:
        pen.n.text(c, s, 'cinzel', size, col, angle=angle); return S.text_size(s, 'cinzel', size)
    ft = ImageFont.truetype(K.FONT['cinzel'], int(size * K.TEXT_SCALE))
    ws = [ft.getlength(ch) + size * spacing for ch in s]
    x = c[0] - sum(ws) / 2
    for ch, w in zip(s, ws):
        if ch != ' ': pen.n.text((x + w / 2, c[1]), ch, 'cinzel', size, col)
        x += w
    return sum(ws), S.text_size(s, 'cinzel', size)[1]


def tomb(pen, c, w, h, ang, col=IRON, width=2.0):
    """A sarcophagus on the survey: a ruled box with a cross on its lid, turned to the tomb's heading."""
    a = math.radians(ang)
    def R(dx, dy): return (c[0] + dx * math.cos(a) - dy * math.sin(a), c[1] + dx * math.sin(a) + dy * math.cos(a))
    box = [R(-w / 2, -h / 2), R(w / 2, -h / 2), R(w / 2, h / 2), R(-w / 2, h / 2)]
    pen.n.d.line([(u * 2, v * 2) for u, v in box + box[:1]], fill=col + (255,), width=int(width * 2))
    pen.n.d.line([(u * 2, v * 2) for u, v in (R(-w * 0.3, 0), R(w * 0.3, 0))], fill=col + (255,), width=int(width * 1.4))
    pen.n.d.line([(u * 2, v * 2) for u, v in (R(-w * 0.12, -h * 0.3), R(-w * 0.12, h * 0.3))], fill=col + (255,), width=int(width * 1.4))
    r = max(w, h) / 2 + 3
    return (c[0] - r, c[1] - r, c[0] + r, c[1] + r)


def compass(pen, c, r, col=IRON, north=-90):
    """The masons' compass: a ring, a four-pointed star, N lettered at the point that faces north (north: its
    page angle in degrees, -90 = up)."""
    pen.n.circle(c, r, col, 2.4, seed=3)
    for k in range(4):
        a = math.radians(north + k * 90)
        tip = (c[0] + math.cos(a) * r * 1.15, c[1] + math.sin(a) * r * 1.15)
        l = (c[0] + math.cos(a + math.pi / 2) * r * 0.18, c[1] + math.sin(a + math.pi / 2) * r * 0.18)
        rr = (c[0] + math.cos(a - math.pi / 2) * r * 0.18, c[1] + math.sin(a - math.pi / 2) * r * 0.18)
        pen.n.d.polygon([(tip[0] * 2, tip[1] * 2), (l[0] * 2, l[1] * 2), (c[0] * 2, c[1] * 2)], fill=col + (255,))
        pen.n.d.polygon([(tip[0] * 2, tip[1] * 2), (rr[0] * 2, rr[1] * 2), (c[0] * 2, c[1] * 2)], outline=col + (255,), width=3)
    an = math.radians(north)
    pen.n.text((c[0] + math.cos(an) * (r * 1.15 + 24), c[1] + math.sin(an) * (r * 1.15 + 24)), 'N', 'cinzel', 26, col)
    return (c[0] - r * 1.3 - 40, c[1] - r * 1.3 - 40, c[0] + r * 1.3 + 40, c[1] + r * 1.3 + 40)
