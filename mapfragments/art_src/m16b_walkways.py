"""the bridges and the middle tower (Mage Towers), page B (found in the gardens). The keeper of the cisterns,
a hired man who keeps the towers' water standing where the mages want it, set out his rounds for his own book on
a stout sheet rubbed with oil against the wet. Neat ink, a plain hand (Architect's Daughter), titles in printed
capitals.
Two-pages pass (2026-12-18): the garden page's Water Tower section (m16_mage.py) made a full page by him: the
tower cut through from the hall to the roof at one scale, from the level's own cells (the hall ankle-deep, the
stair up to the tank door, forty feet of water in the tank, the island and its fountains, the walk round the
top), the walls drawn as a mason draws them (stone courses), the water in blue with ripples, each floor
numbered (the hall, the stair, the tank, the island, the walk, the leads) with its height above the flags, and
his note for each floor. HERE_EXTRA moved here with it: each numbered floor of the section is a 'you are here'
piece for the tower's rooms between those heights.
Coverage pass (2026-12-19, user: the page covered little; m16b_water.py renamed): the page is his rounds now.
The bridges (Tower Walkways) in plan, from the level, the four of them from the towers' walks in to the ring round
the middle tower, with the doors halfway across each and the mages' bowmen where they stand on the ring; the
middle tower's own stair block he may only cross to go down to the keep: left out, a smudge and a '?'. Beside
the plan, both towers cut through at one scale with the walk and the ring at one height: the middle tower as far
as he knows it (the stair up from the keep's attic and the ring), its outside drawn but the masters' stair, their
room at the top and its roof left blank ('unknown'); the Water Tower's section as before, smaller, its floor
notes listed under the two. HERE_EXTRA: the Water Tower's six bands, and the middle tower's lower stair, upper
stair, top room and roof as pieces of its section (the top three inside the part left out)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, helpers_b as B, tips_h as TH, tips_i as TI, icons as I, inkmap as K
import cv2, numpy as np

M = G.Mission(16)
INK, BLUE = (30, 36, 52), (46, 82, 150)
F, FC = 'arch', 'caps'
pen = S.Pen2('neat', col=INK, width=2.4)

# ================================================================ the bridges, in plan
walk = M.select(rooms=r'^Tower Walkways', z=(30, 47))
P = G.Panel(walk, (150, 150, 1290, 1300), pad=30, world=(-112, 112, -112, 112))
mwalk = P.mask(walk, close=5)
pen.walls(mwalk, seed=3)
# the middle tower's stair block in the ring: he crosses it to go down to the keep and no further (left out)
blk = np.zeros((G.H, G.W), np.uint8)
cv2.fillPoly(blk, [np.array([P.T(w) for w in [(-13, -13), (-13, 13), (13, 13), (13, -13)]], np.int32)], 255)
# the doors halfway across each bridge: a wall across with a door in it
def doorway(world, d, hw=9.5, gap=2.4):
    c = np.array(P.T(world)); a = np.array(P.T((world[0] + d[1], world[1] - d[0]))) - c; a /= np.linalg.norm(a)
    for s_ in (1, -1):
        pen.c.stroke([tuple(c + a * s_ * gap * P.s), tuple(c + a * s_ * hw * P.s)], 3.0, INK, amp=0.2, seed=int(c[0]) + s_, closed=False)
    q = np.array(P.T((world[0] + d[0] * 3.4, world[1] + d[1] * 3.4))) - c
    pen.c.stroke([tuple(c + a * gap * P.s), tuple(c + a * gap * P.s + q)], 1.8, INK, amp=0.1, seed=int(c[1]), closed=False)
DOORS = [((sx * 54, sy * 54), (sx / math.sqrt(2), sy / math.sqrt(2))) for sx in (-1, 1) for sy in (-1, 1)]
for w, d in DOORS: doorway(w, d)
lay = S.Layout(pen, plan=mwalk)
lay.block(tuple(cv2.boundingRect(blk)[i] + (cv2.boundingRect(blk)[i - 2] if i >= 2 else 0) for i in range(4)))
# where the bowmen stand on the ring, one at each corner
for o in M.objects(r'MageBowMan'):
    if 30 < o[2] < 45 and abs(o[0]) < 30 and abs(o[1]) < 30:
        t = P.T(o); I.icon(pen, 'guard', t, 11, INK, 'symbol', seed=int(o[0] * 7)); lay.block((t[0] - 16, t[1] - 16, t[0] + 16, t[1] + 16))
cx0, cy0 = P.T((0, 0))
dA, dB = P.T((18, -7.5)), P.T((18, -2.5))
pen.n.stroke([dA, dB], 5.0, INK, amp=0.1, seed=77, closed=False, taper=False)          # the door from the ring into it
S.rough_text(pen, (cx0, cy0 + 6), '?', size=60, col=INK, seed=5, font=F)
# the tower at each end of its bridge, named
for (wx, wy), nm, off in (((-104, -104), 'to the Fire tower', (60, -40)), ((-104, 104), 'to the Air tower', (-60, -40)),
                          ((104, -104), 'to the Earth tower', (60, 40)), ((104, 104), 'to the Water Tower', (-60, 40))):
    t = P.T((wx, wy)); lay.place((t[0] + off[0] * 1.6, t[1] + off[1]), nm, F, 24, INK, search=60, outside=True)

# ================================================================ both towers cut through, at one scale
SC = 3.05
ZLO, ZHI = -52, 114
TOPY = 236
def Y(z): return TOPY + (ZHI - z) * SC
# ---- the middle tower (plane y = 0), from its rooms' floors and heads; the part above the ring he has not seen
CL, CH_ = -46, 46
CX0 = 1338
def XC(u): return CX0 + (u - CL) * SC
def box(m, u0, u1, z0, z1):
    cv2.rectangle(m, (int(XC(u0)), int(Y(z1))), (int(XC(u1)), int(Y(z0))), 255, -1)
c_air = np.zeros((G.H, G.W), np.uint8)            # from the rooms' floors and heads where the plane cuts them
box(c_air, -13.5, 13.5, -0.8, 33); box(c_air, -14, 14, 33, 47); box(c_air, -31, -20, 33, 47); box(c_air, 20, 31, 33, 47)
box(c_air, -14, 14, 47, 76); box(c_air, -41, 41, 78, 92); box(c_air, -16, 28, 92, 104)
c_out = np.zeros_like(c_air)                              # its outside, as he sees it from the bridges
box(c_out, -16.5, 16.5, -2, 78); box(c_out, -32.5, 32.5, 32, 50.5); box(c_out, -43, 43, 75, 106)
cv2.fillPoly(c_out, [np.array([(XC(-43), Y(75)), (XC(-16.5), Y(68)), (XC(16.5), Y(68)), (XC(43), Y(75))], np.int32)], 255)   # the corbels under the top room
c_air = cv2.bitwise_and(c_air, cv2.erode(c_out, np.ones((5, 5), np.uint8)))
c_solid = cv2.subtract(c_out, c_air)
# the part he has not seen: inside the stair block above the ring's floor, and all of the top
c_unk = np.zeros_like(c_air)
box(c_unk, -15, 15, 35, 75); box(c_unk, -41, 41, 76, 104)
TH.coursing(pen, cv2.subtract(c_solid, cv2.dilate(c_unk, np.ones((9, 9), np.uint8))), INK, course=max(7, int(SC * 1.4)), joint=int(SC * 3.6), seed=21)
for c in K.contours(cv2.subtract(c_air, c_unk), eps=1.4, min_area=30):
    pen.c.stroke(c, 2.2, INK, amp=0.3, seed=23)
for c in K.contours(c_out, eps=1.4, min_area=30):       # the outline in the writing layer: it stays when the inside is left out
    pen.n.stroke(c, 3.0, INK, amp=0.3, seed=24)
pen.n.stroke([(XC(-44), Y(106)), (XC(44), Y(106))], 2.0, INK, amp=0.2, seed=25, closed=False)
for k, u in enumerate(np.arange(-42, 42, 6.0)):        # the parapet's blocks along the top
    pen.n.stroke([(XC(u), Y(106)), (XC(u), Y(108)), (XC(u + 4), Y(108)), (XC(u + 4), Y(106))], 1.8, INK, amp=0.15, seed=30 + k, closed=False)
# the stair up from the keep's attic, flight by flight, and the keep's roof it comes up through
for k, (za, zb) in enumerate(((0, 6), (6, 12), (12, 18), (18, 24), (24, 33))):
    ua, ub = (-12, 12) if k % 2 == 0 else (12, -12)
    pen.c.stroke([(XC(ua), Y(za)), (XC(ub), Y(zb))], 1.8, INK, amp=0.2, seed=40 + k, closed=False)
KR = Y(-2)
for xa, xb in ((XC(CL) - 6, XC(-16.5)), (XC(16.5), XC(CH_) + 6)):
    pen.c.stroke([(xa, KR), (xb, KR)], 2.6, INK, amp=0.3, seed=int(xa), closed=False)
    for x in np.arange(xa + 6, xb - 4, 12):
        pen.c.stroke([(x, KR), (x + 7, KR + 7)], 1.2, INK, amp=0.1, seed=int(x), closed=False)
# ---- the Water Tower (plane y = 128), from the level's cells, as on his first sheet
LO, HI = 82, 176
WX0 = 1660
SR = (WX0, int(Y(ZHI)), WX0 + (HI - LO) * SC, int(Y(ZLO)))
air, wat, T, sc = B.section_masks(B.section_air(16, 'y', 128, LO, HI, ZLO, 64), SR, LO, HI, ZLO, ZHI, scale=SC)
def X(u): return T(u, 0)[0]
X0, X1 = X(93), X(174)
TOP = 44
tower = np.zeros((G.H, G.W), np.uint8); cv2.rectangle(tower, (int(X0), int(Y(TOP))), (int(X1), int(Y(-51))), 255, -1)
air = cv2.bitwise_and(air, tower); wat = cv2.bitwise_and(wat, tower)
solid = cv2.subtract(tower, air)
TH.coursing(pen, solid, INK, course=max(7, int(sc * 1.4)), joint=int(sc * 3.6), seed=3)
TH.ripples(pen, wat, BLUE, spacing=14, step=30, seed=5, width=1.3)
for c in K.contours(air, eps=1.4, min_area=30):
    pen.c.stroke(c, 2.2, INK, amp=0.3, seed=7)
pen.c.stroke([(X0, Y(-51)), (X0, Y(TOP + 4)), (X1, Y(TOP + 4)), (X1, Y(-51))], 3.0, INK, amp=0.3, seed=8, closed=False)
pen.c.stroke([(X0 + 2, Y(TOP)), (X1 - 2, Y(TOP))], 2.0, INK, amp=0.3, seed=9, closed=False)        # the leads, the parapet round them
for k, u in enumerate(np.arange(96, 172, 6.0)):                                                       # its coping, in blocks
    pen.c.stroke([(X(u), Y(TOP + 4)), (X(u), Y(TOP + 5.5)), (X(u + 4), Y(TOP + 5.5)), (X(u + 4), Y(TOP + 4))], 1.6, INK, amp=0.2, seed=20 + k, closed=False)
# the walk round the outside of the top: planks on brackets out from the face, a rail
WY = Y(33)
pen.c.stroke([(X(84), WY), (X0, WY)], 2.6, INK, amp=0.3, seed=11, closed=False)
pen.c.stroke([(X(84), Y(36.5)), (X0, Y(36.5))], 1.6, INK, amp=0.3, seed=12, closed=False)
for u in (84.5, 88.5):
    pen.c.stroke([(X(u), WY), (X(u), Y(36.5))], 1.5, INK, amp=0.2, seed=int(u), closed=False)
pen.c.stroke([(X(85), WY), (X0, Y(30))], 1.6, INK, amp=0.2, seed=13, closed=False)                   # the bracket
# the bridge from the walk to the ring, broken off (it runs a hundred feet, slantwise)
RX_ = XC(32.5)
for yy in (Y(33), Y(36.5)):
    pen.c.stroke([(RX_, yy), (RX_ + 32, yy)], 1.8, INK, amp=0.2, seed=int(yy), closed=False)
    pen.c.stroke([(X(84) - 32, yy), (X(84), yy)], 1.8, INK, amp=0.2, seed=int(yy) + 1, closed=False)
for xb in (RX_ + 32, X(84) - 32):                         # break marks
    pen.c.stroke([(xb - 4, Y(31.5)), (xb + 4, Y(38))], 1.6, INK, amp=0.1, seed=int(xb), closed=False)
bx_ = (RX_ + X(84)) / 2
pen.n.text((bx_, Y(41.5)), 'bridge', F, 17, INK)
# the ground outside, at the gardens' level, with the lawn's grass
GL = Y(-48)
for xa, xb in ((X0 - 70, X0), (X1, min(2058, X1 + 40))):
    pen.c.stroke([(xa, GL), (xb, GL)], 2.2, INK, amp=0.4, seed=int(xa), closed=False)
    for x in np.arange(xa + 6, xb - 3, 12):
        pen.c.stroke([(x, GL), (x - 2, GL - 6)], 1.2, INK, amp=0.2, seed=int(x), closed=False)
def door(u, z, h=8.0, w=3.2):
    x, y = X(u), Y(z)
    pen.n.d.rectangle([(x - w * sc / 2) * 2, (y - h * sc) * 2, (x + w * sc / 2) * 2, y * 2], outline=INK + (255,), width=3)
    pen.n.d.arc([(x - w * sc / 2) * 2, (y - h * sc - w * sc / 2) * 2, (x + w * sc / 2) * 2, (y - h * sc + w * sc / 2) * 2], 180, 360, fill=INK + (255,), width=3)
door(97.5, -48)
door(147, -26)
for u in (128.0, 140.0):                                     # the two fountains, side by side on the island
    x, y = X(u), Y(17.6)
    pen.n.stroke([(x - 4, y), (x - 2.5, y - 8), (x + 2.5, y - 8), (x + 4, y)], 1.6, INK, amp=0.2, seed=int(u), closed=False)
    for k in (-1, 0, 1):
        pen.n.stroke([(x, y - 8), (x + k * 5, y - 17), (x + k * 8, y - 11)], 1.2, BLUE, amp=0.3, seed=int(u) + k, closed=False)
# the floors, numbered (the hall, the stair, the tank, the island, the walk, the leads), each with its height
# above the hall's flags; each band of the section is a 'you are here' piece for the tower's rooms in it
levels = [-48, -25, -15, 17, 33, 44, 62]
NX = X1 + 12
for i, z in enumerate(levels[:-1]):
    y = Y(z); yt = Y(levels[i + 1])
    pen.n.stroke([(X1 + 3, y), (NX + 12, y)], 1.4, INK, amp=0.2, seed=i, closed=False)
    if i: pen.n.text((NX + 58, y - 1), '%d ft' % (z + 48), F, 17, INK)
    pen.n.text((NX + 8, (y + yt) / 2 + (4 if i == 5 else 0)), str(i + 1), FC, 24, INK)
HERE_EXTRA = [dict(rect=(int(X0), int(Y(levels[i + 1])), int(X1), int(Y(levels[i]))), rooms=r'Water Tower', z=(levels[i] - 1, levels[i + 1] - 1))
              for i in range(len(levels) - 1)]
# the middle tower's pieces: the stair from the keep, and the three he has not seen (inside the part left out)
def crect(u0, u1, z0, z1): return (int(XC(u0)), int(Y(z1)), int(XC(u1)), int(Y(z0)))
HERE_EXTRA += [dict(rect=crect(-16, 16, -2, 33), rooms=r'^lower central tower', z=(-2, 32.5)),
               dict(rect=crect(-15, 15, 46, 76), rooms=r'^Upper Central Tower', z=(45, 79)),
               dict(rect=crect(-41, 41, 77, 93), rooms=r'^Talisman Chamber', z=(77, 93)),
               dict(rect=crect(-41, 41, 93, 106), rooms=r'^Central Tower \|', z=(98, 108))]
# the middle tower's heights, on its left, on the same flags as the Water Tower's
for z, s_ in ((-2, '46 ft'), (33, '81 ft')):
    pen.n.stroke([(XC(CL) - 4, Y(z)), (XC(-16.5) - 2 if z < 30 else XC(-32.5) - 2, Y(z))], 1.4, INK, amp=0.2, seed=int(z) + 90, closed=False)
cx_ = XC(0)
S.rough_text(pen, (cx_, Y(90)), '?', size=56, col=INK, seed=9, font=F)
S.rough_text(pen, (cx_, Y(56)), '?', size=40, col=INK, seed=10, font=F)

lay2 = lay                                     # one layout for the whole sheet: block the sections
lay.block((XC(CL) - 8, Y(110), XC(CH_) + 8, Y(-6)))
lay.block((X0 - 75, Y(50), NX + 100, GL + 8))
lay.block((RX_, Y(40), X(84), Y(29)))

# ---- the titles over the two, the heights' words, what they are
lay.place((cx_, Y(-2) + 40), 'THE MIDDLE TOWER', FC, 26, INK, search=10)
lay.place((cx_, Y(-2) + 74), 'as far as I may go', F, 20, INK, search=10)
lay.place(((X0 + X1) / 2, Y(TOP + 8) - 84), 'THE WATER TOWER', FC, 30, INK, search=10)
lay.place(((X0 + X1) / 2, Y(TOP + 8) - 50), 'cut through, floor by floor', F, 20, INK, search=10)
lay.place((XC(CL) + 6, Y(-2) - 14), '46 ft', F, 17, INK, search=6)
lay.place((XC(CL) + 6, Y(33) - 14), '81 ft', F, 17, INK, search=6)
pen.n.text((X0 - 40, GL + 22), 'the gardens', F, 17, INK)
lay.block((X0 - 90, GL + 8, X0 + 10, GL + 36))
SX0, SY0 = XC(CL) + 30, Y(-2) + 116
for k in range(4):                                       # twenty feet, in fives
    x0_ = SX0 + k * 5 * SC
    if k % 2 == 0: pen.n.d.rectangle([x0_ * 2, (SY0 - 3) * 2, (x0_ + 5 * SC) * 2, (SY0 + 3) * 2], fill=INK + (255,))
    else: pen.n.d.rectangle([x0_ * 2, (SY0 - 3) * 2, (x0_ + 5 * SC) * 2, (SY0 + 3) * 2], outline=INK + (255,), width=2)
for k in (0, 20): pen.n.text((SX0 + k * SC + (8 if k else 0), SY0 + 20), str(k) + (' ft' if k == 20 else ''), F, 16, INK)
lay.block((SX0 - 20, SY0 - 14, SX0 + 20 * SC + 40, SY0 + 34))

# ---- his notes for the Water Tower's floors, listed under the two sections
NL = ['1  The hall under the tank. Water over the flags to the ankle, winter and summer. The door from the gardens is on this side.',
      '2  The stair up the far wall to the tank door.',
      '3  The tank. Forty feet of water and no air in it until you come up beside the island. Fill your chest before you go in.',
      "4  The island and the fountains, in the air over the tank. The masters keep something of the Earth tower's on the fountain. It is not mine to touch and I never have.",
      "5  The walk round the outside of the top, out to the bridges to the middle tower. One of the mages' guards stands on it.",
      '6  The leads, inside the parapet. Nothing up there but the weather.']
def wrap(s, w, size):
    out, cur = [], ''
    for word in s.split():
        t = (cur + ' ' + word).strip()
        if S.text_size(t, F, size)[0] > w and cur: out.append(cur); cur = word
        else: cur = t
    return out + [cur]
ny = Y(-52) + 38
for i, s_ in enumerate(NL):
    for j, ln in enumerate(wrap(s_, 700, 20)):
        pen.n.text((1340, ny + 7), ln, F, 20, INK, anchor='ls'); ny += 29
    ny += 7
lay.block((1330, Y(-52) + 20, 2060, ny))
lay.place_lines((XC(0), 206), ['both at one scale, heights', 'from the Water Tower flags'], F, 17, INK, spacing=1.1, search=10)

# ================================================================ the title, his name, his notes on the rounds
lay.place((720, 186), 'THE BRIDGES', FC, 50, INK, search=10)
lay.place((720, 236), 'my round from the Water Tower to the middle tower', F, 22, INK, search=10)
lay.place((720, 290), 'for the cistern book.', F, 22, INK, search=10)
lay.place((720, 322), 'J. Weller, keeper of the cisterns', F, 22, INK, search=10)
def note(at, lines, size=22, search=60):
    return lay.place_lines(at, lines, F, size, INK, spacing=1.12, jitter=0.3, seed=int(at[0]), search=search, align='l')
def lead(box_, t, stop=14):
    x, y, w, h = box_
    ex = min(max(t[0], x - w / 2 - 6), x + w / 2 + 6); ey = min(max(t[1], y - h / 2 - 4), y + h / 2 + 4)
    L = math.hypot(ex - t[0], ey - t[1]); k = stop / max(L, 1)
    pen.n.stroke([(ex, ey), (t[0] + (ex - t[0]) * k, t[1] + (ey - t[1]) * k)], 1.4, INK, amp=0.15, seed=int(ex), closed=False)
b1 = note((330, 600), ["A bowman at each corner of", "the ring. From there they", "see down the bridges."])
lead(b1, P.T((-20, -19)), stop=22)
b2 = note((300, 870), ["A door halfway", "over every bridge,", "a torch by it."])
b3 = note((1150, 615), ["In at this door is", "the stair down to the", "keep, my way up, and", "the masters' stair,", "which is not."], search=30)
lead(b3, P.T((18, -5)), stop=8)
bt = note((1840, 250), ["The room at the top is", "the masters'. There is a", "light in it most nights."], search=20)
lead(bt, (XC(41) + 10, Y(92)), stop=6)
note((720, 380), ['The pumps want greasing', 'at every new moon.'], size=21, search=30)
nx_, ny_ = lay.spot((1000, 1160), 90, 100, search=80, outside=True)
TI.north(pen, lay, nx_, ny_, INK, angle=0)
sx_, sy_ = lay.spot((440, 1170), 25 * P.s + 50, 70, search=80, outside=True)
for k in range(5):                                       # fifty feet, in tens
    x0_ = sx_ - 25 * P.s + k * 10 * P.s
    if k % 2 == 0: pen.n.d.rectangle([x0_ * 2, (sy_ - 4) * 2, (x0_ + 10 * P.s) * 2, (sy_ + 4) * 2], fill=INK + (255,))
    else: pen.n.d.rectangle([x0_ * 2, (sy_ - 4) * 2, (x0_ + 10 * P.s) * 2, (sy_ + 4) * 2], outline=INK + (255,), width=3)
for k in (0, 25, 50): pen.n.text((sx_ - 25 * P.s + k * P.s, sy_ + 24), str(k) + (' ft' if k == 50 else ''), F, 19, INK)
lay.block((sx_ - 25 * P.s - 20, sy_ - 16, sx_ + 25 * P.s + 40, sy_ + 40))

paper = TH.oiled(seed=61)
S.finish(pen, paper, [(blk, 'unknown:12', 11), (c_unk, 'unknown:26', 12)]).save(os.path.join(S.ART, 'out', 'm16b_frag.png')); print('ok')
