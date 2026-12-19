"""The street round Lord Bafford's manor and the drains under it (Bafford), page A, sold (two-pages pass,
2026-12-18): drawn by a rat-catcher who works the drains of that quarter and was shut out of the manor by its
steward, for a fence who pays for such things. On the back of one of his own handbills (cheap grey-white paper,
the bill's big type and its woodcut rat showing through backwards, a grease spot or two, folded once), in a stub
of black grease pencil, the drains and their iron lids in the red raddle he marks bait holes with, in his rough
hand (Covered By Your Grace). The street at the lowest floor everywhere (from the level), the blocks of houses
hatched, the manor only its outer wall with the lord's name across it (inside is no business of his: the
cellars are page B, m2b_cellars.py, found by the well house); the drains under the street dashed, the lids
ringed, the well house where the well goes down to the water under the house; the deep drain where the spiders
are, the guards on the gate and by the well. Left off for treasure note 2b: the flooded room past the wooden
door in the drain under the south street (not drawn) and its switch."""
import sys, os, math, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, tips_e as E, tips_g as TG
import cv2, numpy as np

M = G.Mission(2)
BAS = r'^Basement|ActuallyBasement|ConversationTrigger|EnterBasement'
MANOR = r'1st Floor|2nd Floor|^Courtyard|Carriage'
WORLD = (-125, 158, -205, 172)
polys = [p for p in M.select(medium=None, exclude=BAS) if -25 <= p['z'] <= 40]
P = G.Panel(polys, (630, 95, 2120, 1300), pad=10, world=WORLD)
GR, RD = TG.GREASE, TG.RADDLE
pen = TG.Grease(GR, width=4.4)
F = 'grace'

def in_manor(p): return bool(re.search(MANOR, ' | '.join(M.chain(p))))
def flooded_room(p):                                   # treasure note 2b's room past the wooden door
    cx = sum(v[0] for v in p['verts']) / len(p['verts']); cy = sum(v[1] for v in p['verts']) / len(p['verts'])
    return 104 <= cx <= 130 and 4 <= cy <= 26
