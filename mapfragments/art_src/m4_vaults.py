"""The gate and the upper vaults of the Halls of Echoing Repose (Bonehoard), page A, sold (two-pages pass,
2026-12-18): the Hammer masons' own survey, made when the halls were built and long before the burricks dug under
them, copied out of the lodge's books by someone who sells such things. Heavy cream parchment with a ruled double
border and the faint pricked grid the masons set out on; iron-gall ink gone brown, the stone floors laid in a pale
red ochre wash, walls ruled, every tomb drawn as a box with a cross on its lid, stairs marked, lettered in square
capitals (Cinzel). The main plan is the upper vaults, north and south, on their own levels; the gate at the top of
the hill is a separate plan beside it. The masons' own warning on the pressure plates they laid before the south
vault, their compass, scale and the lodge's hammer. Not drawn, for treasure note 4c: the closed room with the two
chests and the mouths in its walls, and the water that runs to it under the floor. The burrick tunnels (page B,
m4b_tunnels.py, found in the upper vaults) are not on it: the masons never knew them."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, tips_e as E, tips_g as TG
import cv2, numpy as np

M = G.Mission(4)
def box_in(p, x0, x1, y0, y1): return all(x0 <= v[0] <= x1 and y0 <= v[1] <= y1 for v in p['verts'])
def hidden(p):                                          # treasure note 4c's closed room, its pool, the swim to it
    return box_in(p, 60, 103, 28, 60) and 15 <= p['z'] <= 40 or (p['medium'] == 2 and box_in(p, 97, 121, 36, 74))
up = [p for p in M.select(rooms=r'Upper', medium=None) if not hidden(p)]
upw = [p for p in up if p['medium'] == 2]; upf = [p for p in up if p['medium'] == 1]
ent = [p for p in M.select(medium=None) if box_in(p, 262, 412, 25, 188) and p['z'] > 78]   # the hilltop: the court and the rim round it
IRON, OCHRE = TG.IRON, TG.OCHRE
P1 = G.Panel(upf + upw, (150, 400, 1590, 1250), pad=20, rot=270)
P2 = G.Panel(ent, (1650, 300, 2080, 960), pad=20, rot=270, world=(262, 412, 25, 188))
pen = S.Pen2('neat', col=IRON, width=2.6)
m1 = P1.mask(upf, close=3); mw = P1.mask(upw, close=3)
m2 = E.fill_holes(P2.mask([p for p in ent if p['medium'] == 1], close=9), 500)   # the hilltop court, rim to rim
m2lo = P2.mask([p for p in ent if p['medium'] == 1 and p['z'] < 100], close=7)   # the low middle the stair goes down from
for m_ in (m1, m2): pen.wash(m_, OCHRE, alpha=0.22, seed=4)
pen.wash(mw, (90, 110, 130), alpha=0.25, seed=5)
pen.walls(cv2.bitwise_or(m1, mw), eps=1.4, seed=6)
pen.walls(m2, eps=1.4, seed=7)
pen.walls(m2lo, eps=1.6, seed=17, dashed=True)
G.water_hatch(pen.c, mw, spacing=9, amp=1.0, col=IRON, width=1.2, seed=8)
lay = S.Layout(pen, plan=cv2.bitwise_or(cv2.bitwise_or(m1, mw), m2))
for Pn, ps in ((P1, upf), (P2, [p for p in ent if p['medium'] == 1])):
    S.levels(pen, Pn, 4, ps, M, 3, IRON, 'cinzel', 18, lay=lay, max_labels=6, up_word='UP')

# ---- every tomb in the vaults as a box with a cross on its lid (the closed room's are left off with it)
for (x, y, z, yaw, nm) in M.objects(r'Sarcophagus'):
    if not (20 <= x <= 335 and 10 <= y <= 118) or (60 <= x <= 103 and 28 <= y <= 60): continue
    c = P1.T((x, y)); lay.block(TG.tomb(pen, c, 30, 14, -yaw, IRON))
# ---- the plates the masons laid before the south vault door, and their warning
PL = [(x, y) for (x, y, z, yaw, nm) in M.objects(r'Pllate4x4') if 40 < z < 60]
for (x, y) in PL:
    c = P1.T((x, y)); pen.n.d.rectangle([(c[0] - 8) * 2, (c[1] - 8) * 2, (c[0] + 8) * 2, (c[1] + 8) * 2], outline=IRON + (255,), width=4)
    pen.n.d.line([((c[0] - 8) * 2, (c[1] - 8) * 2), ((c[0] + 8) * 2, (c[1] + 8) * 2)], fill=IRON + (255,), width=2)
    lay.block((c[0] - 10, c[1] - 10, c[0] + 10, c[1] + 10))
if PL:
    pc = P1.T((sum(x for x, y in PL) / len(PL), sum(y for x, y in PL) / len(PL)))
    WARN = ['THE PLATES BEFORE THIS DOOR', 'LOOSE THE ARROWS IN THE WALL', 'STEP OVER THEM']
    wx_, wy_ = pc[0] + 40, 1180
    for k, ln in enumerate(WARN): TG.caps(pen, (wx_, wy_ + k * 34), ln, 22, IRON)
    lay.block((wx_ - 230, wy_ - 20, wx_ + 230, wy_ + 2 * 34 + 20))
    pen.n.arrow((wx_ - 120, wy_ - 22), (pc[0] + 2, pc[1] + 14), IRON, 2.2, seed=12, bend=0.15)

# ---- the masons' lettering
def cap(at, s, size, search=60, outside=False):
    w, h = S.text_size(s, 'cinzel', size); cx, cy = lay.spot(at, w * 1.1, h, search=search, outside=outside)
    TG.caps(pen, (cx, cy), s, size, IRON); lay.block((cx - w * 0.6, cy - h / 2 - 4, cx + w * 0.6, cy + h / 2 + 4)); return cx, cy
cap(P1.T((150, 50)), 'THE NORTH VAULT', 28, search=120)
cap(P1.T((300, 50)), 'THE SOUTH VAULT', 28, search=120)
ys_, xs_ = np.nonzero(m1); k_ = int(np.argmin(xs_)); lw = (xs_[k_], ys_[k_])          # the west end, up the stair to the octagons
cx_, cy_ = cap((lw[0] + 150, lw[1] - 110), 'TO THE OCTAGON HALLS', 20, search=40, outside=True)
pen.n.arrow((cx_ - 90, cy_ + 14), (lw[0] + 10, lw[1] - 12), IRON, 2.2, seed=13, bend=0.2)
gx_ = (P2.rect[0] + P2.rect[2]) / 2
TG.caps(pen, (gx_, P2.rect[1] - 30), 'THE GATE', 30, IRON); lay.block((gx_ - 120, P2.rect[1] - 55, gx_ + 120, P2.rect[1] - 5))
TG.caps(pen, (gx_, P2.rect[1] + 2), 'ON THE HILL ABOVE THE VAULTS', 16, IRON)
dn = P1.T((330, 70)); g2 = P2.T((300, 70))
TG.caps(pen, (gx_ - 20, P2.rect[3] + 30), 'THE STAIR GOES DOWN', 18, IRON)
TG.caps(pen, (gx_ - 20, P2.rect[3] + 58), 'TO THE SOUTH VAULT', 18, IRON)
lay.block((P2.rect[0], P2.rect[3] + 10, P2.rect[2], P2.rect[3] + 74))
# ---- title, the lodge's hammer, compass and scale
TX = 870
TG.caps(pen, (TX, 205), 'THE HALLS OF ECHOING REPOSE', 48, IRON)
TG.caps(pen, (TX, 272), 'THE GATE AND THE UPPER VAULTS AS THEY WERE BUILT', 28, IRON)
TG.caps(pen, (TX, 318), 'SURVEYED FOR THE LODGE BY BROTHER ANSELM THE MASON', 20, IRON)
pen.n.d.line([((TX - 520) * 2, 240 * 2), ((TX + 520) * 2, 240 * 2)], fill=IRON + (255,), width=3)
lay.block((TX - 560, 150, TX + 560, 340))
import tips_d as TD
for hx in (TX - 690, TX + 690): lay.block(TD.first_hammer(pen, (hx, 240), 34, IRON, seed=int(hx)))
lay.block(TG.compass(pen, (1880, 1160), 52, IRON, north=180))
SX, SY = 190, 1230
for k in range(5):
    pen.n.d.rectangle([(SX + k * 10 * P1.s) * 2, (SY - 5) * 2, (SX + (k + 1) * 10 * P1.s) * 2, (SY + 5) * 2], fill=(IRON + (255,)) if k % 2 == 0 else None, outline=IRON + (255,), width=2)
TG.caps(pen, (SX, SY + 26), '0', 16, IRON); TG.caps(pen, (SX + 50 * P1.s, SY + 26), '50 FEET', 16, IRON)
lay.block((SX - 10, SY - 15, SX + 50 * P1.s + 60, SY + 40))
# the key
KX, KY = 200, 1090
TG.tomb(pen, (KX, KY), 30, 14, 0, IRON); pen.n.text((KX + 30, KY), 'A TOMB', 'cinzel', 18, IRON, anchor='lm')
pen.n.d.rectangle([(KX - 8) * 2, (KY + 34) * 2, (KX + 8) * 2, (KY + 50) * 2], outline=IRON + (255,), width=4)
pen.n.d.line([((KX - 8) * 2, (KY + 34) * 2), ((KX + 8) * 2, (KY + 50) * 2)], fill=IRON + (255,), width=2)
pen.n.text((KX + 30, KY + 42), 'A PLATE', 'cinzel', 18, IRON, anchor='lm')
lay.block((KX - 30, KY - 20, KX + 160, KY + 60))
paper = TG.survey_sheet(seed=44)
S.finish(pen, paper, []).save(os.path.join(S.ART, 'out', 'm4_frag.png')); print('ok', round(P1.s, 2), round(P2.s, 2))
