"""the Lost City, page A (sold), new in the two-pages pass (2026-12-18): the upper half of the buried city as a
scavenger from the Old Quarter knows it. Since the quake he goes down past the Watch's barricade for whatever
can be carried off, and he drew what he had seen for the fence on the back of the very notice that closed
the quarter, torn off a wall (the print through backwards, dried paste brushed across it, scraps of an older
bill stuck to it). A stub of blue-black grease crayon, even and waxy, skipping over the paper's grain, and a
red one for what to keep away from; his plain round hand (Gochi Hand). The ruins above where you come down,
the caves round to the way out, the library, the houses and the market, nothing past the market (Sangar's
sheet, page B m9b_palace.py, has that). What lives where drawn small with a key in his words; the doused fire
in the houses' square where a party camped (page B lies there). Moved here from Sangar's sheet: the way in and
the way out, the view over the roofs (the lanes burn) and the carved slab, redrawn in his crayon. Left off
for the treasure notes: the cache behind the dark gate (9a), the idol square's roofs (9b), the masks (9c)."""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, icons as I, frag as G, helpers_a as A, tips_h as TH
import cv2, numpy as np
from PIL import Image

M = G.Mission(9)
INK, RED = TH.CRAYON, TH.RED_CRAYON
F = 'gochi'
AR = r"^(UpperCity|Caverns( \||$)|Library|L2R|Resident|R2M|Marketplace)"
area = M.select(rooms=AR, medium=1)
wat = M.select(rooms=AR, medium=2)
P = G.Panel(area + wat, (130, 300, 1620, 1330), pad=20, rot=270)
def clean(m, keep=0.004):                       # drop stray bits that aren't part of the city
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((9, 9), np.uint8)))
    tot = st[1:, cv2.CC_STAT_AREA].sum()
    ok = [j for j in range(1, n) if st[j, cv2.CC_STAT_AREA] >= keep * tot]
    return (np.isin(lab, ok) & (m > 0)).astype(np.uint8) * 255
mw = clean(P.mask(wat, close=3), 0.0005)
mall = clean(cv2.bitwise_or(P.mask(area), mw), 0.02)
mw = cv2.bitwise_and(mw, mall)
pen = TH.Crayon(width=4.6)
pen.walls(mall, seed=9)
G.water_hatch(pen.c, mw, spacing=15, amp=2, col=INK, width=1.8, seed=10)
lay = S.Layout(pen, plan=mall); J = 0.8

# ---- what lives where, drawn small where he met it (the fire in red), and a key for them
SIGNS = [('flame', 'FireElementalYellow', 'fire that moves about', RED), ('beast', '^Burrick$', 'burricks', INK),
         ('spider', 'Spider', 'big spiders', INK), ('lava', '^amb .*lava|^lava', 'hot ground', RED)]
def objs(pat, gap=70):
    keep = []
    m = cv2.dilate(mall, np.ones((41, 41), np.uint8))
    for o in M.objects(pat.strip('^$')):
        if not re.search(pat, o[4]): continue
        t = P.T(o)
        if not (0 <= int(t[1]) < G.H and 0 <= int(t[0]) < G.W and m[int(t[1]), int(t[0])]): continue
        if all(np.hypot(t[0] - k[0], t[1] - k[1]) > gap for k in keep): keep.append(t)
    return keep
FOUND = [(k, objs(pat, 260 if k == 'lava' else 70), txt, col) for k, pat, txt, col in SIGNS]
FOUND = [f for f in FOUND if f[1]]

# ---- two things he drew down there (Sangar's brush drawings, gone over in his crayon)
import shotart as SA
def crayoned(n, key, subject, c, cap, height=None, width=None, sides=None, grow=2, strength=1.0):
    art = SA.cut_image(SA.cut_drawing(n, key, subject, 'crayon'), INK, height=height, width=width, sides=sides, seed=n + 40, shake=2.0)
    art = TH.crayon_art(art, grow=grow, strength=strength)
    A.put(pen, art, c)
    lay.block((c[0] - art.width / 2 - 8, c[1] - art.height / 2 - 8, c[0] + art.width / 2 + 8, c[1] + art.height / 2 + 8))
    lay.place_lines((c[0], c[1] + art.height / 2 + 44), cap, F, 26, INK, spacing=1.05, jitter=J, seed=n, search=40)
