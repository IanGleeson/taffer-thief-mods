"""Constantine's mansion (The Sword), page A (two-pages pass, 2026-12-18): the first sheet of the thief who got
lost twice, the one the fence copied and sells: the ground floor and the gardens. Brown ink on blue-grey sugar
paper. The ground floor as before (floors shaded in along the walls, stairs sketched where he found them, about
half of them), and now the grounds round it at the same scale: the front court and the gate, the garden courts
open to the sky inside the house and the stream that runs through them, drawn lighter and dotted where he only
walked the edge, the trees as quick round scribbles. His upstairs sheet is page B (m6b_upstairs.py, found on the
ground floor).
Pass 3 (2026-12-16): the places he noticed written on them (the tree growing indoors, the guards inside the
door), the indoor tree, the carved faces cut down from shot 61 on a torn card pinned beside the plan.
Fourth pass (2026-12-16): the carved panel redrawn alone in pencil on the card; the indoor tree drawn in his brown
pen from shot 62 in place of the model icon.
Lore/doodle pass (2026-12-18): what he heard about the builders' pay, one line.
Two-pages pass: the checked hall card, the glyph, the trap, the ceiling room, the grass, the crossed-out top
floor, the sword and his lost track went to the upstairs sheet with their floors; the carved faces card is
number 1 here. Nothing marks the stone face in the garden or the swim north (treasure note 6a), the stream is
drawn only as far as the house's own rooms, and nothing marks the cups under the bar (6b)."""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, shotart as SA, helpers_b as B, tips_g as TG
from PIL import Image, ImageDraw
import math
import cv2, numpy as np
# his hands, for the AI redraws of the shots (fourth pass: things cut out by their own outline)
PEN = ("a hasty sketch by a thief with a scratchy dip pen in brown ink: uneven quick lines that overshoot at the "
       "corners, loose zigzag hatching for the dark parts, brown ink only, no colour")
