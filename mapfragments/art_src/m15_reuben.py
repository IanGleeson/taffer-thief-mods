"""Reuben's house (Thieves' Guild), page A (sold), sketched in pencil by a thief watching through the windows,
on cheap thin paper (a city notice printed on the back shows through). Upstairs dashed (guessed); stairs only
where seen.
Pass 3 (2026-12-16): the things he could see through the glass drawn small from the level itself (Reuben's
two dining tables with their gold chairs). It rained while he watched: drops dried on the sheet and blurred
the pencil under them.
Two-pages pass (2026-12-18): this was one sheet of both houses (m15_guild.py); now each house has its own
sheet, with more room. This one is Reuben's: the ground floor big on the left, the upstairs and the cellar on
the right. His notes on Reuben's house came with it (the books in the bunk room, the loud tile, the gaming
wheel upstairs, the caged spider in the cellar, the two dining tables). Donal's house, its painting and the
Downwinders' door word went to his other sheet (m15b_donal.py, page B)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, vignette as V, helpers_c as C, tips_c as TC
import cv2, numpy as np
M = G.Mission(15)
r1 = M.select(rooms=r'R1stFlr'); r2 = M.select(rooms=r'R2ndFloor'); rb = M.select(rooms=r'RBasement')
PR1 = G.Panel(r1, (330, 240, 1250, 1290), pad=30, trim=1)
PR2 = G.Panel(r2, (1300, 330, 2070, 780), pad=30, trim=1)
PRB = G.Panel(rb, (1560, 880, 2060, 1250), pad=26, trim=1)
GR = S.GRAPHITE
pen = S.Pen('pencil')
plan = np.zeros((G.H, G.W), np.uint8)
for i, (Pn, ps, dashed) in enumerate([(PR1, r1, False), (PR2, r2, True), (PRB, rb, False)]):
    m = Pn.mask(ps); plan |= m
    pen.walls(m, seed=20 + i * 9, dashed=dashed)
lay = S.Layout(pen, plan=plan); J = 0.9
S.levels(pen, PR1, 15, r1, M, 2, GR, 'nothing', 30, lay=lay, max_labels=2)
lay.place((690, 175), "Reuben's", 'nothing', 80, GR, jitter=J, seed=1)
for (x, y, s) in [(300, 250, 'ground'), (1400, 330, 'upstairs?'), (1640, 870, 'cellar')]:
    lay.place((x, y), s, 'nothing', 36, GR, jitter=J, seed=x + y, search=30, outside=True)

# ---- what he could see through the glass, drawn small from the things themselves
def model_icon(n, pos, only, off, r, size, Pn, world, style='sketch', fov=45):
    sc = V.Scene(n, pos, r, walls=False, only=only)
    eye = (pos[0] + off[0], pos[1] + off[1], pos[2] + off[2])
    im = V.icon_image(sc.view(eye, pos, fov=fov, size=(220, 220)), style, size, col=GR, seed=3)
    t = Pn.T(world); C.paste(pen, im, t, (size, size)); lay.block((t[0] - size / 2.4, t[1] - size / 2.4, t[0] + size / 2.4, t[1] + size / 2.4))
    return t
model_icon(15, (-487.0, 36.0, 2.0), r'GoldChair', (-16, -14, 16), 12, 150, PR1, (-487, 36))
model_icon(15, (-376.0, 0.0, 2.0), r'GoldChair', (-16, -14, 16), 12, 130, PR1, (-376, 0))

# ---- the one thing he noticed and could not explain: books on a shelf in the servants' bunk room (the
# bookcase stair, #38). No pointing hand: he only says what he saw.
bk = PR1.T((-461.4, 17.8))
bx_, by_, bw_, bh_ = lay.place_lines((230, bk[1] - 60), ['books in the', 'bunk room.', 'who reads', 'in there?'], 'nothing', 30, GR,
                                     spacing=1.05, jitter=J, seed=44, search=120)
pen.n.stroke([(bx_ + bw_ / 2 + 6, by_ - 4), (bk[0] - 14, bk[1] - 2)], 2.0, GR, amp=0.5, seed=44, closed=False)

C.write_note(lay, pen, (1180, 175), ['watched through the windows.', 'the upstairs is guesswork.'], 'nothing', 30, GR, jitter=J, seed=7, reach=60)

# ---- tips pass (2026-12-18): what else he saw and heard from the street
def tnote(at, lines, seed, size=28, spacing=1.1, search=60):
    return lay.place_lines(at, lines, 'nothing', size, GR, spacing=spacing, jitter=J, seed=seed, search=search, outside=True)
def lead(box, t, seed, stop=22):                     # his short pencil line from a note to the thing
    x, y, w, h = box
    ex = min(max(t[0], x - w / 2 + 4), x + w / 2 - 4); ey = min(max(t[1], y - h / 2 + 6), y + h / 2 - 6)
    L = np.hypot(ex - t[0], ey - t[1]); k = stop / L
    pen.n.stroke([(ex, ey), (t[0] + (ex - t[0]) * k, t[1] + (ey - t[1]) * k)], 2.0, GR, amp=0.5, seed=seed, closed=False)
# Reuben's spider, caged in his cellar
# (the cell it is kept in is too small on his plan to draw in, so it is drawn just outside, with a tick to the cell)
cell = PRB.T((-449.8, -30.0)); sp = (cell[0] - 110, cell[1] - 4)
TC.draw_caged_spider(pen, sp, 40, GR, seed=150); lay.block((sp[0] - 44, sp[1] - 42, sp[0] + 44, sp[1] + 40))
pen.n.stroke([(sp[0] + 46, sp[1] + 2), (cell[0] - 14, cell[1] - 1)], 1.8, GR, amp=0.4, seed=155, closed=False)
b_ = tnote((sp[0] - 40, sp[1] + 130), ['he keeps a spider in a cage', 'down there, big as a dog.', 'heard it before I saw it'], 151, size=26, spacing=1.05, search=60)
lead(b_, (sp[0], sp[1] + 26), 151, stop=6)
# the gaming wheel in his upstairs
wh = lay.spot(PR2.T((-419.8, 115.1)), 40, 46, search=30)
TC.draw_gaming_wheel(pen, wh, 18, GR, seed=152); lay.block((wh[0] - 18, wh[1] - 22, wh[0] + 18, wh[1] + 20))
b_ = tnote((wh[0] + 40, wh[1] - 130), ['a gaming wheel', 'up there. card', 'room, I reckon'], 153, size=26, spacing=1.05, search=60)
lead(b_, (wh[0] + 4, wh[1] - 8), 153, stop=16)
# the loud tile (no line to it: he only heard it), in the margin by his kitchens
kt = PR1.T((-397.8, 75.8))
tnote((1390, 900), ['tile in the hall past', 'his kitchen. you can', 'hear boots on it', 'from the street'], 154, search=120)

paper = S.thin(seed=8)
img = S.finish(pen, paper)
img = C.rain_spots(img, paper, (150, 200, 1230, 900), n=9, seed=4, rmin=8, rmax=22)
img = C.rain_spots(img, paper, (1300, 250, 2080, 800), n=5, seed=5, rmin=8, rmax=20)
img.save(os.path.join(S.ART, 'out', 'm15_frag.png')); print('ok')
