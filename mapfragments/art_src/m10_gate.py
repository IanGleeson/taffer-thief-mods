"""the Hammer temple from the street (Undercover), page A (2026-12-18, two-page split, sold): drawn for the fence
by the glazier who re-leaded the window in the temple's front hall last spring, the one outsider in a long while
the brothers let past the gate. A round lead pencil run along a rule on the back of one of his own cartoons (the
faint red-chalk lead lines and colour letters of an old window still on the sheet, pin holes at the corners, a
smear of putty), red crayon for what to keep clear of; a plain tradesman's print (Patrick Hand), no thee and thou.
He draws what he walked: the streets round the front of the temple from the corner where the night starts, the
forecourt with the two stone brothers on their plinths, the gate, the front hall and the barracks either side of
it. The rest of the temple is only its outer wall (the crypts are page B, m10b_crypts.py, a novice's crib).
Three pictures, moved here from the crib in the two-pages pass and redrawn in his pencil (pictures go on the page
that shows their place): the gate from the street with its stone brothers (shot 15), the hall window he mended
(shot 17) and the brothers' banner he saw through the barracks door (shot 18). His notes: the gate brother asks
every novice for his letter, the barracks, the upside-down red hammer, the notice about Cragscleft. Nothing in
the temple is marked for loot (note 10a's letter points at none)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, shotart as SA, tips_e as E, tips_j as J
import cv2, numpy as np

M = G.Mission(10)
INK, RED = J.LEAD, J.CRAYON
F = 'patrick'
st = M.select(rooms=r'^(WestStreets|CentralStreets|EastStreets|HallPass)')
fy = M.select(rooms=r'^Foyer')
bk = M.select(rooms=r'^Barracks')
tp = [p for p in M.select(rooms=r'Interior Temple') if p['z'] > -42]
WORLD = (-126, 44, -124, 76)                           # x0, x1, y0, y1: the front of the temple and its streets
P = G.Panel(st, (140, 250, 1380, 1330), pad=0, world=WORLD)   # the plan on the left, his pictures down the right
pen = J.Glazier()

ms = P.mask(st, close=5)
n_, lab, stt, _ = cv2.connectedComponentsWithStats(ms)          # (crumbs of street off by themselves: not drawn)
ms = (np.isin(lab, [j for j in range(1, n_) if stt[j, cv2.CC_STAT_AREA] > 900]) * 255).astype(np.uint8)
mf = P.mask(fy, close=5)
mb = P.mask(bk, close=5)
# the temple's outer wall: its footprint filled by hand (not through Panel.mask: he never saw its floors, so
# 'you are here' should not light them on this page)
mt = np.zeros((G.H, G.W), np.uint8)
for p in tp: cv2.fillPoly(mt, [np.array([P.T(v) for v in p['verts']], np.int32)], 255)
mt = E.fill_holes(cv2.morphologyEx(mt, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8)), 3000)
mt = cv2.subtract(mt, cv2.dilate(ms, np.ones((3, 3), np.uint8)))
TOP = 270                                               # the sheet ends here; the temple goes on back past it
mt[:TOP] = 0

# ---- streets, the hall and the barracks: ruled pencil; the temple's outer wall heavier, open at the top
pen.walls(ms, eps=2.0, min_area=200, seed=5)
pen.walls(mf, eps=1.6, min_area=200, seed=7, width=3.0)
pen.walls(mb, eps=1.6, min_area=200, seed=9, width=3.0)
for i, c in enumerate(K.contours(mt, eps=2.4, min_area=4000)):
    n = len(c)
    for k in range(n):
        a, b = c[k], c[(k + 1) % n]
        if a[1] < TOP + 6 and b[1] < TOP + 6: continue           # not along the cut
        pen.line([a, b], seed=40 + i * 31 + k, closed=False, width=4.6)
# the gate: a grille across the gate passage
g0, g1 = P.T((-61.0, -8.0)), P.T((-61.0, 8.0))
for k in range(9):
    t = k / 8; x = g0[0] + (g1[0] - g0[0]) * t
    pen.line([(x, g0[1] - 7), (x, g0[1] + 7)], seed=60 + k, closed=False, width=2.2, layer=pen.n)
pen.line([(g0[0], g0[1] - 7), (g1[0], g1[1] - 7)], seed=70, closed=False, width=2.2, layer=pen.n)
pen.line([(g0[0], g0[1] + 7), (g1[0], g1[1] + 7)], seed=71, closed=False, width=2.2, layer=pen.n)
# the stone brothers on their plinths, either side of the forecourt
sb = [J.stone_brother(pen, P.T((-41.5, y)), 4.0 * P.s, INK, seed=80 + i) for i, y in enumerate((-10.2, 10.2))]

lay = S.Layout(pen, plan=ms | mf | mb)
J_ = 0.6
for b_ in sb: lay.block(b_)
lay.block((min(g0[0], g1[0]) - 4, g0[1] - 12, max(g0[0], g1[0]) + 4, g0[1] + 12))
def say(at, s, size, seed=0, search=60, outside=False, col=INK):
    return lay.place(at, s, F, size, col, jitter=J_, seed=seed, search=search, outside=outside)
def lines(at, ls, size, seed=0, search=120, col=INK, align='l', outside=True):
    return lay.place_lines(at, ls, F, size, col, spacing=1.08, jitter=J_, seed=seed, search=search, align=align, outside=outside)

# ---- names on the plan
ys_, xs_ = np.nonzero(mf); say((xs_.mean(), ys_.mean() - 30), 'the hall', 38, seed=1, search=40)
nb, lb, sbk, cb = cv2.connectedComponentsWithStats(mb)
for j in range(1, nb):
    if sbk[j, cv2.CC_STAT_AREA] < 3000: continue
    say((cb[j][0], cb[j][1] + 10), 'barracks', 30, seed=2 + j, search=50)
say(P.T((-48.5, 0.0)), 'gate', 32, seed=4, search=30)
tm = np.nonzero(mt[TOP:TOP + 200, :]); tcx = np.median(tm[1])
lines((tcx, TOP + 70), ['The rest of the temple.', 'They never let me past the hall.'], 28, seed=5, search=60, align='c')

# ---- title, top of the right-hand column
lay.place((1745, 215), "THE HAMMERS' TEMPLE", F, 56, INK, jitter=J_, seed=10, search=0)
lines((1745, 290), ['the street, the gate and the front hall,', 'drawn while I mended their window'], 27, seed=11, search=10, align='c')

# ---- the three pictures, in his pencil
def pic(name, kw, at, search=40, outside=True):
    art = SA.cut_image(os.path.join(SA.STYLED, name), INK, **kw)
    cx, cy = lay.spot(at, art.width + 16, art.height + 16, search=search, outside=outside)
    pen.n.layer.alpha_composite(art.resize((art.width * 2, art.height * 2), S.Image.LANCZOS), (int((cx - art.width / 2) * 2), int((cy - art.height / 2) * 2)))
    lay.block((cx - art.width / 2 - 8, cy - art.height / 2 - 8, cx + art.width / 2 + 8, cy + art.height / 2 + 8))
    return cx, cy, art.width, art.height
gx, gy, gw, gh = pic('15_gate_exnovice.png', dict(width=450, sides={'b': 0.3}, seed=15, shake=0.6), (1745, 1130))
lines((gx, gy - gh / 2 - 50), ['The gate from the street,', 'a stone brother either side.'], 28, seed=20, search=30, align='c')
bx, by, bw, bh = pic('18_banner_exnovice.png', dict(height=190, sides={'b': 0.4}, seed=18, shake=0.5), (1560, 700))
lines((bx + bw / 2 + 190, by), ['their banner, seen', 'through the barracks', 'door'], 27, seed=23, search=30)
wx, wy, ww, wh = pic('17_window_exnovice.png', dict(height=170, seed=17, shake=0.4), (830, 1212), search=20, outside=False)
lines((wx + ww / 2 + 170, wy + 14), ['The window in the hall. I', 're-leaded it in the spring,', 'with a brother stood at the', 'foot of my ladder the whole', 'eleven days.'], 22, seed=21, search=20, outside=False)

# ---- his notes
hx, hy, hw, hh = lines((1790, 450), ['A red hammer painted upside', 'down on a door means keep', 'out. Novices are not allowed', 'through those doors at all.'], 26, seed=41, search=30)
lay.block(J.inverted_hammer(pen, (hx - hw / 2 - 34, hy - hh / 2 + 30), 22, seed=40))
lines((254, 470), ['Barracks either', 'side of the hall.', 'If a novice wanders', 'in they tell him to', 'be off, and if he', 'goes straight out', 'nobody says any', 'more about it.'], 24, seed=32, search=30)
gt = P.T((-60.0, 6.0))
def fixed(x0, y0, ls, size, seed=0):
    """Lines written left-aligned from (x0, y0) exactly there (a gap between street walls too tight for place())."""
    lh = S.text_size('Mg', F, size)[1] * 1.08 + 4; wmax = 0
    for i, ln in enumerate(ls):
        w_ = S.text_size(ln, F, size)[0]; wmax = max(wmax, w_)
        S.hand_text(pen, (x0 + w_ / 2, y0 + i * lh), ln, F, size, INK, J_, seed + i)
    lay.block((x0 - 4, y0 - lh / 2 - 4, x0 + wmax + 4, y0 + lh * (len(ls) - 0.5) + 4))
    return x0, y0, wmax, lh * len(ls)
nx, ny, nw, nh = fixed(985, 860, ['The gate brother asks', 'every novice for his', 'letter. He asked me for', 'my chit every morning.'], 22, seed=30)
pen.n.arrow((nx + nw - 40, ny - 22), (gt[0] + 14, gt[1] + 16), INK, 2.0, seed=31, bend=0.3)
lines((1760, 845), ['There is a notice up inside the gate:', 'the patrols are doubled since the', 'trouble at Cragscleft.'], 25, seed=42, search=20, align='c')

# ---- the temple shaded in pencil, round what he walked and round the writing (done last, so nothing
# was placed by it)
hm = cv2.subtract(mt, cv2.dilate(mf | mb, np.ones((7, 7), np.uint8)))
hm[lay.occ >= 25] = 0
E.hatch(pen.c, hm, INK, spacing=11, angle=50, width=1.3, alpha=70, seed=3)

paper = J.cartoon(seed=61)
pen.compose(paper).save(os.path.join(S.ART, 'out', 'm10_frag.png')); print('ok')
