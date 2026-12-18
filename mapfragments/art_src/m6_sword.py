"""Constantine's mansion (The Sword) by a thief who got lost twice: brown ink on blue-grey sugar
paper, a first try at the top floor drawn too small and crossed out, stairs sketched where he found them.
Pass 3 (2026-12-16): the places he noticed written on them (the tree growing indoors, a
trap room, the guards inside the door), his wandering track looping round upstairs, the indoor tree drawn
from its own model, and a pencil sketch of the checked hall on a scrap of other paper taped in (shot 65),
a cup ring over its corner, and the carved faces cut down from shot 61 on a torn card pinned between the plans.
Fourth pass (2026-12-16): the checked tunnel and the carved panel redrawn alone in pencil on the cards; the indoor
tree drawn in his brown pen from shot 62 in place of the model icon.
Tips pass (2026-12-18): the glyph upstairs that sets off the stone faces, drawn small with his warning beside it;
the quiet grass on the top floor.
Lore/doodle pass (2026-12-18): what he heard about the builders' pay, one line in the small gap at the bottom
middle (no drawing)."""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, vignette as V, shotart as SA, helpers_b as B, tips_a as T
from PIL import Image, ImageDraw
import math
import cv2, numpy as np
# his hands, for the AI redraws of the shots (fourth pass: things cut out by their own outline)
PEN = ("a hasty sketch by a thief with a scratchy dip pen in brown ink: uneven quick lines that overshoot at the "
       "corners, loose zigzag hatching for the dark parts, brown ink only, no colour")
PENCIL = "a quick loose graphite pencil sketch by a thief: fast searching lines, rough scribbled shading, grey pencil only, no colour"
def clean(im, lo=40):
    """Drop the faint wash a drawing's own paper leaves (on blue paper it shows as a pale box)."""
    a = np.asarray(im).copy(); al = a[..., 3].astype(np.float32)
    a[..., 3] = np.clip((al - lo) * 255 / (255 - lo), 0, 255).astype(np.uint8); return Image.fromarray(a)
