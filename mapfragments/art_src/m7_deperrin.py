"""De Perrin Street (Haunted Cathedral), page A, sold: the City Census Bureau's printed plan of the west end of the
Fourth Ward, sheet 14: De Perrin St. and Rubin St. with the houses, inside and out, which the mission's own street
map leaves out. A trimmed sheet of white printing paper with a pressed plate mark, crisp printed walls, the houses
hatched, the canal in engraved wave lines, printed street names, house numbers, title cartouche, legend, scale and
north point, and the Bureau's filing stamp (the plate style lives in styles/tips_g.py, shared with sheet 15). A
thief has carried it folded in four and written his warnings over it in red and brown: the trapped door, the dead
on Rubin St. and what he knows of them, a glint in the leaves, the fortune-teller's sign, the light boxes. His charcoal of the house with the
columns is drawn straight onto the sheet, cut out by its roofline. The flooded run under the pub stays off the
plan (treasure note 7c); nothing marks the torc house (7a) or the Watchman's Grave (7b).
Two-pages pass (2026-12-18): the sheet split at Rubin St. The canal side east of it, toward the market, is sheet 15
(page B, m7b_canal.py, found on De Perrin St.); the Bureau's plate of the cathedral front and the barber's pole went
to it, as the cathedral and the barber's lie that way. The page about the dead stays here by the dead on Rubin St.
Hidden-areas pass (2026-12-19): houses 2 and 4, which the clerk never got into, are printed as their outer walls only
(no rooms, hatching or upper floors) with the Bureau's NOT SURVEYED; they keep their numbers (styles/tips_m.py)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, shotart as SA, tips_m as TM, bestiary as BE, tips_b as T, tips_g as TG
import helpers_d as D
import inkmap as K
import cv2, numpy as np

W, H = G.W, G.H
M = G.Mission(7)
WORLD = (36, 302, -606, -366)
ground, upper = TG.census_floors(M, r'MagicArea|TorcResidence', WORLD)
water = M.select(rooms=r'SewerCanal', z=(-75.5, -60), medium=2, bbox=(78, 126, -480, -366))
P = G.Panel(ground, (780, 90, 2150, 1360), pad=20, world=WORLD)
m_out = P.mask([p for p in ground if p['out']])
m_in = cv2.morphologyEx(P.mask([p for p in ground if not p['out']]), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
m_up = P.mask(upper)
m_wat = P.mask(water, close=9)
# hidden-areas pass (2026-12-19): houses the clerk never got into: their outer walls only, no rooms, no hatching,
# no upper floors, and the Bureau's NOT SURVEYED in them (they keep their numbers)
HID = TM.census_houses(P, m_in, [(93, -488), (138, -450)])
m_in_s, m_up = cv2.subtract(m_in, HID), cv2.subtract(m_up, cv2.dilate(HID, np.ones((5, 5), np.uint8)))
paper, PM = TG.census_paper(m_in_s, m_wat, seed=27)
PR, WATER = TG.PR, TG.WATER
pen = S.Pen2('neat', col=PR, width=2.6)
TG.census_print(pen, m_out, m_in_s, m_up, m_wat)
TM.census_outline(pen, HID, PR)
lay = S.Layout(pen, plan=cv2.bitwise_or(cv2.bitwise_or(m_out, m_in), m_wat))
INK, BR, RED = K.INK, K.BROWN, K.RED

# ---- the Bureau's printing: street names, house numbers, title, legend
TG.census_street(pen, lay, P, (207, -554), 'DE PERRIN ST.', 30)
TG.census_street(pen, lay, P, (262, -388), 'RUBIN ST.', 30, angle=-90)
TG.census_street(pen, lay, P, (93, -396), 'Canal', 28, col=WATER)
TG.census_numbers(pen, lay, m_in, 1)
# the fortune-teller's: the thief has drawn in the sign the street map uses, a crescent with a star
def star_moon(c, r, col=INK):
    d, ss = pen.n.d, pen.n.ss
    x, y = c[0] * ss, c[1] * ss; R = r * ss
    d.ellipse([x - R, y - R, x + R, y + R], fill=col + (255,))
    d.ellipse([x - R * 0.55, y - R * 1.05, x + R * 1.35, y + R * 0.85], fill=(0, 0, 0, 0))
    sx, sy, sr = x + R * 1.25, y - R * 0.15, R * 0.62
    pts = [(sx + (sr if k % 2 == 0 else sr * 0.42) * math.cos(-math.pi / 2 + k * math.pi / 5),
            sy + (sr if k % 2 == 0 else sr * 0.42) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=col + (255,))
fc = P.T((152, -536)); star_moon(fc, 19, RED); lay.block((fc[0] - 24, fc[1] - 24, fc[0] + 44, fc[1] + 24))
TG.census_cartouche(pen, lay, (400, 215), 'CITY CENSUS BUREAU', 'DE PERRIN STREET', 'and Rubin Street, with the houses', gear=T.gear)
TG.census_scale(pen, lay, P, 830, 1300, 1120, 1280)
pen.n.text((PM[2] - 150, PM[3] - 22), 'Sheet 14 of the Fourth Ward', 'fell', 20, PR)
TG.census_stamp(pen, (612, 312), 78, 17)

# ---- the thief's notes, over the print
def note(lines, at, size=36, col=BR, angle=-2, font='hand'): return TG.thief_note(pen, lay, lines, at, size, col, angle, font)
# a glint in the leaves, out past the arch (far west end); (user 2026-12-18: the line and a thin leader are enough)
tx, ty = P.T((165, -596))
gw_, _ = note(['a glint in the leaves, out past the arch'], (470, 785), size=34)
pen.n.stroke([(470 + gw_ / 2 + 4, 775), (tx - 6, ty + 10)], 1.8, BR, amp=0.4, seed=33, closed=False)
# the thief's house: a mine behind the door ('TRAPPED!' alone, user 2026-12-18)
dx, dy = P.T((226, -558))
pen.n.circle((dx + 6, dy + 34), 40, RED, 5, seed=13)
mx, my = dx + 360, dy + 250
pen.n.text((mx, my), 'TRAPPED!', 'brush', 72, RED, angle=-3); lay.block((mx - 190, my - 50, mx + 190, my + 50))
pen.n.arrow((mx - 196, my - 6), (dx + 46, dy + 56), INK, 5, seed=21, bend=0.2)
D.mine(pen, (dx + 6, dy + 34), 15, INK, seed=5)
# the dead on Rubin St.: his skull mark where one lies
rx, ry = P.T((236, -394))
S.drawn_skull(pen, (rx - 4, ry + 4), 16, RED, seed=7)
lay.block((rx - 24, ry - 16, rx + 16, ry + 26))

# ---- his charcoal sketch of the house drawn straight onto the sheet, cut out by its own roofline
CHARCOAL = ("a fast charcoal sketch by a thief: bold smudgy black strokes, rough shading rubbed in with a finger, "
            "confident but quick, black charcoal only, no colour")
e67 = D.shot(67)
HX, HY = 440, 540
house = TG.put_art(pen, SA.cut_image(SA.cut_drawing(67, 'house_thief', 'house with the columns', CHARCOAL), (30, 26, 22), height=225,
                                     sides={'b': 0.3, 'r': 0.18}, seed=67, shake=1.4), (HX, HY), angle=-2)
lay.block((HX - house.width / 2, HY - house.height / 2, HX + house.width / 2, HY + house.height / 2))
note(['the house with the columns'], (HX + 10, HY + house.height / 2 + 22), size=32, angle=-1)
x, y = SA.sight_mark(pen, P, e67, BR, length=44, spread=26, seed=67); lay.block((x - 8, y - 8, x + 8, y + 8))

# ---- tips pass (2026-12-18): the light boxes: the Bureau's gear printed at the station on this house's wall;
# his note on pulling one
gx, gy = P.T((166.8, -443.0)); gx, gy = gx + 1, gy - 22               # (on the wall's outer face: the house number sits inside)
T.gear(pen, (gx, gy), 10, PR); lay.block((gx - 12, gy - 12, gx + 12, gy + 12))
LB = ['Pull a light box and every lamp comes on,', 'down the sewers too. Fewer shadows for you after.']
lw = max(S.text_size(l, 'hand', 28)[0] for l in LB); llh = S.text_size('Ag', 'hand', 28)[1] * 1.25 + 4
cx_, cy_ = lay.spot((1010, 520), lw, llh * 2, search=60, outside=False)
note(LB, (cx_, cy_ - llh / 2), size=28, angle=-1)
pen.n.arrow((cx_ + lw / 2 + 12, cy_ - 6), (gx - 12, gy + 4), BR, 4, seed=47, bend=-0.2)
# what he knows of the dead, in the left margin (tips pass; picture to come)
BE.entry(pen, lay, (436, 1068), 'zombie', 'THE DEAD',
         ['Slow, and they hear you long', 'before they see you.', 'Lose one round a corner and', 'it soon forgets you.',
          'A blade only lays it down,', 'and it gets up as you pass.', 'Holy water or a fire arrow', 'keeps it down.'],
         'hand', 28, BR, title_font='brush', title_size=42, pic_h=370, pic_w=230, search=60, jitter=0.5, seed=71)
# landmarks: the broken wagon out on De Perrin St.
wx, wy = P.T((229.0, -491.7))
lay.block(T.broken_cart(pen, (wx - 8, wy - 30), 22, BR, seed=83, w=2.8))
# the Bureau's road label where Rubin St. runs off the plan
pen.n.text((rx - 12, ry + 158), 'TO SHALEBRIDGE', 'marcellus', 20, PR, angle=-90)

TM.not_surveyed(pen, lay, HID, PR)
out = S.finish(pen, paper, [])
# folded in four in his coat
out = D.fold(out, (W / 2 + 6, 0), (W / 2 - 4, H), strength=1.0, seed=1)
out = D.fold(out, (0, H / 2 - 8), (W, H / 2 + 4), strength=0.8, seed=2)
out.save(os.path.join(S.ART, 'out', 'm7_frag.png')); print('ok', round(P.s, 2))