PENCIL = "a quick loose graphite pencil sketch by a thief: fast searching lines, rough scribbled shading, grey pencil only, no colour"
M = G.Mission(6)
def inside(p, x0=25, x1=360, y0=-130, y1=260): return all(x0 <= v[0] <= x1 and y0 <= v[1] <= y1 for v in p['verts'])
f1 = M.select(z=(-90, -60), outdoor=False, bbox=(29, 320, -112, 160), exclude=r'LittleBig')   # (to -50 took in the whole 2nd floor)
gr = [p for p in M.select(medium=None, z=(-95, -58), outdoor=True, exclude=r'LittleBig') if inside(p) and p['medium'] == 1]
wat = [p for p in M.select(medium=2, z=(-100, -58), exclude=r'LittleBig') if inside(p, x0=95)]     # (not north past the house's rooms)
P1 = G.Panel(f1 + gr + wat, (520, 150, 1700, 1320), pad=20)
INK = (62, 34, 20)
pen = S.Pen2('scratch', col=INK, width=3.0)
# walls between rooms are only a pixel or two thick at this scale: seal hairline cracks between cells only
# (close 2), so the inner walls stay; a light open drops single-pixel specks
m1 = cv2.morphologyEx(P1.mask(f1, close=2), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
mg = cv2.subtract(P1.mask(gr, close=5), cv2.dilate(m1, np.ones((5, 5), np.uint8)))
mg = cv2.morphologyEx(mg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
mw = P1.mask(wat, close=3)
pen.walls(m1, seed=10)
TG.under_tone(pen, m1, INK)
# the grounds: only their edges, light and broken, he walked them in the dark
for i, c in enumerate(K.contours(mg, eps=2.0, min_area=300)):
    TG.dotted_edge(pen, c, INK, seed=300 + i)
G.water_hatch(pen.c, mw, spacing=11, amp=1.6, col=INK, width=1.5, seed=7)
lay = S.Layout(pen, plan=cv2.bitwise_or(cv2.bitwise_or(m1, mg), mw))
st, ob = S.level_changes(6, f1, M)
S.stairs_clean(pen, P1, st[::2], 2, INK, 'zeyada', 30, lay=lay, max_labels=2)        # he found about half of them
J = 0.8
def say(at, s, size=40, seed=0, search=60, outside=False):
    return lay.place(at, s, 'zeyada', size, INK, jitter=J, seed=seed, search=search, outside=outside)
def lines(at, ls, size=30, seed=0, search=80, outside=True):
    return lay.place_lines(at, ls, 'zeyada', size, INK, spacing=1.0, jitter=J, seed=seed, search=search, outside=outside)

# the tree that grows inside the house, drawn from shot 62, with his note
tp = P1.T((177, 118))
ti = SA.cut_image(SA.cut_drawing(62, 'tree_thief', 'tree in its stone planter', PEN), INK, height=120, sides={'b': 0.15}, seed=62, shake=1.5); ti = TG.clean(ti)
pen.n.layer.alpha_composite(ti.resize((ti.width * 2, ti.height * 2), Image.LANCZOS), (int((tp[0] - ti.width / 2) * 2), int((tp[1] - 100) * 2)))
lay.block((tp[0] - ti.width / 2, tp[1] - 100, tp[0] + ti.width / 2, tp[1] + 20))
# the other trees, as scribbles where they stand (in the garden courts and the front court)
for (x, y, z, yaw, nm) in M.objects(r'(^|\| )Tree0'):
    if not (-82 < z < -40 and 25 <= x <= 360 and -130 <= y <= 260) or math.hypot(x - 177, y - 118) < 10: continue
    c = P1.T((x, y)); lay.block(TG.tree_scribble(pen, c, 13, INK, seed=int(x * 7 + y)))

# headings
say((280, 190), "Constantine's house", 72, seed=1, search=30)
lines((280, 262), ['the ground floor', 'and the gardens'], 40, seed=3, search=30)
# the front: the gate, the court, the door and the two guards inside it
u, v = P1.T((306, 2)); lay.callout((u - 4, v + 10), 'front door', (u - 330, v + 60), 'zeyada', 42, INK, bend=-0.15, jitter=J, seed=7)
gd = P1.T((292, 10)); x_, y_, w_, h_ = say((gd[0] + 40, gd[1] - 62), 'two guards', 30, seed=25, search=30, outside=False)
pen.n.stroke([(x_ - w_ / 2 + 10, y_ + h_ / 2), (gd[0] + 2, gd[1] - 4)], 2.0, INK, amp=0.4, seed=25, closed=False)
say(P1.T((335, -45)), 'the front court', 34, seed=12, search=40, outside=False)
gt = P1.T((356, 2)); lay.callout((gt[0], gt[1] - 6), 'the gate', (gt[0] + 260, gt[1] - 20), 'zeyada', 38, INK, bend=0.2, jitter=J, seed=13)
# the gardens
oc = P1.T((135, -4)); lay.callout((oc[0] - 30, oc[1] - 20), 'open to the sky', (oc[0] - 250, oc[1] - 150), 'zeyada', 32, INK, bend=-0.2, jitter=J, seed=14, width=2)
lay.place((tp[0] + 215, tp[1] - 70), 'a tree indoors', 'zeyada', 34, INK, jitter=J, seed=23, search=40)
sx, sy, sw, sh = lines((1830, 820), ['the garden is inside the house.', 'half of it has no roof.', 'a stream runs through the middle'], 30, seed=15, search=120)
sk = P1.T((170, 138)); pen.n.arrow((sx - sw / 2 + 30, sy - sh / 2 - 6), (sk[0] + 16, sk[1] + 8), INK, 2.6, seed=16, bend=-0.2)

# the carved faces in the big hall: a pencil study cut down to the middle of the panel, on a card pinned
# beside the plan (shot 61)
e61 = next(q for q in SA.index() if q['n'] == 61)
rel = SA.cut_image(SA.cut_drawing(61, 'faces_thief', 'carved relief panel', PENCIL), (60, 60, 66), width=330, sides={'r': 0.25}, seed=61, shake=1.2); rel = TG.clean(rel, 25)
rc = B.print_card(rel, paper_col=(230, 226, 212), border=10, seed=61, edge='torn')
RX, RY = 455, 600
rw, rh = B.place_card(pen, rc, (RX, RY), angle=4)
B.drawing_pin(pen, (RX + 4, RY - rh / 2 + 16))
lay.block((RX - rw / 2 - 8, RY - rh / 2 - 8, RX + rw / 2 + 8, RY + rh / 2 + 50))
S.hand_text(pen, (RX - 130, RY + rh / 2 + 26), '1', 'zeyada', 44, INK, J, 31); pen.n.circle((RX - 130, RY + rh / 2 + 24), 20, INK, 2.4, seed=6)
S.hand_text(pen, (RX + 10, RY + rh / 2 + 28), 'faces in the hall', 'zeyada', 30, INK, J, 32)
q2 = SA.sight_mark(pen, P1, e61, INK, length=36, spread=24, seed=61)
S.hand_text(pen, (q2[0] - 50, q2[1] - 6), '1', 'zeyada', 44, INK, J, 33); pen.n.circle((q2[0] - 50, q2[1] - 8), 20, INK, 2.4, seed=7)
lay.block((q2[0] - 75, q2[1] - 35, q2[0] + 40, q2[1] + 45))

# lore/doodle pass (2026-12-18): one line, no drawing
lines((1950, 1240), ["his builders were paid", "in raw gold, I'm told"], 32, seed=60, search=80)
paper = S.sugar(seed=24)
S.finish(pen, paper, []).save(os.path.join(S.ART, 'out', 'm6_frag.png')); print('ok')
