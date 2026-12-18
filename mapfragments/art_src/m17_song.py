"""the caves to Giry's (Song of the Caverns) as a cave surveyor's sheet, pass 3 (2026-12-16).
Fine ink, hachures outward from the passage walls, water ruled (not washed blue: the map's 'you are here'
tint is blue) with soundings in feet from the level's real depths. His traverse runs from the cellar door
through the passages (shortest way along the floor, from the level), straight legs between stations with
the length of each in feet; the numbered stations at the places named, explained in a station book table.
Craymen and spiders drawn small where he met them (from their own models). The shrine he did not go
into: it fades out, 'not surveyed', with his pencil sketch from its door. Two leaves torn from his field
book, pencil sketches, are taped onto the sheet; one has a cup ring and a damp corner.
Lore/doodle pass (2026-12-18): his chain sagging between two pins, and the singers above, at the top between
the station book and the plan."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, vignette as V, shotart as SA
import helpers_d as D, bestiary as B, tips_d as TD
import cv2, numpy as np
from PIL import Image
from skimage.graph import route_through_array

M = G.Mission(17)
cav = M.select(rooms=r'Cavern|Sewer|Giry|Hermit')
wat = M.select(rooms=r'Cavern|Sewer|Giry|Hermit', medium=2)
P = G.Panel(cav + wat, (720, 200, 2080, 1300), pad=40)
INK, BLUE, PENC = (34, 38, 40), (36, 64, 110), (70, 70, 76)
pen = S.Pen2('survey', col=INK, width=2.4)
mw = P.mask(wat, close=3)
mall = cv2.bitwise_or(P.mask(cav), mw)
G.water_hatch(pen.c, mw, spacing=10, amp=1, col=(70, 90, 110), width=1.2, seed=2)
pen.walls(mall, seed=7)
pen.hachures(mall, seed=8)
# page px -> world (P.T is affine): for the spot where the passage from station 3 comes into the shrine's cavern
_A = np.array([[*P.T((0, 0)), 1], [*P.T((100, 0)), 1], [*P.T((0, 100)), 1]], float)
_X = np.linalg.solve(_A, np.array([[0, 0], [100, 0], [0, 100]], float))
def WP(px): return tuple(np.array([px[0], px[1], 1.0]) @ _X)
SH_IN = WP((1690, 903))                    # station 4: where he came into the shrine's cavern (he ran through it, no survey)
# stations, in the order he surveyed them, from the cellar door in
ST = [((-80, -21), 'cellar door'), ((-140, -56), 'sewer'), ((-225, -57), "hermit's hut"), (SH_IN, 'shrine, not entered'),
      ((-262, -279), 'deep water, craymen'), ((-414, -287), 'swim'), ((-489, -296), "Giry's"), ((-407, -407), 'up and out')]
SHRINE = 3
unk = S.region(P, (-186, -170), 15)          # the shrine past its door: not drawn (he never went in)
cv2.fillPoly(unk, [np.array([(1505, 878), (1558, 878), (1558, 932), (1548, 962), (1604, 975), (1612, 1072), (1505, 1072)], np.int32)], 255)   # its stair ramps
# the whole cavern round the shrine, above the water (user: hide the upper floors too; 'not surveyed' = he ran through)
def _pc(p): q = [P.T(v) for v in p['verts']]; return sum(a for a, _ in q) / len(q), sum(b for _, b in q) / len(q)
_up = [p for p in cav if p['z'] > -12 and 1400 < _pc(p)[0] < 1680 and 840 < _pc(p)[1] < 1110 and 'Talisman' in ' '.join(M.chain(p))]
unk = cv2.bitwise_or(unk, cv2.dilate(P.mask(_up), np.ones((9, 9), np.uint8)))
unk_near = cv2.dilate(unk, np.ones((61, 61), np.uint8))     # no stair words or soundings in there

# ---- the traverse: shortest way along the floor from station 1 to each of the others, as straight legs
cost = np.where(cv2.erode(mall, np.ones((3, 3), np.uint8)) > 0, 1.0, 1e4)
dt = cv2.distanceTransform((mall > 0).astype(np.uint8), cv2.DIST_L2, 5)
cost = cost / (1 + np.minimum(dt, 12) * 0.25)               # keep to the middle of the passage
pts = [tuple(int(v) for v in P.T(w)) for w, _ in ST]
legs, seen = [], set()
for j in range(1, len(ST)):
    if j == SHRINE: continue                                   # he stopped at its door
    path, _ = route_through_array(cost, pts[0][::-1], pts[j][::-1], fully_connected=True, geometric=True)
    path = [(c, r) for r, c in path]
    # the part not already walked
    k = 0
    while k < len(path) and (path[k][0] // 6, path[k][1] // 6) in seen: k += 1
    k = max(0, k - 1)
    for q in path: seen.add((q[0] // 6, q[1] // 6))
    sub = np.array(path[k:], np.int32).reshape(-1, 1, 2)
    if len(sub) < 3: continue
    poly = cv2.approxPolyDP(sub, 13, False).reshape(-1, 2)
    legs.append(poly)
door = tuple(int(v) for v in P.T(SH_IN))                       # where he came into the shrine's cavern: a short leg to it
path, _ = route_through_array(cost, pts[2][::-1], door[::-1], fully_connected=True, geometric=True)
legs.append(cv2.approxPolyDP(np.array([(c, r) for r, c in path], np.int32).reshape(-1, 1, 2), 9, False).reshape(-1, 2)[-3:])
mids = []
for poly in legs:
    for a, b in zip(poly[:-1], poly[1:]):
        L = np.hypot(*(b - a))
        n = max(1, int(L / 14))
        for t in range(0, n, 2):                               # dashed, ruled
            p0 = a + (b - a) * t / n; p1 = a + (b - a) * min(1, (t + 1) / n)
            pen.c.d.line([tuple(p0 * 2), tuple(p1 * 2)], fill=(150, 40, 30, 230), width=3)
        if L / P.s > 34: mids.append(((a + b) / 2, b - a, L / P.s))
    for v in poly[1:-1]:                                       # the stations between: small open circles
        pen.c.d.ellipse([(v[0] - 4) * 2, (v[1] - 4) * 2, (v[0] + 4) * 2, (v[1] + 4) * 2], outline=(150, 40, 30, 255), width=3)

lay = S.Layout(pen, plan=mall)
S.levels(pen, P, 17, [p for p in cav if not unk_near[min(G.H - 1, max(0, int(np.mean([P.T(v)[1] for v in p['verts']])))), min(G.W - 1, max(0, int(np.mean([P.T(v)[0] for v in p['verts']]))))]], M, 2, INK, 'footlight', 24, lay=lay, max_labels=3)
for i, c in enumerate(pts):
    S.station(pen, c, '', INK)
    lay.block((c[0] - 12, c[1] - 12, c[0] + 12, c[1] + 8))
for i, c in enumerate(pts):
    lay.place((c[0] + 26, c[1] - 18), str(i + 1), 'footlight', 34, INK, search=40)
# leg lengths in feet, beside the longer legs
for m, d, ft in mids:
    nrm = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
    ang = -math.degrees(math.atan2(d[1], d[0]))
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    for s_ in (1, -1):
        q = m + nrm * 20 * s_
        w, h = S.text_size('%d' % round(ft), 'footlight', 20)
        if lay._cost(q[0], q[1], w + 6, h + 6) == 0:
            pen.n.text(tuple(q), '%d' % round(ft), 'footlight', 20, (150, 40, 30), angle=ang if abs(ang) > 8 else 0)
            lay.block((q[0] - w / 2 - 3, q[1] - h / 2 - 3, q[0] + w / 2 + 3, q[1] + h / 2 + 3)); break

# ---- soundings in the water (real depths)
def parea(q): return abs(sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))) / 2
snd = []
for p in sorted(wat, key=lambda p: -parea([P.T(v) for v in p['verts']])):
    d = p['ctop'] - p['z']
    if d < 2: continue
    c = np.mean([P.T(v) for v in p['verts']], 0)
    if 0 <= int(c[1]) < G.H and 0 <= int(c[0]) < G.W and unk_near[int(c[1]), int(c[0])]: continue
    if all(np.hypot(*(c - q)) > 110 for q, _ in snd): snd.append((c, d))
    if len(snd) >= 7: break
for c, d in snd: lay.place(tuple(c), '%d' % round(d), 'footlight', 26, BLUE, search=30)

# ---- craymen and spiders, small signs where he met them
import icons as I
cr = [o for o in M.objects('Crayman') if o[4] == 'Crayman']
sp = [o for o in M.objects('SewerSpider') if o[4] == 'SewerSpider']
def put(kind, t, gap, done, r):
    if any(np.hypot(t[0] - q[0], t[1] - q[1]) < gap for q in done): return
    x, y = lay.spot(t, 2.7 * r, 2.7 * r, search=50)
    if kind == 'crayman': D.crayman(pen, (x, y), r, INK, seed=int(x))
    else: I.icon(pen, 'spider', (x, y), r, INK, 'symbol', seed=int(x))
    lay.block((x - 1.4 * r, y - 1.4 * r, x + 1.4 * r, y + 1.4 * r)); done.append(t)
dn = []
for o in cr:
    t = P.T(o)
    if not unk[int(t[1]), int(t[0])]: put('crayman', t, 70, dn, 17)
dn = []
for o in sp:
    t = P.T(o)
    if 0 <= int(t[1]) < G.H and 0 <= int(t[0]) < G.W and mall[int(t[1]), int(t[0])] and not unk[int(t[1]), int(t[0])]: put('spider', t, 60, dn, 12)

# ---- title box, north, scale and his signs: top right, where the sheet is bare
tb = (1560, 225, 2050, 365)
pen.n.d.rectangle([tb[0] * 2, tb[1] * 2, tb[2] * 2, tb[3] * 2], outline=INK + (255,), width=4)
pen.n.d.rectangle([(tb[0] + 6) * 2, (tb[1] + 6) * 2, (tb[2] - 6) * 2, (tb[3] - 6) * 2], outline=INK + (255,), width=2)
pen.n.text(((tb[0] + tb[2]) / 2, tb[1] + 42), "THE CAVES TO GIRY'S", 'carleton', 23, INK)
pen.n.text(((tb[0] + tb[2]) / 2, tb[1] + 84), 'traverse from the cellar door', 'footlight', 22, INK)
pen.n.text(((tb[0] + tb[2]) / 2, tb[1] + 114), 'water ruled, soundings in feet', 'footlight', 22, INK)
lay.block((tb[0] - 6, tb[1] - 6, tb[2] + 6, tb[3] + 6))
NX, NY = 1610, 470
pen.n.d.polygon([(NX * 2, (NY - 44) * 2), ((NX + 14) * 2, (NY + 20) * 2), (NX * 2, (NY + 8) * 2), ((NX - 14) * 2, (NY + 20) * 2)], outline=INK + (255,), width=3)
pen.n.d.polygon([(NX * 2, (NY - 44) * 2), (NX * 2, (NY + 8) * 2), ((NX - 14) * 2, (NY + 20) * 2)], fill=INK + (255,))
pen.n.text((NX, NY - 66), 'N', 'carleton', 30, INK)
lay.block((NX - 30, NY - 90, NX + 30, NY + 30))
SX, SY = 1700, 470
for k in range(5):
    x0 = SX + k * 20 * P.s
    if k % 2 == 0: pen.n.d.rectangle([x0 * 2, (SY - 4) * 2, (x0 + 20 * P.s) * 2, (SY + 4) * 2], fill=INK + (255,))
    else: pen.n.d.rectangle([x0 * 2, (SY - 4) * 2, (x0 + 20 * P.s) * 2, (SY + 4) * 2], outline=INK + (255,), width=2)
for k in (0, 50, 100): pen.n.text((SX + k * P.s, SY + 24), str(k), 'footlight', 20, INK)
pen.n.text((SX + 50 * P.s, SY - 24), 'scale of feet', 'footlight', 22, INK)
lay.block((SX - 20, SY - 44, SX + 100 * P.s + 20, SY + 40))
KX, KY = 1640, 580
for i, (k, txt) in enumerate([('st', 'station'), ('tr', 'traverse'), ('sd', 'sounding, feet'), ('cr', 'craymen seen'), ('sp', 'spiders seen')]):
    y = KY + i * 46
    if k == 'st': S.station(pen, (KX, y + 2), '', INK)
    elif k == 'tr':
        for t in range(3): pen.n.d.line([((KX - 24 + t * 18) * 2, y * 2), ((KX - 14 + t * 18) * 2, y * 2)], fill=(150, 40, 30, 230), width=3)
        pen.n.d.ellipse([(KX - 4) * 2, (y - 4) * 2, (KX + 4) * 2, (y + 4) * 2], outline=(150, 40, 30, 255), width=3)
    elif k == 'sd': pen.n.text((KX, y), '9', 'footlight', 26, BLUE)
    elif k == 'cr': D.crayman(pen, (KX, y), 14, INK, seed=3)
    else: I.icon(pen, 'spider', (KX, y), 11, INK, 'symbol', seed=4)
    pen.n.text((KX + 36, y), txt, 'footlight', 24, INK, anchor='lm')
lay.block((KX - 30, KY - 26, KX + 300, KY + 5 * 46))

# ---- the station book, top left: each station, how far from the one before along the passage, what is there
def walk(a, b):
    path, _ = route_through_array(cost, a[::-1], b[::-1], fully_connected=True, geometric=True)
    q = np.array(path, float)
    return np.sum(np.hypot(*np.diff(q, axis=0).T)) / P.s
FT = [None] + [walk(pts[j - 1] if j != SHRINE + 1 else pts[SHRINE - 1], pts[j]) for j in range(1, len(pts))]
TX, TY = 190, 300
pen.n.text((TX, TY - 62), 'STATION BOOK', 'carleton', 36, INK, anchor='lm')
pen.n.text((TX + 4, TY - 22), 'sta.', 'footlight', 20, INK, anchor='lm'); pen.n.text((TX + 70, TY - 22), 'ft', 'footlight', 20, INK, anchor='lm')
pen.n.text((TX + 150, TY - 22), 'remarks', 'footlight', 20, INK, anchor='lm')
pen.n.d.line([(TX * 2, (TY - 6) * 2), ((TX + 520) * 2, (TY - 6) * 2)], fill=INK + (255,), width=3)
for i, (w, txt) in enumerate(ST):
    y = TY + 24 + i * 42
    pen.n.text((TX + 14, y), '%d' % (i + 1), 'footlight', 30, INK, anchor='lm')
    if FT[i]: pen.n.text((TX + 92, y), '%d' % (round(FT[i] / 5) * 5), 'footlight', 26, (150, 40, 30))
    pen.n.text((TX + 150, y), txt, 'footlight', 30, INK, anchor='lm')
for xx in (TX + 52, TX + 132):
    pen.n.d.line([(xx * 2, (TY - 36) * 2), (xx * 2, (TY + 8 * 42 + 8) * 2)], fill=INK + (200,), width=2)
lay.block((TX - 20, TY - 95, TX + 540, TY + 8 * 42 + 20))
pen.n.text((TX + 260, TY + 8 * 42 + 40), 'ft along the passage from the station before (4 from 3)', 'footlight', 18, INK)
lay.block((TX - 20, TY + 8 * 42 + 20, TX + 540, TY + 8 * 42 + 60))

# ---- fourth pass: the hut drawn straight onto the sheet, cut out by its own shape; the shrine (which he
# did not enter) on a leaf torn from his field book and taped on, only its platform drawn, construction
# lines left in
HAND = ("a surveyor's careful field sketch in hard pencil: thin precise lines, measured proportions, light even hatching "
        "for the shadows, a few faint construction lines left in, no smudging, grey pencil only")
e9 = D.shot(9)
def boost(art, k):
    a = np.asarray(art).copy(); a[..., 3] = np.clip(a[..., 3].astype(np.float32) * k, 0, 255).astype(np.uint8); return Image.fromarray(a)
hut = boost(SA.cut_image(SA.cut_drawing(9, 'hut_surveyor', 'hut front', HAND), PENC, height=250, sides={'b': 0.3}, seed=9, shake=0.4), 1.3)
HX, HY = 350, 870
pen.n.layer.alpha_composite(hut.resize((hut.width * 2, hut.height * 2), Image.LANCZOS), (int((HX - hut.width / 2) * 2), int((HY - hut.height / 2) * 2)))
lay.block((HX - hut.width / 2, HY - hut.height / 2, HX + hut.width / 2, HY + hut.height / 2))
lay.place((HX, HY + hut.height / 2 + 18), "3, the hermit's hut, looking %s" % D.compass_word(D.bearing(e9)), 'footlight', 18, PENC, search=30)
bx, by = SA.sight_mark(pen, P, e9, INK, length=34, spread=22, seed=9); lay.block((bx - 8, by - 8, bx + 8, by + 8))
e8 = D.shot(8)
alt = boost(SA.cut_image(SA.cut_drawing(8, 'altar_surveyor', 'shrine platform', HAND), PENC, width=310, sides={'b': 0.25}, seed=8, shake=0.3), 1.9)
b2 = D.card(pen, alt, (600, 1175), angle=1.8, pad=(30, 26, 18, 52), paper=(238, 236, 222), outline='torn', torn_sides='t',
            ruled=(22, (110, 140, 170), (190, 90, 80)), caption=('the shrine from its door, looking %s' % D.compass_word(D.bearing(e8)), 'footlight', 17, PENC, 30),
            wear=[('ring', (0.78, 0.30), 58), ('damp', (1.0, 1.0), 120)], hold=['tape'], seed=8)
lay.block(b2)
# (no mark on the plan for this one: he drew it inside the part he never surveyed, which the plan leaves out)
D.ring(pen, (720, 1030), 60, seed=4, alpha=0.22)                # the same cup, set down again on the sheet

_uy, _ux = np.nonzero(unk)                                     # in the middle of the part he never surveyed
nsx, nsy = 1590, 965; nsw, nsh = S.text_size('not surveyed', 'footlight', 26)   # set by hand: the layout still counts the walls the page leaves out
pen.n.text((nsx, nsy), 'not surveyed', 'footlight', 26, INK); lay.block((nsx - nsw / 2 - 4, nsy - nsh / 2 - 4, nsx + nsw / 2 + 4, nsy + nsh / 2 + 4))

# ---- tips pass (2026-12-18): what the others told him, in the margin by each place
def remark(at, lines, size=24, search=60, spacing=1.2):
    return lay.place_lines(at, lines, 'footlight', size, INK, spacing=spacing, search=search, outside=True)
def lead(box, t, stop=10):
    x, y, w, h = box
    ex = min(max(t[0], x - w / 2 + 4), x + w / 2 - 4); ey = min(max(t[1], y - h / 2 + 4), y + h / 2 - 4)
    L = math.hypot(ex - t[0], ey - t[1]); k = stop / L
    pen.n.stroke([(ex, ey), (t[0] + (ex - t[0]) * k, t[1] + (ey - t[1]) * k)], 1.8, INK, amp=0.15, seed=int(ex), closed=False, taper=False)
remark((nsx - 130, nsy + 62), ['Hollis walked in on his feet and the', 'walls shot him. Arrows, chest high.'], size=22, search=40)
# the swim from 5 to 6
b6 = remark((1065, 628), ['air in the roof here and there.', 'after each breath look which', 'way you face'], size=24, search=40)
lead(b6, (pts[5][0] - 4, pts[5][1] + 60), stop=8)
# the bones at the deep pool, a sign like his others
bp = P.T((-215.3, -277.8))
bx_, by_ = lay.spot(bp, 30, 30, search=30)
I.icon(pen, 'skull', (bx_, by_), 11, INK, 'symbol', seed=994); lay.block((bx_ - 16, by_ - 16, bx_ + 16, by_ + 16))
bb = remark((1040, 1065), ['bones at the deep pool. long swim,', 'and no climbing back out'], size=22, search=40)
lead(bb, (bx_ - 12, by_ + 10), stop=6)
# the crayman, as the bestiary has it
B.entry(pen, lay, (826, 860), 'crayman', 'CRAYMAN.',
        ['Breathes the water, so the', 'pools are his. Turns slow;', 'get round behind him. Face', 'on he parries a sword like',
         "a fencing master, and dead", "he's too heavy to shift.", "The spiders won't follow", 'you into the water.'],
        'footlight', 22, INK, title_font='carleton', title_size=28, pic_w=220, pic_h=200, side='left', seed=171, search=60)
# lore/doodle pass (2026-12-18): the singers above, and his chain between two pins, top middle
sx_, sy_, sw_, sh_ = remark((960, 195), ['The singers above drowned out', 'my chain all evening.'], size=24, search=60)
cx_, cy_ = lay.spot((sx_ - 50, sy_ + sh_ / 2 + 34), 150, 52, search=40)
lay.block(TD.survey_chain(pen, (cx_ - 62, cy_ - 6), (cx_ + 62, cy_ - 6), INK, seed=181, w=1.4, sag=0.1))
paper = S.survey(seed=29)
S.finish(pen, paper, [(unk, 'unknown:70', 13)]).save(os.path.join(S.ART, 'out', 'm17_frag.png')); print('ok')
