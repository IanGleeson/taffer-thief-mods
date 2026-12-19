"""the cathedral grounds (Return to the Cathedral), page A (sold): drawn from memory for the fence by an old woman
who kept the candle stall at the cathedral gate until the Quarter was walled up. Faded blue-black ink in an old,
unsteady school hand (Cedarville Cursive) on the soft yellow paper she wrapped her candles in (grease spots, drips
of wax, creased where the string went round a bundle). The plan turned so the gate from the street is on the left.
Outside pass (2026-12-19, user: page A covered little and redrew the game's own cathedral page): the outside of the
walled-up quarter as she knew it. The yard all round the cathedral with the gateway from the street (dashed, it is
shut now) and her stall; the cathedral itself and St. Yora's only as their outer walls, washed (she never went in;
filled by hand, not through Panel.mask, so 'you are here' lights neither on this page); the brothers' garden behind
the cathedral dashed (seen over the wall); the lane behind the cloister and the cloister gate; and the brothers'
cemetery, every stone drawn, which she knew from the one day a year the brothers let the Quarter in with candles
for the graves. The cloister between is not drawn: only the way the candle-carriers were walked, dotted, from the
cloister gate to the cemetery gate, and the chapels' names where she saw them over the crowd (their plans are on
page B, m11b_passages.py, and the game's own outer-buildings page).
Kept from the earlier page: the great doors and the four empty places round them, the dead in the yard (a blade
drops them for a while, fire or the brothers' water finishes them), the pilgrims' way out through the back, her
stall, the pilgrims' print of the cathedral front (shot 19) that she sold, not burnt (that was the brother's copy).
Nothing marked for loot (notes 11a-d own the cup, the roof, the cemetery hammers and the bell-room necklace: the
cemetery's stones are all drawn alike, none singled out)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, shotart as SA, helpers_b as B, tips_e as E, tips_j as J, helpers_c as C
import cv2, numpy as np
from PIL import Image

M = G.Mission(11)
INK = (54, 58, 90)                                    # cheap blue-black ink gone grey
F, JIT = 'cedar', 1.1
yard = M.select(rooms=r'^Out_Cathedral', z=(-2, 10))
gard = M.select(rooms=r'^(Garden|FirstOutOfCath)', z=(-10, 10))
cem = M.select(rooms=r'^(Cemetery|Martello_Grave|Renault_Grave|Cemetery_Gate)', z=(-10, 8))
lane = M.select(rooms=r'^Out_Cloister', z=(-14, 6))
cath = M.select(rooms=r'(^|\| )Cathedral( \||$)', medium=None)
yora = M.select(rooms=r'^St_Yoras', medium=None)
WORLD = (-270, 162, -146, 134)                        # x0, x1, y0, y1: the cemetery on the right to the gate from the street on the left
P = G.Panel(yard + cem, (110, 110, 2100, 1340), pad=0, rot=90, world=WORLD)
pen = S.Pen2('shaky', col=INK, width=2.8)


def keep_big(m, area):
    n_, lab, stt, _ = cv2.connectedComponentsWithStats(m)
    return (np.isin(lab, [j for j in range(1, n_) if stt[j, cv2.CC_STAT_AREA] > area]) * 255).astype(np.uint8)


def by_hand(polys, close, grow_out):
    """A building's footprint filled by hand (she draws only its outside; not through Panel.mask, so 'you are here'
    does not light the inside on this page)."""
    m = np.zeros((G.H, G.W), np.uint8)
    for p in polys: cv2.fillPoly(m, [np.array([P.T(v) for v in p['verts']], np.int32)], 255)
    m = E.fill_holes(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((close, close), np.uint8)), 3000)
    return cv2.subtract(m, cv2.dilate(grow_out, np.ones((3, 3), np.uint8)))


my = keep_big(P.mask(yard, close=5), 300)
mg = keep_big(P.mask(gard, close=5), 300)
mm = keep_big(P.mask(cem, close=7), 300)
ml = keep_big(P.mask(lane, close=7), 300)
mc = keep_big(by_hand(cath, 17, my | mg), 2000)
mo = keep_big(by_hand(yora, 17, my | mg), 2000)
# the gateway from the street (dashed: shut now), filled by hand too
gw = np.zeros((G.H, G.W), np.uint8)
cv2.fillPoly(gw, [np.array([P.T(v) for v in ((122, -15), (158, -15), (158, 15), (122, 15))], np.int32)], 255)

pen.walls(my, eps=2.0, min_area=300, seed=5)
pen.walls(mm, eps=2.0, min_area=300, seed=6)
pen.walls(ml, eps=2.0, min_area=300, seed=8)
pen.walls(mc, eps=2.0, min_area=2000, seed=7)
pen.wash(mc, (96, 100, 130), alpha=0.16, seed=3)
pen.walls(mo, eps=2.4, min_area=2000, seed=12)
pen.wash(mo, (96, 100, 130), alpha=0.12, seed=4)
pen.walls(mg, eps=2.0, min_area=300, seed=9, dashed=True)
pen.walls(gw, eps=2.0, min_area=300, seed=11, dashed=True)

lay = S.Layout(pen, safe=(130, 120, G.W - 130, G.H - 110), plan=my | mg | mc | mm | ml | mo)


def say(at, s, size, seed=0, search=60, outside=False, angle=0):
    return lay.place(at, s, F, size, INK, jitter=0 if angle else JIT, seed=seed, search=search, outside=outside, angle=angle)


def lines(at, ls, size, seed=0, search=60, align='l', outside=True):
    return lay.place_lines(at, ls, F, size, INK, spacing=1.12, jitter=JIT, seed=seed, search=search, align=align, outside=outside)


# the feast day, under the cemetery (written first: the labels round it find their own room)
lines((1818, 1222), ['Once a year the brothers opened', 'the cloister gate and let the Quarter', 'through with candles for the graves.', 'I sold more that day than all winter.'], 22, seed=54, search=20)
# ---- the cemetery: every stone, small (none singled out)
for i, (x, y, z, yaw, nm) in enumerate(M.objects(r'gravestone|graveobelisk|graveDeath', bbox=(-270, -165, -20, 90))):
    t = P.T((x, y)); C.draw_gravestone(pen, t, 8, INK, seed=140 + i, w=1.7); lay.block((t[0] - 8, t[1] - 9, t[0] + 8, t[1] + 8))
# the cemetery gate and the cloister gate: a pair of leaves each
for i, (a, b) in enumerate((((-170.0, 9.0), (-170.0, 15.0)), ((-114.0, 83.5), (-122.0, 83.5)))):
    pa, pb = P.T(a), P.T(b)
    pen.n.stroke([pa, pb], 3.2, INK, amp=0.3, seed=60 + i, closed=False)
    lay.block((min(pa[0], pb[0]) - 10, min(pa[1], pb[1]) - 10, max(pa[0], pb[0]) + 10, max(pa[1], pb[1]) + 10))

# ---- the way the candle-carriers were walked, dotted: in at the cloister gate, along, up to the cemetery gate
ROUTE = [(-118.0, 92.0), (-118.0, 80.0), (-140.0, 80.5), (-160.0, 79.0), (-163.0, 60.0), (-163.0, 35.0), (-164.0, 14.0), (-174.0, 12.0)]
pts = [P.T(v) for v in ROUTE]
dense = []
for a, b in zip(pts, pts[1:]):
    n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 4))
    dense += [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n)]
for k in range(0, len(dense) - 3, 5):
    pen.n.stroke(dense[k:k + 3], 2.8, INK, amp=0.2, seed=200 + k, closed=False)
pen.n.arrow(dense[-6], P.T((-176.0, 12.0)), INK, 2.6, seed=209, bend=0)
for q in dense: lay.block((q[0] - 6, q[1] - 6, q[0] + 6, q[1] + 6))

# ---- the great doors: two leaves at the cathedral's front, with the four empty places round them
dr = P.T((80.5, 0.0))
for k in (-1, 1):
    pen.n.stroke([(dr[0] - 5, dr[1] + k * 2), (dr[0] - 5, dr[1] + k * 12), (dr[0] + 5, dr[1] + k * 12), (dr[0] + 5, dr[1] + k * 2)], 2.4, INK, amp=0.5, seed=20 + k, closed=False)
for (wx, wy) in ((85.5, -4.4), (85.4, 4.5), (83.8, 2.8), (83.8, -2.7)):          # the four wards, as she saw them: empty
    q = P.T((wx + 3.0, wy * 2.2))
    pen.n.stroke([(q[0] + 4 * math.cos(a), q[1] + 4 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 10)[:-1]], 1.8, INK, amp=0.3, seed=int(wy * 10), closed=True)
lay.block((dr[0] - 12, dr[1] - 24, dr[0] + 28, dr[1] + 24))
ce_ = P.T((40.0, 0.0))                                  # the middle of the nave
S.hand_text(pen, ce_, 'the Cathedral', F, 40, INK, JIT, 1)
w_, h_ = S.text_size('the Cathedral', F, 40); lay.block((ce_[0] - w_ / 2, ce_[1] - h_ / 2 - 6, ce_[0] + w_ / 2, ce_[1] + h_ / 2 + 6))
lay.callout((dr[0] - 10, dr[1] - 14), 'the great doors', (dr[0] - 100, dr[1] - 120), F, 28, INK, bend=0.2, jitter=JIT, seed=2, width=2, outside=False)
gx_, gy_ = P.T((140.0, 0.0))
say((gx_, gy_ - 110), 'the gate', 30, seed=3, search=10, outside=True)
lay.place_lines((gx_ - 4, gy_ + 26), ['from the', 'street'], F, 24, INK, spacing=1.1, jitter=JIT, seed=4, search=20, outside=False, align='c')
# her stall, just inside the gate
st = P.T((106.0, 21.0))
lay.block(J.candle(pen, (st[0], st[1]), 28, INK, seed=30, w=2.2))
say((st[0] - 4, st[1] + 50), 'my stall', 26, seed=31, search=20)
say(P.T((50.0, 50.0)), 'the yard', 30, seed=8, search=30)
gc = P.T((-40.0, -40.0))
lay.place_lines(gc, ["the brothers'", 'garden'], F, 28, INK, spacing=1.1, jitter=JIT, seed=5, search=60, outside=False, align='c')
ys_, xs_ = np.nonzero(mo)
say((xs_.mean(), ys_.mean()), "St. Yora's", 32, seed=9, search=60)
ys_, xs_ = np.nonzero(mm)
say((xs_.mean(), ys_.min() - 40), "the brothers' graves", 36, seed=10, search=40, outside=True)
ys_, xs_ = np.nonzero(ml)
say((xs_.mean(), ys_.mean() + 10), 'the lane behind', 26, seed=12, search=40)
cg = P.T((-118.0, 84.0))
lay.callout((cg[0] + 8, cg[1] + 4), 'the cloister gate', (cg[0] - 230, cg[1] + 70), F, 26, INK, bend=-0.2, jitter=JIT, seed=13, width=2, outside=True)
# the chapels round the cloister, by name only, where she saw them over the crowd
for nm, w in (("St. Vale's", (-128.0, 35.0)), ("St. Jenel's", (-70.0, 50.0)), ("St. Tennor's", (-120.0, -27.0))):
    say(P.T(w), nm, 24, seed=int(abs(w[0])), search=50)
lines((1250, 775), ['The cloister. We went through it in', 'a line, and the brothers saw that', 'nobody wandered off.'], 24, seed=55, search=40)

# ---- title, top right
lay.place((1720, 200), 'The Cathedral grounds', F, 58, INK, jitter=JIT, seed=40, search=0)
lines((1720, 282), ['when I kept the candle', 'stall at the gate'], 28, seed=41, search=10, align='c')

# ---- the pilgrims' print she sold, pasted on (bottom left, under the yard)
eng = SA.cut_image(os.path.join(SA.STYLED, '19_facade_print.png'), (34, 30, 28), width=280, seed=19)
card = B.print_card(eng, paper_col=(236, 230, 212), border=14, seed=19)
lab = Image.new('RGBA', (card.width, 40), (236, 230, 212, 255))
from PIL import ImageDraw, ImageFont
ImageDraw.Draw(lab).text((card.width / 2, 20), 'THE CATHEDRAL, FROM THE YARD', font=ImageFont.truetype(K.FONT['caps'], 18), fill=(40, 34, 30, 255), anchor='mm')
both = Image.new('RGBA', (card.width, card.height + 36), (0, 0, 0, 0)); both.alpha_composite(card, (0, 0)); both.alpha_composite(lab, (0, card.height - 4))
both = B.ring_stain(both, c=(both.width * 0.7, both.height * 0.3), r=56, strength=0.25, seed=19)
EX, EY = 345, 1170
cw, ch = B.place_card(pen, both, (EX, EY), angle=-2.5)
lay.block((EX - cw / 2 - 10, EY - ch / 2 - 10, EX + cw / 2 + 10, EY + ch / 2 + 10))
lines((EX + cw / 2 + 190, EY + 40), ['The Cathedral, before', 'it was shut. We sold', 'these at the stall.'], 25, seed=42, search=20)

# ---- her notes
lines((480, 215), ['My nephew went over the wall last winter.', 'He says the dead walk in the yard now,', 'and a blade only puts them down for a while.', "Fire finishes them, or the brothers' water."], 25, seed=51, search=10)
fx, fy, fw, fh = lines((440, 445), ['Four empty places in the stone round the', 'great doors. Nobody in the Quarter could', 'tell me what they were for.'], 23, seed=50, search=10)
wd = P.T((85.0, -5.0)); pen.n.arrow((fx + 30, fy + fh / 2 + 6), (wd[0] - 6, wd[1] - 12), INK, 2.0, seed=53, bend=0.15)
lines((1700, 440), ['The pilgrims came in at the front', 'and went out the back, through', "the brothers' garden and the cloister."], 24, seed=52, search=40, align='c')

paper = J.candlewrap(seed=71)
S.finish(pen, paper, []).save(os.path.join(S.ART, 'out', 'm11_frag.png')); print('ok')