street, indoor, water, bridge = E.lowest_floors(M, P, polys, skip=in_manor)
P.mask([p for p in polys if p['out'] and p['medium'] == 1 and not in_manor(p)])      # (unused) so herezones sees the street as floor drawn here
manor = P.mask([p for p in polys if in_manor(p)], close=11)
manor = E.fill_holes(cv2.morphologyEx(manor, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8)), 3000)
x0, y0 = [int(v) for v in P.T((WORLD[0], WORLD[2]))]; x1, y1 = [int(v) for v in P.T((WORLD[1], WORLD[3]))]
town = np.zeros_like(street); cv2.rectangle(town, (x0, y0), (x1, y1), 255, -1)
street = cv2.subtract(cv2.morphologyEx(street, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), cv2.dilate(manor, np.ones((5, 5), np.uint8)))
blocks = cv2.subtract(cv2.subtract(town, street), cv2.dilate(manor, np.ones((9, 9), np.uint8)))
blocks = cv2.morphologyEx(blocks, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
drains = [p for p in M.select(medium=2, exclude=BAS) if -25 <= p['z'] <= -5 and not in_manor(p) and not flooded_room(p)]
md = P.mask(drains, close=5)
P.mask(drains)                                          # (unused) the drains are drawn floor too

# ---- the drawing: blocks hatched in grease, their fronts outlined; the manor's wall heavy; the drains in raddle
E.hatch(pen.c, blocks, GR, spacing=11, angle=50, width=1.6, alpha=120, seed=3, wobble=0.8)
pen.walls(blocks, eps=2.2, min_area=200, seed=5, width=4.4)
pen.walls(manor, eps=2.5, min_area=1000, seed=9, width=7.0)
for i, c in enumerate(K.contours(md, eps=1.8, min_area=60)):
    pen.raddle(c, seed=40 + i * 5, closed=True, width=4.4, dashed=True)
G.water_hatch(pen.n, md, spacing=12, amp=1.4, col=RD, width=1.4, seed=7)
lay = S.Layout(pen, plan=cv2.bitwise_or(blocks, manor))
J = 0.7
def say(at, s, size, seed=0, search=60, outside=False, col=GR):
    return lay.place(at, s, F, size, col, jitter=J, seed=seed, search=search, outside=outside)
def lines(at, ls, size=34, seed=0, search=100, col=GR, outside=True, align='c'):
    return lay.place_lines(at, ls, F, size, col, spacing=1.0, jitter=J, seed=seed, search=search, outside=outside, align=align)

# ---- the lids of the drains, ringed; the well house
LIDS = [(x, y) for (x, y, z, yaw, nm) in M.objects(r'Manhole') if -5 < z < 20]
for i, (x, y) in enumerate(LIDS): lay.block(TG.manhole(pen, P.T((x, y)), 13, seed=60 + i * 3))
wh = P.T((89.0, 56.0))
# ---- the manor: the lord's name across it and why he never went in
hm = np.nonzero(manor); hc = (hm[1].mean(), hm[0].mean())
lay.occ[manor > 0] = 25; lay.ii = None                 # written in by hand below, nothing else on it
S.hand_text(pen, (hc[0], hc[1] - 110), "LORD BAFFORD'S", F, 62, GR, J, 1)
for k, ln in enumerate(['his steward sets his own traps', 'he says. shut the door on me']):
    S.hand_text(pen, (hc[0], hc[1] - 40 + k * 44), ln, F, 34, GR, J, 2 + k)

# ---- his notes: down the left margin, and the well's inside the wall over it (it goes down under the house)
lines((380, 200), ['the lords street', 'and the drains under it'], 46, seed=40, search=30)
lay.block(TG.rat(pen, (420, 375), 62, GR, seed=41, width=4.2))
lines((370, 470), ['J. Pell, ratter', 'Old Quarter'], 30, seed=42, search=30)
lx, ly, lw, lh = lines((400, 580), ['lid of a drain'], 30, seed=43, search=20, align='l')
TG.manhole(pen, (lx - lw / 2 - 30, ly), 13, seed=44); lay.block((lx - lw / 2 - 48, ly - 18, lx - lw / 2 - 12, ly + 18))
lx, ly, lw, lh = lines((400, 632), ['the drains'], 30, seed=45, search=20, align='l')
pen.raddle([(lx - lw / 2 - 64, ly), (lx - lw / 2 - 12, ly)], seed=46, width=3.6, dashed=True); lay.block((lx - lw / 2 - 70, ly - 10, lx - lw / 2 - 8, ly + 10))
gt = P.T((0.0, -138.0))
gx, gy, gw, gh = lines((390, 800), ['guards on the gate.', 'they moved me on twice'], 34, seed=10, search=40)
pen.n.arrow((gx + gw / 2 + 8, gy - 6), (gt[0] - 12, gt[1] + 6), GR, 2.6, seed=11, bend=-0.15)
sp = P.T((122.0, -16.0))                                # the deep drain and its spiders: a raddle cross on it
for d_ in (1, -1): pen.raddle([(sp[0] - 12, sp[1] - 12 * d_), (sp[0] + 12, sp[1] + 12 * d_)], seed=20 + d_, width=4.6)
lay.block((sp[0] - 16, sp[1] - 16, sp[0] + 16, sp[1] + 16))
sx, sy, sw, sh = lines((390, 1000), ['spiders in the deep drain.', 'I dont send the dogs down there'], 32, seed=21, search=40)
pen.n.stroke([(sx + sw / 2 + 8, sy + 4), (sp[0] - 16, sp[1] + 2)], 2.0, GR, amp=0.4, seed=22, closed=False)
dl = P.T((140.0, -87.0)) if any(abs(x - 140) < 3 for x, y in LIDS) else P.T(LIDS[0])
dx, dy, dw, dh = lines((390, 1190), ['the drains run under the street.', 'lift any of the iron lids'], 34, seed=12, search=40, col=RD)
pen.n.arrow((dx + dw / 2 + 8, dy + 4), (dl[0] - 16, dl[1] + 2), RD, 2.6, seed=13, bend=0.1)
WL = ['the well in the well house goes down', 'to the water under the house. swim it', 'and you come up in his cellars.', "one of the lord's men stands by it"]
for k, ln in enumerate(WL): S.hand_text(pen, (wh[0] - 120, wh[1] - 250 + k * 44), ln, F, 32, GR, J, 30 + k)   # inside the wall, over the well
pen.n.arrow((wh[0] - 30, wh[1] - 250 + 3 * 44 + 22), (wh[0] - 4, wh[1] - 18), GR, 2.8, seed=31, bend=0.1)

paper = TG.handbill(seed=61)
S.finish(pen, paper, []).save(os.path.join(S.ART, 'out', 'm2_frag.png')); print('ok', round(P.s, 2))
