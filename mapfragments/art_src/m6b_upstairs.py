"""Constantine's mansion upstairs (The Sword), page B (two-pages pass, 2026-12-18): the second sheet of the thief
who got lost twice, the one he lost on the ground floor when he ran (page A, m6_sword.py, is his first sheet: the
ground floor and the gardens, which the fence copied before he went back in). The same brown ink on the same
blue-grey sugar paper: the upstairs floor and the top floor at a bigger scale than his first sheet allowed, a first
try at the top floor drawn too small and crossed out, stairs sketched where he found them, his wandering track
looping round upstairs.
Moved here from the one-sheet page (m6_sword.py before the split): the checked hall on its taped pencil card
(shot 65, taken on the top floor) with its sight mark, the glyph that sets off the stone faces and his warning,
the trap, the ceiling that looks wrong (#17), the grass on the top floor, 'the sword in here?', 'I got lost in here
twice', and 'I couldn't make the stairs line up with the floors'. Nothing marks the east sitting room's chimney
or its chest (treasure note 6c).
Hidden-areas pass (2026-12-19): the top floor's east wing, past the sword room and up the tunnel by the
conservatory, is not drawn (he never got up there): the passages give out, his '?' and 'never got up this far' in
the blank; his crossed-out first try leaves it out too."""
import sys, os, random, math, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, shotart as SA, helpers_b as B, tips_a as T, tips_g as TG
from PIL import Image, ImageDraw
import cv2, numpy as np
PENCIL = "a quick loose graphite pencil sketch by a thief: fast searching lines, rough scribbled shading, grey pencil only, no colour"
M = G.Mission(6)
f2 = M.select(rooms=r'SecondFloor|TrapRoom')
f3 = M.select(rooms=r'ThirdFloor|SwordRoom|HallsNearAlcove|TunnelNearConv|AlcoveDoor', z=(-60, 40))   # ('ThirdFloor' also reaches down to -170)
P2 = G.Panel(f2, (120, 250, 1110, 1250), pad=30, trim=1.5)
P3 = G.Panel(f3, (1130, 330, 2090, 1070), pad=30, trim=1.5)
INK = (62, 34, 20)
pen = S.Pen2('scratch', col=INK, width=3.0)
FLOORS = []
for i, (Pn, ps) in enumerate([(P2, f2), (P3, f3)]):
    m_ = cv2.morphologyEx(Pn.mask(ps, close=2), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    FLOORS.append(m_)
    pen.walls(m_, seed=20 + i * 10)
fl = FLOORS[0] | FLOORS[1]
TG.under_tone(pen, fl, INK)
lay = S.Layout(pen)
for Pn, ps in ((P2, f2), (P3, f3)):
    st, ob = S.level_changes(6, ps, M)
    S.stairs_clean(pen, Pn, st[::2], 2, INK, 'zeyada', 30, lay=lay, max_labels=2)        # he found about half of them
unk = S.room_mask(P3, M, r'^SwordRoom', grow=25, z=(-60, 40))
# hidden-areas pass (2026-12-19): the top floor's east wing past the sword room, up the tunnel by the conservatory,
# he never got up to: not drawn, the passages give out, his '?' and a line in the blank
def _wc(p): return np.mean([v[0] for v in p['verts']]), np.mean([v[1] for v in p['verts']])
wing = [p for p in f3 if _wc(p)[0] < 135 and _wc(p)[1] > 118 and not re.search(r'SwordRoom|AlcoveDoor|HallsNearAlcove', ' '.join(M.chain(p)))]
unk_w = cv2.dilate(P3.mask(wing), np.ones((7, 7), np.uint8))
J = 0.8
def say(at, s, size=40, seed=0, search=60):
    return lay.place(at, s, 'zeyada', size, INK, jitter=J, seed=seed, search=search)
def lines(at, ls, size=28, seed=0, search=60, outside=True):
    return lay.place_lines(at, ls, 'zeyada', size, INK, spacing=1.0, jitter=J, seed=seed, search=search, outside=outside)

# a first try at the top floor, drawn too small and crossed out (in the gap under the top-floor plan)
m3 = FLOORS[1]
small = cv2.warpAffine(m3, np.float32([[0.27, 0, 0], [0, 0.27, 0]]), (G.W, G.H))
ys2, xs2 = np.nonzero(small)
dx, dy = 1180 - xs2.min(), 1110 - ys2.min()
small = cv2.warpAffine(cv2.warpAffine(m3 & ~unk_w, np.float32([[0.27, 0, 0], [0, 0.27, 0]]), (G.W, G.H)),   # (no east wing on it either; same spot)
                       np.float32([[1, 0, dx], [0, 1, dy]]), (G.W, G.H))
for c in K.contours(small, eps=2, min_area=40)[:14]:
    pen.c.stroke(c, 2.4, INK, amp=1.0, seed=int(c[0][0]))
ys, xs = np.nonzero(small)
x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
r = random.Random(3)
for k in range(9):
    pen.c.stroke([(x0 - 8 + r.uniform(-6, 6), y0 + (y1 - y0) * k / 8), (x1 + 8 + r.uniform(-6, 6), y0 + (y1 - y0) * (k + 0.6) / 8)], 3.2, INK, amp=1.5, seed=k, closed=False)
lay.block((x0 - 10, y0 - 10, x1 + 10, y1 + 10))
lay.place((x1 + 100, (y0 + y1) / 2 + 6), 'no. wrong', 'zeyada', 38, INK, jitter=J, seed=6, search=40)

# headings: his second sheet
tx_, ty_, tw_, th_ = say((560, 165), "Constantine's house", 70, seed=1, search=30)
nx_ = tx_ + tw_ / 2 + 60
pen.n.circle((nx_, ty_ + 4), 32, INK, 2.6, seed=2); S.hand_text(pen, (nx_, ty_ + 6), '2', 'zeyada', 50, INK, J, 2)
lay.block((nx_ - 36, ty_ - 32, nx_ + 36, ty_ + 40))
say((P2.T((205, 10))[0], 235), 'upstairs', 46, seed=4, search=40)
say((1450, 245), 'top floor', 48, seed=5, search=40)

# the sword room: smudged out, a question mark, his guess
s = P3.T((140, 97)); pen.n.text(s, '?', 'zeyada', 96, INK)
lay.block((s[0] - 32, s[1] - 54, s[0] + 32, s[1] + 54))
c1 = say((1880, 262), 'the sword', 42, seed=8, search=30)
c2 = lay.place((c1[0], c1[1] + 46), 'in here?', 'zeyada', 42, INK, jitter=J, seed=11, search=10)
pen.n.arrow((c2[0] - c2[2] / 2 + 10, c2[1] + 26), (s[0] + 20, s[1] - 50), INK, 3, seed=8, bend=-0.25)

# tips pass (2026-12-18): the glyph upstairs that sets off the stone faces, the sign drawn small where it is,
# his warning beside the plan; the quiet grass on the top floor
gl = P2.T((191.0, -82.9)); gl = (gl[0] + 9, gl[1] - 10)            # in the passage, off its wall line
lay.block(T.draw(pen, 'lit_glyph', gl, 16, INK, mode='sketch', seed=41, width=2.0))
gx, gy, gw, gh = lines((gl[0] - 40, gl[1] - 210), ['if a carved sign lights up', 'as you pass, move.', 'the faces behind you spit'], 30, seed=42, search=120)
pen.n.stroke([(gx, gy + gh / 2 + 2), (gl[0] - 6, gl[1] - 18)], 2.0, INK, amp=0.4, seed=47, closed=False)
gr = P3.T((150, 30))
lines((gr[0], gr[1] + 300), ['walk the grass up here.', 'on the tiles they hear', 'you a floor down'], 30, seed=48, search=200)

# guards upstairs: a trap; the camouflaged room in the ceiling (#17): a dashed box overhead where the chests
# are, and what he noticed
tr = P2.T((202, 92)); S.small_cross(pen, tr, INK, 13, seed=4)
lay.callout((tr[0] + 8, tr[1] - 8), 'trap!', (tr[0] + 110, tr[1] - 110), 'zeyada', 44, INK, bend=0.2, jitter=J, seed=26)
cr = P2.T((244, -48))
TG.dashed_box(pen, cr, 34, 26, INK, seed=170)
lay.block((cr[0] - 20, cr[1] - 16, cr[0] + 20, cr[1] + 16))
cx_, cy_, cw_, ch_ = lines((cr[0] + 10, cr[1] + 170), ['the ceiling', 'looks wrong', 'in here'], 30, seed=171, search=150, outside=False)
pen.n.stroke([(cx_, cy_ - ch_ / 2 - 2), (cr[0] + 4, cr[1] + 18)], 2.2, INK, amp=0.4, seed=173, closed=False)
# where he went round and round upstairs: a dotted track with two loops
lc = P2.T((215, 20))
TG.loop_track(pen, lc, 260, 70, INK, seed=5)
lay.block((lc[0] - 270, lc[1] - 80, lc[0] + 270, lc[1] + 120))
say((lc[0] + 40, lc[1] + 190), 'I got lost in here twice', 40, seed=10, search=120)

# the checked hall, sketched in pencil on a scrap of other paper and taped in (shot 65, taken on the top floor);
# his words written on the scrap under the sketch
e = next(q for q in SA.index() if q['n'] == 65)
art = SA.cut_image(SA.cut_drawing(65, 'tunnel_thief', 'twisting checked tunnel', PENCIL), (60, 60, 66), height=200, sides={'b': 0.22, 'l': 0.18}, seed=65, shake=1.0); art = TG.clean(art, 25)
pad = Image.new('RGBA', (320, 268), (0, 0, 0, 0)); pad.alpha_composite(art, (int(170 - art.width / 2), 0))
card = B.print_card(pad, paper_col=(232, 228, 214), border=14, seed=6, edge='torn')
cd_ = K.Canvas(card.size[0], card.size[1])
S.hand_text(type('P', (), {'n': cd_})(), (card.size[0] / 2 + 10, 236), 'the checked hall.', 'zeyada', 28, INK, J, 21)
S.hand_text(type('P', (), {'n': cd_})(), (card.size[0] / 2 + 10, 266), 'it turns you round', 'zeyada', 28, INK, J, 27)
S.hand_text(type('P', (), {'n': cd_})(), (34, 250), '1', 'zeyada', 44, INK, J, 28); cd_.circle((34, 248), 20, INK, 2.4, seed=4)
card.alpha_composite(cd_.layer.resize(card.size, Image.LANCZOS))
card = B.ring_stain(card, c=(card.size[0] * 0.9, card.size[1] * 0.22), r=card.size[1] * 0.36, col=(110, 80, 50), strength=0.5, seed=3)
CX, CY = 1905, 1228
cw, ch = B.place_card(pen, card, (CX, CY), angle=-4)
B.tape(pen, (CX - cw / 2 + 34, CY - ch / 2 + 10), 110, angle=-38, seed=1)
B.tape(pen, (CX + cw / 2 - 30, CY + ch / 2 - 10), 100, angle=-35, seed=2)
lay.block((CX - cw / 2 - 10, CY - ch / 2 - 20, CX + cw / 2 + 10, CY + ch / 2 + 10))
q = SA.sight_mark(pen, P3, e, INK, length=40, spread=24, seed=65)
lay.block((q[0] - 40, q[1] - 10, q[0] + 40, q[1] + 50))
S.hand_text(pen, (q[0] - 62, q[1] + 8), '1', 'zeyada', 48, INK, J, 22); pen.n.circle((q[0] - 62, q[1] + 6), 22, INK, 2.6, seed=3)

lay.place((640, 1290), "I couldn't make the stairs line up with the floors.", 'zeyada', 40, INK, jitter=J, seed=9, search=80)
uy_, ux_ = np.nonzero(unk_w); ucx, ucy = ux_.mean() + 10, uy_.mean() - 40
pen.n.text((ucx, ucy), '?', 'zeyada', 96, INK)
S.hand_text(pen, (ucx - 6, ucy + 88), 'never got', 'zeyada', 34, INK, J, 51)
S.hand_text(pen, (ucx - 6, ucy + 124), 'up this far', 'zeyada', 34, INK, J, 52)
paper = S.sugar(seed=26)
S.finish(pen, paper, [(unk_w, 'unknown:36', 9), (unk, 'scribble', 8)]).save(os.path.join(S.ART, 'out', 'm6b_frag.png')); print('ok')
