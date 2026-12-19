"""the big house the assassins lead you to (Assassins), as the builder's drawings: an architect's
sheet on drafting linen in Architect's Daughter capitals. All three floors at one scale with hatched
(poché) walls, every stair, the fireplaces drawn as hearths; a section cut through the house (from the
level's own cells) with its floor levels; the front elevation; scale of feet, north point and title block.
The counting room was left off the drawing ('NOT SHOWN'). A servant took it from the steward's desk; the
thief who bought it added red-pencil notes.
Pass 3 (2026-12-16): one scale for every plan, cellars no longer turned, section A-A + elevation added,
names kept on their own floors (none over walls), no screenshot (the only miss 5 shot is a rooftop
view over the market, nowhere near this house).
Fourth pass (2026-12-16): the elevation redrawn by the AI from the level's render as the builder's finished, ruled drawing.
Tips pass (2026-12-18): red pencil along the gravel strip in the gateway (the bowmen's wall) and red crosses on the
three ground-floor alarm pulls, keyed by a note under the section.
Lore/doodle pass (2026-12-18): a small dagger and the buyer's word on the watch (and Mosley) in red pencil, in
the bare linen below the cellars, left of the title block (the bottom left is full).
Hidden-areas pass (2026-12-19): the two bedchambers beside the master's suite on the first floor are left off the
sheet as well, the same hatched block with NOT SHOWN (his own bedroom keeps note 5a's ring and the red-pencil
fireplace, the library keeps the books note); the suite's name is BEDCHAMBER now."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, vignette as V, helpers_b as B, tips_d as TD
import cv2, numpy as np
from PIL import Image

M = G.Mission(5)
l1 = M.select(rooms=r'L1 \(|Front Gate|Garden', z=(25, 63))
yard = M.select(rooms=r'Yard', z=(25, 80))
l2 = M.select(rooms=r'L2 \(', z=(50, 80))
bs = M.select(rooms=r'Basement', z=(-10, 31))
SC = 2.9                                               # px per foot, every plan
P1 = B.panel_at(l1 + yard, (150, 195), SC)
P2 = B.panel_at(l2, (1050, 185), SC)
PB = B.panel_at(bs, (1050, 590), SC)
INK, RB = (26, 30, 44), (156, 50, 34)
F = 'arch'
pen = S.Pen2('neat', col=INK, width=2.0)
m1, m2, mb = P1.mask(l1, close=2), P2.mask(l2, close=2), PB.mask(bs, close=2)
MASK = {id(P1): m1, id(P2): m2, id(PB): mb}
for m in (m1, m2, mb): S.poche(pen, m, 7, INK)
my = P1.mask(yard, close=7)
for c in K.contours(my, eps=2.5, min_area=400):           # the yard wall, a single ruled line
    pen.c.d.line([(x * 2, y * 2) for x, y in c] + [(c[0][0] * 2, c[0][1] * 2)], fill=INK + (200,), width=3)

# hearths: the fireplaces as an architect draws them (a solid back in the wall, the opening, a hearthstone)
def hearth(P, m, x, y, yaw, s=SC * 1.2):
    c = P.T((x, y)); best = None
    for a0 in (0, 90, 180, 270):                        # the opening faces the room: the side with floor
        a = math.radians(yaw + a0)
        q = (c[0] - math.sin(a) * 5 * s, c[1] + math.cos(a) * 5 * s)
        inside = m[int(q[1]), int(q[0])] > 0 if 0 <= int(q[1]) < G.H and 0 <= int(q[0]) < G.W else False
        back = (c[0] + math.sin(a) * 3 * s, c[1] - math.cos(a) * 3 * s)
        wall = m[int(back[1]), int(back[0])] == 0
        sc_ = inside * 2 + wall
        if best is None or sc_ > best[0]: best = (sc_, a)
    a = best[1]
    def R(dx, dy): return (c[0] + (dx * math.cos(a) - dy * math.sin(a)) * s, c[1] + (dx * math.sin(a) + dy * math.cos(a)) * s)
    pen.c.d.polygon([(u * 2, v * 2) for u, v in [R(-3.5, -2.2), R(3.5, -2.2), R(2.6, -0.6), R(-2.6, -0.6)]], fill=INK + (255,))
    pen.c.d.line([(u * 2, v * 2) for u, v in [R(-3.5, -2.2), R(-3.5, 1.2), R(3.5, 1.2), R(3.5, -2.2)]], fill=INK + (255,), width=4)
    pen.c.d.rectangle([min(R(-4.6, 1.2)[0], R(4.6, 3.2)[0]) * 2, min(R(-4.6, 1.2)[1], R(4.6, 3.2)[1]) * 2,
                       max(R(-4.6, 1.2)[0], R(4.6, 3.2)[0]) * 2, max(R(-4.6, 1.2)[1], R(4.6, 3.2)[1]) * 2], outline=INK + (220,), width=2)
HEARTHS = {}
for (x, y, z, yaw, nm) in M.objects(r'FireplaceYellow|doused_campfire'):
    k = 'l2' if 50 < z < 70 else 'l1' if 35 < z < 50 else None
    if not k or any(math.hypot(x - q[0], y - q[1]) < 5 for q in HEARTHS.get(k, [])): continue
    HEARTHS.setdefault(k, []).append((x, y))
    hearth(P2 if k == 'l2' else P1, m2 if k == 'l2' else m1, x, y, yaw)

lay0 = S.Layout(pen)
for Pn, ps in ((P1, l1), (P2, l2), (PB, bs)):
    S.levels(pen, Pn, 5, ps, M, 3, INK, F, 18, lay=lay0, max_labels=8, up_word='UP')
unk = S.room_mask(PB, M, r'^Counting Room', grow=9, z=(-10, 31))
uy, ux = np.nonzero(unk)

# section A-A: a cut through the house at y = -345, looking toward +y (the plan's right)
AT = -345
LO, HI, ZLO, ZHI = -98, 112, -8, 96
SR = (165, 880, 165 + (HI - LO) * SC, 880 + (ZHI - ZLO) * SC)
air, wat, TS, ss = B.section_masks(B.section_air(5, 'y', AT, LO, HI, ZLO, ZHI), SR, LO, HI, ZLO, ZHI, scale=SC)
B.poche_band(pen, air, 9, INK, hatch=7, outline=2, rect=SR)
G.water_hatch(pen.c, wat, spacing=7, amp=0.6, col=INK, width=1.2, seed=4)

# the front elevation, from the street (the level's walls of the house only)
EL = (1535, 640, 2060, 850)
sc = V.Scene(5, (20, -312, 60), 260, objects=False, box=(-80, 112, -460, -180, 26, 160))
ev = V.subject(sc).view((900, -318, 120), (0, -318, 55), fov=16, size=(1060, 420))
art = V.ink(ev, 'hatch', col=INK, line=2, hatch=6, background=1.0)
# fourth pass: the level's elevation redrawn by the AI as the builder's own ruled drawing (crisp, no shake)
import shotart as SA
EL_SRC = os.path.join(SA.STYLED, 'src_el5.png'); EL_OUT = os.path.join(SA.STYLED, 'el5_architect.png')
if not os.path.exists(EL_OUT):
    bg = Image.new('RGBA', art.size, (255, 255, 255, 255)); bg.alpha_composite(art); bg.convert('RGB').save(EL_SRC)
    sys.path.insert(0, S.ART); import comfy_edit
    comfy_edit.run(EL_SRC, EL_SRC, EL_OUT, "Image 1 is a rough, broken computer line render of a house front. Turn it into a "
                   "finished architect's front elevation of the same house, drawn in ink on drafting linen: every wall given "
                   "proper tall windows with glazing bars and stone sills, ashlar stone courses drawn in fine ruled lines, the "
                   "two octagonal towers with tiled conical roofs (fine ruled hatching on the roof slopes), a proper front gate "
                   "with steps, chimneys on the roofs, all the broken stray dashes and gaps cleaned up, crisp ruled black lines "
                   "of even weight, flat orthographic view, plain white background, no text, no frame, no ground shading. "
                   "Keep the same overall outline, towers and proportions as in image 1.", seed=552, steps=4, mp=1.0)
art = SA.cut_image(EL_OUT, INK, width=1000)
a = np.asarray(art).copy()
ys, xs = np.nonzero(a[..., 3] > 30)
art = art.crop((xs.min() - 4, ys.min() - 4, xs.max() + 4, ys.max() + 4))
k = min((EL[2] - EL[0]) / art.size[0], (EL[3] - EL[1]) / art.size[1])
aw, ah = int(art.size[0] * k), int(art.size[1] * k)
ex, ey = (EL[0] + EL[2]) // 2 - aw // 2, EL[3] - ah
pen.c.layer.alpha_composite(art.resize((aw * 2, ah * 2), Image.LANCZOS), (ex * 2, ey * 2))
from PIL import ImageDraw
pen.c.d = ImageDraw.Draw(pen.c.layer)
pen.c.d.line([((ex - 20) * 2, (EL[3] + 1) * 2), ((ex + aw + 20) * 2, (EL[3] + 1) * 2)], fill=INK + (255,), width=5)   # ground line

lay = S.Layout(pen)
lay.occ = np.maximum(lay.occ, lay0.occ); lay.ii = None
lay.block((ux.min() - 4, uy.min() - 4, ux.max() + 4, uy.max() + 4))
# hidden-areas pass (2026-12-19): the two bedchambers next to the master's suite left off the sheet as well, the
# same hatched block. (His own bedroom keeps the ring of treasure note 5a and the red-pencil fireplace, so it stays.)
_a, _b = P2.T((-17.6, -371.2)), P2.T((27.6, -345.4))
unk2 = np.zeros((G.H, G.W), np.uint8)
cv2.rectangle(unk2, (int(min(_a[0], _b[0])), int(min(_a[1], _b[1]))), (int(max(_a[0], _b[0])), int(max(_a[1], _b[1]))), 255, -1)
uy2, ux2 = np.nonzero(unk2)
lay.block((ux2.min() - 4, uy2.min() - 4, ux2.max() + 4, uy2.max() + 4))
lay.block((ex - 10, ey - 10, ex + aw + 10, EL[3] + 10))
lay.block(SR)
# titles of each drawing, underlined twice the way draughtsmen do
def title(xy, txt, size=34):
    w, h = S.text_size(txt, F, size)
    x = xy[0] + w / 2
    pen.n.text((x, xy[1]), txt, F, size, INK)
    pen.n.d.line([((x - w / 2) * 2, (xy[1] + h * 0.9) * 2), ((x + w / 2) * 2, (xy[1] + h * 0.9) * 2)], fill=INK + (255,), width=4)
    pen.n.d.line([((x - w / 2) * 2, (xy[1] + h * 0.9 + 6) * 2), ((x + w / 2) * 2, (xy[1] + h * 0.9 + 6) * 2)], fill=INK + (255,), width=2)
    lay.block((xy[0] - 6, xy[1] - h, xy[0] + w + 6, xy[1] + h + 10))
title((540, 158), 'GROUND FLOOR')
title((1060, 158), 'FIRST FLOOR')
title((1060, 565), 'CELLARS')
title((1545, 600), 'ELEVATION TO THE STREET', 26)
title((175, 838), 'SECTION A-A', 30)

# section: floor levels from the level itself (ground floor = 0)
for z, txt in ((58, 'FIRST  +18\''), (40, 'GROUND  0\''), (17, 'CELLAR  -23\''), (-4, 'PIT  -44\'')):
    p = TS(HI, z)
    B.level_mark(pen, (p[0] + 34, p[1]), txt, INK, F, 17, left=False)
    pen.n.d.line([((p[0] - 120) * 2, p[1] * 2), ((p[0] + 26) * 2, p[1] * 2)], fill=INK + (150,), width=1)
    lay.block((p[0] + 10, p[1] - 28, p[0] + 200, p[1] + 4))
# the cut, marked on the ground floor across the yard walls
yy0, yy1 = np.nonzero(my)[0].min(), np.nonzero(my)[0].max()
ua = P1.T((0, AT))[0]
B.cut_line(pen, (ua, yy0 - 22), (ua, yy1 + 22), 'A', INK, F, 26, look=(1, 0))
lay.block((ua - 30, yy0 - 60, ua + 40, yy0 + 4)); lay.block((ua - 30, yy1 - 4, ua + 40, yy1 + 60)); lay.block((ua - 3, yy0, ua + 3, yy1))

# rooms: each name on its own floor (spots read off the plan; the level's rooms here are only quarters)
for xy, txt in [((355, 388), 'KITCHEN'), ((322, 462), 'SERVANTS'), ((567, 482), 'GARDEN'),
                ((697, 376), 'DINING'), ((790, 470), 'STUDY'), ((590, 706), 'GATE'), ((640, 262), 'YARD'),
                ((1612, 352), 'LIBRARY'), ((1392, 1002), 'PIT'), ((1345, 690), 'STORES')]:
    B.place_clear(lay, xy, txt, F, (20, 18, 16), INK, search=60)
B.place_clear(lay, (1140, 335), 'BEDCHAMBER', F, (18, 16, 14), INK, search=60)     # (one now: the two beside it are not shown)
B.place_clear(lay, (ua - 22, 435), 'TROPHY ROOM', F, (18, 16), INK, search=30, angle=90)
B.place_clear(lay, P2.T((-11, -313)), 'OPEN TO BELOW', F, (16, 14), INK, search=30, angle=90)
# the counting room: left off by order
lay.callout((ux.mean(), uy.mean()), 'NOT SHOWN', (ux.mean() + 150, uy.mean() - 40), F, 20, INK, bend=0.0, width=2)

# dimensions of the ground floor (feet)
xs = [v[0] for p in l1 + yard for v in p['verts']]; ys = [v[1] for p in l1 + yard for v in p['verts']]
a = P1.T((max(xs), min(ys))); c = P1.T((max(xs), max(ys))); b = P1.T((min(xs), max(ys)))
S.dimension(pen, a, c, '%d FT' % round(max(ys) - min(ys)), INK, off=(0, 52), size=18)
S.dimension(pen, b, c, '%d FT' % round(max(xs) - min(xs)), INK, off=(30, 0), size=18)
lay.block((a[0], a[1] + 30, c[0], c[1] + 80)); lay.block((b[0] + 10, b[1], c[0] + 60, c[1]))

# scale, north point, title block
S.scale_bar(pen, P1, (1570, 950), 100, INK, step=10, label_every=25)
lay.block((1550, 900, 1570 + 100 * SC + 30, 990))
S.north_arrow(pen, (1990, 960), INK)
lay.block((1950, 880, 2030, 1010))
TB = (1530, 1110, 2060, 1290)
d = pen.n.d
d.rectangle([TB[0] * 2, TB[1] * 2, TB[2] * 2, TB[3] * 2], outline=INK + (255,), width=5)
d.rectangle([(TB[0] + 6) * 2, (TB[1] + 6) * 2, (TB[2] - 6) * 2, (TB[3] - 6) * 2], outline=INK + (255,), width=2)
d.line([(TB[0] * 2, (TB[1] + 62) * 2), (TB[2] * 2, (TB[1] + 62) * 2)], fill=INK + (255,), width=2)
d.line([(TB[0] * 2, (TB[1] + 132) * 2), (TB[2] * 2, (TB[1] + 132) * 2)], fill=INK + (255,), width=2)
d.line([((TB[0] + 300) * 2, (TB[1] + 132) * 2), ((TB[0] + 300) * 2, TB[3] * 2)], fill=INK + (255,), width=2)
pen.n.text(((TB[0] + TB[2]) / 2, TB[1] + 34), "A GENTLEMAN'S RESIDENCE", F, 29, INK)
pen.n.text(((TB[0] + TB[2]) / 2, TB[1] + 82), 'PLANS, SECTION AND ELEVATION', F, 20, INK)
pen.n.text(((TB[0] + TB[2]) / 2, TB[1] + 112), 'FOR THE BUILDER. NOT TO BE COPIED', F, 17, INK)
pen.n.text((TB[0] + 150, TB[1] + 156), 'SCALE 1 IN. TO 8 FT', F, 16, INK)
pen.n.text((TB[0] + 415, TB[1] + 156), 'SHEET 2 OF 6', F, 16, INK)
lay.block((TB[0] - 10, TB[1] - 10, TB[2] + 10, TB[3] + 10))

# the buyer's red pencil
def red(target, txt, at, bend=0.15, seed=1):
    S.small_cross(pen, target, RB, size=10, seed=seed)
    return lay.callout((target[0], target[1] + 8), txt, at, 'hand', 30, RB, bend=bend, jitter=0.8, seed=seed)
g = P1.T((18, -404)); B.place_clear(lay, (g[0] + 40, g[1] + 20), 'guards!', 'hand', (32, 28), RB, search=90, jitter=0.8, seed=2)
bk = P2.T((25, -248)); red(bk, "his books are never out of place", (1890, 395), bend=0.2, seed=7)
fp = P2.T(min(HEARTHS.get('l2', [(3, -387)]), key=lambda q: q[1]))
red(fp, 'huge fireplaces up here', (1180, 528), bend=-0.2, seed=11)
pt = PB.T((55, -308)); red(pt, 'burricks. stay off the planks', (1760, 1050), bend=0.2, seed=13)
lay.place((640, 1285), "a servant took this off the steward's desk. it cost me a week's take.", 'hand', 30, RB, jitter=0.7, seed=5, search=80)
# tips pass (2026-12-18): the gravel strip in the gateway under the bowmen's wall, wavy red pencil along it
gx = P1.T((88.5, -338)); gx1 = P1.T((88.5, -283))
wav = [(gx[0] + (gx1[0] - gx[0]) * t, gx[1] + (gx1[1] - gx[1]) * t + 3.2 * math.sin(t * 2 * math.pi * 11)) for t in np.linspace(0, 1, 90)]
pen.n.stroke(wav, 2.4, RB, amp=0.3, seed=21, closed=False)
lay.block((min(gx[0], gx1[0]) - 4, gx[1] - 8, max(gx[0], gx1[0]) + 4, gx[1] + 8))
gm = ((gx[0] + gx1[0]) / 2 + 40, gx[1] + 4)
def red_lines(c, lines, size=28, seed=0, lh=40):
    """The buyer's red pencil, written exactly at c (a spot checked by eye: blank paper the layout keeps
    for the section's frame), blocked in the layout. Returns (cx, cy, w, h)."""
    dims = [S.text_size(l, 'hand', size) for l in lines]
    w, h = max(d[0] for d in dims), lh * len(lines)
    for i, ln in enumerate(lines):
        S.hand_text(pen, (c[0], c[1] - h / 2 + lh / 2 + i * lh), ln, 'hand', size, RB, 0.8, seed + i)
    lay.block((c[0] - w / 2 - 4, c[1] - h / 2 - 4, c[0] + w / 2 + 4, c[1] + h / 2 + 4))
    return c[0], c[1], w, h
