"""the gardens and the Water Tower (Mage Towers) as a garden designer's plan, pass 3 (2026-12-16).
Fine ink on heavy cream paper, the grounds washed green, each tower in its element's colour, the clipped
hedges filled dark, every tree and shrub where it stands (from the level), the statue rows, a lettered key.
The keep is only its outline to him: he works outside it. Beside the plan: the four towers drawn in
elevation from the level, each in its colour, a hand-coloured print of the grounds pinned into photo
corners (sun-faded on one side), and the Water Tower in section, numbered by floor (HERE_EXTRA follows it).
Lore/doodle pass (2026-12-18): a watering can and a sprig, with what came in at the north gate, in the bare top
margin over the view of the grounds (the bottom right has no room)."""
import sys, os, math, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, icons as I, vignette as V, shotart as SA, floors as F
import helpers_d as D, tips_c as TC, tips_d as TD
import cv2, numpy as np
from PIL import Image

M = G.Mission(16)
grounds = M.select(rooms=r'grounds|Wall|Water Trig', z=(-52, -15))
towers = M.select(rooms=r'Fire Tower|Air Tower|Earth Tower|Water Tower', z=(-50, -38), medium=None)
keep = M.select(rooms=r'Great Hall|1st floor|Library|Mage Keep', z=(-58, -40))
P = G.Panel(grounds + towers, (150, 220, 1300, 1290), pad=30, world=(-175, 175, -175, 175))
INK = (46, 38, 28)
GREEN, HEDGE = (70, 130, 60), (34, 84, 40)
TCOL = {'Fire': (200, 80, 40), 'Air': (176, 160, 214), 'Earth': (120, 96, 52), 'Water': (60, 100, 180)}
pen = S.Pen2('neat', col=INK, width=2.6)
# the grounds split by height: the lawn and paths (and the steps), the hedge maze (its tops stand about 12 ft
# above the lawn, so the level gives them as floor too) and the walls between the gardens (wall-top walks)
def ch0(p):
    c = M.chain(p); return c[0] if c else ''
GR = lambda p: re.search(r'grounds|Water Trig', ch0(p))
ground = [p for p in grounds if GR(p) and p['z'] <= -42.5]
hedge = [p for p in grounds if GR(p) and -42.5 < p['z'] <= -35]
wallp = [p for p in grounds if 'Wall' in ch0(p) or (GR(p) and p['z'] > -35)]
mall_g = P.mask(grounds)
mg = P.mask(ground); mt = P.mask(towers)
mhz = P.mask(hedge, close=3)
# the curtain wall round the gardens between the towers: unnamed rooms on its top walk (and the tops of the
# cross walls), some 45 ft up; the keep's own roofs at that height are left to the keep
curtain = [p for p in M.fp if p['medium'] == 1 and not ch0(p) and -20 <= p['z'] <= -3
           and all(-180 <= v[0] <= 180 and -180 <= v[1] <= 180 for v in p['verts'])]
