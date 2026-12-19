"""the burrick tunnels (Bonehoard) in the grave robber Adolpho's old-fashioned hand, scratchy ink on
stained vellum. Small drawn skulls where the burricks are, deep passages dashed, crude arrows up and down.
Third pass (2026-12-16): the skulls are burrick skulls now (long jaw, crest), one for each beast and
crossed out where three lay dead; the fire arrows he found on a shelf drawn where they lie, with a quick
pen sketch of the shelf from where he stood; the dates he came down kept in the margin; a plate of the
octagon halls cut from some old book pinned to the sheet, one corner torn off. His blood over the worst
nest, where the drawing gives out.
Fourth pass (2026-12-16): the shelf and the horn redrawn alone in his scratchy quill hand (cut out by their outline).
Tips pass (2026-12-18): a burrick entry (bestiary.py) in the right margin in place of his red note on the skulls; the
plate made smaller and moved to the left margin, his dates to the foot; the draughtboard floor of the shelf room added
to his fire-arrow note; the nine Hammer saints drawn in their little room with a note.
Two-pages pass (2026-12-18): this is page B now, found in the upper vaults (where his tunnels come up); page A is
the Hammer masons' survey of the gate and the upper vaults (m4_vaults.py, sold). Nothing moved: the shelf and the
saints are in his tunnels, and the horn and the octagon plate show places neither page draws.
Hidden-areas pass (2026-12-19): the deeper passages under the rest are no longer drawn, only his '?' where each
lies; the shelf room and the way to it stay dashed."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, helpers_a as A, shotart as SA, tips_a as T, bestiary as BE
import cv2, numpy as np
from PIL import Image
# his hand, for the AI redraws of the shots (fourth pass: things cut out by their own outline)
HAND = ("a quick old-fashioned pen sketch by a grave robber with a scratchy quill: spidery dark brown ink lines, "
        "quick scratchy cross-hatching in the shadows, practised but hasty, brown ink only, no colour")
M = G.Mission(4)
hi = M.select(rooms=r'BurrickTunnels', z=(-48, 30))
lo = M.select(rooms=r'BurrickTunnels', z=(-130, -48))
wat = M.select(rooms=r'BurrickTunnels', medium=2)
P = G.Panel(hi + lo + wat, (130, 230, 2080, 1300), pad=30)
INK, LEAD, RED = (40, 22, 12), (110, 70, 44), (120, 26, 16)
pen = S.Pen2('scratch', col=INK, width=4.2)
mh = P.mask(hi); ml = P.mask(lo); mw = P.mask(wat, close=3)
pen.walls(cv2.bitwise_or(mh, mw), seed=4)
G.water_hatch(pen.c, mw, spacing=16, amp=2, col=INK, width=1.6, seed=6)
only_low = cv2.subtract(ml, cv2.dilate(mh, np.ones((5, 5), np.uint8)))
# hidden-areas pass (2026-12-19): the deeper passages he only knew went on below are no longer drawn (no dashes);
# the upper tunnels' walls stay as they were (the deep ones ran beside and under them); his '?' on each. The shelf
# room and the way to it stay dashed. (The unknown op is kept inside them, for the 'you are here' zones.)
def _cw(p): return np.mean([v[0] for v in p['verts']])
deep = cv2.subtract(P.mask([p for p in lo if _cw(p) < 215]), cv2.dilate(mh, np.ones((5, 5), np.uint8)))
deep = cv2.dilate(cv2.morphologyEx(deep, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), np.ones((7, 7), np.uint8))
pen.walls(cv2.subtract(only_low, deep), seed=50, dashed=True, min_area=200)
plan = cv2.bitwise_or(mh, ml)
lay = S.Layout(pen, plan=plan)
S.levels(pen, P, 4, hi + lo, M, 1, INK, 'apple', 26, lay=lay, max_labels=4)

# a burrick skull for each beast, crossed through where they lay dead
seen, dead_seen = [], []
for x, y, z, yaw, nm in M.objects(r'Burrick'):
    if nm not in ('Burrick', 'DeadBurrick1', 'DeadBurrick2'): continue
    c = P.T((x, y))
    if not (S.SAFE[0] < c[0] < S.SAFE[2] and S.SAFE[1] < c[1] < S.SAFE[3]): continue
    isdead = nm.startswith('Dead')
    if (isdead and dead_seen) or (not isdead and any(np.hypot(c[0] - q[0], c[1] - q[1]) < 50 for q in seen)): continue
    if isdead: c = (c[0] + 10, c[1] + 40)     # the dead lie a little apart from the live one
    cx, cy = lay.spot(c, 76, 56, search=60)
    (dead_seen if isdead else seen).append((cx, cy))
    A.draw(pen, 'burrick', (cx, cy), 32, RED, seed=len(seen) + 7 * len(dead_seen), width=3.0)
    if nm.startswith('Dead'):
        pen.n.stroke([(cx - 34, cy + 24), (cx + 34, cy - 24)], 3.4, INK, amp=0.3, seed=len(seen), closed=False)
    lay.block((cx - 38, cy - 34, cx + 38, cy + 28))
dead = dead_seen[0] if dead_seen else P.T((-1, 300))

# the fire arrows on the shelf, and the shelf as he drew it from the doorway
fa = P.T((229.4, 88)); fa = (fa[0], fa[1] + 42)
A.draw(pen, 'arrows', fa, 22, INK, seed=8, width=2.8); lay.block((fa[0] - 26, fa[1] - 26, fa[0] + 26, fa[1] + 26))
e50 = A.entry(50)
sk = SA.cut_image(SA.cut_drawing(50, 'shelf_adolpho', 'stone shelf with arrows', HAND), INK, width=430, sides={'r': 0.3}, seed=50, shake=1.2)
q50 = SA.sight_mark(pen, P, e50, INK, length=36, spread=22, seed=50)
SKX, SKY = fa[0] - 380, fa[1] - 80
A.put(pen, sk, (SKX, SKY), angle=-3); lay.block((SKX - sk.width / 2, SKY - sk.height / 2, SKX + sk.width / 2, SKY + sk.height / 2))
pen.n.arrow((SKX + 175, SKY + 20), (fa[0] - 34, fa[1] - 4), INK, 2, seed=9, bend=-0.15)

# the plate cut from a book: room kept for it (tips pass: smaller, moved to the left margin so the
# burrick entry can have the right-hand margin)
PW, PH = 330, 236
PX, PY = 340, 706
lay.block((PX - PW / 2 - 14, PY - PH / 2 - 18, PX + PW / 2 + 14, PY + PH / 2 + 16))

# the horn on its stone, drawn close up (the shot cut down to it; taken beyond these tunnels, so no mark)
e52 = A.entry(52)
horn = SA.cut_image(SA.cut_drawing(52, 'horn_adolpho', 'horn on its stone block', HAND), INK, height=165, sides={'b': 0.35}, seed=52, shake=1.2)
HW, HH = horn.width, horn.height
hx, hy = 2000, 330
A.put(pen, horn, (hx, hy)); lay.block((hx - HW / 2 - 10, hy - HH / 2 - 10, hx + HW / 2 + 10, hy + HH / 2 + 10))
pass     # no words: the horn needs none
lay.block((hx - HW / 2 - 170, hy - 52, hx - HW / 2 - 6, hy + 24))


lay.place((560, 160), 'the burrick tunnels', 'apple', 58, INK, search=30)
lay.place((560, 228), 'under the Halls of Echoing Repose', 'apple', 30, INK, search=30)
def say(at, lines, size, target, col=LEAD, seed=0):
    x, y, w, h = A.write(lay, pen, at, lines, 'apple', size, col)
    if target:
        ex = min(max(target[0], x - w / 2 - 6), x + w / 2 + 6); ey = min(max(target[1], y - h / 2 - 2), y + h / 2 + 2)
        pen.n.stroke([(ex, ey), target], 2, col, amp=0.4, seed=seed, closed=False)
    return x, y, w, h
say((480, 320), ['up to the octagons'], 30, P.T((-15, 38)), seed=1)
say((250, 520), ['to the lower', 'octagons'], 28, P.T((-38, -120)), seed=2)
say((700, 790), ['up to the vaults'], 30, P.T((51, 86)), seed=3)
# the shelf room's floor (tips pass); his fire-arrow line is gone (user 2026-12-18: the shelf drawing says it)
A.write(lay, pen, (SKX + 10, SKY - 150), ['the floor in there is laid like', 'a draughtboard. the low stones', 'loose arrows'], 'apple', 22, INK, spacing=1.0)
x, y, w, h = lay.place_lines((1190, 330), ['three lie dead', 'in here'], 'apple', 26, RED, search=30, spacing=1.0)   # (tips pass: moved left for the statue note)
pen.n.arrow((x + w / 2 + 6, y + h / 2 - 10), (dead[0] - 8, dead[1] - 30), RED, 2, seed=5, bend=0.1)
A.write(lay, pen, (SKX, SKY + 145), ['- - -  deeper, under the rest'], 'apple', 24, INK)
# the days he came down, kept at the foot of the sheet (tips pass: moved here from the left margin)
A.write(lay, pen, (1356, 1262), ['down on the 3rd, the 9th,', 'the 14th, the 22nd'], 'apple', 19, LEAD)
# tips pass (2026-12-18): the nine Hammer saints in their ring at the north end, up the rope
rg = P.T((-13, 440)); rg = (rg[0] - 1, rg[1] - 31)              # in the body of the little cross-shaped room, off its neck
lay.block(T.draw(pen, 'statue_ring', rg, 20, INK, mode='sketch', seed=60, width=2.0))
sx, sy, sw, sh = A.write(lay, pen, (1676, 352), ['nine Hammer saints in a ring,', 'up a rope. The Hammers', 'built these tombs.'],
                         'apple', 20, INK, spacing=1.0)
pen.n.stroke([(sx + sw / 2 - 20, sy + 6), (rg[0] - 26, rg[1] - 8)], 2, INK, amp=0.4, seed=61, closed=False)
# the burrick, as he knew it (bestiary entry; replaces his old red note on the skulls, which said they hear every step)
BE.entry(pen, lay, (1795, 962), 'burrick', 'The burrick.',
         ['Slow on its feet but keen of eye,', 'and hard to creep up on.', 'Its belch is a cloud of poison.',
          'Keep to its flank and never', 'stand before the mouth.'], 'apple', 22, INK, pic_w=250, pic_h=170, side='top', seed=62, search=60)
A.write(lay, pen, (1935, 1276), ['Adolpho'], 'apple', 40, INK)

cl = max(seen, key=lambda q: sum(np.hypot(q[0] - o[0], q[1] - o[1]) < 220 for o in seen)) if seen else (1100, 700)
n_, lab_, st_, cen_ = cv2.connectedComponentsWithStats(cv2.dilate(deep, np.ones((61, 61), np.uint8)))
far = cv2.distanceTransform((mh == 0).astype(np.uint8), cv2.DIST_L2, 5)
for i in range(1, n_):                                    # his '?' where each of them lies, clear of the upper walls
    if st_[i][4] < 9000: continue
    ys_, xs_ = np.nonzero((lab_ == i) & (deep > 0)); k = int(np.argmax(far[ys_, xs_]))
    pen.n.text((xs_[k], ys_[k]), '?', 'apple', 56, INK)
paper = S.vellum(seed=22)
img = S.finish(pen, paper, [(cv2.subtract(cv2.erode(deep, np.ones((15, 15), np.uint8)), cv2.dilate(mh, np.ones((31, 31), np.uint8))), 'unknown:6', 7)])


def adolpho_blood(img, c, seed=0):
    """His blood over the worst place, covering the plan there (user 2026-12-19: the old soft wash read as
    spilt wine): long dried, so dark brown-red, crisp and ragged at the edge, darker at the dried rim,
    mottled where it pooled thick or thin, a few clots, and drops splashed round it."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:G.H, 0:G.W].astype(np.float32)
    def nz(sc, k): return S.K.noise(G.H, G.W, sc, seed + k)
    cx, cy = c
    # the pool: ragged at two scales, a lobe or two where it ran
    r = np.hypot((xx - cx) / 118, (yy - cy) / 96) + (nz(40, 1) - 0.5) * 0.55 + (nz(9, 2) - 0.5) * 0.14
    for k in range(3):
        a_ = rng.uniform(0, 2 * np.pi); lx, ly = cx + np.cos(a_) * rng.uniform(70, 110), cy + np.sin(a_) * rng.uniform(55, 90)
        r = np.minimum(r, np.hypot((xx - lx) / rng.uniform(30, 50), (yy - ly) / rng.uniform(25, 45)) + (nz(10, 3 + k) - 0.5) * 0.3)
    pool = np.clip((1 - r) / 0.05, 0, 1)
    th = pool * (0.35 + 0.5 * np.clip((nz(35, 6) - 0.3) * 1.5, 0, 1) + 0.15 * nz(4, 7))
    for k in range(6):                                        # clots
        d = np.hypot(xx - (cx + rng.normal(0, 45)), yy - (cy + rng.normal(0, 38))) / rng.uniform(5, 11)
        th = np.maximum(th, np.clip((1 - d) / 0.3, 0, 1) * 0.95 * pool)
    # drops thrown out round it, crisp, with fine specks; a few big ones ran a little
    for k in range(26):
        a_ = rng.uniform(0, 2 * np.pi); dd = rng.uniform(100, 230)
        x, y = cx + np.cos(a_) * dd * 1.15, cy + np.sin(a_) * dd * 0.9
        rad = rng.uniform(2.5, 11) * (1.3 - dd / 330)
        d = np.hypot(xx - x, yy - y) / (rad * (1 + (nz(3, 60 + k) - 0.5) * 0.35))
        th = np.maximum(th, np.clip((1 - d) / 0.12, 0, 1) * 0.95)
        if rad > 8 and rng.random() < 0.4:
            run = rng.uniform(10, 24); t = np.clip((yy - y) / run, 0, 1)
            tail = (yy > y) & (yy < y + run) & (np.abs(xx - x) < rad * 0.4 * (1 - t))
            th = np.maximum(th, tail * 0.6 * (1 - 0.5 * t))
        for _ in range(int(rad / 2.2)):
            sx, sy = x + rng.normal(0, rad * 2.3), y + rng.normal(0, rad * 2.3)
            th = np.maximum(th, (np.hypot(xx - sx, yy - sy) < rng.uniform(1, 2.4)) * 0.85)
    m = (th > 0.05).astype(np.uint8)
    rim = cv2.GaussianBlur((m - cv2.erode(m, np.ones((7, 7), np.uint8))).astype(np.float32), (0, 0), 1.2)
    th = np.clip(cv2.GaussianBlur(th, (0, 0), 0.8) * (0.8 + 0.3 * nz(4, 70)) + rim * 0.5, 0, 1)
    soak = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3) * 0.10 * (1 - m)   # where the vellum drank it
    f = np.asarray(img.convert('RGB')).astype(np.float32) / 255
    body = np.array([0.40, 0.10, 0.07], np.float32); dark = np.array([0.21, 0.05, 0.03], np.float32)
    col = body * (1 - th[..., None]) + dark * th[..., None]
    a = np.clip(0.80 + th * 0.18, 0, 0.96) * m                     # thick: it lies over the ink and hides most of the plan
    f = f * (1 - a[..., None]) + col * a[..., None]
    f = f * (1 - soak[..., None] * (1 - body))                       # the halo only tints the paper round it
    return S.Image.fromarray(np.clip(f * 255, 0, 255).astype(np.uint8))