cx, cy, w, h = red_lines((812, 885), ['gravel in the gate passage.', 'the bowmen on the wall hear it'], seed=22)
pen.n.arrow((cx - w / 2 + 20, cy - h / 2 - 4), (gm[0] - 8, gm[1] + 4), RB, 2, seed=23, bend=-0.1)
# the alarm pulls (tips pass): the note under the section, keyed with the same red cross
cx, cy, w, h = red_lines((575, 1203), ['alarm pulls. one guard at one of these and the streets fill up'], seed=24)
S.small_cross(pen, (cx - w / 2 - 24, cy - h / 4), RB, size=10, seed=35); lay.block((cx - w / 2 - 40, cy - h / 2, cx - w / 2, cy))
for k, (w_, dy) in enumerate([((0.1, -377.2), -6), ((14, -215), 0), ((64, -289.6), 0)]):   # the first nudged clear of 'guards!'
    q = P1.T(w_); S.small_cross(pen, (q[0], q[1] + dy), RB, size=10, seed=31 + k)
# lore/doodle pass (2026-12-18): the watch here, in red pencil with a small dagger beside it
wx_, wy_, ww_, wh_ = lay.place_lines((1305, 1228), ['the watch round here takes coin.', 'all but the woman, Mosley'], 'hand', 28, RB,
                                     spacing=1.3, jitter=0.8, seed=40, search=30, align='l')
dg = lay.spot((wx_ - ww_ / 2 - 46, wy_), 70, 94, search=40)
lay.block(TD.dagger(pen, dg, 44, RB, seed=41, w=2.2))
paper = S.linen(seed=23)
lay.callout((ux2.mean() + 10, uy2.min() + 18), 'NOT SHOWN', (1450, 172), F, 20, INK, bend=0.0, width=2)
S.finish(pen, paper, [(unk, 'redact', 7), (unk2, 'redact', 17)]).save(os.path.join(S.ART, 'out', 'm5b_frag.png')); print('ok')