crayoned(3, 'roofs_explorer', 'rooftops', (1850, 360), ['the houses from up on a roof.', 'the lanes burn'], width=360, sides={'l': 0.25, 'b': 0.3})
crayoned(2, 'slab_explorer', 'carved slab', (1860, 760), ['a stone with pictures cut in.', 'too heavy to carry off'], height=170, grow=1, strength=0.7)

# ---- the names, first, where the floor has room
lay.place((640, 160), 'Under the Old Quarter', F, 70, INK, jitter=J, seed=1, search=20)
lay.place((640, 238), 'as far as the market and no further', F, 32, INK, jitter=J, seed=2, search=20)
def chain0(p):
    ch = M.chain(p); return ch[0] if ch and ch[0] else ''
for name, rx, size in [('the Old Quarter, fallen in', r'^UpperCity', 34), ('caves', r'^Caverns$', 36), ('the library', r'^Library', 34),
                       ('houses', r'^Resident', 36), ('the market', r'^Marketplace', 36)]:
    qm = cv2.bitwise_and(P.mask([p for p in area if re.search(rx, chain0(p))]), mall)
    if not qm.any(): continue
    dt = cv2.distanceTransform((qm > 0).astype(np.uint8), cv2.DIST_L2, 5)
    cy, cx = np.unravel_index(dt.argmax(), dt.shape)
    A.label(lay, pen, (cx, cy), name, F, size, INK, reach=320, jitter=J, seed=len(name), lead_w=2.6, shrink=(1.0, 0.85))

# ---- the way down and the way out
for w, txt in [((-156.5, 129.0), 'the way down'), ((-108, -173), 'way out')]:
    t = P.T(w); S.small_cross(pen, t, INK, 11)
    A.label(lay, pen, t, txt, F, 32, INK, reach=260, jitter=J, seed=len(txt), lead_w=2.6)

# ---- the camp in the houses' square: a doused fire, sticks crossed under it
ct = P.T((184.6, 23.6))
for k in (-1, 1): pen.n.stroke([(ct[0] - 18, ct[1] + 9 * k + 10), (ct[0] + 18, ct[1] - 9 * k + 10)], 4.0, INK, amp=0.3, seed=80 + k, closed=False)
for k in range(3): pen.n.stroke([(ct[0] - 8 + k * 8, ct[1] + 2), (ct[0] - 10 + k * 9, ct[1] - 12 - (k % 2) * 6)], 2.4, INK, amp=0.6, seed=84 + k, closed=False)   # the smoke of a fire gone out
lay.block((ct[0] - 24, ct[1] - 26, ct[0] + 24, ct[1] + 24))
A.label(lay, pen, (ct[0], ct[1] - 4), "somebody's camp, gone cold", F, 28, INK, reach=300, jitter=J, seed=83, lead_w=2.6)

for i, (kind, pts, txt, col) in enumerate(FOUND):
    for j, t in enumerate(pts):
        x, y = lay.spot(t, 34, 34, search=40)
        I.icon(pen, kind, (x, y), 15, col, 'sketch', seed=10 * i + j)
        lay.block((x - 18, y - 18, x + 18, y + 18))

# ---- his warnings
kx, ky, kw, kh = lay.place_lines((1850, 1180), ['     ' + f[2] for f in FOUND], F, 28, INK, align='l', spacing=1.1, jitter=J, seed=90, search=80)
lh = kh / len(FOUND)
for i, (kind, pts, txt, col) in enumerate(FOUND):
    I.icon(pen, kind, (kx - kw / 2 + 18, ky - kh / 2 + lh * (i + 0.5)), 14, col, 'sketch', seed=50 + i)
mk = P.T((150.0, -100.0))
x, y, w, h = lay.place_lines((mk[0] + 40, mk[1] + 190), ['past the market the fire walks.', 'I turned back here'], F, 30, RED, spacing=1.05, jitter=J, seed=95, search=160)
lay.place_lines((1380, 228), ['the quake took the streets down.', 'mind where you put your feet', 'in the old quarter'], F, 28, INK, spacing=1.05, jitter=J, seed=96, search=60)

paper = TH.notice_back(seed=91)
pen.compose(paper).save(os.path.join(S.ART, 'out', 'm9_frag.png')); print('ok')
