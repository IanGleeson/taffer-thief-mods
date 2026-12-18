"""De Perrin Street (Haunted Cathedral), pass 3b (2026-12-16): the houses round De Perrin St. and
Rubin St. from the inside, which the mission's own street map leaves out. The sheet is the City Census
Bureau's printed plan of the quarter (user: make the mod's maps differ MORE from the game's own, so no
painted mission-map look): a trimmed sheet of white printing paper with a pressed plate mark, crisp printed
walls, the houses hatched, the canal in engraved wave lines, printed street names, house numbers, title
cartouche, legend, scale and north point, and the Bureau's filing stamp. A thief has carried it folded in
four and written his warnings over it in red and brown: the trapped door, the dead that get up again, a
glint in the leaves, the fortune-teller's sign. He glued on two charcoal sketches on scraps of grey paper:
the big house up from the canal (glue gone brown round it, a corner torn off) and the cathedral, a scrap
that came through a fire. The flooded run under the pub stays off the plan (treasure note 7c gives it
away); nothing marks the torc house (7a) or the Watchman's Grave (7b).
Fourth pass (2026-12-16): the grey scraps gone. His charcoal of the house drawn straight onto the sheet, cut out by its
roofline; the cathedral front as the Bureau's own engraved plate in an arched vignette with a printed caption."""
import sys, os, math, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, icons as I, shotart as SA, bestiary as BE, tips_b as T
import helpers_d as D
import inkmap as K
import cv2, numpy as np
from PIL import Image

W, H = G.W, G.H
M = G.Mission(7)
AREA = r'MagicArea|TorcResidence'
WORLD = (36, 302, -606, -282)
# ---- the plan, sorted as on the installed page: a floor with another 6 ft or more under it is upstairs
allp = M.select(rooms=AREA, z=(-80, 0))
X0, X1, Y0, Y1 = WORLD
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
water = M.select(rooms=r'SewerCanal', z=(-75.5, -60), medium=2, bbox=(78, 126, -480, -300))
P = G.Panel(ground, (700, 90, 2150, 1360), pad=20, world=WORLD)
m_out = P.mask([p for p in ground if p['out']])
m_in = cv2.morphologyEx(P.mask([p for p in ground if not p['out']]), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
m_up = P.mask(upper)
m_wat = P.mask(water, close=9)

# ---- the sheet: white printing paper, trimmed straight, a plate mark pressed round the print
PR = (40, 30, 22)                                       # the Bureau's printing ink
WATER = (44, 62, 92)                                    # its second plate: the water, in blue
rng = np.random.default_rng(27)
img = np.ones((H, W, 3), np.float32) * (np.array((241, 237, 226), np.float32) / 255)
img *= (0.97 + 0.04 * K.noise(H, W, 260, 27))[..., None]
img += (rng.random((H, W, 1)).astype(np.float32) - 0.5) * 0.018
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
edge = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy))
img *= (1 - 0.10 * np.clip(1 - edge / 120, 0, 1) ** 2 * (0.6 + 0.8 * K.noise(H, W, 80, 28)))[..., None]   # yellowed at the edges
PM = (70, 60, W - 70, H - 60)                                             # the plate mark: a pressed rim
pm = np.zeros((H, W), np.float32); cv2.rectangle(pm, (PM[0], PM[1]), (PM[2], PM[3]), 1.0, 3)
img *= (1 - 0.06 * cv2.GaussianBlur(pm, (0, 0), 2.5))[..., None]
img = np.clip(img, 0, 1)
# the houses hatched, as a printed plan shows built ground
hat = np.zeros((H, W), np.uint8)
for k in range(-H, W, 9): cv2.line(hat, (k, 0), (k + H, H), 255, 1, cv2.LINE_AA)
hm = (np.minimum(hat, m_in).astype(np.float32) / 255 * 0.45)[..., None]
img = img * (1 - hm) + (np.array(PR, np.float32) / 255) * hm
# the canal, engraved: close wavy lines in the blue plate
wav = np.zeros((H, W), np.uint8)
for yk in range(0, H, 7):
    pts = np.array([[x, yk + 2.0 * math.sin(x / 13.0 + yk)] for x in range(0, W, 6)], np.int32)
    cv2.polylines(wav, [pts], False, 255, 1, cv2.LINE_AA)
wm = (np.minimum(wav, m_wat).astype(np.float32) / 255 * 0.75)[..., None]
img = img * (1 - wm) + (np.array(WATER, np.float32) / 255) * wm
poly = [(PM[0] - 34, PM[1] - 30), (PM[2] + 34, PM[1] - 30), (PM[2] + 34, PM[3] + 30), (PM[0] - 34, PM[3] + 30)]
img = S._finish(img, poly, edge_dark=0.08, edge_px=20)
paper = img

