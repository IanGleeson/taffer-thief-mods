"""the Hammer temple from outside (Undercover), page A (sold). Drawn for the fence by the glazier who did the
temple's windows last spring, the one outsider in a long while the brothers let past the gate. A round lead
pencil run along a rule on the back of one of his own cartoons (the faint red-chalk lead lines and colour letters
of an old window still on the sheet, pin holes at the corners, a smear of putty), red crayon for what to keep
clear of; a plain tradesman's print (Patrick Hand), no thee and thou.
Outside-the-temple pass (2026-12-19, user: page A covered little and redrew the game's own floor plans): he draws
what he walked and worked in. The streets round the temple (West, Central and East Streets) from the corner where
the night starts, the forecourt with the two stone brothers on their plinths, the gate, and the two walled yards
the brothers took him through to with his ladder: the graveyard (five tombs along its wall, the
stones, the tree) and the garden (its trees, the walk round it). The temple itself is only its outer wall, shaded
over: they walked him through it with his eyes on his boots, so none of its floors are drawn (filled by hand,
not through Panel.mask, so 'you are here' lights nothing in there on this page). The hall, the barracks and the
interior are the game's own pages; the crypts are page B (m10b_crypts.py, a novice's crib).
Kept from the earlier page: the gate from the street with its stone brothers (shot 15), the hall window he mended
(shot 17) and the brothers' banner he saw through the barracks door (shot 18), all in his pencil; the gate
brother and the letter, the barracks warning, the upside-down red hammer, the notice about Cragscleft.
New: the tombs and their vases (all five carry SuspiciousToTake; KC: lifting one raises the alarm), the gate
lever (pulling it is an alarm too, FW/AF), how he got into the yards. Nothing marked for loot (no treasure note
owns any of it; the vases are drawn as tombs, not as loot)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, shotart as SA, tips_e as E, tips_g as TG, tips_j as J, helpers_c as C
import cv2, numpy as np

M = G.Mission(10)
INK, RED = J.LEAD, J.CRAYON
F = 'patrick'
st = M.select(rooms=r'^(WestStreets|CentralStreets|EastStreets|HallPass)')
gd = M.select(rooms=r'^Garden', z=(-48, -34))
gy = M.select(rooms=r'^Graveyard', z=(-48, -34))
tp = M.select(rooms=r'Interior Temple', exclude=r'^(Garden|Graveyard|TalismanRoom|MagicTrigger|ScrollTrigger)', medium=None)
tp = [p for p in tp if p['z'] > -50]
WORLD = (-226, 42, -149, 142)                        # x0, x1, y0, y1: the whole temple block and the streets round it
P = G.Panel(st + gd + gy, (96, 120, 1476, 1400), pad=0, world=WORLD)   # the plan on the left, his pictures down the right
pen = J.Glazier()


def keep_big(m, area):
    n_, lab, stt, _ = cv2.connectedComponentsWithStats(m)
    return (np.isin(lab, [j for j in range(1, n_) if stt[j, cv2.CC_STAT_AREA] > area]) * 255).astype(np.uint8)


ms = keep_big(P.mask(st, close=5), 600)              # (crumbs of street off by themselves: not drawn)
mg = keep_big(P.mask(gd, close=7), 400)
my = keep_big(P.mask(gy, close=7), 400)
yards = mg | my
# the temple's outer wall: its footprint filled by hand (not through Panel.mask: he never saw its floors, so
# 'you are here' should not light them on this page)
mt = np.zeros((G.H, G.W), np.uint8)
for p in tp: cv2.fillPoly(mt, [np.array([P.T(v) for v in p['verts']], np.int32)], 255)
mt = E.fill_holes(cv2.morphologyEx(mt, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)), 3000)
mt = cv2.subtract(mt, cv2.dilate(ms | yards, np.ones((3, 3), np.uint8)))
mt = keep_big(mt, 4000)

# ---- streets and the two yards: ruled pencil; the temple's outer wall heavier
pen.walls(ms, eps=2.0, min_area=200, seed=5)
pen.walls(mg, eps=1.6, min_area=200, seed=7, width=3.0)
pen.walls(my, eps=1.6, min_area=200, seed=9, width=3.0)
# the garden's raised walk round three sides, dashed (a step up, not a wall)
mw = cv2.erode(keep_big(P.mask(M.select(rooms=r'^Garden', z=(-37, -35)), close=5), 150), np.ones((3, 3), np.uint8))
pen.walls(mw, eps=1.6, min_area=150, seed=11, width=1.8, dashed=True)
for i, c in enumerate(K.contours(mt, eps=2.4, min_area=4000)):
    n = len(c)
    for k in range(n):
        pen.line([c[k], c[(k + 1) % n]], seed=40 + i * 31 + k, closed=False, width=4.6)
# the gate: a grille across the gate passage
g0, g1 = P.T((-61.0, -8.0)), P.T((-61.0, 8.0))
for k in range(7):
    t = k / 6; x = g0[0] + (g1[0] - g0[0]) * t
    pen.line([(x, g0[1] - 6), (x, g0[1] + 6)], seed=60 + k, closed=False, width=2.0, layer=pen.n)
pen.line([(g0[0], g0[1] - 6), (g1[0], g1[1] - 6)], seed=70, closed=False, width=2.0, layer=pen.n)
pen.line([(g0[0], g0[1] + 6), (g1[0], g1[1] + 6)], seed=71, closed=False, width=2.0, layer=pen.n)
# the stone brothers on their plinths, either side of the forecourt
sb = [J.stone_brother(pen, P.T((-41.5, y)), 4.0 * P.s, INK, seed=80 + i) for i, y in enumerate((-10.2, 10.2))]

lay = S.Layout(pen, safe=(120, 120, G.W - 120, G.H - 110), plan=ms | yards | mt)            # (notes keep off the temple too; its name goes on it)
J_ = 0.6
for b_ in sb: lay.block(b_)
lay.block((min(g0[0], g1[0]) - 4, g0[1] - 10, max(g0[0], g1[0]) + 4, g0[1] + 10))

# ---- what he saw in the yards: the garden's trees from above, the graveyard's tree and stones, the five tombs
for i, (x, y, z, yaw, nm) in enumerate(M.objects(r'(^|\| )Tree0', bbox=(-226, -90, -100, 100))):
    if z < -48 or z > -36: continue
    t = P.T((x, y))
    if not (yards[int(t[1]), int(t[0])] if 0 <= int(t[1]) < G.H and 0 <= int(t[0]) < G.W else 0): continue
    lay.block(TG.tree_scribble(pen, t, 3.3 * P.s, INK, seed=90 + i, width=1.6))
for i, (x, y, z, yaw, nm) in enumerate(M.objects(r'gravestone', bbox=(-190, -105, -90, -40))):
    t = P.T((x, y)); C.draw_gravestone(pen, t, 9, INK, seed=120 + i, w=1.8); lay.block((t[0] - 9, t[1] - 10, t[0] + 9, t[1] + 9))
TOMBS = [(x, y) for (x, y, z, yaw, nm) in M.objects(r'GoldPlaque', bbox=(-190, -105, -90, -40))]
for i, (x, y) in enumerate(TOMBS):
    t = P.T((x, y - 2.6))
    lay.block(TG.tomb(pen, t, 4.8 * P.s, 2.2 * P.s, 0, col=INK, width=1.6))


def say(at, s, size, seed=0, search=60, outside=False, col=INK):
    return lay.place(at, s, F, size, col, jitter=J_, seed=seed, search=search, outside=outside)


def lines(at, ls, size, seed=0, search=120, col=INK, align='l', outside=True):
    return lay.place_lines(at, ls, F, size, col, spacing=1.08, jitter=J_, seed=seed, search=search, align=align, outside=outside)


# ---- names on the plan (the yards are too narrow and too full for their names: those head his notes on them)
say(P.T((-49.0, 0.0)), 'gate', 30, seed=4, search=30)
tm = np.nonzero(mt); tcx, tcy = np.median(tm[1]), np.median(tm[0])
lines((tcx, tcy - 60), ['THE TEMPLE'], 36, seed=5, search=40, align='c', outside=False)
lines((tcx, tcy + 10), ['They walked me through', 'it with my eyes on my', 'boots, there and back.'], 24, seed=6, search=60, align='c', outside=False)

# ---- title, top of the right-hand column
lay.place((1810, 190), "THE HAMMERS' TEMPLE", F, 54, INK, jitter=J_, seed=10, search=0)
lines((1810, 262), ['the streets, the gate and the two yards,', 'drawn while I did their windows'], 26, seed=11, search=10, align='c')


# ---- the three pictures, in his pencil
def pic(name, kw, at, search=40, outside=True):
    art = SA.cut_image(os.path.join(SA.STYLED, name), INK, **kw)
    cx, cy = lay.spot(at, art.width + 16, art.height + 16, search=search, outside=outside)
    pen.n.layer.alpha_composite(art.resize((art.width * 2, art.height * 2), S.Image.LANCZOS), (int((cx - art.width / 2) * 2), int((cy - art.height / 2) * 2)))
    lay.block((cx - art.width / 2 - 8, cy - art.height / 2 - 8, cx + art.width / 2 + 8, cy + art.height / 2 + 8))
    return cx, cy, art.width, art.height


# his notes, right-hand column first
hx, hy, hw, hh = lines((1840, 410), ['A red hammer painted upside', 'down on a door means keep', 'out. Novices are not allowed', 'through those doors at all.'], 25, seed=41, search=10)
lay.block(J.inverted_hammer(pen, (hx - hw / 2 - 34, hy - hh / 2 + 30), 22, seed=40))
gx, gy_, gw, gh = pic('15_gate_exnovice.png', dict(width=430, sides={'b': 0.3}, seed=15, shake=0.6), (1810, 1235), search=10)
lines((gx, gy_ - gh / 2 - 44), ['The gate from the street,', 'a stone brother either side.'], 27, seed=20, search=10, align='c')
wx, wy, ww, wh = pic('17_window_exnovice.png', dict(height=160, seed=17, shake=0.4), (1610, 625), search=10)
lines((wx + ww / 2 + 160, wy + 2), ['The window in their front', 'hall. I re-leaded it in the', 'spring, with a brother stood', 'at the foot of my ladder the', 'whole eleven days.'], 22, seed=21, search=10)
bx, by, bw, bh = pic('18_banner_exnovice.png', dict(height=140, sides={'b': 0.4}, seed=18, shake=0.5), (1610, 860), search=10)
lines((bx + bw / 2 + 150, by + 4), ['their banner, seen', 'through the barracks', 'door'], 23, seed=23, search=10)
# the graveyard: the tombs along its wall (top left, an arrow down to them)
tb = P.T((np.mean([x for x, _ in TOMBS]), -84.0))
ox, oy, ow, oh = lines((265, 215), ['THE GRAVEYARD', 'Five of their dead lie in tombs', 'along the wall, a gold vase', 'on each. The brothers know', 'every vase, and they ring', 'the bell if one goes.'], 23, seed=50, search=20)
t2 = P.T((-160.0, -79.0))
pen.n.arrow((ox - 10, oy + oh / 2 + 8), (t2[0] - 14, t2[1] - 8), INK, 2.4, seed=51, bend=-0.2)
# the barracks, left of the front of the temple
lines((235, 690), ['Barracks either side of', 'the hall. If a novice', 'wanders in they tell him', 'to be off, and if he goes', 'straight out nobody says', 'any more about it.'], 23, seed=32, search=20)
# the garden: right of it
ex, ey, ew, eh = lines((1345, 470), ['THE GARDEN', 'A walk runs round', 'three sides, up at', 'the height of the', 'windows. I set my', 'ladder on that.'], 23, seed=52, search=20)
gm = P.T((-150.0, 86.0))
pen.n.arrow((ex - ew / 2 - 6, ey - eh / 2 + 16), (gm[0] + 4, gm[1] - 6), INK, 2.4, seed=53, bend=0.3)
# the notice, over the garden
lines((1240, 200), ['There is a notice up inside the gate:', 'the patrols are doubled since the', 'trouble at Cragscleft.'], 23, seed=42, search=20, align='c')
# the gate: the brother who checks letters, the lever
gt = P.T((-60.0, 6.0))
nx, ny, nw, nh = lines((1290, 1150), ['The gate brother wants a letter', 'from each novice. He had my chit', 'off me every morning.'], 23, seed=30, search=20)
pen.n.arrow((nx - nw / 2 - 6, ny - nh / 2 + 4), (gt[0] + 16, gt[1] + 12), INK, 2.0, seed=31, bend=-0.25)
lines((1290, 1318), ['The lever for the gate is just', 'inside. Only a brother may', 'work it.'], 23, seed=33, search=20)

# ---- the temple shaded in pencil, round the writing (done last, so nothing was placed by it)
hm = mt.copy()
hm[lay.occ >= 25] = 0
E.hatch(pen.c, hm, INK, spacing=11, angle=50, width=1.3, alpha=70, seed=3)

paper = J.cartoon(seed=61)
pen.compose(paper).save(os.path.join(S.ART, 'out', 'm10_frag.png')); print('ok')