img = adolpho_blood(img, cl, seed=6)

# the plate: cut square from a printed book, the octagon halls in a line engraving, a printed caption;
# pinned through the top, the lower corner torn away
sheet, m0 = A.scrap_sheet((PW, PH), (226, 216, 192), seed=40, torn_edges=False, fibres=False)
art = SA.shot_image(SA.path_of(A.entry(51)), 'engraving', (PW - 60, PH - 80), ink=(30, 26, 22), seed=51, fade=0.02)
d = __import__('PIL.ImageDraw', fromlist=['x']).Draw(sheet)
d.rectangle([m0 + 26, m0 + 22, m0 + PW - 26, m0 + PH - 54], outline=(40, 34, 28, 255), width=2)
sheet.alpha_composite(art, (m0 + 30, m0 + 26))
A.print_text(sheet, (m0 + PW / 2, m0 + PH - 30), 'The Octagon Halls, looking down.', 'fell', 19, (40, 34, 28))
A.print_text(sheet, (m0 + PW - 30, m0 + 12), '47', 'fell', 16, (60, 52, 44))
sheet = A.tear_corner(sheet, 'br', 70, seed=4)
img = A.glue(img, sheet, (PX, PY), angle=3, shadow=(8, 10), dark=0.4, blur=6)
img = A.pin(img, (PX - 10, PY - PH / 2 + 4), col=(60, 60, 64))
img.save(os.path.join(S.ART, 'out', 'm4b_frag.png')); print('ok')
