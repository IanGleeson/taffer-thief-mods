"""The canal side (Haunted Cathedral), page B, found: the City Census Bureau's sheet 15 of the Fourth Ward, the
sheet that joins sheet 14 (page A, m7_deperrin.py) at Rubin St.: the canal and the houses east of Rubin St. toward
the market. The same printing as sheet 14 (styles/tips_g.py): white printing paper with a plate mark, crisp printed
walls, the houses hatched and numbered on from sheet 14, the canal in the blue plate, the Bureau's gear printed at
the two Public Works stations on this sheet (the light boxes for the market and Cathedral St.), cartouche, scale,
north point, the filing stamp. The same thief carried both sheets folded in four; this one he lost on De Perrin St.
Moved here from the one-sheet page (two-pages pass, 2026-12-18): the Bureau's engraved plate of the cathedral front
in its arched vignette with his 'I went no nearer' (the cathedral lies past this sheet's east edge), the barber's
pole on Rubin St. Nothing marks the market bridge's hole in the wall (treasure note 7a) or the cubby in the market
sewer; the flooded run under the pub stays off the plan (7c).
Hidden-areas pass (2026-12-19): house 9 and the long house on the road to the cathedral, which the clerk never got
into, are printed as their outer walls only with the Bureau's NOT SURVEYED, as on sheet 14 (styles/tips_m.py)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, shotart as SA, tips_m as TM, tips_b as T, tips_g as TG
import helpers_d as D
import inkmap as K
import cv2, numpy as np

W, H = G.W, G.H
M = G.Mission(7)
WORLD = (36, 302, -412, -176)
NOT = r'KeeperGrotto|KeeperEntrance|TriggerPedestal|MarketSewer'
ground, upper = TG.census_floors(M, r'MagicArea|MarketArea', WORLD, exclude=NOT)
water = [p for p in M.select(rooms=r'SewerCanal|MagicArea|MarketArea', z=(-75.5, -58), medium=2, exclude=NOT)
         if all(36 <= v[0] <= 160 and -412 <= v[1] <= -176 for v in p['verts'])]
P = G.Panel(ground, (60, 90, 1430, 1360), pad=20, world=WORLD)
m_out = P.mask([p for p in ground if p['out']])
m_in = cv2.morphologyEx(P.mask([p for p in ground if not p['out']]), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
m_up = P.mask(upper)
m_wat = P.mask(water, close=9)
# hidden-areas pass (2026-12-19): houses the clerk never got into: their outer walls only, no rooms, no hatching,
# no upper floors, and the Bureau's NOT SURVEYED in them (they keep their numbers)
HID = TM.census_houses(P, m_in, [(70, -362), (86, -204)])
m_in_s, m_up = cv2.subtract(m_in, HID), cv2.subtract(m_up, cv2.dilate(HID, np.ones((5, 5), np.uint8)))
paper, PM = TG.census_paper(m_in_s, m_wat, seed=28)
PR, WATER = TG.PR, TG.WATER
pen = S.Pen2('neat', col=PR, width=2.6)
TG.census_print(pen, m_out, m_in_s, m_up, m_wat)
TM.census_outline(pen, HID, PR)
lay = S.Layout(pen, plan=cv2.bitwise_or(cv2.bitwise_or(m_out, m_in), m_wat))
INK, BR, RED = K.INK, K.BROWN, K.RED

# ---- the Bureau's printing
TG.census_street(pen, lay, P, (262, -390), 'RUBIN ST.', 30, angle=-90)
TG.census_street(pen, lay, P, (93, -330), 'Canal', 28, col=WATER)
on14 = np.zeros((H, W), np.uint8); cv2.rectangle(on14, (0, 0), (int(P.T((0, -366))[0]), H), 255, -1)   # houses numbered on sheet 14
TG.census_numbers(pen, lay, m_in, 9, skip=on14)
for (x, y) in ((222.0, -289.3), (154.0, -272.5)):        # the light boxes (relays for Cathedral St. and the market)
    gx, gy = P.T((x, y)); T.gear(pen, (gx, gy), 10, PR); lay.block((gx - 12, gy - 12, gx + 12, gy + 12))
TG.census_cartouche(pen, lay, (1800, 215), 'CITY CENSUS BUREAU', 'THE CANAL SIDE', 'and the houses toward the market', gear=T.gear)
TG.census_scale(pen, lay, P, 1530, 1300, 1830, 1280)
ce = P.T((103, -176)); pen.n.text((ce[0] + 22, ce[1] + 2), 'TO THE CATHEDRAL', 'marcellus', 20, PR, angle=-90)   # the road off the east edge
lay.block((ce[0] + 8, ce[1] - 110, ce[0] + 36, ce[1] + 110))
pen.n.text((PM[2] - 150, PM[3] - 22), 'Sheet 15 of the Fourth Ward', 'fell', 20, PR)
TG.census_stamp(pen, (2010, 330), 74, -12, seed=72)

# ---- the Bureau's own view of the cathedral, printed in an arched vignette (moved from sheet 14)
ENGRAVED = ("a fine steel engraving from a printed city guide book: crisp black parallel lines and cross-hatching of "
            "even weight, every line engraved, no grey wash, no smudges, black ink only")
cat = SA.cut_image(SA.cut_drawing(69, 'cathedral_engraved', 'cathedral front at the end of the street', ENGRAVED), PR, height=300, seed=69)
ca = np.asarray(cat).copy(); h_, w_ = ca.shape[:2]
r_ = w_ / 2; yy_, xx_ = np.mgrid[0:h_, 0:w_]
arch = (yy_ >= r_) | (np.hypot(xx_ - w_ / 2, yy_ - r_) <= r_ - 1)
ca[..., 3] = (ca[..., 3] * arch).astype(np.uint8)
from PIL import Image
cat = Image.fromarray(ca)
CXc, CYc = 1800, 640
TG.put_art(pen, cat, (CXc, CYc))
x0c, y0c, x1c, y1c = CXc - w_ / 2 - 8, CYc - h_ / 2 - 8, CXc + w_ / 2 + 8, CYc + h_ / 2 + 8
rr = (x1c - x0c) / 2
pts = [(x0c, y1c), (x0c, y0c + rr)] + [(CXc - rr * math.cos(t), y0c + rr - rr * math.sin(t)) for t in np.linspace(0, math.pi, 40)] + [(x1c, y0c + rr), (x1c, y1c), (x0c, y1c)]
pen.n.d.line([(u * 2, v * 2) for u, v in pts], fill=PR + (255,), width=4)
pen.n.text((CXc, y1c + 26), 'The Cathedral front.', 'fell', 22, PR)
lay.block((x0c - 10, y0c - 10, x1c + 10, y1c + 44))
TG.thief_note(pen, lay, ['I went no nearer'], (CXc + 30, y1c + 66), size=32, angle=-2)

# ---- the thief's marks: the barber's pole on Rubin St.
bx, by = P.T((260.0, -323.4))
lay.block(T.barber_pole(pen, (bx + 26, by + 2), 25, INK, stripe=RED, seed=81, w=2.6))
lay.place((bx + 90, by + 10), "barber's", 'hand', 28, BR, search=60)

TM.not_surveyed(pen, lay, HID, PR)
out = S.finish(pen, paper, [])
out = D.fold(out, (W / 2 + 6, 0), (W / 2 - 4, H), strength=1.0, seed=3)      # folded in four in his coat, like sheet 14
out = D.fold(out, (0, H / 2 - 8), (W, H / 2 + 4), strength=0.8, seed=4)
out.save(os.path.join(S.ART, 'out', 'm7b_frag.png')); print('ok', round(P.s, 2))
