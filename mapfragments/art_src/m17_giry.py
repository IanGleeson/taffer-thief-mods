"""the caves to Giry's (Song of the Caverns), page A (sold): sheet 2 of a cave surveyor's survey, one of
Captain Colliard's men sent down after the spiders. He surveyed from the opera's cellar door outward, so his
sheet 1 is the far end for anyone coming in from the street (page B, m17b_shrine.py); this sheet is the end
where the street comes down: the deep water and its craymen, the swim, Giry's, and the way up and out.
Fine ink, hachures outward from the passage walls, water ruled (not washed blue: the map's 'you are here'
tint is blue) with soundings in feet from the level's real depths. His traverse comes in off the sheet from
station 3 (on sheet 1) and runs on through the passages (shortest way along the floor, from the level),
straight legs between stations with the length of each in feet; the numbered stations 5 to 8 at the places
named, in this sheet's own station book (station 5's length is from 3, along the passage on both sheets).
Craymen and spiders drawn small where he met them (from their own models).
From the one survey sheet (m17_song.py, pass 3 2026-12-16; tips pass 2026-12-18): the bones at the deep
pool, the air pockets on the swim from 5 to 6, the crayman as the bestiary has it.
Two-pages pass (2026-12-18): the one sheet split in two at the shrine; the hut, the shrine, the singers
above and his chain went to sheet 1 (page B)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, bestiary as B, icons as I, tips_i as TI
import cv2, numpy as np

M = G.Mission(17)
RX = r'Crayman|Lake|Giry|CavernsOutside'
cav = M.select(rooms=RX)
wat = M.select(rooms=RX, medium=2)
P = G.Panel(cav + wat, (150, 150, 2090, 1310), pad=40, rot=90)     # turned: north to the right, to fit the sheet
INK, BLUE = (34, 38, 40), (36, 64, 110)
pen = S.Pen2('survey', col=INK, width=2.4)
mw = P.mask(wat, close=3)
mall = cv2.bitwise_or(P.mask(cav), mw)
G.water_hatch(pen.c, mw, spacing=10, amp=1, col=(70, 90, 110), width=1.2, seed=2)
pen.walls(mall, seed=7)
pen.hachures(mall, seed=8)

# his stations, numbered from the cellar door (1 to 4 are on sheet 1)
ALL = M.select(rooms=r'Cavern|Sewer|Giry|Hermit') + M.select(rooms=r'Cavern|Sewer|Giry|Hermit', medium=2)
ST1 = [(-80, -21), (-140, -56), (-225, -57), (-227.1, -110.6)]      # 1-4: cellar door, sewer, hermit's hut, shrine door
ST = [((-262, -279), 'deep water, craymen'), ((-414, -287), 'swim'), ((-489, -296), "Giry's"), ((-407, -407), 'up and out')]
FT = TI.walk_ft(ALL, [(ST1[2], ST[0][0]), (ST[0][0], ST[1][0]), (ST[1][0], ST[2][0]), (ST[2][0], ST[3][0])])
pts = [tuple(int(v) for v in P.T(w)) for w, _ in ST]
# where the passage from the shrine's cavern (sheet 1) comes onto this sheet
tal = TI.quiet_mask(P, M.select(rooms=r'Talisman') + M.select(rooms=r'Talisman', medium=2))
near = cv2.dilate(tal, np.ones((9, 9), np.uint8)) & cv2.erode(mall, np.ones((5, 5), np.uint8))
ys_, xs_ = np.nonzero(near)
E = (int(xs_[np.argmax(ys_ - xs_)]), int(ys_[np.argmax(ys_ - xs_)])) if len(xs_) else pts[0]

cost = TI.passage_cost(mall)
mids = TI.traverse(pen, P, cost, [(E, p) for p in pts])
lay = S.Layout(pen, plan=mall)
TBAT, NAT, SCAT, KAT, BEAT = (1820, 1050), (1470, 1215), (1820, 1225), (300, 900), (980, 420)
S.levels(pen, P, 17, cav, M, 2, INK, 'footlight', 24, lay=lay, max_labels=3)
TI.stations(pen, lay, pts, [5, 6, 7, 8], INK)
lay.place((E[0] + 10, E[1] + 40), 'from 3, sheet 1', 'footlight', 22, INK, search=60)
TI.leg_lengths(pen, lay, mids)
TI.soundings(lay, P, wat, BLUE, n=7, gap=100)
TI.creature_signs(pen, lay, P, M, mall, INK)

# ---- the station book top left, where the sheet is bare; title box, north, scale and his signs in the gaps
TI.station_book(pen, lay, 190, 300, [(5 + i, FT[i], txt) for i, (_, txt) in enumerate(ST)],
                'ft along the passage from the station before (5 from 3)', INK)
tx, ty = lay.spot(TBAT, 500, 180, search=120, outside=True)
TI.title_box(pen, lay, (tx - 245, ty - 85, tx + 245, ty + 85), "THE CAVES TO GIRY'S", ['sheet 2, traverse from station 3', 'water ruled, soundings in feet'], INK)
nx, ny = lay.spot(NAT, 110, 110, search=120, outside=True)
TI.north(pen, lay, nx, ny, INK, angle=90)
sx, sy = lay.spot(SCAT, 100 * P.s + 60, 90, search=120, outside=True)
TI.scale_bar(pen, lay, P, sx - 50 * P.s, sy, INK)
kx, ky = lay.spot(KAT, 340, 5 * 46 + 30, search=120, outside=True)
TI.key(pen, lay, kx - 140, ky - 100, ['st', 'tr', 'sd', 'cr', 'sp'], INK, BLUE)

# ---- tips pass (2026-12-18): what the others told him, in the margin by each place
def remark(at, lines, size=24, search=60, spacing=1.2):
    return lay.place_lines(at, lines, 'footlight', size, INK, spacing=spacing, search=search, outside=True)
def lead(box, t, stop=10):
    x, y, w, h = box
    ex = min(max(t[0], x - w / 2 + 4), x + w / 2 - 4); ey = min(max(t[1], y - h / 2 + 4), y + h / 2 - 4)
    L = math.hypot(ex - t[0], ey - t[1]); k = stop / L
    pen.n.stroke([(ex, ey), (t[0] + (ex - t[0]) * k, t[1] + (ey - t[1]) * k)], 1.8, INK, amp=0.15, seed=int(ex), closed=False, taper=False)
# the swim from 5 to 6
b6 = remark((1600, 690), ['air in the roof here and there.', 'after each breath look which', 'way you face'], size=24, search=80)
lead(b6, pts[1], stop=30)
# the bones at the deep pool, a sign like his others
bp = P.T((-215.3, -277.8))
bx_, by_ = lay.spot(bp, 30, 30, search=30)
I.icon(pen, 'skull', (bx_, by_), 12, INK, 'symbol', seed=994); lay.block((bx_ - 17, by_ - 17, bx_ + 17, by_ + 17))
bb = remark((bx_ - 190, by_ - 150), ['bones at the deep pool. long swim,', 'and no climbing back out'], size=24, search=60)
lead(bb, (bx_, by_), stop=18)
# the crayman, as the bestiary has it
B.entry(pen, lay, BEAT, 'crayman', 'CRAYMAN.',
        ['Breathes the water, so the', 'pools are his. Turns slow;', 'get round behind him. Face', 'on he parries a sword like',
         "a fencing master, and dead", "he's too heavy to shift.", "The spiders won't follow", 'you into the water.'],
        'footlight', 22, INK, title_font='carleton', title_size=28, pic_w=220, pic_h=200, side='left', seed=171, search=60)

paper = S.survey(seed=31)
S.finish(pen, paper).save(os.path.join(S.ART, 'out', 'm17_frag.png')); print('ok')
