"""the sparring yard (Training) drawn by a novice in shaky pencil on a page torn from a drill book.
No circles: what matters is underlined. Stairs: only a rough zigzag where he noticed them.
Third pass (2026-12-16): the plan drawn bigger; the yard's things drawn where they stand (the straw man and
the table from their own models, the targets, the trees, the gate); the partner's rooms faded with a '?'
and what he glimpsed through the bars drawn small beside them; the lock lesson's door copied into the
book as an exercise in a ruled box, a corner of it rubbed out with bread and drawn again.
Lore/doodle pass (2026-12-18): a row of heel-and-toe footprints (the drill) beside the yard; under REMARKS,
what Artemus made of the drill."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, icons as I, helpers_a as A, shotart as SA, tips_d as TD
import cv2, numpy as np
M = G.Mission(1)
cb = M.select(rooms=r'^(Combat|PartnerRooms|SparringArea|Porch|TableArea|ShootingArea|PorchDoorTrigger|PortArea)\b')
P = G.Panel(cb, (260, 150, 1260, 1360), pad=40, world=(-208, -78, 175, 304))
GR = S.GRAPHITE
pen = S.Pen2('shaky', col=GR, width=3.6)
m = cv2.morphologyEx(P.mask(cb), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))     # no slivers
pen.walls(m, seed=1)
lay = S.Layout(pen, plan=m); J = 1.6
S.levels(pen, P, 1, cb, M, 1, GR, 'hand', 30, lay=lay, ladder_word='', max_labels=3)
unk = S.room_mask(P, M, r'^PartnerRooms', grow=21)
T = P.T

# the things in the yard, drawn where they stand
def obj_icon(world, art, w=None):
    t = T(world); A.put(pen, art, t)
    s = (w or art.width) / 2; lay.block((t[0] - s, t[1] - s, t[0] + s, t[1] + s)); return t
dummy = obj_icon((-127, 209), A.landmark(1, (-127, 209, 3), 8, 'PracticeDummy', (-115, 200, 8), 70, 'sketch', GR))
table = obj_icon((-121.5, 198), A.landmark(1, (-122.4, 197.2, 9.3), 8, 'table|Chest|Sword', (-110, 188, 16), 66, 'sketch', GR))
for i, w in enumerate([(-117, 215), (-150.1, 239.1), (-136.9, 240.6)]):
    t = T(w); A.draw(pen, 'tree', t, 26, GR, seed=20 + i); lay.block((t[0] - 28, t[1] - 30, t[0] + 28, t[1] + 30))
tg = T((-184.8, 212)); A.draw(pen, 'target', (tg[0], tg[1] + 8), 30, GR, seed=5); lay.block((tg[0] - 28, tg[1] - 24, tg[0] + 28, tg[1] + 36))
gate = T((-117, 260)); A.draw(pen, 'portcullis', gate, 20, GR, seed=7, width=2.4); lay.block((gate[0] - 24, gate[1] - 24, gate[0] + 24, gate[1] + 24))
partner = T((-124.1, 267.5)); I.icon(pen, 'guard', partner, 18, GR, 'sketch', seed=3); lay.block((partner[0] - 22, partner[1] - 24, partner[0] + 22, partner[1] + 24))

ys, xs = np.nonzero(unk); uc = (xs.mean(), ys.mean() - 30)
pen.n.text(uc, '?', 'hand', 120, GR); lay.block((uc[0] - 40, uc[1] - 64, uc[0] + 40, uc[1] + 64))

# the lock lesson's door, copied into the book as an exercise: the lock plate and key drawn alone (cut
# out by their own outline), the key drawn again on its own, and a first crooked keyhole rubbed out
FX, FY = 1690, 1000
lock = SA.cut_image(SA.cut_drawing(40, 'lock_novice', 'iron lock plate with its keyhole and the key beside it', 'novice'),
                    GR, height=330, sides={'b': 0.28, 'l': 0.1}, seed=7, shake=2.4)
A.put(pen, lock, (FX, FY), angle=-3)
lay.block((FX - lock.width / 2 - 10, FY - lock.height / 2 - 10, FX + lock.width / 2 + 10, FY + lock.height / 2 + 10))
key = SA.cut_image(SA.cut_drawing(40, 'key_novice', 'old key', 'novice'), GR, width=190, sides={'r': 0.22}, seed=8, shake=2.5)
KX, KY = FX + lock.width / 2 + 110, FY + 70
A.put(pen, key, (KX, KY), angle=24)
lay.block((KX - 110, KY - 90, KX + 110, KY + 90))
lay.place((KX - 20, KY - 80), 'again', 'hand', 30, GR, jitter=J, seed=22, search=30)
# his first keyhole, crooked, before he started over (rubbed out after the page is finished)
EX, EY = FX - lock.width / 2 - 110, FY + 70
ring = [(EX + 34 * np.cos(t), EY - 30 + 38 * np.sin(t)) for t in np.linspace(0.75 * np.pi, 2.25 * np.pi, 16)]
pen.n.stroke(ring + [(EX + 30, EY + 70), (EX - 36, EY + 76), ring[0]], 2.8, GR, amp=1.2, seed=41, closed=False)
pen.n.stroke([(EX - 70, EY - 90), (EX + 60, EY - 96)], 2.2, GR, amp=0.8, seed=42, closed=False)
lay.place_lines((FX + 40, FY + lock.height / 2 + 60), ['lesson 2. the iron door off the', 'first hall. draw the lock as it is'], 'hand', 32, GR, jitter=J, seed=21, search=40)

# his words
tx, ty, tw, th = lay.place((1060, 190), 'the sparring yard', 'hand', 66, GR, jitter=J, seed=1, search=20)
S.underline(pen, (tx, ty + th / 2 + 8), tw, GR, seed=2)
lay.place((tx + 30, ty + th / 2 + 50), 'and the rooms past the gate', 'hand', 38, GR, jitter=J, seed=3, search=30)
def on(world, txt, size=36, seed=0, search=60, dx=0, dy=0):
    t = T(world); return lay.place((t[0] + dx, t[1] + dy), txt, 'hand', size, GR, jitter=J, seed=seed, search=search)
on((-133, 228), 'the yard', 46, 6)
on((-176, 213), 'targets', 30, 8, search=90)
sh = T((-163, 212)); S.small_cross(pen, sh, GR, 9, seed=3); lay.block((sh[0] - 12, sh[1] - 12, sh[0] + 12, sh[1] + 12))
on((-163, 212), 'shoot from here', 28, 7, search=90, dy=34)
on((-127, 209), 'straw man', 30, 9, search=70, dy=48)
on((-112, 186), 'porch', 34, 4, search=60, dx=-30)
x, y, w, h = lay.place_lines((262, table[1] - 30), ['bow, arrows and', 'a sword on the', 'table'], 'hand', 30, GR, jitter=J, seed=5, search=120)
pen.n.arrow((x + w / 2 + 6, y + 10), (table[0] - 30, table[1] - 2), GR, 2.4, seed=15, bend=-0.1)
cx, cy, _, _ = on((-117, 260), 'portcullis', 34, 10, search=90, dy=70)
lay.place((cx, cy + 40), 'it drops fast', 'hand', 32, GR, jitter=J, seed=11)
S.underline(pen, (cx, cy + 62), 180, GR, n=2, seed=12)
px, py, pw, ph = lay.place_lines((partner[0] + 270, partner[1] - 30), ['my partner waits here.', 'he keeps a key on his belt'], 'hand', 32, GR, jitter=J, seed=13, search=140)
pen.n.arrow((px - pw / 2 - 8, py), (partner[0] + 26, partner[1]), GR, 2.4, seed=14, bend=0.15)
# (no underline under the key line: user 2026-12-18, too blatant)
b = T((-82, 228)); lay.place((b[0] + 170, b[1] - 20), 'from the first halls', 'hand', 32, GR, jitter=J, seed=17, search=60)

# what he saw through the bars: a hoop on its pole and a ball, each drawn alone as he remembered them
hoop = SA.cut_image(SA.cut_drawing(38, 'hoop_novice', 'hoop with its board on a pole', 'novice'), GR, height=240, sides={'b': 0.45}, seed=4, shake=1.8)
ball = SA.cut_image(SA.cut_drawing(38, 'ball_novice', 'ball', 'novice'), GR, height=96, sides={'r': 0.15}, seed=5, shake=2)
hx, hy = uc[0] + 520, uc[1] - 60
bx, by = uc[0] + 330, uc[1] + 20
A.put(pen, hoop, (hx, hy), angle=4); lay.block((hx - hoop.width / 2, hy - hoop.height / 2, hx + hoop.width / 2, hy + hoop.height / 2))
A.put(pen, ball, (bx, by), angle=-10); lay.block((bx - 56, by - 56, bx + 56, by + 56))
lay.place_lines((bx + 90, by + 120), ['through the bars: a hoop', 'on a pole, and a ball'], 'hand', 30, GR, jitter=J, seed=18, search=60)
pen.n.arrow((bx - 64, by - 10), (uc[0] + 50, uc[1]), GR, 2.2, seed=19, bend=-0.2)

# lore/doodle pass (2026-12-18): the heel-and-toe drill drawn beside the yard; what Brother said, under REMARKS
fx_, fy_ = lay.spot((890, 730), 44, 4 * 38 * 1.08 + 12, search=80)
lay.block(TD.bootprints(pen, (fx_, fy_), 70, GR, seed=61, w=2.2))   # two clear boot prints (four small separate soles and heels read as pebbles)
lay.place_lines((1850, 275), ['Artemus watched the drill', 'today. He said nothing,', 'which Brother says', 'is praise.'], 'hand', 28, GR, spacing=1.33,
                jitter=J, seed=62, search=80, align='l')

paper = S.drillbook(seed=21)
rooms_only = unk.copy(); rooms_only[790:] = 0          # the hall below them, where the partner waits, stays drawn
img = S.finish(pen, paper, [(rooms_only, 'unknown:60', 3)])
img = A.eraser(img, paper, (EX - 70, EY - 100, EX + 60, EY + 100), seed=3, strength=0.86, grey_amt=0.08)     # the first keyhole, rubbed out
img.save(os.path.join(S.ART, 'out', 'm1_frag.png')); print('ok')
