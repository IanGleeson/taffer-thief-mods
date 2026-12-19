"""where the beasts took the brothers (Strange Bedfellows), page B (2026-12-18, two-page split, found; a thin page,
the user reviews it after): drawn by the novice who was keeping the third hour's vigil in the great chapel with
Brother Hale the night the beasts came up through the altar. He hid among the pews, saw the brothers carried down,
and when it was quiet went down the ladder inside the altar as far as his candle showed. He drew it in a soft
pencil, quickly and shakily (Shadows Into Light), on the only paper there was: the leaf of the vigil roll he
should have signed, the last nights' names entered at the top in the brothers' brown ink, his own line empty.
He dropped it in the street outside the graveyard gate as he ran (found there; the novice's west-way page,
m13_bedfellows.py, is page A, sold).
The plan turned so the hall is on the right and the chapel runs left to the altar: the hall he came from, the
great chapel with its pews, the altar and the ladder. Below it, dashed, the one cave he saw by candle, with the
mouths of the passages going on from it, unknown. Two drawings in the margin: the altar slid aside, and the
ladder going down. His notes: the altar tip (moved here from page A, which leaves the chapel out), the High
Priest carried down, Brother Hale going after them, the red spitting things. In the map's order this page comes
before the game's own cave pages (key 350), which the survivor below gives you."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, tips_j as J
import cv2, numpy as np

M = G.Mission(13)
INK = (60, 60, 66)                                    # soft pencil
F, JIT = 'shadows', 1.0
hall = M.select(rooms=r'^(Center|JustInMainHall)', z=(-40, -30))
chap = M.select(rooms=r'^MainChurch', z=(-40, -28))
cave = M.select(rooms=r'^StorageRmA', medium=None)
more = M.select(rooms=r'^StorageRm[BCDE]', medium=None)
WORLD = (-262, -98, -56, 28)                          # x0, x1, y0, y1: the cave under the altar to the hall
P = G.Panel(hall + chap, (170, 560, 1480, 1300), pad=0, rot=270, world=WORLD)
pen = S.Pen2('shaky', col=INK, width=3.0)

mh = P.mask(hall, close=5)
mc = P.mask(chap, close=5)
ma = P.mask(cave, close=5)
reach = cv2.dilate(ma, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(9 * P.s) * 2 + 1,) * 2))
mm = cv2.bitwise_and(P.mask(more, close=5), reach)                 # only the mouths of the passages on from it
mm = cv2.subtract(mm, ma)

pen.walls(mh, eps=2.0, min_area=300, seed=5)
pen.walls(mc, eps=2.0, min_area=300, seed=7)
pen.walls(ma, eps=2.2, min_area=300, seed=9, dashed=True)
pen.walls(mm, eps=2.2, min_area=120, seed=11, dashed=True)

# the pews where they stand, little bars; the altar at the far end, drawn slid aside
for i, (x, y, z, yaw, nm) in enumerate(M.objects(r'^Pew$|< Pews|Pew <')):
    q = P.T((x, y))
    if not (170 <= q[0] <= 1480 and 560 <= q[1] <= 1300) or not mc[int(q[1]), int(q[0])]: continue
    a = math.radians(yaw)
    dx, dy = math.cos(a) * 14, math.sin(a) * 14
    pen.n.stroke([(q[0] - dy, q[1] - dx), (q[0] + dy, q[1] + dx)], 4.0, INK, amp=0.4, seed=20 + i, closed=False)
al = P.T((-226.9, -10.2))
pen.n.stroke([(al[0] - 16, al[1] - 28), (al[0] + 16, al[1] - 28), (al[0] + 16, al[1] + 28), (al[0] - 16, al[1] + 28)], 2.6, INK, amp=0.5, seed=30, closed=True)
ld = P.T((-231.9, 3.9))                                # the ladder down, where the altar stood
for k in range(5):
    pen.n.stroke([(ld[0] - 9 + k * 4.5, ld[1] - 12), (ld[0] - 9 + k * 4.5, ld[1] + 12)], 1.6, INK, amp=0.2, seed=31 + k, closed=False)
pen.n.stroke([(ld[0] - 11, ld[1] - 12), (ld[0] + 11, ld[1] - 12)], 2.2, INK, amp=0.2, seed=37, closed=False)
pen.n.stroke([(ld[0] - 11, ld[1] + 12), (ld[0] + 11, ld[1] + 12)], 2.2, INK, amp=0.2, seed=38, closed=False)

lay = S.Layout(pen, plan=mh | mc | ma)
lay.block((0, 0, G.W, 476))                             # the brothers' entries on the roll
lay.block((al[0] - 20, al[1] - 32, al[0] + 20, al[1] + 32)); lay.block((ld[0] - 14, ld[1] - 16, ld[0] + 14, ld[1] + 16))
def say(at, s, size, seed=0, search=60, outside=False):
    return lay.place(at, s, F, size, INK, jitter=JIT, seed=seed, search=search, outside=outside)
def lines(at, ls, size, seed=0, search=60, align='l', outside=True):
    return lay.place_lines(at, ls, F, size, INK, spacing=1.08, jitter=JIT, seed=seed, search=search, align=align, outside=outside)

# ---- names
ys_, xs_ = np.nonzero(mh); say((xs_.mean(), ys_.mean()), 'the hall', 36, seed=1, search=60)
say(P.T((-200.0, -4.0)), 'the great chapel', 38, seed=2, search=60)
say((al[0] + 60, al[1] - 50), 'the altar', 28, seed=3, search=40)
ys_, xs_ = np.nonzero(ma); say((xs_.mean(), ys_.max() + 34), 'the cave under it', 28, seed=4, search=60, outside=True)
nm_, lm_, sm_, cm_ = cv2.connectedComponentsWithStats(mm)
for j in range(1, nm_):
    if sm_[j, cv2.CC_STAT_AREA] < 150: continue
    say((cm_[j][0], cm_[j][1]), '?', 34, seed=5 + j, search=40, outside=True)

# ---- title and his first line, under the brothers' entries on the roll
lay.place((1080, 522), 'Where they took the brothers', F, 58, INK, jitter=JIT, seed=10, search=0)

# ---- the two drawings in the margin
bx = J.open_altar(pen, (1760, 650), 84, INK, seed=40, w=2.6)
lay.block(bx)
lines(((bx[0] + bx[2]) / 2, bx[3] + 40), ['the altar, as they left it'], 26, seed=41, search=20, align='c')
lb = J.ladder_down(pen, (1620, 1020), 95, INK, seed=42, w=2.6)
lay.block(lb)
lines((1880, 1010), ['The ladder goeth down', 'inside it a long way.', 'I went down as far as', 'my candle showed.'], 27, seed=43, search=30)

# ---- his notes
nx, ny, nw, nh = lines((400, 558), ['The altar standeth open,', 'and that is the road they', 'took the brothers by.'], 26, seed=50, search=30)
pen.n.arrow((nx - 40, ny + nh / 2 + 4), (al[0] - 4, al[1] - 36), INK, 2.2, seed=51, bend=0.2)
lines((1790, 1230), ['They carried the High Priest down', 'too. I heard him praying below', 'a long while after.'], 26, seed=52, search=40)
lines((420, 1240), ['Brother Hale took the altar lamp and went', 'down after them. He did not come back up', 'while I waited.'], 26, seed=53, search=40)
lines((1180, 1240), ['Red things on many legs came up', 'with them and spat at the candles.'], 26, seed=54, search=40)

paper = J.vigil_roll(seed=81)
S.finish(pen, paper, []).save(os.path.join(S.ART, 'out', 'm13b_frag.png')); print('ok')
