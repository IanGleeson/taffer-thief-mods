"""Bafford's cellars drawn by a former servant on a page torn from the household account book.
Neat brown ink, a careful hand, the main stairs with a few treads; secrets as small numbers with a key.
Third pass (2026-12-16): the plan bigger and every cellar named on its floor; small neat drawings of what
is kept where (barrels, the steward's key board, the well, the spiders' pool); two little pen-and-wash
pictures she made in the margin, the steward's room and the misty passage, each with the spot it was
drawn from marked; a teacup ring dried across one of them and the book's fold running through the other.
The counting room she never got into stays faded.
Tips pass (2026-12-18): Remark 5 (the house guards below stairs, its number where they stand) and the groom's
word on the spider added to Remark 3, the Remarks set closer; the casks with the skull drawn in their room.
Lore/doodle pass (2026-12-18): a small loaf and a ladle, with Cook's word on the price of flour, in the bare
paper below the well (the top left and under the Remarks have no room).
Two-pages pass (2026-12-18): this is page B now, found by the well house (the well is the way into the cellars,
and whoever carried her plan meant to take it); page A is the rat-catcher's plan of the street and the drains
(m2_streets.py, sold). Nothing moved: everything on it is in the cellars."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, icons as I, shotart as SA, helpers_a as A, tips_a as T, tips_d as TD
import cv2, numpy as np
M = G.Mission(2)
cel = M.select(rooms=r'^Basement|ActuallyBasement|ConversationTrigger|EnterBasement')
wat = M.select(rooms=r'^Basement|ActuallyBasement|Well Shack', medium=2)
P = G.Panel(cel + wat, (170, 180, 1400, 1330), pad=40)
INK = S.BROWN_INK
WASH = (176, 132, 84)
pen = S.Pen('ink')
mw = P.mask(wat, close=3)
mall = cv2.bitwise_or(P.mask(cel), mw)
pen.walls(mall, seed=2)
pen.water(mw, seed=4)
lay = S.Layout(pen, plan=mall)
def _c(p): q = [P.T(v) for v in p['verts']]; return sum(x for x, _ in q) / len(q), sum(y for _, y in q) / len(q)
hid = [p for p in cel if p['z'] > -47 and 720 < _c(p)[0] < 1030 and 320 < _c(p)[1] < 455]   # never found: the passage above and the stair to it
S.levels(pen, P, 2, [p for p in cel if p not in hid], M, 2, INK, 'delphin', 28, lay=lay, max_labels=2)
unk = cv2.dilate(P.mask(hid), np.ones((9, 9), np.uint8))
def pt(x, y): return P.T((x, y))

# what is kept where, drawn small and neat
def mark(kind, world, size, seed=0, style=None, tint=WASH):
    t = pt(*world)
    if style: I.icon(pen, kind, t, size, INK, style, seed=seed, tint=tint)
    else: A.draw(pen, kind, t, size, INK, seed=seed, mode='neat', width=2.4)
    lay.block((t[0] - size * 1.2, t[1] - size * 1.2, t[0] + size * 1.2, t[1] + size * 1.2)); return t
mark('barrels', (12, 95), 26, 1)
mark('barrels', (60, 66), 24, 2)
kb = mark('keyboard', (-9.5, 27), 15, 3)
mark('spider', (124, -14), 24, 4, 'wash')
mark('well', (101, 64), 22, 5, 'wash')
# tips pass (2026-12-18): the casks with the skull on them, first room in from the crack
ck = pt(2.9, -58); ck = (ck[0] + 12, ck[1] - 8); lay.block(T.draw(pen, 'skull_cask', ck, 32, INK, mode='neat', seed=6, width=2.4))

# her drawings, cut out and set down like an inventory: each thing alone, lettered, the spot it was
# drawn from lettered on the plan (fourth pass: no framed views; the things the Remarks talk about)
def thing(n, key, subject, c, height, cap, letter, sides=None, angle=0, mark=True):
    art = SA.cut_image(SA.cut_drawing(n, key, subject, 'hettie'), INK, height=height, sides=sides, seed=n, keep_tone=True, shake=0.7)
    A.put(pen, art, c, angle=angle)
    lay.block((c[0] - art.width / 2 - 8, c[1] - art.height / 2 - 8, c[0] + art.width / 2 + 8, c[1] + art.height / 2 + 8))
    if mark:
        e = A.entry(n)
        q = SA.sight_mark(pen, P, e, INK, length=40, spread=24, seed=n)
        lay.block((q[0] - 14, q[1] - 14, q[0] + 14, q[1] + 14))
        lay.place((q[0] - 22, q[1] + 24), letter, 'delphin', 30, INK, search=40)
    lay.place_lines((c[0], c[1] + art.height / 2 + 36), [letter + '.  ' + cap[0]] + cap[1:], 'delphin', 27, INK, search=50)
    return art
thing(45, 'table_hettie', "steward's writing table", (1690, 1105), 150, ['His table. The book', 'lies open on it.'], 'A', sides={'b': 0.2})
thing(46, 'keyboard_hettie', 'key board', (1975, 1090), 140, [''], 'B', angle=3, mark=False)
thing(44, 'door_hettie', 'doorway with mist', (330, 1000), 270, ['The passage by the store', 'rooms. Always a mist in it.'], 'C', sides={'b': 0.22})
# the cellars, named on their floors
def name(world, txt, size=34, search=None, **kw):
    return A.label(lay, pen, pt(*world), txt, 'delphin', size, INK, **kw)
A.label(lay, pen, (1085, 700), 'store rooms', 'delphin', 34, INK)
name((25, 95), 'barrel store', 30, angles=(0, 90))
name((2, 33), "the steward's room", 28)
name((120, -28), 'lower cellar', 32)
name((30, -40), 'crates', 30)
name((20, -88), 'the old drain', 30)
T.note(lay, pen, (ck[0] + 30, ck[1] - 22), ['casks marked', 'with a skull'], (ck[0] + 150, ck[1] - 120), 'delphin', 28, INK, stop=14, search=60, spacing=1.1)
w0 = pt(101, 62); lay.callout((w0[0] + 20, w0[1] + 10), 'the well', (w0[0] + 150, w0[1] + 70), 'delphin', 34, INK, bend=0.2, width=3)
s0 = pt(-36, 96); lay.callout((s0[0] + 10, s0[1] - 8), "servants' stair", (s0[0] - 130, s0[1] - 90), 'delphin', 34, INK, bend=-0.2, width=3)

lay.place((700, 130), 'The Cellars under the House', 'delphin', 60, INK, search=20)
pen.n.stroke([(430, 172), (970, 170)], 2.5, INK, amp=0.4, seed=3, closed=False)

def num(world, k, dy=0, aim=False):
    t = pt(*world); t = (t[0], t[1] + dy)
    cx, cy, w, h = lay.place(t, '00', 'marcellus', 30, INK, search=70, draw=False)
    if aim: t = pt(*world)                                # the leader to the spot itself (the middle of her ring)
    if abs(cx - t[0]) + abs(cy - t[1]) > 18:
        pen.n.stroke([(cx, cy), t], 2, INK, amp=0.2, seed=k, closed=False)
    pen.n.d.ellipse([(cx - 22) * 2, (cy - 22) * 2, (cx + 22) * 2, (cy + 22) * 2], fill=(236, 226, 198, 255), outline=INK + (255,), width=5)
    pen.n.text((cx, cy), str(k), 'marcellus', 30, INK)
# the counting room she never found: not drawn, only her dotted guess at where it lies
_c = pt(-24, 24); _r = 13 * P.s * 0.5
pen.n.dots([(_c[0] + _r * math.cos(k * math.pi / 12), _c[1] + _r * 0.85 * math.sin(k * math.pi / 12)) for k in range(24)], spacing=14, r=2.4, col=INK, seed=9)
lay.block((_c[0] - _r, _c[1] - _r, _c[0] + _r, _c[1] + _r))
num((-24, 24), 1, 40, aim=True); num((118, -40), 2); num((132, -24), 3); num((-4, 21), 4)
num((17.6, -13.4), 5)                  # where the two house guards stand talking below stairs

# the remarks
kx = 1660
lay.place((kx + 120, 245), 'Remarks', 'delphin', 46, INK, search=10)
lines = [(1, ["The master's counting room, I think.", "I saw lamplight through a crack but", "never found the door. It must be", "reached from upstairs."]),
         (2, ["Water stands in the lower cellar,", "deep enough to drown in."]),
         (3, ["Something lives down here with too", "many legs. Cook would not come", "down after dark. The groom swears it",
              "jumps clean over your head and", "bites from behind."]),
         (4, ["The steward kept this book on his", "table. He hangs a key on the board", "by the door."]),
         (5, ["In the street the house guard lets", "a body pass. Below stairs they will", "not stop to ask your business."])]
y, LH = 312, 36
for k, ls in lines:
    pen.n.d.ellipse([(kx - 140 - 18) * 2, (y + 4 - 18) * 2, (kx - 140 + 18) * 2, (y + 4 + 18) * 2], outline=INK + (255,), width=4)
    pen.n.text((kx - 140, y + 4), str(k), 'marcellus', 26, INK)
    for i, s in enumerate(ls): pen.n.text((kx - 105, y + i * LH), s, 'delphin', 28, INK, anchor='lm')
    lay.block((kx - 165, y - 25, kx + 420, y + len(ls) * LH))
    y += len(ls) * LH + 22

lay.place((1990, 1285), 'H.', 'delphin', 44, INK, search=40)          # Hettie's mark, in the corner

# lore/doodle pass (2026-12-18): a loaf and a ladle, and what Cook says, in the bare paper below the well
lx_, ly_, lw_, lh_ = lay.place_lines((1150, 1240), ['Cook says flour is dear again', 'since the river went low.'], 'delphin', 26, INK, search=80, align='l')
dc = lay.spot((lx_ - lw_ / 2 - 76, ly_ + 2), 118, 84, search=40)
lay.block(TD.loaf_ladle(pen, dc, 56, INK, seed=71, w=2.4))

paper = S.ledger(seed=5)
img = S.finish(pen, paper, [(unk, 'unknown:40', 4)])
img = A.thumb(img, (430, 1110), col=(0.42, 0.3, 0.18), alpha=0.3, seed=5, size=30, angle=-20)   # a greasy thumb from the kitchen
img = A.ring_stain(img, (1750, 1085), 80, seed=3, alpha=0.55, gap=(2.2, 3.0))     # her cup, set down on the page
img.save(os.path.join(S.ART, 'out', 'm2b_frag.png')); print('ok')