pen = S.Pen2('neat', col=PR, width=2.6)
for i, c in enumerate(K.contours(m_out, eps=1.5, min_area=300)):           # street edges: one fine printed line
    pen.c.stroke(c, 1.8, PR, amp=0.1, seed=i, taper=False)
for i, c in enumerate(K.contours(m_wat, eps=1.5, min_area=200)):
    pen.c.stroke(c, 2.4, WATER, amp=0.1, seed=500 + i, taper=False)
for i, c in enumerate(K.contours(m_in, eps=1.2, min_area=120)):            # house walls: crisp, even
    pen.c.stroke(c, 3.4, PR, amp=0.05, seed=900 + i, taper=False)
for i, c in enumerate(K.contours(m_up, eps=1.5, min_area=150)):            # upper floors dashed
    Q = K.wobble(c, 0, 0, step=3)
    for j in range(0, len(Q) - 4, 8):
        pen.c.stroke([tuple(q) for q in Q[j:j + 4]], 2.0, PR, amp=0.0, seed=j, closed=False, taper=False)
plan = cv2.bitwise_or(cv2.bitwise_or(m_out, m_in), m_wat)
lay = S.Layout(pen, plan=plan)
INK, BR, RED = K.INK, K.BROWN, K.RED

# ---- the Bureau's printing: street names, house numbers, title, legend
def street(w, txt, size, angle=0, col=PR):
    u, v = P.T(w); pen.n.text((u, v), txt, 'marcellus', size, col, angle=angle)
    tw, th = S.text_size(txt, 'marcellus', size)
    if angle: tw, th = th, tw
    lay.block((u - tw / 2 - 4, v - th / 2 - 4, u + tw / 2 + 4, v + th / 2 + 4))
