"""Donal's house (Thieves' Guild), page B (found in the Guild's north quarter), the same thief's other sheet:
pencil on the same cheap thin paper, a city notice printed on the back showing through. Upstairs dashed
(guessed); stairs only where seen; the cellar he never saw into is a smudge and a '?'.
From the one sheet of both houses (m15_guild.py, pass 3 2026-12-16): the things he could see through the
glass drawn small from the level itself (the statue in Donal's hall, Donal's Hammer banners upstairs); the
painting in Donal's upstairs hall roughed in on the sheet from the window (shot 58). It rained while he
watched: drops dried on the sheet and blurred the pencil under them (more on this sheet: the rain came on
while he was at Donal's).
Lore/doodle pass (2026-12-18): the Downwinders' sign (a hand drawn over a foot) and their door word, kept off
Donal's cellar.
Two-pages pass (2026-12-18): Donal's half of the old sheet, with more room: the ground floor big along the top
left, the upstairs on the right, the cellar below it. Reuben's house is on page A (m15_reuben.py)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, shotart as SA, vignette as V, helpers_c as C, tips_d as TD
import cv2, numpy as np
from PIL import Image
M = G.Mission(15)
d1 = M.select(rooms=r'DonalFirstFlr'); d2 = M.select(rooms=r'DonalSecondFlr'); db = M.select(rooms=r'DonalBasement|TrigSutter')
PD1 = G.Panel(d1, (150, 250, 1400, 960), pad=30, trim=1)
d2 = [p for p in d2 if all(-215 <= v[0] <= -110 and -420 <= v[1] <= -300 for v in p['verts'])]   # his house only, out to the far end
PD2 = G.Panel(d2, (1460, 290, 2070, 830), pad=24)
PDB = G.Panel(db, (1520, 900, 2060, 1260), pad=30, trim=1)
GR = S.GRAPHITE
pen = S.Pen('pencil')
plan = np.zeros((G.H, G.W), np.uint8)
for i, (Pn, ps, dashed) in enumerate([(PD1, d1, False), (PD2, d2, True), (PDB, db, False)]):
    m = Pn.mask(ps); plan |= m
    pen.walls(m, seed=47 + i * 9, dashed=dashed)
lay = S.Layout(pen, plan=plan); J = 0.9
S.levels(pen, PD1, 15, d1, M, 2, GR, 'nothing', 30, lay=lay, max_labels=2)
unk = cv2.dilate(PDB.mask(db), np.ones((15, 15), np.uint8))
ys, xs = np.nonzero(unk); uc = (xs.mean(), ys.mean())
pen.n.text(uc, '?', 'nothing', 140, GR); lay.block((uc[0] - 50, uc[1] - 76, uc[0] + 50, uc[1] + 76))
lay.place((520, 175), "Donal's", 'nothing', 80, GR, jitter=J, seed=2)
for (x, y, s) in [(230, 255, 'ground'), (1520, 290, 'upstairs?'), (1590, 900, 'cellar')]:
    lay.place((x, y), s, 'nothing', 36, GR, jitter=J, seed=x + y, search=30, outside=True)

# ---- the painting, roughed in straight on the sheet in a minute at the window (fourth pass, 2026-12-16:
# cut out by its own frame; no scrap); the rain got onto it
HAND = ("a rough, quick pencil note by a thief, made in a minute while watching through a window: soft grey "
        "graphite, the frame drawn as a few quick lines with a scribble for its carving, the figures inside only "
        "rough blobs and gestures with no faces, loose scribbled shading, much paper left bare")
e = next(x for x in SA.index() if x['n'] == 58)
pic = SA.cut_image(SA.cut_drawing(58, 'painting_watcher', 'framed painting', HAND), GR, height=300, sides={'b': 0.12}, seed=58, shake=1.0)
pic = pic.rotate(-3, resample=Image.BICUBIC, expand=True)
SC = lay.spot((430, 1130), pic.size[0] + 30, pic.size[1] + 70, search=200, outside=True)
C.paste(pen, pic, SC, pic.size)
S.hand_text(pen, (SC[0] - 45, SC[1] + pic.size[1] / 2 + 30), '1  Donal’s picture', 'nothing', 28, GR, J, 51, angle=0)
lay.block((SC[0] - pic.size[0] / 2 - 14, SC[1] - pic.size[1] / 2 - 14, SC[0] + pic.size[0] / 2 + 14, SC[1] + pic.size[1] / 2 + 56))
x, y = SA.sight_mark(pen, PD2, e, GR, length=40, spread=22, seed=58)
lay.block((x - 10, y - 10, x + 10, y + 10)); lay.place((x + 18, y - 20), '1', 'nothing', 32, GR, search=30)

# ---- what he could see through the glass, drawn small from the things themselves
def model_icon(n, pos, only, off, r, size, Pn, world, style='sketch', fov=45):
    sc = V.Scene(n, pos, r, walls=False, only=only)
    eye = (pos[0] + off[0], pos[1] + off[1], pos[2] + off[2])
    im = V.icon_image(sc.view(eye, pos, fov=fov, size=(220, 220)), style, size, col=GR, seed=3)
    t = Pn.T(world); C.paste(pen, im, t, (size, size)); lay.block((t[0] - size / 2.4, t[1] - size / 2.4, t[0] + size / 2.4, t[1] + size / 2.4))
    return t
st3 = model_icon(15, (-183.6, -361.8, 4.3), r'Statue3', (-10, 6, 3), 5, 100, PD1, (-183.6, -361.8))
for k, (x, y, z, yaw, nm) in enumerate(M.objects(r'HammBanner')):
    if not (-215 <= x <= -110 and -420 <= y <= -330) or z < 15: continue
    t = PD2.T((x, y)); C.draw_banner(pen, t, 15, GR, seed=60 + k, w=2.0); lay.block((t[0] - 14, t[1] - 18, t[0] + 14, t[1] + 17))

C.write_note(lay, pen, (1180, 185), ['the other house.', 'the upstairs is guesswork here too.'], 'nothing', 30, GR, jitter=J, seed=7, reach=60)

# lore/doodle pass (2026-12-18): the Downwinders' sign and their door word, kept off Donal's cellar
def tnote(at, lines, seed, size=26, spacing=1.1, search=60):
    return lay.place_lines(at, lines, 'nothing', size, GR, spacing=spacing, jitter=J, seed=seed, search=search, outside=True)
uy_, ux_ = np.nonzero(unk); lay.block((ux_.min(), uy_.min(), ux_.max(), uy_.max()))       # (unk is already grown 15 px)
dx_, dy_, dw_, dh_ = tnote((1260, 1215), ['the door word is', "'hand of shadow, foot of air'"], 160, size=28, search=60)
hf = lay.spot((dx_ - dw_ / 2 - 60, dy_ - 2), 76, 112, search=40)
lay.block(TD.hand_over_foot(pen, hf, 54, GR, seed=161, w=2.0))

paper = S.thin(seed=9)
img = S.finish(pen, paper, [(unk, 'unknown', 12)])
img = C.rain_spots(img, paper, (150, 200, 1400, 960), n=18, seed=3, rmin=9, rmax=26)
img = C.rain_spots(img, paper, (1460, 250, 2080, 850), n=7, seed=7, rmin=8, rmax=20)
img = C.rain_spots(img, paper, (SC[0] - 120, SC[1] - 150, SC[0] + 120, SC[1] + 150), n=3, seed=6, rmin=10, rmax=20)
img.save(os.path.join(S.ART, 'out', 'm15b_frag.png')); print('ok')
