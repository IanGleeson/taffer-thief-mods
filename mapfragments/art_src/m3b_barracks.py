"""Cragscleft's barracks by a former prisoner, a burnt stick on a scrap of wrapping paper. Crude
misspelt capitals, a tally of days, a scratched X for the banner, crude UP arrows for stairs.
Third pass (2026-12-16): the places named on their floors; what he saw drawn crude where it is (bunks,
the mess table, the hammer on the shrine, the officers' banners); the old chapel down in the mine drawn
on a second, paler scrap and stuck on with a smear of tallow, his black thumb on its corner. The upper
officers' room he never saw stays a smudge.
Fourth pass (2026-12-16): the scrap's chapel cut down to the basin and the hammer banner in his burnt-stick hand;
the lightning posts down the mine scratched onto the paper (shot 49).
Tips pass (2026-12-18): the periscope eyes at the guard posts below, under the bunks end; why they called him a
heretic, under his tally (the tally moved up for it).
Lore/doodle pass (2026-12-18): the empty guard posts, between the title and OFISERS (kept off the officers'
smear); a crude hammer scratched in the bottom left corner.
Two-pages pass (2026-12-18): this is page B now (found in the mines; m3_mines.py is page A, sold). The lightning
posts are in the mines, so they went to the mines page with their warning; in their place his drawing of an
eye on its pole drawn over the eyes line (the eyes stand at the guard posts by the cells, on neither page's
plan, and the line is his), and the hammer he scratched in moved into the posts' gap, bigger."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, helpers_a as A, shotart as SA, tips_d as TD, tips_f as TF
import cv2, numpy as np
# his hand, for the AI redraws of the shots (fourth pass: things cut out by their own outline)
HAND = ("a crude drawing done with a burnt stick by a prisoner who cannot draw: thick smudgy black charcoal lines, "
        "lumpy wobbly shapes, wrong perspective, a few heavy smeared strokes for the dark parts, black only, nothing neat")
M = G.Mission(3)
low = M.select(rooms=r'Upper', z=(-22, 6.5))
low_w = M.select(rooms=r'Upper', z=(-22, 6.5), medium=2)
hi = M.select(rooms=r'Quarters|^Upper <', z=(7, 22))
P = G.Panel(low + low_w, (170, 250, 1440, 1300), pad=40)
PQ = G.Panel(hi, (1620, 300, 2080, 800), pad=40)
C = S.CHAR
pen = S.Pen('charcoal')
mw = P.mask(low_w, close=3)
mlow = cv2.bitwise_or(P.mask(low), mw)
pen.walls(mlow, seed=3, eps=2.5)
pen.water(mw, seed=5)
mq = PQ.mask(hi)
pen.walls(mq, seed=7, eps=2.5)
lay = S.Layout(pen, plan=cv2.bitwise_or(mlow, mq)); J = 1.3
for Pn, ps in ((P, low), (PQ, hi)):
    S.levels(pen, Pn, 3, ps, M, 1, C, 'rocksalt', 26, lay=lay, up_word='UP', ladder_word='LADER', lift_word='LIFT', max_labels=3)
ymid = np.median([PQ.T(v)[1] for p in hi for v in p['verts']])
up = [p for p in hi if np.mean([PQ.T(v)[1] for v in p['verts']]) < ymid]
unk = PQ.mask(up) if up else None

# what he saw, drawn crude where it is
def mark(kind, Pn, world, size, seed, w=5):
    t = Pn.T(world); A.draw(pen, kind, t, size, C, seed=seed, width=w)
    lay.block((t[0] - size * 1.15, t[1] - size * 1.15, t[0] + size * 1.15, t[1] + size * 1.15)); return t
for i, w in enumerate([(43, -10), (61, -10)]): mark('bunk', P, w, 22, 10 + i)
mark('table', P, (76, 14), 30, 14)
alt = mark('hammer', P, (21, 65), 22, 15)
bq = PQ.T((81, 95))
for i, w in enumerate([(57, 95), (81, 95)]):
    t = PQ.T(w); t = (t[0], t[1] + (34 if i == 0 else -40)); A.draw(pen, 'banner', t, 34, C, seed=20 + i, width=5)
    lay.block((t[0] - 34, t[1] - 34, t[0] + 34, t[1] + 34))

# the old chapel down the mine, drawn on another scrap and stuck on
SW, SH = 360, 240
SX, SY = 1465, 600
lay.block((SX - SW / 2 - 30, SY - SH / 2 - 20, SX + SW / 2 + 30, SY + SH / 2 + 110))

# his words
def lab(t, s, size=30, seed=0, **kw):
    return A.label(lay, pen, t, s, 'rocksalt', size, C, jitter=J, seed=seed, lead_w=4, reach=220, shrink=(1.0, 0.8, 0.66), **kw)
lay.place((700, 160), 'WERE THE GARDS SLEEP', 'rocksalt', 50, C, jitter=J, seed=1, search=30)
lay.place((1850, 210), 'OFISERS', 'rocksalt', 38, C, jitter=J, seed=2, search=30)
lay.place((1850, 262), 'UP STAIRS', 'rocksalt', 28, C, jitter=J, seed=3, search=30)
lab((1040, 488), 'QUARY', 32, seed=8)
def say(at, s, size, target=None, seed=0, angle=0):
    x, y, w, h = lay.place(at, s, 'rocksalt', size, C, jitter=0 if angle else J, seed=seed, search=0, angle=angle)
    if target:
        ex = min(max(target[0], x - w / 2 - 6), x + w / 2 + 6); ey = min(max(target[1], y - h / 2 - 4), y + h / 2 + 4)
        pen.n.stroke([(ex, ey), target], 4, C, amp=0.5, seed=seed, closed=False)
say((245, 760), 'BUNKS', 26, (362, 760), 4)
say((800, 830), 'MESS', 30, (650, 835), 5)
say((890, 640), 'CHAPEL', 26, (836, 578), 6)
lay.place((alt[0] + 10, alt[1] - 95), 'GOLD HAMER', 'rocksalt', 16, C, jitter=J, seed=7, search=140)   # small, no line to it (user 2026-12-18: was too blatant)
say((300, 470), 'FROM THE CELLS', 22, None, 10, angle=90)
lab((726, 1236), 'DEAD END', 26, seed=12)
lay.block((1600, 960, 2140, 1050))      # the tally, drawn below
# tips pass (2026-12-18): the periscope eyes at the guard posts a floor down, under the bunks end; two-pages pass:
# one drawn as he saw it, above the line
lay.block(TF.crude_eye(pen, (228, 884), 78, C, seed=49, w=9.0))
lay.place_lines((385, 1098), ['EYES ON POLES AT THE', 'GARD POSTS BELOW.', 'BRUTHER KARRAS', 'MADE THEM.', 'KEEP OUT OF THERE LITE'], 'rocksalt', 20, C, jitter=J, seed=30, search=40)
S.tally(pen, (1640, 990), 23, seed=17)
lay.block((1620, 960, 2120, 1050))
lay.place_lines((1850, 1160), ['HERETIC THEY SED.', 'I ONLY SED', 'THE BUILDER DONT', 'NEED OUR GOLD'], 'rocksalt', 22, C, jitter=J, seed=23, search=40)
lay.place((990, 892), 'GARDS EAT AT NITE  GO THEN', 'rocksalt', 26, C, jitter=J, seed=18, search=30)

# lore/doodle pass (2026-12-18): the empty posts, in the gap between the title and OFISERS; a hammer
# scratched in (two-pages pass: bigger, in the gap the lightning posts left at the bottom)
if unk is not None:                                     # keep clear of the officers' smear and its '?'
    ys_, xs_ = np.nonzero(unk); lay.block((xs_.min() - 50, ys_.min() - 50, xs_.max() + 50, ys_.max() + 50))
lay.place_lines((1460, 300), ['HAFE THE POSTS', 'STAND EMTY NOW.', 'FEWER BRUTHERS', 'EVRY MUNTH'], 'rocksalt', 22, C, jitter=J, seed=60, search=80)
hx_, hy_ = lay.spot((1390, 1070), 150, 156, search=60)
lay.block(TD.crude_hammer(pen, (hx_, hy_), 70, C, seed=61, w=7.0, rot=-0.6))

paper = S.wrapping(seed=6)
if unk is not None:                                     # he knows a room is up there, nothing more
    ys_, xs_ = np.nonzero(unk); S.rough_text(pen, (xs_.mean(), ys_.mean() + 10), '?', size=84, col=C, seed=33, font='rocksalt')
img = S.finish(pen, paper, [(unk, 'unknown_smudge', 5)] if unk is not None else [])

# the scrap: paler paper, the chapel in charcoal, his caption under it
sheet, m0 = A.scrap_sheet((SW, SH + 96), (196, 186, 164), seed=31)
art = SA.cut_image(SA.cut_drawing(48, 'font_prisoner', 'stone basin and the hammer banner', HAND), C, height=SH - 24, sides={'b': 0.18}, seed=48, shake=2.4)
sheet.alpha_composite(art, (int(m0 + SW / 2 - art.width / 2), m0 + 10))
tmp = S.Pen('charcoal'); tmp.n = __import__('inkmap').Canvas(sheet.width, sheet.height)
S.hand_text(tmp, (sheet.width / 2, m0 + SH + 22), 'OLD CHAPEL', 'rocksalt', 20, C, J, 41)
S.hand_text(tmp, (sheet.width / 2, m0 + SH + 64), 'IN THE MINE', 'rocksalt', 20, C, J, 42)
sheet.alpha_composite(tmp.n.layer.resize(sheet.size, __import__('PIL').Image.LANCZOS))
img = A.glue(img, sheet, (SX, SY + 30), angle=-4, shadow=(6, 8), dark=0.35, blur=5)
img = A.stain(img, (SX - SW / 2 + 26, SY - SH / 2 + 30), 34, seed=9, alpha=0.4)    # the tallow that holds it
img = A.stain(img, (SX + SW / 2 - 20, SY - SH / 2 + 40), 26, seed=4, alpha=0.35)
img = A.thumb(img, (SX + SW / 2 - 50, SY + SH / 2 + 30), col=(0.12, 0.11, 0.1), alpha=0.45, seed=7, size=32, angle=40)
img.save(os.path.join(S.ART, 'out', 'm3b_frag.png')); print('ok')