street((207, -554), 'DE PERRIN ST.', 30)
street((262, -388), 'RUBIN ST.', 30, angle=-90)
street((91, -350), 'Canal', 28, col=WATER)
# house numbers: the Bureau counts by the house; each ground-floor house gets its number, in its widest room
ink_a = np.asarray(pen.c.layer.resize((W, H)))[..., 3] > 30
inked = cv2.dilate(ink_a.astype(np.uint8), np.ones((5, 5), np.uint8))
n_, lab, st, cen = cv2.connectedComponentsWithStats((m_in > 0).astype(np.uint8))
order = sorted([j for j in range(1, n_) if st[j, cv2.CC_STAT_AREA] > 2500], key=lambda j: (cen[j][1] // 180, cen[j][0]))
k = 0
for j in order:
    comp = ((lab == j) & (inked == 0)).astype(np.uint8)
    dt = cv2.distanceTransform(comp, cv2.DIST_L2, 5)
    cy, cx = np.unravel_index(dt.argmax(), dt.shape)
    if dt.max() < 12: continue
    w_, h_ = S.text_size('%d' % (k + 1), 'fell', 22)
    if lay._cost(cx, cy, w_ + 4, h_ + 4) >= 25 * 4: continue          # (only text counts heavily here)
    pen.n.text((cx, cy), '%d' % (k + 1), 'fell', 22, PR); k += 1
    lay.block((cx - w_ / 2 - 3, cy - h_ / 2 - 3, cx + w_ / 2 + 3, cy + h_ / 2 + 3))
# the fortune-teller's: the thief has drawn in the sign the street map uses, a crescent with a star
def star_moon(c, r, col=INK):
    d, ss = pen.n.d, pen.n.ss
    x, y = c[0] * ss, c[1] * ss; R = r * ss
    d.ellipse([x - R, y - R, x + R, y + R], fill=col + (255,))
    d.ellipse([x - R * 0.55, y - R * 1.05, x + R * 1.35, y + R * 0.85], fill=(0, 0, 0, 0))
    sx, sy, sr = x + R * 1.25, y - R * 0.15, R * 0.62
    pts = [(sx + (sr if k % 2 == 0 else sr * 0.42) * math.cos(-math.pi / 2 + k * math.pi / 5),
            sy + (sr if k % 2 == 0 else sr * 0.42) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=col + (255,))
fc = P.T((152, -536)); star_moon(fc, 19, RED); lay.block((fc[0] - 24, fc[1] - 24, fc[0] + 44, fc[1] + 24))
# title cartouche, top left
TX, TY = 400, 215
pen.n.d.rectangle([(TX - 230) * 2, (TY - 105) * 2, (TX + 230) * 2, (TY + 125) * 2], outline=PR + (255,), width=5)
pen.n.d.rectangle([(TX - 220) * 2, (TY - 95) * 2, (TX + 220) * 2, (TY + 115) * 2], outline=PR + (255,), width=2)
pen.n.text((TX, TY - 64), 'CITY CENSUS BUREAU', 'marcellus', 22, PR)
pen.n.text((TX, TY - 22), 'DE PERRIN STREET', 'marcellus', 40, PR)
pen.n.text((TX, TY + 24), 'and Rubin Street, with the houses', 'fell', 24, PR)
lay.block((TX - 240, TY - 115, TX + 240, TY + 135))
# the Bureau's legend, in the cartouche
LX, LY = TX - 150, TY + 62
pen.n.d.rectangle([(LX - 44) * 2, (LY - 10) * 2, (LX - 14) * 2, (LY + 10) * 2], outline=PR + (255,), width=3)
for k in range(5): pen.n.d.line([((LX - 44 + k * 6) * 2, (LY + 10) * 2), ((LX - 34 + k * 6) * 2, (LY - 10) * 2)], fill=PR + (200,), width=2)
pen.n.text((LX - 4, LY), 'houses', 'fell', 22, PR, anchor='lm')
for k in range(3): pen.n.d.line([((LX + 110 + k * 16) * 2, LY * 2), ((LX + 120 + k * 16) * 2, LY * 2)], fill=PR + (255,), width=5)
pen.n.text((LX + 166, LY), 'upper floors', 'fell', 22, PR, anchor='lm')
T.gear(pen, (LX - 29, LY + 34), 11, PR)                       # tips pass: the Bureau marks its Public Works stations with a gear
pen.n.text((LX - 4, LY + 34), 'Public Works station', 'fell', 22, PR, anchor='lm')
# scale and north point, printed at the foot of the sheet
sx0, sy0 = 700, 1300
ft = P.s
for k in range(4):
    pen.n.d.rectangle([(sx0 + k * 12.5 * ft) * 2, (sy0 - 5) * 2, (sx0 + (k + 1) * 12.5 * ft) * 2, (sy0 + 5) * 2],
                      fill=(PR + (255,)) if k % 2 == 0 else None, outline=PR + (255,), width=2)
for k, t in enumerate(('0', '25', '50 ft')):
    pen.n.text((sx0 + k * 25 * ft, sy0 + 24), t, 'fell', 18, PR)
nx, ny = 990, 1280
pen.n.d.polygon([(nx * 2, (ny - 34) * 2), ((nx - 12) * 2, (ny + 16) * 2), (nx * 2, (ny + 6) * 2)], fill=PR + (255,))
pen.n.d.polygon([(nx * 2, (ny - 34) * 2), ((nx + 12) * 2, (ny + 16) * 2), (nx * 2, (ny + 6) * 2)], outline=PR + (255,), width=3)
pen.n.text((nx, ny - 52), 'N', 'marcellus', 22, PR)
lay.block((680, 1240, 1040, 1330))
pen.n.text((PM[2] - 150, PM[3] - 22), 'Sheet 14 of the Fourth Ward', 'fell', 20, PR)
# the Bureau's filing stamp, struck crooked in violet ink, half dry
def stamp(c, r, ang, col=(96, 52, 118)):
    lay_ = Image.new('RGBA', (int(r * 2.6), int(r * 2.6)), (0, 0, 0, 0)); d = __import__('PIL.ImageDraw', fromlist=['x']).Draw(lay_)
    o = r * 1.3
    d.ellipse([o - r, o - r, o + r, o + r], outline=col + (255,), width=6)
    d.ellipse([o - r * 0.74, o - r * 0.74, o + r * 0.74, o + r * 0.74], outline=col + (255,), width=3)
    from PIL import ImageFont
    f1 = ImageFont.truetype(K.FONT['marcellus'], int(r * 0.2)); f2 = ImageFont.truetype(K.FONT['marcellus'], int(r * 0.3))
    for i, ch in enumerate('CENSUS BUREAU · FILED ·'):
        a_ = -math.pi * 0.95 + i * (math.pi * 1.9 / 22)
        g = Image.new('RGBA', (int(r * 0.3), int(r * 0.3)), (0, 0, 0, 0)); __import__('PIL.ImageDraw', fromlist=['x']).Draw(g).text((r * 0.15, r * 0.15), ch, font=f1, fill=col + (255,), anchor='mm')
        g = g.rotate(-math.degrees(a_) - 90, resample=Image.BICUBIC)
        lay_.alpha_composite(g, (int(o + r * 0.87 * math.cos(a_) - r * 0.15), int(o + r * 0.87 * math.sin(a_) - r * 0.15)))
    d.text((o, o), 'IV', font=f2, fill=col + (255,), anchor='mm')
    a = np.asarray(lay_.rotate(ang, resample=Image.BICUBIC)).astype(np.float32)
    a[..., 3] *= np.clip(0.35 + 0.8 * K.noise(a.shape[0], a.shape[1], 9, 71), 0, 1)       # uneven: the pad was drying
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((a.shape[1] * 2, a.shape[0] * 2))
    pen.n.layer.alpha_composite(im, (int((c[0] - a.shape[1] / 2) * 2), int((c[1] - a.shape[0] / 2) * 2)))
stamp((612, 312), 78, 17)

# ---- the thief's notes, over the print
def note(lines, at, size=36, col=BR, angle=-2, font='hand'):
    w = max(S.text_size(l, font, size)[0] for l in lines); lh = S.text_size('Ag', font, size)[1] * 1.25 + 4
    for i, l in enumerate(lines): pen.n.text((at[0], at[1] + i * lh), l, font, size, col, angle=angle)
    lay.block((at[0] - w / 2 - 6, at[1] - lh / 2 - 4, at[0] + w / 2 + 6, at[1] + lh * (len(lines) - 0.5) + 4))
    return w, lh
# a glint in the leaves, out past the arch (far west end)
tx, ty = P.T((165, -596))
pen.n.circle((tx + 10, ty), 34, RED, 4, seed=31); pen.n.text((tx + 10, ty), '?', 'brush', 44, RED)
lay.block((tx - 30, ty - 34, tx + 50, ty + 34))
note(['a glint in the leaves, out past the arch'], (440, 800), size=34)
pen.n.arrow((700, 776), (tx - 24, ty + 22), BR, 4, seed=33, bend=0.2)
# the thief's house: a mine behind the door (tips pass: TRAPPED! moved under the plan, right of the
# house, so the left margin can take the page about the dead)
dx, dy = P.T((226, -558))
pen.n.circle((dx + 6, dy + 34), 40, RED, 5, seed=13)
mx, my = 1290, 1165
pen.n.text((mx, my), 'TRAPPED!', 'brush', 72, RED, angle=-3); lay.block((mx - 190, my - 50, mx + 190, my + 50))
note(['a mine just inside the door.'], (mx, my + 84), size=36, angle=-2)
pen.n.arrow((mx - 196, my - 6), (dx + 46, dy + 56), INK, 5, seed=21, bend=0.2)
D.mine(pen, (dx + 6, dy + 34), 15, INK, seed=5)
# the dead on Rubin St.: his skull mark where one lies
rx, ry = P.T((236, -394))
S.drawn_skull(pen, (rx - 4, ry + 4), 16, RED, seed=7)
lay.block((rx - 24, ry - 16, rx + 16, ry + 26))

# ---- pictures (fourth pass): his charcoal sketch of the house drawn straight onto the sheet, cut out by
# its own roofline; and the Bureau's own engraved view of the cathedral, printed in an arched vignette
CHARCOAL = ("a fast charcoal sketch by a thief: bold smudgy black strokes, rough shading rubbed in with a finger, "
            "confident but quick, black charcoal only, no colour")
ENGRAVED = ("a fine steel engraving from a printed city guide book: crisp black parallel lines and cross-hatching of "
            "even weight, every line engraved, no grey wash, no smudges, black ink only")
def put(art, c, angle=0):
    if angle: art = art.rotate(angle, resample=Image.BICUBIC, expand=True)
    big = art.resize((art.width * 2, art.height * 2), Image.LANCZOS)
    pen.n.layer.alpha_composite(big, (int(c[0] * 2 - big.width / 2), int(c[1] * 2 - big.height / 2)))
    return art
e67 = D.shot(67)
house = put(SA.cut_image(SA.cut_drawing(67, 'house_thief', 'house with the columns', CHARCOAL), (30, 26, 22), height=260,
                         sides={'b': 0.3, 'r': 0.18}, seed=67, shake=1.4), (905, 290), angle=-2)
lay.block((905 - house.width / 2, 290 - house.height / 2, 905 + house.width / 2, 290 + house.height / 2))
note(['the house with the columns'], (880, 452), size=32, angle=-1)
x, y = SA.sight_mark(pen, P, e67, BR, length=44, spread=26, seed=67); lay.block((x - 8, y - 8, x + 8, y + 8))

# the cathedral plate: printed in the plan's own ink, an arched top, a ruled border, a printed caption
cat = SA.cut_image(SA.cut_drawing(69, 'cathedral_engraved', 'cathedral front at the end of the street', ENGRAVED), PR, height=280, seed=69)
ca = np.asarray(cat).copy(); h_, w_ = ca.shape[:2]
r_ = w_ / 2; yy_, xx_ = np.mgrid[0:h_, 0:w_]
arch = (yy_ >= r_) | (np.hypot(xx_ - w_ / 2, yy_ - r_) <= r_ - 1)
ca[..., 3] = (ca[..., 3] * arch).astype(np.uint8); cat = Image.fromarray(ca)
CXc, CYc = 400, 505
put(cat, (CXc, CYc))
x0c, y0c, x1c, y1c = CXc - w_ / 2 - 8, CYc - h_ / 2 - 8, CXc + w_ / 2 + 8, CYc + h_ / 2 + 8
rr = (x1c - x0c) / 2
pts = [(x0c, y1c), (x0c, y0c + rr)] + [(CXc - rr * math.cos(t), y0c + rr - rr * math.sin(t)) for t in np.linspace(0, math.pi, 40)] + [(x1c, y0c + rr), (x1c, y1c), (x0c, y1c)]
pen.n.d.line([(u * 2, v * 2) for u, v in pts], fill=PR + (255,), width=4)
pen.n.text((CXc, y1c + 26), 'The Cathedral front.', 'fell', 22, PR)
lay.block((x0c - 10, y0c - 10, x1c + 10, y1c + 44))
note(['I went no nearer'], (CXc + 30, y1c + 64), size=32, angle=-2)

# ---- tips pass (2026-12-18), after the pictures so it keeps clear of them: what he knows of the dead, in
# the left margin (picture to come)
BE.entry(pen, lay, (436, 1068), 'zombie', 'THE DEAD',
         ['Slow, and they hear you long', 'before they see you.', 'Lose one round a corner and', 'it soon forgets you.',
          'A blade only lays it down,', 'and it gets up as you pass.', 'Holy water or a fire arrow', 'keeps it down.'],
         'hand', 28, BR, title_font='brush', title_size=42, pic_h=240, pic_w=180, search=60, jitter=0.5, seed=71)
# the light boxes: the Bureau's gear printed at the station on this house's wall; his note on pulling one
gx, gy = P.T((166.8, -443.0)); gx, gy = gx + 1, gy - 22               # (on the wall's outer face: the house number sits inside)
T.gear(pen, (gx, gy), 10, PR); lay.block((gx - 12, gy - 12, gx + 12, gy + 12))
LB = ['Pull a light box and every lamp comes on,', 'down the sewers too. Fewer shadows for you after.']
lw = max(S.text_size(l, 'hand', 28)[0] for l in LB); llh = S.text_size('Ag', 'hand', 28)[1] * 1.25 + 4
cx_, cy_ = lay.spot((960, 545), lw, llh * 2, search=60, outside=True)
note(LB, (cx_, cy_ - llh / 2), size=28, angle=-1)
pen.n.arrow((cx_ + lw / 2 + 12, cy_ + 6), (gx - 12, gy - 6), BR, 4, seed=47, bend=-0.25)
# landmarks: the barber's pole on Rubin St., and the broken wagon out on De Perrin St.
bx, by = P.T((260.0, -323.4))
lay.block(T.barber_pole(pen, (bx + 26, by + 2), 25, INK, stripe=RED, seed=81, w=2.6))
lay.place((bx + 90, by + 10), "barber's", 'hand', 28, BR, search=60)
wx, wy = P.T((229.0, -491.7))
lay.block(T.broken_cart(pen, (wx - 8, wy - 30), 22, BR, seed=83, w=2.8))
# the Bureau's road label where Rubin St. runs off the plan
pen.n.text((rx - 12, ry + 158), 'TO SHALEBRIDGE', 'marcellus', 20, PR, angle=-90)

out = S.finish(pen, paper, [])
# folded in four in his coat
out = D.fold(out, (W / 2 + 6, 0), (W / 2 - 4, H), strength=1.0, seed=1)
out = D.fold(out, (0, H / 2 - 8), (W, H / 2 + 4), strength=0.8, seed=2)
out.save(os.path.join(S.ART, 'out', 'm7_frag.png')); print('ok', round(P.s, 2), P.T((45.3, -494.8)))