mw = cv2.bitwise_or(P.mask(wallp, close=3), P.mask(curtain, close=3))
mw = cv2.subtract(mw, cv2.dilate(mt, np.ones((3, 3), np.uint8)))
# the keep: its outline only, filled (he has never been inside)
mk0 = P.mask(keep, close=15)
mk = np.zeros_like(mk0)
for c in cv2.findContours(mk0, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
    if cv2.contourArea(c) > 2000: cv2.drawContours(mk, [c], -1, 255, -1)
mk = cv2.subtract(mk, mall_g)
mw = cv2.subtract(mw, cv2.dilate(mk, np.ones((21, 21), np.uint8)))

# ---- the hedges: the cross-shaped beds walled in by the paths (holes in the grounds, away from the keep)
hull = np.zeros_like(mg)
for c in cv2.findContours(cv2.bitwise_or(mall_g, mk), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
    cv2.drawContours(hull, [c], -1, 255, -1)
holes = cv2.subtract(cv2.subtract(hull, cv2.dilate(mall_g, np.ones((3, 3), np.uint8))), cv2.dilate(mk, np.ones((9, 9), np.uint8)))
n_, lab, st, cen = cv2.connectedComponentsWithStats(holes)
mh = np.zeros_like(mg)
HC = [P.T(w) for w in [(-72, -72), (-72, 72), (62, -70), (62, 72)]]
for j in range(1, n_):
    if st[j, cv2.CC_STAT_AREA] > 1500 and min(np.hypot(cen[j][0] - h[0], cen[j][1] - h[1]) for h in HC) < 70:
        mh[lab == j] = 255
mh = cv2.erode(mh, np.ones((5, 5), np.uint8))
mh = cv2.bitwise_or(mh, cv2.subtract(mhz, mw))          # the beds and the maze
# solid masonry with no floor at any height (the round turrets in the south wall): holes closed in by the walls
_u = mg | mh | mw | mk | mt
_ff = np.pad(_u, 1).copy(); cv2.floodFill(_ff, None, (0, 0), 128)
_enc = ((_ff[1:-1, 1:-1] == 0)).astype(np.uint8) * 255
n_e, lab_e, st_e, _ = cv2.connectedComponentsWithStats(_enc)
for j in range(1, n_e):
    if st_e[j, cv2.CC_STAT_AREA] < 20000 and not (cv2.dilate((lab_e == j).astype(np.uint8), np.ones((5, 5), np.uint8)) & (mk > 0)).any():
        mw[lab_e == j] = 255

pen.wash(mg, GREEN, 0.32, seed=1)
pen.wash(mh, HEDGE, 0.75, seed=2)
for rx, col in TCOL.items():
    pen.wash(cv2.morphologyEx(P.mask([p for p in towers if any(rx + ' Tower' in x for x in M.chain(p))]), cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8)), col, 0.42, seed=len(rx))
pen.wash(mk, (150, 140, 125), 0.34, seed=7)
pen.wash(mw, (92, 82, 70), 0.8, seed=8)                 # walls: solid, as a plan shows masonry
pen.walls(mg, seed=5); pen.walls(mt, seed=9); pen.walls(mk, seed=13); pen.walls(mw, seed=15)
# clipped hedge edge: a scalloped line round each bed
def scallop(mask, r=7, step=11, col=INK, width=1.6, seed=0):
    for c in S.K.contours(mask, eps=1.0, min_area=200):
        Q = S.K.wobble(c, 0, 0, step=step)
        for k, (x, y) in enumerate(Q):
            a = (k * 47 + seed) % 360
            pen.c.d.arc([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2], a, a + 300, fill=col + (230,), width=int(width * 2))
scallop(mh, seed=3)

lay = S.Layout(pen, safe=(150, 140, 2058, 1300), plan=mg | mt | mk | mh | mw)
S.levels(pen, P, 16, grounds, M, 3, INK, 'marcellus', 22, lay=lay, min_rise=6, max_labels=0)

# ---- trees and shrubs where they stand
def on(mask, t, grow=0):
    x, y = int(t[0]), int(t[1])
    return 0 <= y < G.H and 0 <= x < G.W and mask[y, x] > 0
def tree(c, r, seed, shrub=False):
    rr = np.random.default_rng(seed)
    m = np.zeros((G.H, G.W), np.uint8); cv2.circle(m, (int(c[0]), int(c[1])), int(r), 255, -1)
    pen.wash(m, (58, 110, 48) if not shrub else (90, 140, 60), 0.55, seed=seed)
    n = 9 if not shrub else 6
    for k in range(n):                                   # a crown of little arcs
        a0 = 360 * k / n + rr.uniform(-8, 8)
        x, y = c[0] + r * 0.82 * math.cos(math.radians(a0 + 180 / n)), c[1] + r * 0.82 * math.sin(math.radians(a0 + 180 / n))
        q = r * (0.42 if not shrub else 0.5)
        pen.n.d.arc([(x - q) * 2, (y - q) * 2, (x + q) * 2, (y + q) * 2], a0 - 40, a0 + 220, fill=INK + (220,), width=3)
    if not shrub:
        pen.n.d.ellipse([(c[0] - 2.5) * 2, (c[1] - 2.5) * 2, (c[0] + 2.5) * 2, (c[1] + 2.5) * 2], fill=INK + (255,))
    lay.block((c[0] - r, c[1] - r, c[0] + r, c[1] + r))
TREES = [P.T(o) for o in M.objects(r'Tree0') if re.match(r'Tree0', o[4]) if -52 < o[2] < -15 and on(mg, P.T(o))]
SHRUBS = [P.T(o) for o in M.objects(r'Plant0') if re.match(r'Plant0', o[4]) if -52 < o[2] < -15 and on(mg, P.T(o))]
for i, c in enumerate(TREES): tree(c, 9 * P.s / 2.9 * 2.2, 100 + i)
for i, c in enumerate(SHRUBS):
    if all(np.hypot(c[0] - t[0], c[1] - t[1]) > 30 for t in TREES): tree(c, 13, 300 + i, shrub=True)

# ---- the statue rows in front of the keep: the statue itself, small, drawn from its model
STAT = [o for o in M.objects(r'MageStatue') if o[4] == 'MageStatue' if -52 < o[2] < -30 and on(mg, P.T(o))]
o0 = STAT[0]
ssc = V.Scene(16, o0[:3], 6, walls=False, only=r'MageStatue')
simg = V.subject(ssc).view((o0[0] + 14, o0[1] + 6, o0[2] + 5), (o0[0], o0[1], o0[2] + 3.5), fov=40, size=(160, 160))
sic = V.icon_image(simg, 'wash', 30, INK, tint=(150, 146, 136))
done = []
for o in STAT:
    c = P.T(o)
    if any(np.hypot(c[0] - q[0], c[1] - q[1]) < 18 for q in done): continue
    done.append(c)
    pen.n.layer.alpha_composite(sic.resize((60, 60)), (int(c[0] * 2 - 30), int(c[1] * 2 - 36)))
    lay.block((c[0] - 14, c[1] - 18, c[0] + 14, c[1] + 12))

# ---- names
lay.place((720, 172), 'THE GARDENS', 'marcellus', 58, INK, search=40)
for nm, (x, y), at in [('Fire', (-128, -128), (480, 355)), ('Air', (-128, 128), (960, 355)), ('Earth', (128, -128), (510, 1140)), ('Water', (128, 128), (930, 1150))]:
    lay.place(at, nm.upper(), 'marcellus', 30, INK, search=60)
dt = cv2.distanceTransform((mk > 0).astype(np.uint8), cv2.DIST_L2, 5)
ky, kx = np.unravel_index(dt.argmax(), dt.shape)
pen.n.text((kx, ky), 'THE KEEP', 'marcellus', 34, INK); lay.block((kx - 110, ky - 25, kx + 110, ky + 25))
sx = np.mean([P.T(o)[0] for o in STAT]); sy = min(P.T(o)[1] for o in STAT)
lay.place((sx, sy - 26), 'the statue walk', 'marcellus', 24, INK, search=60)

# ---- the grounds from the outer wall, drawn and tinted by him (fourth pass: no print, no card); the view
# stops at the roofline and gives out at its sides and foot. Where he drew it from is B on the plan.
HAND = ("a garden designer's neat pen drawing in fine brown ink with soft hand-coloured watercolour tints: careful exact "
        "lines, pale washes of green on the lawns and hedges, faded terracotta on the roofs, the sky left as bare white paper")
def soften(art, sat=0.55):
    a = np.asarray(art).astype(np.float32).copy()
    lum = a[..., :3].mean(2, keepdims=True); a[..., :3] = lum + (a[..., :3] - lum) * sat
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
e = D.shot(72)
art = soften(SA.cut_image(SA.cut_drawing(72, 'grounds_designer', 'grounds', HAND), INK, width=450, sides={'b': 0.35, 'l': 0.18, 'r': 0.12},
                          seed=72, keep_tone=True, shake=0.4))
PX, PY = 1545, 400
pen.n.layer.alpha_composite(art.resize((art.width * 2, art.height * 2), Image.LANCZOS), (int((PX - art.width / 2) * 2), int((PY - art.height / 2) * 2)))
lay.block((PX - art.width / 2, PY - art.height / 2, PX + art.width / 2, PY + art.height / 2))
lay.place((PX, PY + art.height / 2 + 14), 'B.  the grounds from the outer wall', 'marcellus', 20, INK, search=20)
bx, by = SA.sight_mark(pen, P, e, INK, length=40, spread=24, seed=72)
lay.block((bx - 10, by - 10, bx + 10, by + 10))
lay.place((bx - 26, by - 4), 'B', 'marcellus', 28, INK, search=30)

# ---- the four towers in elevation, from the level, each in its colour
EY = 760
lay.place((1550, EY - 160), 'the towers, as built', 'marcellus', 26, INK, search=20)
TPOS = {'Fire': (-128, -128), 'Air': (-128, 128), 'Earth': (128, -128), 'Water': (128, 128)}
def elevation_drawn(nm, eh, seed):
    """His elevation of a tower: the level's tower redrawn in ink (shots/styled/m16_tower_<nm>_designer.png,
    made from its render src_m16_tower_<nm>.png), the tower's colour laid inside its own shape (taken from
    the render, so it never runs past the walls), paler on the lit faces and deeper on the shaded ones,
    in a few brush passes that stop just short of the outline here and there."""
    dr = cv2.imread(os.path.join(SA.STYLED, 'm16_tower_%s_designer.png' % nm))
    H0, W0 = dr.shape[:2]
    src = cv2.resize(cv2.imread(os.path.join(SA.STYLED, 'src_m16_tower_%s.png' % nm)), (W0, H0), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY).astype(np.float32)
    sil = (g < 246).astype(np.uint8)
    sil = cv2.morphologyEx(sil, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(np.float32)
    shade = 1 - g / 255                                          # 0 lit .. 1 deep shadow
    ink = cv2.cvtColor(dr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    pap = np.percentile(ink, 90)
    la = np.clip((pap - ink - 6) / (pap * 0.85) * 2.4, 0, 1)
    la = np.clip((la - 0.22) / 0.78, 0, 1)                    # the drawing's own paper shading is not ink
    ys, xs = np.nonzero(np.maximum(sil, (la > 0.2)))
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    k = eh / (y1 - y0); W, H = int((x1 - x0) * k), eh
    rs = lambda m: cv2.resize(m[y0:y1, x0:x1], (W, H), interpolation=cv2.INTER_AREA)
    sil, shade, la = rs(sil), rs(shade), rs(la)
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = cv2.resize(rng.random((H // 14 + 2, W // 14 + 2)).astype(np.float32), (W, H))
    # the brush stops short of the outline in places: shrink the shape by a wandering amount
    dist = cv2.distanceTransform((sil > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
    inset = 1.0 + 3.5 * cv2.resize(rng.random((H // 30 + 2, W // 30 + 2)).astype(np.float32), (W, H))
    body = np.clip((dist - inset) / 1.5, 0, 1)
    wa = body * (0.22 + 0.42 * shade) * (0.85 + 0.3 * v)
    wa *= 0.9 + 0.1 * np.sin(yy * 0.35 + v * 6)                 # the strokes of the brush, faintly
    out = np.zeros((H, W, 4), np.float32)
    out[..., :3] = np.array(TCOL[nm], np.float32) * (1 - la[..., None]) + np.array(INK, np.float32) * la[..., None]
    out[..., 3] = np.maximum(wa, la) * 255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
for i, (nm, (tx, ty)) in enumerate(TPOS.items()):
    ic = elevation_drawn(nm, 200, i)
    eh = 200; ew = ic.size[0]
    ex = 1375 + i * 118
    pen.n.layer.alpha_composite(ic.resize((ew * 2, eh * 2), Image.LANCZOS), (int(ex * 2 - ew), int((EY + 100 - eh) * 2)))
    pen.n.stroke([(ex - ew / 2 - 10, EY + 100), (ex + ew / 2 + 10, EY + 100)], 2.2, INK, amp=0.2, seed=i, closed=False)
    lay.block((ex - ew / 2 - 10, EY + 100 - eh, ex + ew / 2 + 10, EY + 102))
    pen.n.text((ex, EY + 124), nm.upper(), 'marcellus', 20, INK); lay.block((ex - 50, EY + 108, ex + 50, EY + 140))

# ---- the key
KX, KY = 1335, 985
# tips pass (2026-12-18): the hedge row says what the clipped hedges will bear; a row for the box beside
# each tower door (drawn on the plan at each door). Rows of more than one line take more room.
rows = [('tree', ['trees']), ('shrub', ['shrubs']), ('hedge', ['clipped hedge, flat-topped,', 'will bear a man']), ('statue', ['statues']),
        ('B', ['where the view was drawn from']),
        ('box', ['The tower doors are not worked', 'at the door. The mages set their', 'key to the box beside it.'])]
ROWY, y_ = [], KY
for k, txt in rows:
    y_ += 13 * (len(txt) - 1); ROWY.append(y_); y_ += 42 + 13 * (len(txt) - 1)
for k in range(5):                                       # his scale: fifty feet in tens
    x0_ = 640 + k * 10 * P.s
    if k % 2 == 0: pen.n.d.rectangle([x0_ * 2, 1246 * 2, (x0_ + 10 * P.s) * 2, 1256 * 2], fill=INK + (255,))
    else: pen.n.d.rectangle([x0_ * 2, 1246 * 2, (x0_ + 10 * P.s) * 2, 1256 * 2], outline=INK + (255,), width=3)
for k in (0, 25, 50): pen.n.text((640 + k * P.s, 1278), str(k), 'marcellus', 20, INK)
pen.n.text((640 + 25 * P.s, 1222), 'scale of feet', 'marcellus', 22, INK)
lay.block((480, 1200, 700, 1295))
lay.block((KX - 40, KY - 60, KX + 420, ROWY[-1] + 34))
pen.n.text((KX + 30, KY - 44), 'KEY', 'marcellus', 28, INK, anchor='lm')
for i, (k, txt) in enumerate(rows):
    y = ROWY[i]; x = KX
    if k == 'tree': tree((x, y), 15, 900)
    elif k == 'shrub': tree((x, y), 10, 901, shrub=True)
    elif k == 'hedge':
        m = np.zeros((G.H, G.W), np.uint8); cv2.rectangle(m, (x - 18, y - 11), (x + 18, y + 11), 255, -1)
        pen.wash(m, HEDGE, 0.75, seed=5); scallop(m, r=5, step=8)
    elif k == 'statue': pen.n.layer.alpha_composite(sic.resize((60, 60)), (int(x * 2 - 30), int(y * 2 - 32)))
    elif k == 'box': TC.draw_lockbox(pen, (x, y), 10, INK, seed=6)
    else:
        pen.n.text((x, y), k + '.', 'marcellus', 26, INK)
    for j, ln in enumerate(txt):
        pen.n.text((x + 30, y + 26 * (j - (len(txt) - 1) / 2)), ln, 'marcellus', 20, INK, anchor='lm')

# ---- the box beside each tower door, on the plan, in the tower's colour
for nm in TCOL:
    for o in M.objects(nm + 'Lck'):
        if o[4] != nm + 'Lck': continue
        c = P.T(o); TC.draw_lockbox(pen, c, 7, INK, tint=TCOL[nm], seed=len(nm)); lay.block((c[0] - 9, c[1] - 9, c[0] + 9, c[1] + 9))

# ---- the Water Tower in section
levels = [-48, -25, -15, 17, 33, 44, 60, 72]
x0, x1 = 1830, 2010
ytop, ybot = 330, 1180
def Y(z): return ybot - (z - levels[0]) / (levels[-1] - levels[0]) * (ybot - ytop)
mb = np.zeros((G.H, G.W), np.uint8); cv2.rectangle(mb, (x0, int(Y(levels[-1]))), (x1, int(Y(levels[0]))), 255, -1)
pen.wash(mb, TCOL['Water'], 0.14, seed=11)
mf = np.zeros((G.H, G.W), np.uint8); cv2.rectangle(mf, (x0, int(Y(-25))), (x1, int(Y(-48))), 255, -1)
pen.wash(mf, (40, 80, 170), 0.5, seed=12)
for xx in (x0 - 14, x1):
    m2 = np.zeros((G.H, G.W), np.uint8); cv2.rectangle(m2, (xx, int(Y(levels[-1]))), (xx + 14, int(Y(levels[0])) + 10), 255, -1)
    S.poche(pen, m2, 1, INK, hatch=7)
pen.c.stroke([(x0 - 26, Y(levels[-1])), ((x0 + x1) / 2, Y(levels[-1]) - 56), (x1 + 26, Y(levels[-1]))], 2.6, INK, amp=0.2, seed=40, closed=False)
for i, z in enumerate(levels[:-1]):
    y = Y(z); d = pen.c.d
    d.rectangle([(x0 - 14) * 2, (y - 3) * 2, (x1 + 14) * 2, (y + 3) * 2], fill=INK + (255,))
    yt = Y(levels[i + 1])
    sx = x1 - 56 if i % 2 else x0 + 10
    for k in range(6):
        d.line([((sx + k * 8) * 2, (y - k * (y - yt) / 7) * 2), ((sx + k * 8 + 8) * 2, (y - k * (y - yt) / 7) * 2)], fill=INK + (220,), width=3)
    wy = (y + yt) / 2 - 10
    d.rectangle([(x0 - 14) * 2, (wy - 12) * 2, x0 * 2, (wy + 12) * 2], fill=(240, 232, 210, 255))
    d.rectangle([x1 * 2, (wy - 12) * 2, (x1 + 14) * 2, (wy + 12) * 2], fill=(240, 232, 210, 255))
    pen.n.text(((x0 + x1) / 2, (y + yt) / 2 + (-14 if i == 0 else 4)), str(i + 1), 'marcellus', 32, INK)
pen.n.text(((x0 + x1) / 2, (Y(-48) + Y(-25)) / 2 + 26), 'flooded', 'marcellus', 22, (236, 232, 220))
lay.block((x0 - 40, ytop - 70, x1 + 40, ybot + 20))
lay.place(((x0 + x1) / 2, ybot + 46), 'WATER TOWER', 'marcellus', 26, INK, search=30)
lay.place(((x0 + x1) / 2, ytop - 92), 'in section', 'marcellus', 24, INK, search=30)
HERE_EXTRA = [dict(rect=(x0, int(Y(levels[i + 1])), x1, int(Y(levels[i]))), rooms=r'Water Tower', z=(levels[i] - 1, levels[i + 1] - 1))
              for i in range(len(levels) - 1)]
# lore/doodle pass (2026-12-18): what came in at the north gate, with a watering can and a sprig, top margin
gx_, gy_, gw_, gh_ = lay.place_lines((1610, 200), ['A camel and a burrick came in at the north gate', 'for the mages. I was not told why.'],
                                     'marcellus', 20, INK, spacing=1.25, search=30, align='l')
wc = lay.spot((gx_ - gw_ / 2 - 64, gy_ - 4), 96, 64, search=30)
lay.block(TD.watering_can(pen, wc, 42, INK, seed=161, w=1.9))
paper = S.gardenplan(seed=28)
S.finish(pen, paper, []).save(os.path.join(S.ART, 'out', 'm16_frag.png')); print('ok')
