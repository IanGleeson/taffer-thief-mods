"""the Water Tower (Mage Towers), page B (found in the gardens), new in the two-pages pass (2026-12-18): the
garden page's Water Tower section (m16_mage.py) made a full page by someone who works inside it. The keeper
of the cisterns, a hired man who keeps the tower's water standing where the mages want it, set it out for
his own book on a stout sheet rubbed with oil against the wet: the tower cut through from the hall to the
roof at one scale, from the level's own cells (the hall ankle-deep, the stair up to the tank door, forty
feet of water in the tank, the island and its fountains, the walk round the top), the walls drawn as a
mason draws them (stone courses, not an architect's hatching), the water in blue with ripples, each floor
numbered (the hall, the stair, the tank, the island, the walk, the leads) with its height above the flags, and his notes beside each floor in
a plain hand (Architect's Daughter), the title in printed capitals. HERE_EXTRA moved here with it: each
numbered floor of the section is a 'you are here' piece for the tower's rooms between those heights."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, helpers_b as B, tips_h as TH, inkmap as K
import cv2, numpy as np

M = G.Mission(16)
INK, BLUE = (30, 36, 52), (46, 82, 150)
F, FC = 'arch', 'caps'
pen = S.Pen2('neat', col=INK, width=2.4)

# ---- the section, cut through the middle of the tower (the plane y = 128), from the level's cells
LO, HI, ZLO, ZHI = 78, 178, -52, 64
SR = (210, 250, 1110, 1290)
air, wat, T, sc = B.section_masks(B.section_air(16, 'y', 128, LO, HI, ZLO, ZHI), SR, LO, HI, ZLO, ZHI)
def Y(z): return T(0, z)[1]
def X(u): return T(u, 0)[0]
X0, X1 = X(93), X(174)                                   # the tower's outer faces (inside, the rooms run 95..172)
TOP = 44                                                 # the leads
tower = np.zeros((G.H, G.W), np.uint8); cv2.rectangle(tower, (int(X0), int(Y(TOP))), (int(X1), int(Y(-51))), 255, -1)
air = cv2.bitwise_and(air, tower); wat = cv2.bitwise_and(wat, tower)
solid = cv2.subtract(tower, air)
TH.coursing(pen, solid, INK, course=max(8, int(sc * 1.4)), joint=int(sc * 3.6), seed=3)
TH.ripples(pen, wat, BLUE, seed=5)
for c in K.contours(air, eps=1.4, min_area=40):
    pen.c.stroke(c, 2.6, INK, amp=0.3, seed=7)
pen.c.stroke([(X0, Y(-51)), (X0, Y(TOP + 4)), (X1, Y(TOP + 4)), (X1, Y(-51))], 3.6, INK, amp=0.3, seed=8, closed=False)
pen.c.stroke([(X0 + 2, Y(TOP)), (X1 - 2, Y(TOP))], 2.4, INK, amp=0.3, seed=9, closed=False)        # the leads, the parapet round them
for k, u in enumerate(np.arange(96, 172, 6.0)):                                                       # its coping, in blocks
    pen.c.stroke([(X(u), Y(TOP + 4)), (X(u), Y(TOP + 5.5)), (X(u + 4), Y(TOP + 5.5)), (X(u + 4), Y(TOP + 4))], 2.0, INK, amp=0.2, seed=20 + k, closed=False)
# the walk round the outside of the top: planks on brackets out from the face, a rail, on to the bridges
WY = Y(33)
pen.c.stroke([(X(84), WY), (X0, WY)], 3.2, INK, amp=0.3, seed=11, closed=False)
pen.c.stroke([(X(84), Y(36.5)), (X0, Y(36.5))], 2.0, INK, amp=0.3, seed=12, closed=False)
for u in (84.5, 88.5):
    pen.c.stroke([(X(u), WY), (X(u), Y(36.5))], 1.8, INK, amp=0.2, seed=int(u), closed=False)
pen.c.stroke([(X(85), WY), (X0, Y(30))], 2.0, INK, amp=0.2, seed=13, closed=False)                   # the bracket
pen.n.arrow((X(88), Y(40)), (X(81), Y(40)), INK, 2.0, seed=14, bend=0)
tw_ = S.text_size('to the bridges', F, 18)[0]
pen.n.text((X(81) - tw_ / 2 - 10, Y(40)), 'to the bridges', F, 18, INK)
# the ground outside, at the gardens' level, with the lawn's grass
GL = Y(-48)
for xa, xb in ((150, X0), (X1, 1150)):
    pen.c.stroke([(xa, GL), (xb, GL)], 2.6, INK, amp=0.4, seed=int(xa), closed=False)
    for x in np.arange(xa + 8, xb - 4, 17):
        pen.c.stroke([(x, GL), (x - 3, GL - 9)], 1.4, INK, amp=0.2, seed=int(x), closed=False)
lay = S.Layout(pen, plan=cv2.bitwise_or(tower, air))
lay.block((SR[0] - 40, Y(TOP + 8) - 10, SR[2] + 30, GL + 20))
lay.block((X(80) - 190, Y(42) - 20, X0, Y(30)))

# ---- what stands in it: the door from the gardens, the tank door, the fountains on the island
def door(u, z, h=8.0, w=3.2):
    x, y = X(u), Y(z)
    pen.n.d.rectangle([(x - w * sc / 2) * 2, (y - h * sc) * 2, (x + w * sc / 2) * 2, y * 2], outline=INK + (255,), width=4)
    pen.n.d.arc([(x - w * sc / 2) * 2, (y - h * sc - w * sc / 2) * 2, (x + w * sc / 2) * 2, (y - h * sc + w * sc / 2) * 2], 180, 360, fill=INK + (255,), width=4)
door(97.5, -48)
door(147, -26)
for u in (128.0, 140.0):                                     # the two fountains, side by side on the island
    x, y = X(u), Y(17.6)
    pen.n.stroke([(x - 7, y), (x - 4, y - 14), (x + 4, y - 14), (x + 7, y)], 2.2, INK, amp=0.2, seed=int(u), closed=False)
    for k in (-1, 0, 1):
        pen.n.stroke([(x, y - 14), (x + k * 9, y - 30), (x + k * 15, y - 20)], 1.6, BLUE, amp=0.3, seed=int(u) + k, closed=False)

# ---- the floors, numbered (the hall, the stair, the tank, the island, the walk, the leads), each with its height
# above the hall's flags; each band of the section is a 'you are here' piece for the tower's rooms in it
levels = [-48, -25, -15, 17, 33, 44, 62]
RX = X1 + 26
for i, z in enumerate(levels[:-1]):
    y = Y(z); yt = Y(levels[i + 1])
    pen.n.stroke([(X1 + 6, y), (RX + 22, y)], 1.8, INK, amp=0.2, seed=i, closed=False)
    if i: pen.n.text((RX + 70, y - 2), '%d ft' % (z + 48), F, 20, INK)
    pen.n.text((RX + 8, (y + yt) / 2 + (6 if i == 5 else 0)), str(i + 1), FC, 34, INK)
HERE_EXTRA = [dict(rect=(int(X0), int(Y(levels[i + 1])), int(X1), int(Y(levels[i]))), rooms=r'Water Tower', z=(levels[i] - 1, levels[i + 1] - 1))
              for i in range(len(levels) - 1)]
lay.block((X1, Y(64), RX + 120, GL + 10))

# ---- his notes, each beside its floor, with a line to it
NXL = 1330
def note(i, lines, dy=0):
    yb = (Y(levels[i]) + Y(levels[i + 1])) / 2
    w = max(S.text_size(l, F, 22)[0] for l in lines)
    x, y2, w, h = lay.place_lines((NXL + w / 2, yb + dy), lines, F, 22, INK, spacing=1.12, jitter=0.3, seed=40 + i, search=50, align='l')
    pen.n.stroke([(x - w / 2 - 12, y2), (RX + 132, yb)], 1.4, INK, amp=0.2, seed=50 + i, closed=False)
    lay.block((RX + 120, min(y2, yb) - 6, x - w / 2, max(y2, yb) + 6))
note(5, ['6  The leads, inside the parapet. Nothing', 'up there but the weather.'], dy=-30)
note(4, ['5  The walk round the outside of the top,', 'out to the bridges to the middle tower.', "One of the mages' guards stands on it."], dy=10)
note(3, ['4  The island and the fountains, in the air', 'over the tank. The masters keep something', "of the Earth tower's on the fountain.", 'It is not mine to touch and I never have.'])
note(2, ['3  The tank. Forty feet of water and no air', 'in it until you come up beside the island.', 'Fill your chest before you go in.'])
note(1, ['2  The stair up the far wall to the tank door.'], dy=-6)
note(0, ['1  The hall under the tank. Water over the', 'flags to the ankle, winter and summer.', 'The door from the gardens is on this side.'], dy=-20)

# ---- title, his name, the scale
lay.place((640, 150), 'THE WATER TOWER', FC, 54, INK, search=10)
lay.place((640, 206), 'cut through the middle, floor by floor', F, 26, INK, search=10)
lay.place((1700, 175), 'for the cistern book.', F, 24, INK, search=10)
lay.place((1700, 212), 'J. Weller, keeper of the cisterns', F, 24, INK, search=10)
pen.n.text((260, Y(-48) + 30), 'the gardens', F, 22, INK)
pen.n.arrow((236, Y(-44)), (X0 - 6, Y(-44)), INK, 2.2, seed=61, bend=0)
lay.block((150, Y(-44) - 20, X0, Y(-48) + 50))
SX0, SY0 = 1720, 1262
for k in range(4):                                       # twenty feet, in fives
    x0_ = SX0 + k * 5 * sc
    if k % 2 == 0: pen.n.d.rectangle([x0_ * 2, (SY0 - 4) * 2, (x0_ + 5 * sc) * 2, (SY0 + 4) * 2], fill=INK + (255,))
    else: pen.n.d.rectangle([x0_ * 2, (SY0 - 4) * 2, (x0_ + 5 * sc) * 2, (SY0 + 4) * 2], outline=INK + (255,), width=3)
for k in (0, 10, 20): pen.n.text((SX0 + k * sc, SY0 + 26), str(k) + (' ft' if k == 20 else ''), F, 20, INK)
lay.block((SX0 - 30, SY0 - 20, SX0 + 20 * sc + 50, SY0 + 45))
# a line of his own, under his name
lay.place_lines((1700, 290), ['The pumps want greasing at every new moon.'], F, 22, INK, spacing=1.12, jitter=0.3, seed=70, search=30)

paper = TH.oiled(seed=61)
S.finish(pen, paper, []).save(os.path.join(S.ART, 'out', 'm16b_frag.png')); print('ok')
