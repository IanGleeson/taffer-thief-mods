"""Reuben's and Donal's houses sketched in pencil by a thief watching through the windows, on cheap
thin paper (a city notice printed on the back shows through). Upstairs dashed (guessed); stairs only
where seen; secrets marked with a drawn pointing hand beside its note.
Pass 3 (2026-12-16): the secrets are other ones than the Assassins page's (fireplace, book): the panel
that slides in Reuben's upstairs wall, the button by the bars in his cellar, and what Donal keeps by
the banner at the end of his upstairs hall (now drawn: that end of the floor was cut off before). The
things he could see through the glass drawn small from the level itself (Reuben's two dining tables
with their gold chairs, the statue in Donal's hall, Donal's Hammer banners). One drawing from the
shots: the painting in Donal's upstairs hall, done on a scrap of better paper and taped on. It rained
while he watched: drops dried on the sheet and blurred the pencil under them.
Lore/doodle pass (2026-12-18): the Downwinders' sign (a hand drawn over a foot) and their door word, bottom
right, kept off Donal's cellar."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, shotart as SA, vignette as V, helpers_c as C, tips_c as TC, tips_d as TD
import cv2, numpy as np
from PIL import Image
M = G.Mission(15)
r1 = M.select(rooms=r'R1stFlr'); r2 = M.select(rooms=r'R2ndFloor'); rb = M.select(rooms=r'RBasement')
d1 = M.select(rooms=r'DonalFirstFlr'); d2 = M.select(rooms=r'DonalSecondFlr'); db = M.select(rooms=r'DonalBasement|TrigSutter')
PR1 = G.Panel(r1, (140, 280, 1000, 820), pad=30, trim=1)
PR2 = G.Panel(r2, (140, 950, 600, 1270), pad=30, trim=1)
PRB = G.Panel(rb, (660, 950, 1060, 1215), pad=26, trim=1)
PD1 = G.Panel(d1, (1230, 280, 2070, 820), pad=30, trim=1)
d2 = [p for p in d2 if all(-215 <= v[0] <= -110 and -420 <= v[1] <= -300 for v in p['verts'])]   # his house only, out to the far end
PD2 = G.Panel(d2, (1170, 900, 1640, 1235), pad=24)
PDB = G.Panel(db, (1680, 900, 2070, 1225), pad=30, trim=1)
GR = S.GRAPHITE
pen = S.Pen('pencil')
plan = np.zeros((G.H, G.W), np.uint8)
for i, (Pn, ps, dashed) in enumerate([(PR1, r1, False), (PR2, r2, True), (PRB, rb, False), (PD1, d1, False), (PD2, d2, True), (PDB, db, False)]):
    m = Pn.mask(ps); plan |= m
    pen.walls(m, seed=20 + i * 9, dashed=dashed)
lay = S.Layout(pen, plan=plan); J = 0.9
for Pn, ps in ((PR1, r1), (PD1, d1)):
    S.levels(pen, Pn, 15, ps, M, 2, GR, 'nothing', 30, lay=lay, max_labels=2)
unk = cv2.dilate(PDB.mask(db), np.ones((15, 15), np.uint8))
ys, xs = np.nonzero(unk); uc = (xs.mean(), ys.mean())
pen.n.text(uc, '?', 'nothing', 110, GR); lay.block((uc[0] - 40, uc[1] - 60, uc[0] + 40, uc[1] + 60))
lay.place((560, 160), "Reuben's", 'nothing', 70, GR, jitter=J, seed=1)
lay.place((1650, 160), "Donal's", 'nothing', 70, GR, jitter=J, seed=2)
for (x, y, s) in [(200, 255, 'ground'), (190, 885, 'upstairs?'), (890, 885, 'cellar'), (1300, 285, 'ground'), (1340, 880, 'upstairs?'), (1820, 880, 'cellar')]:
    lay.place((x, y), s, 'nothing', 34, GR, jitter=J, seed=x + y, search=20, outside=True)

# ---- the painting, roughed in straight on the sheet in a minute at the window (fourth pass, 2026-12-16:
# cut out by its own frame; no scrap); the rain got onto it
HAND = ("a rough, quick pencil note by a thief, made in a minute while watching through a window: soft grey "
        "graphite, the frame drawn as a few quick lines with a scribble for its carving, the figures inside only "
        "rough blobs and gestures with no faces, loose scribbled shading, much paper left bare")
e = next(x for x in SA.index() if x['n'] == 58)
SC = (1110, 540)
pic = SA.cut_image(SA.cut_drawing(58, 'painting_watcher', 'framed painting', HAND), GR, height=330, sides={'b': 0.12}, seed=58, shake=1.0)
pic = pic.rotate(-3, resample=Image.BICUBIC, expand=True)
C.paste(pen, pic, SC, pic.size)
class _Sz: pass
scrap = _Sz(); scrap.size = pic.size
S.hand_text(pen, (SC[0] - 45, SC[1] + scrap.size[1] / 2 + 30), '1  Donal\u2019s picture', 'nothing', 26, GR, J, 51, angle=0)
lay.block((SC[0] - scrap.size[0] / 2 - 14, SC[1] - scrap.size[1] / 2 - 14, SC[0] + scrap.size[0] / 2 + 14, SC[1] + scrap.size[1] / 2 + 56))
x, y = SA.sight_mark(pen, PD2, e, GR, length=34, spread=22, seed=58)
lay.block((x - 10, y - 10, x + 10, y + 10)); lay.place((x + 18, y - 20), '1', 'nothing', 30, GR, search=30)

# ---- what he could see through the glass, drawn small from the things themselves
def model_icon(n, pos, only, off, r, size, Pn, world, style='sketch', fov=45):
    sc = V.Scene(n, pos, r, walls=False, only=only)
    eye = (pos[0] + off[0], pos[1] + off[1], pos[2] + off[2])
    im = V.icon_image(sc.view(eye, pos, fov=fov, size=(220, 220)), style, size, col=GR, seed=3)
    t = Pn.T(world); C.paste(pen, im, t, (size, size)); lay.block((t[0] - size / 2.4, t[1] - size / 2.4, t[0] + size / 2.4, t[1] + size / 2.4))
    return t
model_icon(15, (-487.0, 36.0, 2.0), r'GoldChair', (-16, -14, 16), 12, 92, PR1, (-487, 36))
model_icon(15, (-376.0, 0.0, 2.0), r'GoldChair', (-16, -14, 16), 12, 80, PR1, (-376, 0))
st3 = model_icon(15, (-183.6, -361.8, 4.3), r'Statue3', (-10, 6, 3), 5, 64, PD1, (-183.6, -361.8))
for k, (x, y, z, yaw, nm) in enumerate(M.objects(r'HammBanner')):
    if not (-215 <= x <= -110 and -420 <= y <= -330) or z < 15: continue
    t = PD2.T((x, y)); C.draw_banner(pen, t, 11, GR, seed=60 + k, w=1.8); lay.block((t[0] - 10, t[1] - 13, t[0] + 10, t[1] + 12))

def lbl(t, lines, prefer, seed):
    return C.write_note(lay, pen, (t[0] + prefer[0], t[1] + prefer[1]), lines, 'nothing', 30, GR, jitter=J, seed=seed, target=t, stop=36)

# ---- the one thing he noticed and could not explain: books on a shelf in the servants' bunk room (the
# bookcase stair, #38). No pointing hand: he only says what he saw.
bk = PR1.T((-461.4, 17.8))
for i_, ln in enumerate(['books in the', 'bunk room.', 'who reads', 'in there?']):      # on the bare paper left of the plan
    S.hand_text(pen, (190, 440 + i_ * 34), ln, 'nothing', 27, GR, J, 44 + i_)
lay.block((100, 418, 285, 580))
pen.n.stroke([(262, 476), (bk[0] - 14, bk[1] - 2)], 2.0, GR, amp=0.5, seed=44, closed=False)

C.write_note(lay, pen, (1110, 180), ['watched through the windows.', 'the upstairs is guesswork.'], 'nothing', 28, GR, jitter=J, seed=7, reach=60)

# ---- tips pass (2026-12-18): what else he saw and heard from the street
def tnote(at, lines, seed, size=26, spacing=1.1, search=60):
    return lay.place_lines(at, lines, 'nothing', size, GR, spacing=spacing, jitter=J, seed=seed, search=search, outside=True)
def lead(box, t, seed, stop=22):                     # his short pencil line from a note to the thing
    x, y, w, h = box
    ex = min(max(t[0], x - w / 2 + 4), x + w / 2 - 4); ey = min(max(t[1], y - h / 2 + 6), y + h / 2 - 6)
    L = np.hypot(ex - t[0], ey - t[1]); k = stop / L
    pen.n.stroke([(ex, ey), (t[0] + (ex - t[0]) * k, t[1] + (ey - t[1]) * k)], 2.0, GR, amp=0.5, seed=seed, closed=False)
# Reuben's spider, caged in his cellar
# (the cell it is kept in is too small on his plan to draw in, so it is drawn just outside, with a tick to the cell)
cell = PRB.T((-449.8, -30.0)); sp = (cell[0] - 84, cell[1] - 4)
TC.draw_caged_spider(pen, sp, 28, GR, seed=150); lay.block((sp[0] - 31, sp[1] - 30, sp[0] + 31, sp[1] + 28))
pen.n.stroke([(sp[0] + 34, sp[1] + 2), (cell[0] - 14, cell[1] - 1)], 1.8, GR, amp=0.4, seed=155, closed=False)
b_ = tnote((800, 1250), ['he keeps a spider in a cage down there, big', 'as a dog. heard it before I saw it'], 151, size=24, spacing=1.05, search=40)
lead(b_, (sp[0], sp[1] + 18), 151, stop=6)
# the gaming wheel in his upstairs
wh = lay.spot(PR2.T((-419.8, 115.1)), 30, 34, search=30)
TC.draw_gaming_wheel(pen, wh, 13, GR, seed=152); lay.block((wh[0] - 13, wh[1] - 17, wh[0] + 13, wh[1] + 15))
b_ = tnote((270, 985), ['a gaming wheel', 'up there. card', 'room, I reckon'], 153, size=24, spacing=1.05, search=40)
lead(b_, (wh[0] - 6, wh[1] - 6), 153, stop=14)
# the loud tile (no line to it: he only heard it)
tnote((815, 370), ['tile in the hall past', 'his kitchen. you can', 'hear boots on it', 'from the street'], 154)

# lore/doodle pass (2026-12-18): the Downwinders' sign and their door word, bottom right (off Donal's cellar)
uy_, ux_ = np.nonzero(unk); lay.block((ux_.min(), uy_.min(), ux_.max(), uy_.max()))       # (unk is already grown 15 px)
dx_, dy_, dw_, dh_ = tnote((1850, 1246), ['the door word is', "'hand of shadow, foot of air'"], 160, size=24, search=40)
hf = lay.spot((dx_ - dw_ / 2 - 50, dy_ - 2), 66, 98, search=40)
lay.block(TD.hand_over_foot(pen, hf, 46, GR, seed=161, w=2.0))

paper = S.thin(seed=8)
img = S.finish(pen, paper, [(unk, 'unknown', 12)])
img = C.rain_spots(img, paper, (1200, 200, 2080, 860), n=16, seed=3, rmin=9, rmax=26)
img = C.rain_spots(img, paper, (150, 200, 1000, 700), n=5, seed=4, rmin=8, rmax=18)
img = C.rain_spots(img, paper, (SC[0] - 120, SC[1] - 150, SC[0] + 120, SC[1] + 150), n=3, seed=6, rmin=10, rmax=20)
img.save(os.path.join(S.ART, 'out', 'm15_frag.png')); print('ok')
