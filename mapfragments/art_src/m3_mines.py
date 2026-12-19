"""Cragscleft's mines (page A, sold), new in the two-pages pass (2026-12-18): the foreman of the hired crew
that dug for the Hammers until the night the dead got up, drawing the workings from memory for whoever pays.
A flat carpenter's pencil on the back of an ore tally from the mine office (the printed form shows through,
coal dust in the folds), red keel for what to keep away from. Plain mixed-case notes (Just Another Hand), no
flourishes. The plan turned so north is to the right: the old cut where you come in on the left, the
lower workings past the flooded adit, the top level, and the tunnel up to the works on the right. Level 1
drawn firm; levels 2 and 3 lighter, dashed where they pass under level 1. Level 4 only on the shaft
drawing at the side (shut; he never went back down). Crosses where his men died (the dead lie there).
The Hammers' coil towers (moved here from the barracks page) drawn beside their cave. Left off for the
treasure notes: the cave over the lamp ladder (3c), the gem in the adit, the nugget ledges by the coils (3b)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, tips_f as TF, helpers_a as A
import cv2, numpy as np
import inkmap as K

M = G.Mission(3)
HASK = (199, 219, 35, 62)                   # the lamp ladder's top and the cave behind it: note 3c's
def keep(ps): return [p for p in ps if not (p['z'] > -91 and all(HASK[0] <= v[0] <= HASK[1] and HASK[2] <= v[1] <= HASK[3] for v in p['verts']))]
q = M.select(rooms=r'Q_Outside|Q_UnderWater')
qw = M.select(rooms=r'Q_Outside|Q_UnderWater', medium=2)
l1 = keep(M.select(rooms=r'MineLev1|Q_Flooded', z=(-110, -70)))
l1w = M.select(rooms=r'MineLev1|Q_Flooded', medium=2)
lo = M.select(rooms=r'MineLev2|MineLev3')
low = M.select(rooms=r'MineLev2|MineLev3', medium=2)
ft = M.select(rooms=r'FactoryTunnelSouth|TopConvTrigger', medium=None)
P = G.Panel(q + qw + l1 + l1w + lo + low, (250, 160, 2050, 1290), pad=20, rot=90)
GR, KE = TF.GRAPH, TF.KEEL
pen = TF.Carpenter(GR, width=5.0)

# ---- masks
mq = cv2.bitwise_or(P.mask(q, close=3), P.mask(qw, close=3))
pit = P.mask([p for p in q + qw if p['z'] < -138], close=3)
m1w = P.mask(l1w, close=3); m1 = cv2.bitwise_or(P.mask(l1, close=3), m1w)
mlw = P.mask(low, close=3); mlo = cv2.bitwise_or(P.mask(lo, close=3), mlw)
mft = P.mask(ft, close=3, clip=False)
under1 = cv2.dilate(m1, np.ones((9, 9), np.uint8))

# ---- the old cut: its rim with the faces ticked outward, the floor of the pit inside it
pen.walls(mq, seed=3, width=6.0)
pen.ticks(mq, spacing=15, length=18, seed=4)
pen.walls(pit, seed=5, width=3.0)
# ---- water ruled across in pencil
for m, s_ in ((P.mask(qw, close=3), 6), (m1w, 7), (mlw, 8)):
    G.water_hatch(pen.c, m, spacing=13, amp=1.2, col=GR, width=1.5, seed=s_)
# ---- levels 2 and 3: light, dashed where they run under level 1
LIGHT = (112, 112, 118)
for i, c in enumerate(K.contours(mlo, eps=2.2, min_area=120)):
    n = len(c)
    for k in range(n):
        a, b = c[k], c[(k + 1) % n]
        mx, my = int((a[0] + b[0]) / 2), int((a[1] + b[1]) / 2)
        hid = 0 <= my < G.H and 0 <= mx < G.W and under1[my, mx]
        pen.line([a, b], seed=100 + i * 31 + k, closed=False, width=3.4, col=LIGHT, dashed=hid, over=False)
# ---- level 1: heavy
pen.walls(m1, seed=9, width=7.0)
# ---- the way up to the works: dashed, he only walked it
pen.walls(mft, seed=11, width=3.4, dashed=True)

lay = S.Layout(pen, plan=cv2.bitwise_or(cv2.bitwise_or(mq, m1), cv2.bitwise_or(mlo, mft)))
J = 0.7
def say(at, s, size, seed=0, search=60, outside=False):
    return lay.place(at, s, 'jah', size, GR, jitter=J, seed=seed, search=search, outside=outside)
def lines(at, ls, size, seed=0, search=120, col=GR, align='c'):
    return lay.place_lines(at, ls, 'jah', size, col, spacing=1.06, jitter=J, seed=seed, search=search, align=align)

# ---- the cage and the ladder up from the adit
cage = P.T((287.0, 73.0))
pen.c.d.rectangle([(cage[0] - 15) * 2, (cage[1] - 15) * 2, (cage[0] + 15) * 2, (cage[1] + 15) * 2], outline=GR + (255,), width=6)
for d_ in (1, -1): pen.line([(cage[0] - 15, cage[1] - 15 * d_), (cage[0] + 15, cage[1] + 15 * d_)], seed=7 + d_, closed=False, width=2.6, over=False)
lay.block((cage[0] - 20, cage[1] - 20, cage[0] + 20, cage[1] + 20))
say((cage[0] - 6, cage[1] - 42), 'cage', 32, seed=6, search=50)
def ladder(world, ang_deg, seed):
    c = np.array(P.T(world)); a = math.radians(ang_deg); u = np.array([math.cos(a), math.sin(a)]); nrm = np.array([-u[1], u[0]])
    for sg in (-1, 1): pen.line([tuple(c - u * 18 + nrm * 7 * sg), tuple(c + u * 18 + nrm * 7 * sg)], seed=seed + sg, closed=False, width=2.6, over=False)
    for k in range(-2, 3): pen.line([tuple(c + u * k * 7 - nrm * 7), tuple(c + u * k * 7 + nrm * 7)], seed=seed + 5 + k, closed=False, width=2.0, over=False)
    lay.block((c[0] - 22, c[1] - 22, c[0] + 22, c[1] + 22)); return c
lad = ladder((349.0, 95.0), 90, 40)
say((lad[0] - 60, lad[1] - 4), 'ladder', 30, seed=41, search=40)

# ---- where his men died, in keel
def cross(world, s=11, seed=0):
    c = P.T(world)
    pen.keel([(c[0] - s, c[1] - s), (c[0] + s, c[1] + s)], seed=seed, width=4.6)
    pen.keel([(c[0] + s, c[1] - s), (c[0] - s, c[1] + s)], seed=seed + 1, width=4.6)
    lay.block((c[0] - s - 4, c[1] - s - 4, c[0] + s + 4, c[1] + s + 4)); return c
DEAD = [(343.6, 11.9), (252.8, 87.1), (181.5, 31.2), (216.0, 77.0), (316.5, 153.5)]   # the dead lying there (zombies 729, 775, 807; bodies 840/841, 1034)
for i, w in enumerate(DEAD): cross(w, seed=60 + 3 * i)
coil = P.T((241.0, 87.2))

# ---- names on the plan
say(P.T((520, 140)), 'the old cut', 50, seed=1, search=60)
say(P.T((262, 2)), 'LEVEL 1', 54, seed=2, search=80)
say(P.T((302, 112)), 'chapel', 34, seed=3, search=50)
say(P.T((226, -100)), 'flooded', 34, seed=4, search=60)
say(P.T((330, 168)), 'level 3', 32, seed=5, search=80)

# ---- the notes
# the way up: top right, an arrow down to the end of the tunnel
te = P.T((144.0, -60.0))
wx, wy, ww, wh = lines((1905, 228), ['Up to the works.', 'Hammers on the stair.'], 32, seed=10, search=40)
t0 = P.T((163.0, -6.0))                                   # the walk up the tunnel, its foot to its head
pen.n.arrow((t0[0], t0[1]), (te[0] + 2, te[1] - 6), GR, 3.4, seed=12, bend=0.06)
# the swim
lines(P.T((440, 92)), ['The adit is flooded to the roof', 'since the pumps stopped.', 'You will have to swim it.'], 32, seed=20, search=160)
# the coil towers beside their cave
CX, CY = coil[0] + 360, coil[1] + 215
bx = TF.coil_towers(pen, (CX, CY), 92, GR, KE, seed=30)
lay.block(bx)
lines((CX - 10, bx[3] + 62), ["The Hammers' coil towers.", 'Never walk between them.'], 32, seed=31, search=80)
pen.n.arrow((bx[0] - 8, bx[1] + 40), (coil[0] + 24, coil[1] + 10), GR, 2.8, seed=32, bend=-0.2)

# the shaft on end, down the left side, its landings at their real heights
SX = 300
def zy(z): return 330 + (-78.0 - z) * 4.6               # level 1's landing at y 370
STOPS = [-87.0, -109.0, -143.0, -170.0]                  # the cage's buttons, level by level
LV = [(zy(z), 1) for z in STOPS]
sbox, lands = TF.cage_section(pen, zy(-80.0), zy(-190.0), SX, LV, GR, seed=50)
lay.block(sbox)
for i, ((sx, sy), txt) in enumerate(zip(lands, ['1', '2', '3', '4'])):
    lay.place((sx + 92, sy + 2), txt, 'jah', 40, GR, jitter=J, seed=51 + i, search=10)
lines((lands[0][0] + 116, lands[0][1] + 6), ['top level'], 30, seed=55, search=30, align='l')
lines((lands[2][0] + 150, lands[2][1] + 6), ['the adit, the towers'], 30, seed=56, search=30)
ay = lands[2][1] + 4                                     # the adit going off to the old cut, flooded
pen.line([(SX - 34, ay), (SX - 128, ay + 2)], seed=60, closed=False, width=2.6, over=False)
pen.line([(SX - 34, ay - 34), (SX - 128, ay - 32)], seed=61, closed=False, width=2.6, over=False)
for k in range(3): pen.line([(SX - 120 + k * 28, ay - 12 - (k % 2) * 6), (SX - 104 + k * 28, ay - 12 - ((k + 1) % 2) * 6)], seed=62 + k, closed=False, width=1.6, over=False)
lay.block((SX - 134, ay - 40, SX - 30, ay + 8))
lay.place((SX - 84, ay + 30), 'to the cut', 'jah', 26, GR, jitter=J, seed=65, search=20)
lines((lands[3][0] + 124, lands[3][1] + 6), ['shut'], 30, seed=57, search=30)
lines((SX + 30, zy(-190.0) + 78), ['The cage has a landing on every level.', 'Something nests at the bottom.'], 30, seed=58, search=60)
lay.place((SX, zy(-80.0) - 140), 'the shaft', 'jah', 34, GR, jitter=J, seed=59, search=30)

# title, the key, the maker's mark, north
lay.place((860, 215), 'Cragscleft mine', 'jah', 80, GR, jitter=J, seed=70, search=40)
lines((860, 300), ['the workings the year we stopped'], 34, seed=71, search=40)
ps = TF.pick_shovel(pen, (1185, 222), 40, GR, seed=73)
lay.block(ps)
lines((860, 470), ['Top level drawn heavy.', 'Levels 2 and 3 light,', 'dashed where they pass under it.'], 30, seed=74, search=80)
kx, ky, kw, kh = lines((880, 640), ['where we lost men.', 'They do not stay down.', 'The Hammers keep out of', 'the lower levels now.'], 30, seed=72, search=80, align='l')
cross_at = (kx - kw / 2 - 28, ky - kh / 2 + 22)
for d_ in (1, -1): pen.keel([(cross_at[0] - 11, cross_at[1] - 11 * d_), (cross_at[0] + 11, cross_at[1] + 11 * d_)], seed=90 + d_, width=4.6)
nx, ny = 1160, 330
pen.line([(nx - 50, ny), (nx + 40, ny)], seed=80, closed=False, width=3.0, over=False)
pen.line([(nx + 40, ny), (nx + 22, ny - 12)], seed=81, closed=False, width=3.0, over=False)
pen.line([(nx + 40, ny), (nx + 22, ny + 12)], seed=82, closed=False, width=3.0, over=False)
lay.block((nx - 56, ny - 20, nx + 46, ny + 20))
lay.place((nx + 72, ny + 2), 'N', 'jah', 40, GR, jitter=J, seed=83, search=10)

# the old chapel down the mine, drawn where it is (user 2026-12-18: pictures go on the page that shows their
# place; it was a scrap stuck on Dikket's barracks page): the font and the hammer banner, in his pencil
import shotart as SA
art = SA.cut_image(os.path.join(SA.STYLED, '48_font_prisoner.png'), GR, height=190, sides={'b': 0.2}, seed=48, shake=1.0)
ch = P.T((302, 112))
acx, acy = lay.spot((ch[0] - 40, ch[1] + 250), art.width + 20, art.height + 70, search=260, outside=True)
A.put(pen, art, (acx, acy - 25)); lay.block((acx - art.width / 2 - 10, acy - 25 - art.height / 2 - 10, acx + art.width / 2 + 10, acy - 25 + art.height / 2 + 10))
lines((acx, acy - 25 + art.height / 2 + 30), ["The Hammers' old chapel."], 30, seed=95, search=30)

paper = TF.docket(seed=41)
img = pen.compose(paper)
img = A.thumb(img, (1975, 1215), col=(0.16, 0.15, 0.15), alpha=0.35, seed=5, size=38, angle=-25)
img = A.thumb(img, (205, 1255), col=(0.16, 0.15, 0.15), alpha=0.22, seed=8, size=34, angle=30)
img.save(os.path.join(S.ART, 'out', 'm3_frag.png')); print('ok')
