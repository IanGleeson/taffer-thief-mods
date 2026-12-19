"""the first halls (Training), page B (found in the library where the training starts), THIN (user 2026-12-18:
thinner second pages for the tutorial and three others, reviewed after): the same novice's next leaf from his
drill book, the same shaky pencil on the same printed lines. The library where he starts, the sight hall and
the hearing hall, drawn smaller and in a hurry; the iron door off the first hall marked where he stood to copy
its lock. What matters is underlined, as on his other leaf.
The lock lesson came over from his yard leaf (page A, m1_yard.py; third pass 2026-12-16): the door's lock plate
and key drawn alone (cut out by their own outline, shot 40), the key drawn again on its own, and a first
crooked keyhole rubbed out with bread."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, helpers_a as A, shotart as SA
import cv2, numpy as np
M = G.Mission(1)
hl = M.select(rooms=r'^(Library|Sight\w*|Stealth|Hear\w*)\b')
# the halls' passages that belong to no room, indoors, between them
hl += [p for p in M.fp if p['room'] is None and p['medium'] == 1 and not p['out'] and p['z'] < 14
       and all(-140 <= v[0] <= 46 and -28 <= v[1] <= 188 for v in p['verts'])]
P = G.Panel(hl, (200, 230, 1180, 1340), pad=40)
GR = S.GRAPHITE
pen = S.Pen2('shaky', col=GR, width=3.4)
m = cv2.morphologyEx(P.mask(hl), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))     # no slivers
pen.walls(m, seed=31)
lay = S.Layout(pen, plan=m); J = 1.6
S.levels(pen, P, 1, hl, M, 1, GR, 'hand', 30, lay=lay, ladder_word='', max_labels=2)
T = P.T
def centre(rx):
    ps = M.select(rooms=rx); xs = [v[0] for p in ps for v in p['verts']]; ys = [v[1] for p in ps for v in p['verts']]
    return T(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))

# his words
tx, ty, tw, th = lay.place((1500, 190), 'the first halls', 'hand', 66, GR, jitter=J, seed=1, search=20)
S.underline(pen, (tx, ty + th / 2 + 8), tw, GR, seed=2)
def on(at, txt, size=34, seed=0, search=80):
    return lay.place(at, txt, 'hand', size, GR, jitter=J, seed=seed, search=search)
lx, ly, lw, lh = on(centre(r'^Library\b'), 'library', 38, 3)
lay.place((lx, ly + 44), 'we start here', 'hand', 28, GR, jitter=J, seed=4, search=40)
on(centre(r'^Sight\b'), 'sight', 36, 5)
hx, hy, hw, hh = on(centre(r'^Hearing\b'), 'hearing', 36, 6)
S.underline(pen, (hx, hy + hh / 2 + 6), hw, GR, seed=7)
lay.place_lines((P.T((-100, 200))[0] + 60, P.T((-100, 200))[1] + 60), ['on to the yard'], 'hand', 30, GR, jitter=J, seed=8, search=120)

# where he stood to copy the lock: a dot with the two lines of what he could see
e = next(x for x in SA.index() if x['n'] == 40)
x, y = SA.sight_mark(pen, P, e, GR, length=46, spread=22, seed=40)
lay.block((x - 10, y - 10, x + 10, y + 10))
dx, dy, dw, dh = lay.place_lines((x - 40, y - 120), ['the iron door'], 'hand', 30, GR, jitter=J, seed=9, search=80)
pen.n.arrow((dx, dy + dh / 2 + 4), (x - 4, y - 14), GR, 2.2, seed=10, bend=0.1)

# the lock lesson's door, copied into the book as an exercise: the lock plate and key drawn alone (cut
# out by their own outline), the key drawn again on its own, and a first crooked keyhole rubbed out
FX, FY = 1640, 820
lock = SA.cut_image(SA.cut_drawing(40, 'lock_novice', 'iron lock plate with its keyhole and the key beside it', 'novice'),
                    GR, height=360, sides={'b': 0.28, 'l': 0.1}, seed=7, shake=2.4)
A.put(pen, lock, (FX, FY), angle=-3)
lay.block((FX - lock.width / 2 - 10, FY - lock.height / 2 - 10, FX + lock.width / 2 + 10, FY + lock.height / 2 + 10))
key = SA.cut_image(SA.cut_drawing(40, 'key_novice', 'old key', 'novice'), GR, width=200, sides={'r': 0.22}, seed=8, shake=2.5)
KX, KY = FX + lock.width / 2 + 120, FY + 70
A.put(pen, key, (KX, KY), angle=24)
lay.block((KX - 115, KY - 95, KX + 115, KY + 95))
lay.place((KX - 20, KY - 85), 'again', 'hand', 30, GR, jitter=J, seed=22, search=30)
# his first keyhole, crooked, before he started over (rubbed out after the page is finished)
EX, EY = FX - lock.width / 2 - 120, FY + 70
ring = [(EX + 34 * np.cos(t), EY - 30 + 38 * np.sin(t)) for t in np.linspace(0.75 * np.pi, 2.25 * np.pi, 16)]
pen.n.stroke(ring + [(EX + 30, EY + 70), (EX - 36, EY + 76), ring[0]], 2.8, GR, amp=1.2, seed=41, closed=False)
pen.n.stroke([(EX - 70, EY - 90), (EX + 60, EY - 96)], 2.2, GR, amp=0.8, seed=42, closed=False)
lay.place_lines((FX + 40, FY + lock.height / 2 + 70), ['lesson 2. the iron door off the', 'first hall. draw the lock as it is'], 'hand', 32, GR, jitter=J, seed=21, search=40)

paper = S.drillbook(seed=23)
img = S.finish(pen, paper)
img = A.eraser(img, paper, (EX - 70, EY - 100, EX + 60, EY + 100), seed=3, strength=0.86, grey_amt=0.08)     # the first keyhole, rubbed out
img.save(os.path.join(S.ART, 'out', 'm1b_frag.png')); print('ok')
