"""the cathedral yard (Return to the Cathedral), page A (2026-12-18, two-page split, sold): drawn from memory for
the fence by an old woman who kept the candle stall at the cathedral gate until the Quarter was walled up. Faded
blue-black ink in an old, unsteady school hand (Cedarville Cursive) on the soft yellow paper she wrapped her candles
in (grease spots, drips of wax, creased where the string went round a bundle). The plan turned so the gate from
the street is on the left: the gateway (dashed, it is shut now), the yard all round the cathedral, the cathedral
itself only as its walls with the great doors marked, the brothers' garden behind it dashed (she saw it over the
wall) and the way on to the cloister. Her stall by the gate as a candle. The pilgrims' print of the cathedral front
(shot 19), moved here from the winter passages page in the two-pages pass (the front is on this page), as the print
she sold at the stall: not burnt, that was the brother's copy. Her notes: the four empty places round the doors,
the dead in the yard (a blade drops them for a while, fire or the brothers' water finishes them), the pilgrims'
way out through the back. Nothing marked for loot (notes 11a-d own the cup, the roof, the cemetery hammers and the
bell-room necklace). The winter passages under the cloister are page B, m11b_passages.py."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, shotart as SA, helpers_b as B, tips_e as E, tips_j as J
import cv2, numpy as np
from PIL import Image

M = G.Mission(11)
INK = (54, 58, 90)                                    # cheap blue-black ink gone grey
F, JIT = 'cedar', 1.1
yard = M.select(rooms=r'^Out_Cathedral')
gard = M.select(rooms=r'^(Garden|FirstOutOfCath)')
cath = M.select(rooms=r'(^|\| )Cathedral( \||$)', medium=None)
WORLD = (-70, 160, -112, 62)                          # x0, x1, y0, y1: the garden behind to the gate from the street
P = G.Panel(yard, (130, 230, 1640, 1330), pad=0, rot=90, world=WORLD)
pen = S.Pen2('shaky', col=INK, width=3.0)

my = P.mask(yard, close=5)
mg = P.mask(gard, close=5)
# the cathedral's walls: its footprint filled by hand (she draws only its outside; not through Panel.mask, so
# 'you are here' does not light the inside on this page)
mc = np.zeros((G.H, G.W), np.uint8)
for p in cath: cv2.fillPoly(mc, [np.array([P.T(v) for v in p['verts']], np.int32)], 255)
mc = E.fill_holes(cv2.morphologyEx(mc, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8)), 3000)
mc = cv2.subtract(mc, cv2.dilate(my, np.ones((3, 3), np.uint8)))
# the gateway from the street (dashed: shut now), filled by hand too
gw = np.zeros((G.H, G.W), np.uint8)
cv2.fillPoly(gw, [np.array([P.T(v) for v in ((122, -15), (158, -15), (158, 15), (122, 15))], np.int32)], 255)

pen.walls(my, eps=2.0, min_area=300, seed=5)
pen.walls(mc, eps=2.0, min_area=2000, seed=7)
pen.wash(mc, (96, 100, 130), alpha=0.16, seed=3)
pen.walls(mg, eps=2.0, min_area=300, seed=9, dashed=True)
pen.walls(gw, eps=2.0, min_area=300, seed=11, dashed=True)

lay = S.Layout(pen, plan=my | mg | mc)
def say(at, s, size, seed=0, search=60, outside=False, angle=0):
    return lay.place(at, s, F, size, INK, jitter=0 if angle else JIT, seed=seed, search=search, outside=outside, angle=angle)
def lines(at, ls, size, seed=0, search=60, align='l', outside=True):
    return lay.place_lines(at, ls, F, size, INK, spacing=1.12, jitter=JIT, seed=seed, search=search, align=align, outside=outside)

# ---- title, top right
lay.place((1900, 250), 'The Cathedral yard', F, 60, INK, jitter=JIT, seed=40, search=0)
lines((1900, 330), ['as it was when I kept', 'the candle stall at the gate'], 30, seed=41, search=10, align='c')

# ---- the great doors: two leaves at the cathedral's front, with the four empty places round them
dr = P.T((80.5, 0.0))
for k in (-1, 1):
    pen.n.stroke([(dr[0] - 6, dr[1] + k * 2), (dr[0] - 6, dr[1] + k * 16), (dr[0] + 6, dr[1] + k * 16), (dr[0] + 6, dr[1] + k * 2)], 2.6, INK, amp=0.5, seed=20 + k, closed=False)
for (wx, wy) in ((85.5, -4.4), (85.4, 4.5), (83.8, 2.8), (83.8, -2.7)):          # the four wards, as she saw them: empty
    q = P.T((wx + 3.0, wy * 2.2))
    pen.n.stroke([(q[0] + 5 * math.cos(a), q[1] + 5 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 10)[:-1]], 2.0, INK, amp=0.3, seed=int(wy * 10), closed=True)
lay.block((dr[0] - 14, dr[1] - 30, dr[0] + 34, dr[1] + 30))
ce_ = P.T((38.0, 0.0))                                  # the middle of the nave
S.hand_text(pen, ce_, 'the Cathedral', F, 56, INK, JIT, 1)
w_, h_ = S.text_size('the Cathedral', F, 56); lay.block((ce_[0] - w_ / 2, ce_[1] - h_ / 2 - 6, ce_[0] + w_ / 2, ce_[1] + h_ / 2 + 6))
lay.callout((dr[0] - 12, dr[1] - 18), 'the great doors', (dr[0] - 130, dr[1] - 140), F, 32, INK, bend=0.2, jitter=JIT, seed=2, width=2, outside=False)
gx_, gy_ = P.T((140.0, 0.0))
say((gx_, gy_ - 70), 'the gate', 34, seed=3, search=40, outside=True)
lay.place_lines((gx_ - 10, gy_ + 30), ['from the', 'street'], F, 28, INK, spacing=1.1, jitter=JIT, seed=4, search=20, outside=False, align='c')
ys_, xs_ = np.nonzero(mg)
say((xs_.mean(), ys_.mean()), "the brothers' garden", 34, seed=5, search=80)
lines((1850, 520), ['The pilgrims came in at the', 'great doors and went out the', "back, through the brothers'", 'garden and the cloister.'], 25, seed=52, search=30, align='c')
cl = P.T((-62.0, -40.0)); ce = (cl[0] + 130, cl[1] - 10)
pen.n.arrow((cl[0] + 10, cl[1]), ce, INK, 2.4, seed=6, bend=0.1)
lay.block((cl[0], cl[1] - 14, ce[0] + 6, ce[1] + 14))
lay.place_lines((ce[0] + 60, ce[1] + 50), ['to the', 'cloister'], F, 30, INK, spacing=1.1, jitter=JIT, seed=7, search=40, outside=True, align='c')
# her stall, just inside the gate
st = P.T((106.0, 21.0))
lay.block(J.candle(pen, (st[0], st[1]), 34, INK, seed=30, w=2.4))
say((st[0] - 6, st[1] + 60), 'my stall', 28, seed=31, search=20)
say(P.T((90.0, 47.0)), 'the yard', 38, seed=8, search=30)

# ---- the pilgrims' print she sold, pasted on
eng = SA.cut_image(os.path.join(SA.STYLED, '19_facade_print.png'), (34, 30, 28), width=300, seed=19)
card = B.print_card(eng, paper_col=(236, 230, 212), border=16, seed=19)
lab = Image.new('RGBA', (card.width, 44), (236, 230, 212, 255))
from PIL import ImageDraw, ImageFont
ImageDraw.Draw(lab).text((card.width / 2, 22), 'THE CATHEDRAL, FROM THE YARD', font=ImageFont.truetype(K.FONT['caps'], 20), fill=(40, 34, 30, 255), anchor='mm')
both = Image.new('RGBA', (card.width, card.height + 40), (0, 0, 0, 0)); both.alpha_composite(card, (0, 0)); both.alpha_composite(lab, (0, card.height - 4))
both = B.ring_stain(both, c=(both.width * 0.7, both.height * 0.3), r=60, strength=0.25, seed=19)
EX, EY = 1880, 950
cw, ch = B.place_card(pen, both, (EX, EY), angle=2.5)
lay.block((EX - cw / 2 - 10, EY - ch / 2 - 10, EX + cw / 2 + 10, EY + ch / 2 + 10))
lines((EX, EY + ch / 2 + 50), ['The Cathedral, before it was shut.', 'We sold these at the stall.'], 27, seed=42, search=20, align='c')

# ---- her notes
fx, fy, fw, fh = lines((600, 520), ['Four empty places in the stone round the', 'great doors. Nobody in the Quarter could', 'tell me what they were for.'], 27, seed=50, search=40)
wd = P.T((85.0, -5.0)); pen.n.arrow((fx - 40, fy + fh / 2 + 6), (wd[0] - 8, wd[1] - 14), INK, 2.2, seed=53, bend=0.15)
lines((590, 300), ['My nephew went over the wall last winter.', 'He says the dead walk in the yard now,', 'and a blade only puts them down for a while.', "Fire finishes them, or the brothers' water."], 27, seed=51, search=60)

paper = J.candlewrap(seed=71)
S.finish(pen, paper, []).save(os.path.join(S.ART, 'out', 'm11_frag.png')); print('ok')
