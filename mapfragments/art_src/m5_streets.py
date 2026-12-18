"""the streets the assassins lead you through (Assassins), page A (2026-12-18, two-page split): a night
watchman's beat plan, the kind a fence buys off a bent watchman. The Watch's printed form on cheap grey paper
(printer's black capitals, ruled border, the form's fields), the streets drawn in by the watchman in blue-black
ink with a quick pen: every street and square from New Market and the river up through the Old Quarter and
Riverside to Hightowne (the lowest floor at each spot from the level: streets left white, the blocks between
them shaded, the water in wavy lines, the bridges over it), the lamp posts as small rings, the quarters
written in his narrow hand. The big house at the end is only its outer wall (its inside is page B,
m5b_assassins.py). Nothing on the lower docks is marked (treasure note 5b owns the footlocker there) and
nothing in the house (5a)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, helpers_b as B, tips_e as E
import cv2, numpy as np

M = G.Mission(5)
INK, PRINT = (34, 44, 74), (28, 28, 30)              # watch-house ink (blue-black), the printer's black
F, FP = 'reenie', 'caps'                              # the watchman's hand, the printed form
WORLD = (-100, 262, -460, 212)                        # x0, x1, y0, y1: the whole town part of the level
polys = [p for p in M.select(medium=None) if p['automap'] is not None
         and WORLD[0] <= min(v[0] for v in p['verts']) and WORLD[2] <= min(v[1] for v in p['verts'])]
P = G.Panel(polys, (110, 112, 2100, 112 + (WORLD[1] - WORLD[0]) * 1990 / (WORLD[3] - WORLD[2])), pad=10, world=WORLD)
pen = S.Pen2('scratch', col=INK, width=2.4)

def in_house(p): return 'Mansion' in ' '.join(M.chain(p))
street, indoor, water, bridge = E.lowest_floors(M, P, polys, skip=in_house)
P.mask([p for p in polys if p['out'] and p['medium'] != 2 and not in_house(p)])   # (unused) so herezones sees the streets as floor drawn on this page
house = P.mask(M.select(rooms=r'L1 \(|Front Gate|Garden|Yard', z=(25, 80)), close=15, clip=False)
house = E.fill_holes(cv2.morphologyEx(house, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)), 2000)
street = cv2.subtract(street, cv2.dilate(house, np.ones((5, 5), np.uint8)))
street = cv2.morphologyEx(street, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
street = cv2.morphologyEx(street, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
water = cv2.subtract(water, house)
# the blocks: everything inside the town that isn't street or water (the insides of houses are not his business)
town = E.fill_holes(cv2.morphologyEx(cv2.bitwise_or(cv2.bitwise_or(street, indoor), water), cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8)), 4000)
town = cv2.subtract(town, cv2.dilate(house, np.ones((9, 9), np.uint8)))
blocks = cv2.subtract(cv2.subtract(town, street), water)
blocks = cv2.morphologyEx(blocks, cv2.MORPH_OPEN, np.ones((11, 11), np.uint8))   # no slivers along the town's edge

E.hatch(pen.c, blocks, INK, spacing=8, angle=40, width=1.3, alpha=125, seed=3)
pen.walls(street, eps=1.8, min_area=90, seed=5)
pen.walls(cv2.bitwise_or(water, bridge), eps=1.8, min_area=60, seed=9)
pen.wash(water, (70, 90, 130), alpha=0.22, seed=7)
G.water_hatch(pen.c, water, spacing=10, amp=1.8, col=INK, width=1.6, seed=7)
for i, c in enumerate(K.contours(house, eps=2.5, min_area=400)):      # the big house: its outer wall only, heavy
    pen.c.stroke(c, 4.2, INK, amp=0.9, seed=60 + i)
for (x, y, z, yaw, nm) in M.objects(r'LampPost'):                    # the lamp posts he lights his way by
    q = P.T((x, y))
    if 0 <= int(q[1]) < G.H and 0 <= int(q[0]) < G.W and not house[int(q[1]), int(q[0])]:
        E.lamp(pen.n, q, INK, r=7.5, width=2.0)

# ---- the Watch's printed form: ruled border, the heading and fields in the free corner under the house
d = pen.n.d
d.rectangle([92 * 2, 96 * 2, (G.W - 92) * 2, (G.H - 96) * 2], outline=PRINT + (255,), width=6)
d.rectangle([102 * 2, 106 * 2, (G.W - 102) * 2, (G.H - 106) * 2], outline=PRINT + (255,), width=2)
hx = (P.T((140, -460))[0] + P.T((140, -200))[0]) / 2                 # the middle of the corner under the house
hy = 935
pen.n.text((hx, hy + 10), 'THE CITY WATCH', FP, 50, PRINT)
pen.n.text((hx, hy + 66), 'BEAT PLAN, NIGHT ROUNDS', FP, 28, PRINT)
E.printed_rule(pen.n, hx - 330, hx + 330, hy + 96, PRINT, 2.0, double=True)
FX = hx - 330
fields = [('BEAT No.', '9', hy + 150), ('WARD', 'Riverside to Hightowne', hy + 204), ('KEY', 'lamp post', hy + 258)]
for lab, val, y in fields:
    w, h = S.text_size(lab, FP, 22)
    pen.n.text((FX + w / 2, y), lab, FP, 22, PRINT)
    E.printed_rule(pen.n, FX + w + 10, hx + 330, y + 14, PRINT, 1.0)
    S.hand_text(pen, (FX + w + 30 + (30 if lab == 'KEY' else 0) + S.text_size(val, F, 36)[0] / 2, y - 4), val, F, 36, INK, 0.8, seed=len(val))
E.lamp(pen.n, (FX + S.text_size('KEY', FP, 22)[0] + 34, hy + 250), INK, r=7.5, width=2.0)
pen.n.text((hx, hy + 312), 'TO BE CARRIED ON THE ROUND AND HANDED IN', FP, 17, PRINT)
pen.n.text((hx, hy + 336), 'AT THE WATCH HOUSE BEFORE DAWN', FP, 17, PRINT)

lay = S.Layout(pen)
lay.block((hx - 350, hy - 30, hx + 350, hy + 350))
lay.occ[house > 0] = 25; lay.ii = None                 # the house is written in by hand below, nothing else on it

# ---- his writing: the quarters, the river, the shop where the night started, the big house
def centre(rx, **kw):
    ps = M.select(rooms=rx, **kw)
    xs = [v[0] for p in ps for v in p['verts']]; ys = [v[1] for p in ps for v in p['verts']]
    return ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
for rx, txt, sz in [(r'^Hightowne', 'Hightowne', (40, 36, 32)), (r'^New Market', 'New Market', (40, 36, 32)),
                    (r'^Riverside', 'Riverside', (38, 34, 30)), (r'^North Gate', 'North Gate', (34, 30, 27)),
                    (r'^Central Square', 'Central Sq.', (34, 30)), (r'^East Side', 'East Side', (34, 30)),
                    (r'^Southie', 'Southie', (34, 30)), (r'^Warfs', 'the wharfs', (34, 30)),
                    (r'^Downtowne|^Home Turf|^Industrial', 'Downtowne', (40, 36, 32))]:
    B.place_clear(lay, P.T(centre(rx)), txt, F, sz, INK, search=120, jitter=0.6, seed=len(txt))
oq = P.T(centre(r'Old Quarter'))
B.place_clear(lay, oq, 'OLD QUARTER', F, (52, 46, 40), INK, search=160, jitter=0.6, seed=4)
wl = cv2.connectedComponentsWithStats((water > 0).astype(np.uint8))
big = 1 + int(np.argmax(wl[2][1:, cv2.CC_STAT_AREA]))      # the river: by its longest stretch of water
st = wl[2][big]; rv = (st[0] + st[2] * 0.3, st[1] + st[3] + 26)                      # under its left end
B.place_clear(lay, rv, 'river', F, (32, 28), INK, search=50, jitter=0.6, seed=6)
fk = P.T(centre(r'^FarkusShop'))
lay.callout(fk, "Farkus's shop", (fk[0] - 170, fk[1] + 50), F, 32, INK, bend=0.2, jitter=0.6, seed=8, width=2)
hm = np.nonzero(house); hc = (hm[1].mean(), hm[0].mean())
for k, ln in enumerate(['the big house.', 'private guard, not our beat']):      # written across the middle of it
    S.hand_text(pen, (hc[0], hc[1] - 26 + k * 56), ln, F, 40, INK, 0.7, seed=11 + k)
gt = P.T(centre(r'^Front Gate'))
B.place_clear(lay, (gt[0], gt[1] + 60), 'gate', F, (34, 30), INK, search=60, jitter=0.6, seed=12)

paper = S.cheap(seed=55)
S.finish(pen, paper).save(os.path.join(S.ART, 'out', 'm5_frag.png')); print('ok')