M = G.Mission(6)
f1 = M.select(z=(-90, -60), outdoor=False, bbox=(29, 320, -112, 160), exclude=r'LittleBig')   # (to -50 took in the whole 2nd floor)
f2 = M.select(rooms=r'SecondFloor|TrapRoom')
f3 = M.select(rooms=r'ThirdFloor|SwordRoom|HallsNearAlcove|TunnelNearConv|AlcoveDoor', z=(-60, 40))   # ('ThirdFloor' also reaches down to -170)
P1 = G.Panel(f1, (110, 240, 1080, 1290), pad=40, trim=1)
P2 = G.Panel(f2, (1120, 210, 2090, 760), pad=40, trim=1.5)
P3 = G.Panel(f3, (1120, 800, 2090, 1290), pad=40, trim=1.5)
INK = (62, 34, 20)
pen = S.Pen2('scratch', col=INK, width=3.0)
FLOORS = []
for i, (Pn, ps) in enumerate([(P1, f1), (P2, f2), (P3, f3)]):
    # walls between rooms are only a pixel or two thick at this scale: seal hairline cracks between cells
    # only (close 2), so the inner walls stay; a light open drops single-pixel specks
    m_ = cv2.morphologyEx(Pn.mask(ps, close=2), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    FLOORS.append(m_)
    pen.walls(m_, seed=10 + i * 10)
def under(a, col):
    """An RGBA tone under the ink lines (a: 0..1 at page size)."""
    lay_ = np.zeros((G.H * 2, G.W * 2, 4), np.uint8); lay_[..., :3] = col
    lay_[..., 3] = (cv2.resize(np.clip(a, 0, 1).astype(np.float32), (G.W * 2, G.H * 2)) * 255).astype(np.uint8)
    pen.c.layer = Image.alpha_composite(Image.fromarray(lay_), pen.c.layer); pen.c.d = ImageDraw.Draw(pen.c.layer)
# the floors shaded in along the inside of the walls, fading to the middle of each room, so rooms read from the
# empty paper between them
fl = np.zeros((G.H, G.W), np.uint8)
for m_ in FLOORS: fl |= m_
d_ = cv2.distanceTransform((fl > 0).astype(np.uint8), cv2.DIST_L2, 5)
under(np.clip(1 - d_ / 16, 0, 1) ** 1.4 * (fl > 0) * 0.5 * (0.8 + 0.3 * K.noise(G.H, G.W, 20, 6)), INK)
lay0 = S.Layout(pen)
for Pn, ps in ((P1, f1), (P2, f2), (P3, f3)):
    st, ob = S.level_changes(6, ps, M)
    S.stairs_clean(pen, Pn, st[::2], 2, INK, 'zeyada', 30, lay=lay0, max_labels=2)        # he found about half of them
unk = S.room_mask(P3, M, r'^SwordRoom', grow=25, z=(-60, 40))
# a first try at the top floor, drawn too small and crossed out
m3 = P3.mask(f3)
ys, xs = np.nonzero(m3)
cx, cy = xs.mean(), ys.mean()
small = cv2.warpAffine(m3, np.float32([[0.34, 0, 0], [0, 0.34, 0]]), (G.W, G.H))
ys2, xs2 = np.nonzero(small)
dx, dy = 1110 - xs2.min(), 960 - ys2.min()                       # into the gap left of the top-floor plan
small = cv2.warpAffine(small, np.float32([[1, 0, dx], [0, 1, dy]]), (G.W, G.H))
for c in K.contours(small, eps=2, min_area=40)[:14]:
    pen.c.stroke(c, 2.4, INK, amp=1.0, seed=int(c[0][0]))
ys, xs = np.nonzero(small)
x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
r = random.Random(3)
for k in range(10):
    pen.c.stroke([(x0 - 8 + r.uniform(-6, 6), y0 + (y1 - y0) * k / 9), (x1 + 8 + r.uniform(-6, 6), y0 + (y1 - y0) * (k + 0.6) / 9)], 3.2, INK, amp=1.5, seed=k, closed=False)
lay = lay0
lay.block((x0 - 10, y0 - 10, x1 + 10, y1 + 10))
J = 0.8
lay.place((770, 150), "Constantine's house", 'zeyada', 72, INK, jitter=J, seed=1)
lay.place((690, 228), 'ground floor', 'zeyada', 42, INK, jitter=J, seed=3)
lay.place((1300, 215), 'upstairs', 'zeyada', 48, INK, jitter=J, seed=4)
lay.place((1300, 805), 'top floor', 'zeyada', 48, INK, jitter=J, seed=5)
lay.place(((x0 + x1) / 2, y1 + 36), 'no. wrong', 'zeyada', 38, INK, jitter=J, seed=6)
u, v = P1.T((300, -2)); lay.callout((u - 10, v + 8), 'front door', (u - 200, v + 50), 'zeyada', 42, INK, bend=-0.2, jitter=J, seed=7)
s = P3.T((140, 97)); pen.n.text(s, '?', 'zeyada', 90, INK)
lay.block((s[0] - 30, s[1] - 50, s[0] + 30, s[1] + 50))
c1 = lay.place((1985, 1000), 'the sword', 'zeyada', 40, INK, jitter=J, seed=8)
c2 = lay.place((c1[0], c1[1] + 46), 'in here?', 'zeyada', 40, INK, jitter=J, seed=11)
pen.n.arrow((c1[0] - c1[2] / 2 - 12, c1[1] + 20), (s[0] + 30, s[1] + 20), INK, 3, seed=8, bend=0.2)
lay.place((1450, 1275), "I couldn't make the stairs line up with the floors.", 'zeyada', 40, INK, jitter=J, seed=9, search=60)
lay.place((1700, 775), 'I got lost in here twice', 'zeyada', 40, INK, jitter=J, seed=10)
# tips pass (2026-12-18): the glyph upstairs that sets off the stone faces, the sign drawn small where it is,
# his warning in the gap left of the plan; the quiet grass on the top floor
gl = P2.T((191.0, -82.9)); gl = (gl[0] + 9, gl[1] - 10)            # in the passage, off its wall line
lay.block(T.draw(pen, 'lit_glyph', gl, 14, INK, mode='sketch', seed=41, width=2.0))
for i_, ln in enumerate(['if a carved sign', 'lights up as you', 'pass, move. the', 'faces behind', 'you spit']):
    w_ = S.text_size(ln, 'zeyada', 28)[0]
    S.hand_text(pen, (1048 + w_ / 2, 264 + i_ * 33), ln, 'zeyada', 28, INK, J, 42 + i_)
lay.block((1040, 244, 1262, 414))
pen.n.stroke([(1258, 270), (gl[0] - 16, gl[1] - 2)], 2.0, INK, amp=0.4, seed=47, closed=False)
for i_, ln in enumerate(['walk the grass up here.', 'on the tiles they hear', 'you a floor down']):   # under 'top floor'
    S.hand_text(pen, (1272, 861 + i_ * 33), ln, 'zeyada', 28, INK, J, 48 + i_)
lay.block((1125, 846, 1420, 950))

# the checked hall, sketched in pencil on a scrap of other paper and taped in (shot 65, taken on the top floor);
# his words written on the scrap under the sketch
e = next(q for q in SA.index() if q['n'] == 65)
art = SA.cut_image(SA.cut_drawing(65, 'tunnel_thief', 'twisting checked tunnel', PENCIL), (60, 60, 66), height=200, sides={'b': 0.22, 'l': 0.18}, seed=65, shake=1.0); art = clean(art, 25)
pad = Image.new('RGBA', (320, 268), (0, 0, 0, 0)); pad.alpha_composite(art, (int(170 - art.width / 2), 0))
card = B.print_card(pad, paper_col=(232, 228, 214), border=14, seed=6, edge='torn')
from PIL import ImageDraw as _D
cd_ = K.Canvas(card.size[0], card.size[1])
S.hand_text(type('P', (), {'n': cd_})(), (card.size[0] / 2 + 10, 236), 'the checked hall.', 'zeyada', 28, INK, J, 21)
S.hand_text(type('P', (), {'n': cd_})(), (card.size[0] / 2 + 10, 266), 'it turns you round', 'zeyada', 28, INK, J, 27)
S.hand_text(type('P', (), {'n': cd_})(), (34, 250), '1', 'zeyada', 44, INK, J, 28); cd_.circle((34, 248), 20, INK, 2.4, seed=4)
card.alpha_composite(cd_.layer.resize(card.size, Image.LANCZOS))
card = B.ring_stain(card, c=(card.size[0] * 0.9, card.size[1] * 0.22), r=card.size[1] * 0.36, col=(110, 80, 50), strength=0.5, seed=3)
CX, CY = 318, 360
cw, ch = B.place_card(pen, card, (CX, CY), angle=-4)
B.tape(pen, (CX - cw / 2 + 34, CY - ch / 2 + 10), 110, angle=-38, seed=1)
B.tape(pen, (CX + cw / 2 - 30, CY + ch / 2 - 10), 100, angle=-35, seed=2)
lay.block((CX - cw / 2 - 10, CY - ch / 2 - 20, CX + cw / 2 + 10, CY + ch / 2 + 10))
q = SA.sight_mark(pen, P3, e, INK, length=40, spread=24, seed=65)
lay.block((q[0] - 40, q[1] - 10, q[0] + 40, q[1] + 50))
S.hand_text(pen, (q[0] - 62, q[1] + 8), '1', 'zeyada', 48, INK, J, 22); pen.n.circle((q[0] - 62, q[1] + 6), 22, INK, 2.6, seed=3)

# the carved faces in the big hall: a pencil study cut down to the middle of the panel, on a card pinned
# in the gap between the plans (shot 61)
e61 = next(q for q in SA.index() if q['n'] == 61)
rel = SA.cut_image(SA.cut_drawing(61, 'faces_thief', 'carved relief panel', PENCIL), (60, 60, 66), width=285, sides={'r': 0.25}, seed=61, shake=1.2); rel = clean(rel, 25)
rc = B.print_card(rel, paper_col=(230, 226, 212), border=10, seed=61, edge='torn')
RX, RY = 1138, 500
rw, rh = B.place_card(pen, rc, (RX, RY), angle=5)
B.drawing_pin(pen, (RX + 4, RY - rh / 2 + 16))
lay.block((RX - rw / 2 - 8, RY - rh / 2 - 8, RX + rw / 2 + 8, RY + rh / 2 + 40))
S.hand_text(pen, (RX - 30, RY + rh / 2 + 22), '2', 'zeyada', 44, INK, J, 31); pen.n.circle((RX - 30, RY + rh / 2 + 20), 20, INK, 2.4, seed=6)
q2 = SA.sight_mark(pen, P1, e61, INK, length=36, spread=24, seed=61)
S.hand_text(pen, (q2[0] - 50, q2[1] - 6), '2', 'zeyada', 44, INK, J, 33); pen.n.circle((q2[0] - 50, q2[1] - 8), 20, INK, 2.4, seed=7)
lay.block((q2[0] - 75, q2[1] - 35, q2[0] + 40, q2[1] + 45))

# the tree that grows inside the house, drawn from its model, with his note
tp = P1.T((177, 118))
ti = SA.cut_image(SA.cut_drawing(62, 'tree_thief', 'tree in its stone planter', PEN), INK, height=120, sides={'b': 0.15}, seed=62, shake=1.5); ti = clean(ti)
pen.n.layer.alpha_composite(ti.resize((ti.width * 2, ti.height * 2), Image.LANCZOS), (int((tp[0] - ti.width / 2) * 2), int((tp[1] - 100) * 2)))
lay.block((tp[0] - ti.width / 2, tp[1] - 100, tp[0] + ti.width / 2, tp[1] + 20))
B.note(lay, (tp[0] - 10, tp[1] - 50), 'a tree indoors', (tp[0] - 120, tp[1] - 140), 'zeyada', (36, 32), INK, search=110, jitter=J, seed=23)
# guards inside the door, a trap upstairs
gd = P1.T((306, 8)); S.hand_text(pen, (gd[0] + 20, gd[1] + 52), 'two guards', 'zeyada', 28, INK, J, 25); lay.block((gd[0] - 50, gd[1] + 34, gd[0] + 90, gd[1] + 70)); pen.n.stroke([(gd[0] + 4, gd[1] + 36), (gd[0], gd[1] + 8)], 2.0, INK, amp=0.4, seed=25, closed=False)   # in the porch, by the door
tr = P2.T((202, 92)); S.small_cross(pen, tr, INK, 12, seed=4)
lay.callout((tr[0] + 6, tr[1] - 8), 'trap!', (tr[0] + 90, tr[1] - 90), 'zeyada', 40, INK, bend=0.2, jitter=J, seed=26)
# the camouflaged room in the ceiling (#17): a dashed box overhead where the chests are, and what he noticed
cr = P2.T((244, -48))
for (x0_, y0_, x1_, y1_) in [(cr[0] - 16, cr[1] - 12, cr[0] + 16, cr[1] - 12), (cr[0] + 16, cr[1] - 12, cr[0] + 16, cr[1] + 12),
                             (cr[0] + 16, cr[1] + 12, cr[0] - 16, cr[1] + 12), (cr[0] - 16, cr[1] + 12, cr[0] - 16, cr[1] - 12)]:
    n_ = 4
    for k_ in range(n_):
        t0, t1 = k_ / n_, (k_ + 0.55) / n_
        pen.n.stroke([(x0_ + (x1_ - x0_) * t0, y0_ + (y1_ - y0_) * t0), (x0_ + (x1_ - x0_) * t1, y0_ + (y1_ - y0_) * t1)], 2.4, INK, amp=0.3, seed=170 + k_, closed=False)
for i_, ln in enumerate(['the ceiling', 'looks wrong', 'in here']):        # in the hall beside it, clear of its walls
    S.hand_text(pen, (1572, 572 + i_ * 30), ln, 'zeyada', 28, INK, J, 171 + i_)
lay.block((1505, 552, 1640, 650))
pen.n.stroke([(1508, 574), (cr[0] + 20, cr[1] + 4)], 2.2, INK, amp=0.4, seed=173, closed=False)
# where he went round and round upstairs: a dotted track with two loops
lc = P2.T((215, 20))
pts = []
for t in np.linspace(0, 1, 160):
    a = t * 4 * math.pi
    env = math.sin(math.pi * t) ** 0.6
    pts.append((lc[0] - 190 + 380 * t + 55 * math.sin(a) * env, lc[1] - 55 * math.cos(a) * env + 55 * env))
for j in range(0, len(pts) - 2, 3):
    pen.n.stroke(pts[j:j + 2], 3.0, INK, amp=0.2, seed=j, closed=False, taper=False)
pen.n.arrow(pts[-5], pts[-1], INK, 3, seed=5, bend=0)
# lore/doodle pass (2026-12-18): one line, no drawing, in the clear paper above the upstairs plan (was squeezed in at the bottom)
lay.place_lines((1760, 180), ["his builders were paid in raw gold, I'm told"], 'zeyada', 32, INK, jitter=J, seed=60, search=60)
paper = S.sugar(seed=24)
S.finish(pen, paper, [(unk, 'scribble', 8)]).save(os.path.join(S.ART, 'out', 'm6_frag.png')); print('ok')
