"""the caves from the opera's cellar door (Song of the Caverns), page B (found at Giry's, on
page A's ground): sheet 1 of the cave surveyor's survey (one of Captain Colliard's men sent down after the
spiders), the end he started from: the cellar door, the sewer, the hermit's hut and the shrine he did not go
into. Page A (m17_giry.py) is his sheet 2, the end where the street comes down.
Fine ink, hachures outward from the passage walls, water ruled (not washed blue: the map's 'you are here'
tint is blue) with soundings in feet from the level's real depths. His traverse runs from the cellar door
(shortest way along the floor, from the level), straight legs between stations with the length of each in
feet; the numbered stations 1 to 4 explained in this sheet's own station book. Spiders drawn small where he met
them (from their own models). The shrine he did not go into: it fades out, 'not surveyed', with his pencil
sketch from its door. The hut drawn straight on the sheet; the shrine on a leaf torn from his field book and
taped on, with a cup ring and a damp corner.
From the one survey sheet (m17_song.py, passes 3-4 2026-12-16, tips and lore passes 2026-12-18): Hollis and the
shrine's arrows under 'not surveyed'; his chain sagging between two pins and the singers above (the opera is
over the cellar door end), at the top.
Two-pages pass (2026-12-18): the one sheet split in two at the shrine; the deep water, the swim, Giry's and
the crayman went to sheet 2 (page A).
Coverage pass (2026-12-19, user: the page covered little): the street above added as his surface traverse, on
the same plan at the same scale, so the sheet is turned north to the right like sheet 2. The street (Streets,
OHOutside: its ground, not the roofs) in pencil, plain edges, no hachures; the opera's steps ruled; the lamps,
the trees and the cart he took his bearings from; the opera house only as its front along the street (the
house's people would not have his chain through it, so he ran the street instead). Surface stations A to C
(squares, dash-dot traverse) from the opera steps to the manhole over the sewer, where he tied the surface to
the cave survey down the ladder; the station book takes the surface rows under the cave ones. Everything that
was on the sheet kept, placed again round the bigger plan."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, shotart as SA, helpers_d as D, tips_d as TD, tips_i as TI, tips_l as TL
import cv2, numpy as np
from PIL import Image

M = G.Mission(17)
RX = r'Sewer|Hermit|Talisman'
cav = M.select(rooms=RX)
wat = M.select(rooms=RX, medium=2)
street = M.select(rooms=r'^Streets|^OHOutside', z=(5, 25))          # the ground he walked (the roofs left out)
steps = M.select(rooms=r'^OHOutside', z=(5, 25))
basin = M.select(rooms=r'^Streets', z=(5, 25), medium=2)
P = G.Panel(cav + wat + street, (150, 150, 2090, 1310), pad=40, rot=90)   # turned: north to the right, as sheet 2
INK, BLUE, PENC = (34, 38, 40), (36, 64, 110), (70, 70, 76)
K = P.s / 2.43                               # this sheet's scale against the one sheet's (sizes in px kept in proportion)
pen = S.Pen2('survey', col=INK, width=2.4)
mw = P.mask(wat, close=3)
mall = cv2.bitwise_or(P.mask(cav), mw)
G.water_hatch(pen.c, mw, spacing=10, amp=1, col=(70, 90, 110), width=1.2, seed=2)
pen.walls(mall, seed=7)
pen.hachures(mall, seed=8)

# ---- the street above, in pencil: plain edges, the opera's steps ruled, the fountain basin ruled like his water
mst = TL.surface_mask(P, street, close=5)
mst = cv2.subtract(mst, cv2.dilate(mall, np.ones((5, 5), np.uint8)))   # the caves' walls stay on top where they cross
TL.outline(pen, mst, PENC, width=1.6, eps=1.4, min_area=80, seed=31)
msteps = P.mask(steps, close=3)
TL.treads(pen, cv2.erode(msteps, np.ones((5, 5), np.uint8)), PENC, along='y', step=9, width=1.0)
mb = P.mask(basin, close=3)
G.water_hatch(pen.c, mb, spacing=8, amp=1, col=(70, 90, 110), width=1.0, seed=4)
# the opera house: only its front, the wall along the street and the alley, a heavier pencil line, its doors left open
OH = TI.quiet_mask(P, M.select(rooms=r'^OHFirstFloor|^OHBasement', z=(-15, 25)), close=9)   # not drawn: no 'you are here' in it
oh_edge = cv2.bitwise_and(cv2.morphologyEx(OH, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)), cv2.dilate(mst, np.ones((15, 15), np.uint8)))
for c in TL.K.contours(oh_edge, eps=1.5, min_area=30):
    pen.c.stroke(c, 2.2, PENC, amp=0.3, seed=int(c[0][0]))

SH_IN = (-227.1, -110.6)                   # station 4: where he came into the shrine's cavern (he ran through it, no survey)
ST = [((-80, -21), 'cellar door'), ((-140, -56), 'sewer'), ((-225, -57), "hermit's hut"), (SH_IN, 'shrine, not entered')]
ALL = M.select(rooms=r'Cavern|Sewer|Giry|Hermit') + M.select(rooms=r'Cavern|Sewer|Giry|Hermit', medium=2)
FT = [None] + TI.walk_ft(ALL, [(ST[0][0], ST[1][0]), (ST[1][0], ST[2][0]), (ST[2][0], ST[3][0])])
pts = [tuple(int(v) for v in P.T(w)) for w, _ in ST]
# the surface stations: the opera's middle steps, the corner by the cart, the manhole over the sewer's ladder
SS = [((0, -160), 'opera steps'), ((-113, -168), 'corner by the cart'), ((-107, -98), 'manhole over the sewer')]
SFT = [None] + TI.walk_ft(street, [(SS[0][0], SS[1][0]), (SS[1][0], SS[2][0])])
spts = [tuple(int(v) for v in P.T(w)) for w, _ in SS]
unk = S.region(P, (-186, -170), 15)          # the shrine past its door: not drawn (he never went in)
cv2.fillPoly(unk, [np.array([P.T(w) for w in [(-237.4, -186.9), (-237.4, -165.0), (-215.2, -165.0), (-202.8, -169.2), (-197.5, -146.1),
                                               (-157.5, -142.8), (-157.5, -186.9)]], np.int32)], 255)   # its stair ramps
# the whole cavern round the shrine, above the water (user: hide the upper floors too; 'not surveyed' = he ran through)
def _pc(p): return sum(v[0] for v in p['verts']) / len(p['verts']), sum(v[1] for v in p['verts']) / len(p['verts'])
_up = [p for p in cav if p['z'] > -12 and -253 < _pc(p)[0] < -142 and -230 < _pc(p)[1] < -115 and 'Talisman' in ' '.join(M.chain(p))]
g = int(9 * K) | 1
unk = cv2.bitwise_or(unk, cv2.dilate(P.mask(_up), np.ones((g, g), np.uint8)))
g = int(61 * K) | 1
unk_near = cv2.dilate(unk, np.ones((g, g), np.uint8))     # no stair words or soundings in there

cost = TI.passage_cost(mall)
door = pts[3]
mids = TI.traverse(pen, P, cost, [(pts[0], pts[1]), (pts[0], pts[2])], tail=(pts[2], door, 3))
smids = TL.surface_traverse(pen, TI.passage_cost(cv2.bitwise_or(mst, msteps)), spts)
# what he took his bearings from in the street: the lamps, the trees, the cart
for o in M.objects(r'ElectricLampCenterBall|ElectricLampConeB'):
    t = P.T(o)
    if mst[min(G.H - 1, int(t[1])), min(G.W - 1, int(t[0]))]: TL.lamp(pen, t, PENC)
for o in M.objects(r'RegularTree'):
    TL.tree(pen, P.T(o), 2.6 * P.s, PENC, seed=int(o[0]))
cx_, cy_ = P.T((-123.5, -176.4))
pen.n.d.rectangle([(cx_ - 7) * 2, (cy_ - 12) * 2, (cx_ + 7) * 2, (cy_ + 12) * 2], outline=PENC + (255,), width=3)
for dy in (-8, 8): pen.n.d.ellipse([(cx_ - 11) * 2, (cy_ + dy - 3) * 2, (cx_ - 5) * 2, (cy_ + dy + 3) * 2], fill=PENC + (255,))
TL.lid(pen, P.T((-107, -91)), 9, INK)

lay = S.Layout(pen, plan=cv2.bitwise_or(mall, mst))
_free = cv2.dilate(unk, np.ones((13, 13), np.uint8)) > 0          # the part he never surveyed is blank paper on the sheet: notes may go there
lay.occ[_free] = 0; lay.plan[_free] = 0; lay.pi = cv2.integral(lay.plan); lay.ii = None
lay.block((cx_ - 14, cy_ - 16, cx_ + 14, cy_ + 16))
def _in(p, m):
    c = np.mean([P.T(v) for v in p['verts']], 0); return m[min(G.H - 1, max(0, int(c[1]))), min(G.W - 1, max(0, int(c[0])))]
S.levels(pen, P, 17, [p for p in cav if not _in(p, unk_near)], M, 2, INK, 'footlight', 24, lay=lay, max_labels=3)
TI.stations(pen, lay, pts, [1, 2, 3, 4], INK)
TI.leg_lengths(pen, lay, mids)
for c, k in zip(spts, 'ABC'):
    TL.surface_station(pen, c, INK); lay.block((c[0] - 12, c[1] - 12, c[0] + 12, c[1] + 12))
    lay.place((c[0] + 26, c[1] - 20), k, 'footlight', 30, INK, search=40)
TI.soundings(lay, P, wat, BLUE, avoid=unk_near, n=6, gap=140)
TI.creature_signs(pen, lay, P, M, mall, INK, unk=unk)
# where the water goes on out of the shrine's cavern, to sheet 2 (up the sheet, now it is turned)
ex = P.T((-158.0, -247.0))
pen.n.arrow((ex[0] - 40, ex[1] + 40), (ex[0] - 40, ex[1] - 25), INK, 2.0, seed=17, bend=0.0)
lay.block((ex[0] - 52, ex[1] - 30, ex[0] - 28, ex[1] + 44))
lay.place((ex[0] - 150, ex[1] + 10), 'on to 5, sheet 2', 'footlight', 22, INK, search=40)
# the house, named along its front
ohx, ohy = P.T((0, -135))
lay.place((ohx, 652), 'THE OPERA HOUSE', 'carleton', 26, PENC, search=30)
lay.place((ohx, 688), 'not surveyed', 'footlight', 20, PENC, search=30)

# ---- the station book and the key on the house's ground (he left it blank, under its name), title box top,
# north and scale in the gaps
TL.station_book(pen, lay, 560, 790, [(i + 1, FT[i], txt) for i, (_, txt) in enumerate(ST)]
                + [(k, SFT[i], txt) for i, (k, (_, txt)) in enumerate(zip('ABC', SS))],
                'ft along the passage (A to C, the street) from the station before', INK, rule=4)
TI.title_box(pen, lay, (690, 168, 1290, 338), 'THE CAVES FROM THE OPERA', ['sheet 1, traverse from the cellar door', 'water ruled, soundings in feet',
                                                                          'the street above in pencil'], INK)
nx, ny = lay.spot((1400, 270), 110, 110, search=120, outside=True)
TI.north(pen, lay, nx, ny, INK, angle=90)
sx, sy = lay.spot((1560, 1240), 50 * P.s + 60, 90, search=160, outside=True)
TI.scale_bar(pen, lay, P, sx - 25 * P.s, sy, INK, step=10)
TL.key_rows(pen, lay, 600, 1172, [('st', 'station'), ('tr', 'traverse'), ('sd', 'sounding, feet'), ('sp', 'spiders seen')], INK, gap=38, blue=BLUE)
TL.key_rows(pen, lay, 900, 1172, [('sst', 'surface station'), ('str', 'surface traverse'), ('lid', 'manhole')], INK, gap=38)

# ---- fourth pass: the hut drawn straight onto the sheet, cut out by its own shape; the shrine (which he
# did not enter) on a leaf torn from his field book and taped on, only its platform drawn, construction
# lines left in
HAND = ("a surveyor's careful field sketch in hard pencil: thin precise lines, measured proportions, light even hatching "
        "for the shadows, a few faint construction lines left in, no smudging, grey pencil only")
e9 = D.shot(9)
def boost(art, k):
    a = np.asarray(art).copy(); a[..., 3] = np.clip(a[..., 3].astype(np.float32) * k, 0, 255).astype(np.uint8); return Image.fromarray(a)
hut = boost(SA.cut_image(SA.cut_drawing(9, 'hut_surveyor', 'hut front', HAND), PENC, height=215, sides={'b': 0.3}, seed=9, shake=0.4), 1.3)
HX, HY = 300, 275
pen.n.layer.alpha_composite(hut.resize((hut.width * 2, hut.height * 2), Image.LANCZOS), (int((HX - hut.width / 2) * 2), int((HY - hut.height / 2) * 2)))
lay.block((HX - hut.width / 2, HY - hut.height / 2, HX + hut.width / 2, HY + hut.height / 2))
lay.place((HX, HY + hut.height / 2 + 18), "3, the hermit's hut, looking %s" % D.compass_word(D.bearing(e9)), 'footlight', 18, PENC, search=30)
bx, by = SA.sight_mark(pen, P, e9, INK, length=40, spread=22, seed=9); lay.block((bx - 8, by - 8, bx + 8, by + 8))
e8 = D.shot(8)
alt = boost(SA.cut_image(SA.cut_drawing(8, 'altar_surveyor', 'shrine platform', HAND), PENC, width=310, sides={'b': 0.25}, seed=8, shake=0.3), 1.9)
b2 = D.card(pen, alt, (335, 1105), angle=1.8, pad=(30, 26, 18, 52), paper=(238, 236, 222), outline='torn', torn_sides='t',
            ruled=(22, (110, 140, 170), (190, 90, 80)), caption=('the shrine from its door, looking %s' % D.compass_word(D.bearing(e8)), 'footlight', 17, PENC, 30),
            wear=[('ring', (0.78, 0.30), 58), ('damp', (1.0, 1.0), 120)], hold=['tape'], seed=8)
lay.block(b2)
# (no mark on the plan for this one: he drew it inside the part he never surveyed, which the plan leaves out)
D.ring(pen, (540, 955), 60, seed=4, alpha=0.22)                # the same cup, set down again on the sheet

ns = P.T((-201.6, -151.8))                                     # in the middle of the part he never surveyed
nsx, nsy = ns; nsw, nsh = S.text_size('not surveyed', 'footlight', 28)   # set by hand: the layout still counts the walls the page leaves out
pen.n.text((nsx, nsy), 'not surveyed', 'footlight', 28, INK); lay.block((nsx - nsw / 2 - 4, nsy - nsh / 2 - 4, nsx + nsw / 2 + 4, nsy + nsh / 2 + 4))

# ---- tips pass (2026-12-18): what the others told him, in the margin by each place
def remark(at, lines, size=24, search=60, spacing=1.2):
    return lay.place_lines(at, lines, 'footlight', size, INK, spacing=spacing, search=search, outside=True)
remark((nsx, nsy + 80), ['Hollis walked in on his feet and the', 'walls shot him. Arrows, chest high.'], size=24, search=60)
# lore/doodle pass (2026-12-18): the singers above, and his chain between two pins (left, by the street)
sx_, sy_, sw_, sh_ = remark((290, 690), ['The singers above', 'drowned out my chain', 'all evening.'], size=24, search=60)
cx2, cy2 = lay.spot((sx_, sy_ + sh_ / 2 + 34), 150, 52, search=40)
lay.block(TD.survey_chain(pen, (cx2 - 62, cy2 - 6), (cx2 + 62, cy2 - 6), INK, seed=181, w=1.4, sag=0.1))
# coverage pass (2026-12-19): why the street is on the sheet, by the manhole; the bowman over the steps
remark((1890, 250), ["The house would not have our", "chain through it. I ran the street", "from the steps and tied in at C,",
                     "down the manhole: 24 ft of ladder", "to the sewer."], size=22, search=60)
bw = P.T((55.9, -164.2))
remark((560, 405), ['a bowman on the roof', 'over the south steps'], size=22, search=40)

paper = S.survey(seed=29)
S.finish(pen, paper, [(unk, 'unknown:70', 13)]).save(os.path.join(S.ART, 'out', 'm17b_frag.png')); print('ok')
