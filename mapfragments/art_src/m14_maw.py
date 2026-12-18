"""the Maw, redesign 3 (2026-12-16): the way down drawn as a stack. A scholar's journal leaf,
damp from the caves; he drew each place he reached as a slab seen from above at a slant, one under the
next as deep as he went, with the drops between them dashed in, a rule of how far down he thought he
was, and little drawings of what he met. His hand gets worse the deeper he goes; the pit gives out."""
import sys, os, re, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, icons as I, frag as G, floors as F
import cv2, numpy as np

M = G.Mission(14)
INK = (44, 34, 30)
PAPER = (232, 223, 196); EDGE = (196, 184, 156)
L = [('stair', r'^Stairway', 'the stair', None, 1.0), ('ice', r'^(IceSlides|BottomOfSlope)', 'ice, and fire beside it', 300, 1.2),
     ('caves', r'^The Maw of', 'the cocoon caves', 400, 1.4), ('tree', r'^(TreeLand|ByTheTree)', 'the great tree', 500, 1.7),
     ('pit', r'^(RitualPit|StartRitual|ByBridge|ByBadPortal)', 'the pit', 550, 2.2)]
PS = {k: M.select(rooms=rx) for k, rx, *_ in L}
allv = np.array([v[:2] for ps in PS.values() for p in ps for v in p['verts']])
C = tuple(allv.mean(0))
TOP, STEP, CX = 300, 222, 1230
P = {k: S.Oblique(C, 1.5, 35, 0.4, (CX, TOP + i * STEP)) for i, (k, *_r) in enumerate(L)}

pen = S.Pen2('scratch', col=INK, width=3.0)
masks = {}
for k, *_r in L:
    m = P[k].mask(PS[k])
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((11, 11), np.uint8)))
    if n > 2:
        big = st[1:, cv2.CC_STAT_AREA].max()
        m = (np.isin(lab, [j for j in range(1, n) if st[j, cv2.CC_STAT_AREA] >= 0.15 * big]) & (m > 0)).astype(np.uint8) * 255
    masks[k] = m
# draw from the bottom up, each slab covering what lies under it
for i, (k, *_r) in reversed(list(enumerate(L))):
    m = masks[k]
    side = cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, 16]]), (G.W, G.H))
    slab = cv2.bitwise_or(m, side)
    S.fill_mask(pen, slab, EDGE, 255)
    S.fill_mask(pen, m, PAPER, 255)
    pen.walls(slab, seed=70 + i * 13)
    pen.walls(m, seed=30 + i * 11)
S.bleed(pen, 2.2, 0.28)
plan = np.zeros_like(masks['stair'])
for m in masks.values(): plan = cv2.bitwise_or(plan, m)
lay = S.Layout(pen, plan=plan)

# the drops between them: where one place opens into the next (nearest floors of the two, from the level)
links = [('stair', (17, -61), 'ice', (20, -69)), ('ice', (-12, -12), 'caves', (-12, -12)),
         ('caves', (-143, -34), 'tree', (-162, -83)), ('tree', (-224, -70), 'pit', (-224, -58)),
         ('caves', (-146, 280), 'pit', (-135, 270))]
for a, wa, b, wb in links:
    pa, pb = P[a].T(wa), P[b].T(wb)
    pts = [(pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t) for t in np.linspace(0, 1, 60)]
    for j in range(0, len(pts) - 2, 4):
        pen.n.stroke(pts[j:j + 2], 2.4, INK, amp=0.2, seed=j, closed=False, taper=False)
    for q in (pa, pb):
        pen.n.d.ellipse([(q[0] - 7) * 2, (q[1] - 4) * 2, (q[0] + 7) * 2, (q[1] + 4) * 2], outline=INK + (255,), width=4)
    pen.n.arrow((pb[0], pb[1] - 30), (pb[0], pb[1] - 8), INK, 2.5, seed=int(pb[0]), bend=0)

# the rule down the left: how deep he thought each place was
RX0 = 300
ys = [TOP + i * STEP for i in range(len(L))]
pen.n.stroke([(RX0, ys[0] - 40), (RX0, ys[-1] + 40)], 3, INK, amp=0.8, seed=3, closed=False)
for (k, rx, label, depth, jit), y in zip(L, ys):
    pen.n.stroke([(RX0 - 14, y), (RX0 + 14, y)], 3, INK, amp=0.3, seed=int(y), closed=False)
    S.hand_text(pen, (RX0 - 105, y - 2), 'the door' if depth is None else '%d ft?' % depth, 'calli', 30, INK, jit, int(y))
    lay.block((RX0 - 190, y - 30, RX0 + 20, y + 30))
    # its name, just left of the slab
    ys_, xs_ = np.nonzero(masks[k]); x0 = xs_.min()
    lay.place((max(RX0 + 160, x0 - 150), y - (50 if k == 'pit' else 0)), label, 'calli', 34, INK, jitter=jit, seed=len(label), outside=True, search=120)
    pen.n.stroke([(RX0 + 16, y), (RX0 + 40, y)], 2, INK, amp=0.3, seed=int(y) + 1, closed=False)

# what he met, drawn small where he met it
rooms, names = M.rooms, M.names
RXd = {k: rx for k, rx, *_ in L}
def where(pat, k, gap=60):
    out = []
    for o in M.objects(pat):
        if not re.search(pat, o[4]): continue
        r = F.room_at(rooms, (o[0], o[1], o[2] + 1))
        if not (r and re.search(RXd[k], names.get(r['oid'], ''))): continue
        q = P[k].T(o)
        if masks[k][min(G.H - 1, int(q[1])), min(G.W - 1, int(q[0]))] == 0: continue
        if all(np.hypot(q[0] - c[0], q[1] - c[1]) > gap for c in out): out.append(q)
    return out
spots = {}
marks = [('stair', [P['stair'].T((-415.5, 154.0))], 'door'), ('ice', where('FireElementalYellow', 'ice'), 'flame'),
         ('caves', where('Cocoon', 'caves'), 'cocoon'), ('tree', [P['tree'].T((-24, -182))], 'tree'),
         ('tree', where('HugeSpider', 'tree')[:1], 'spider'), ('tree', where('HealingFruit', 'tree')[:1], 'fruit'),
         ('pit', where('Cocoon', 'pit'), 'cocoon')]
for k, pts, kind in marks:
    for i, q in enumerate(pts):
        I.icon(pen, kind, (q[0], q[1] - 16), 17, INK, 'sketch', seed=hash((k, kind, i)) & 0xffff)   # standing on the floor
        lay.block((q[0] - 20, q[1] - 38, q[0] + 20, q[1] + 4))
        spots.setdefault(kind + k, q)

# three places he drew from life, where he stood marked on the stack (before his notes, which keep clear of them)
def layer_of(e):                                    # the place whose rooms the camera was in
    r = F.room_at(M.rooms, tuple(e['pos']))
    nm = M.names.get(r['oid'], '') if r else ''
    return P[next((k for k, rx, *_ in L if re.search(rx, nm)), 'stair')]
# fourth pass: each drawn alone in his journal pen, cut out by its own shape, his hand shakier the deeper
# he was when he drew it; where he stood marked on its layer with the same numeral
import shotart as SA
from PIL import Image
HAND = ("a scholar's quick pen sketch in dark brown ink in his journal: fine sure pen lines, light cross-hatching "
        "for the shadows, much of it left as bare outline, no wash, no colour, no grey tones")
def arch(img, seed=0):
    """Cut a view to the mouth of the tunnel it shows: a rough round-headed arch, ragged at the edge."""
    a = np.asarray(img).copy(); h, w = a.shape[:2]
    m = np.zeros((h, w), np.uint8)
    r = w * 0.46; cy = int(h * 0.42)
    cv2.ellipse(m, (w // 2, cy), (int(r), int(cy * 0.95)), 0, 180, 360, 255, -1)
    cv2.rectangle(m, (int(w / 2 - r), cy), (int(w / 2 + r), h), 255, -1)
    rng = np.random.default_rng(seed)
    nz = cv2.resize(rng.random((h // 12 + 2, w // 12 + 2)).astype(np.float32), (w, h))
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    k = np.clip((d - 6 + (nz - 0.5) * 18) / 10, 0, 1)
    a[..., 3] = (a[..., 3] * k).astype(np.uint8)
    return Image.fromarray(a)
def drawn(n, key, subject, c, shake, height=None, width=None, sides=None, shape=None, fade=1.0):
    art = SA.cut_image(SA.cut_drawing(n, key, subject, HAND), INK, height=height, width=width, sides=sides, seed=n, shake=shake)
    if shape: art = shape(art, n)
    if fade != 1:
        a = np.asarray(art).copy(); a[..., 3] = np.clip(a[..., 3] * fade, 0, 255).astype(np.uint8); art = Image.fromarray(a)
    if c is None: c = lay.spot(c0[n], art.width, art.height + 70, search=260, outside=True)
    pen.n.layer.alpha_composite(art.resize((art.width * 2, art.height * 2), Image.LANCZOS), (int((c[0] - art.width / 2) * 2), int((c[1] - art.height / 2) * 2)))
    return art, c
def seen_from(n, num):
    e = next(x for x in SA.index() if x['n'] == n)
    q = SA.sight_mark(pen, layer_of(e), e, INK, length=40, spread=24, seed=n)
    pen.n.text((q[0] + 22, q[1] - 22), num, 'calli', 26, INK)
# the door and the passage go in the room the third pass gave its two pictures, and take exactly that room,
# so his notes (and the burnt last words) fall where they always did
for box in [(1340, 355, 1760, 630), (1599, 228, 1617, 255), (1320, 637, 1780, 688),
            (1586, 835, 2006, 1110), (1527, 1119, 1551, 1152), (1671, 1113, 1937, 1164)]:
    lay.block(box)
drawn(32, 'door_scholar', 'door posts', (1550, 492), 0.5, height=245, sides={'b': 0.2})
pen.n.text((1550, 663), '1  the door: two posts that give light', 'calli', 26, INK); seen_from(32, '1')
drawn(35, 'passage_scholar', 'tunnel', (1796, 972), 1.2, width=400, shape=arch, sides={'b': 0.3}, fade=2.1)
pen.n.text((1804, 1138), '2  the passage of fire', 'calli', 26, INK); seen_from(35, '2')
c0 = {36: (800, 1160)}
# his words
lay.place((560, 130), 'Down from the door', 'calli', 52, INK, jitter=0.8, seed=3, search=40)
def note(target, lines, at, jit, seed, size=28, spacing=1.25, search=120):
    x, y, w, h = lay.place_lines(at, lines, 'calli', size, INK, spacing=spacing, jitter=jit, seed=seed, outside=True, search=search)
    sx = x - w / 2 - 8 if target[0] < x else x + w / 2 + 8
    pen.n.arrow((sx, y), (target[0], target[1] - 20), INK, 2.5, seed=seed, bend=0.15)
    return x, y, w, h
note(spots['doorstair'], ['the door I came in by'], (1850, 200), 1.0, 5)
note(spots['flameice'], ['the fires walk about'], (spots['flameice'][0] - 40, spots['flameice'][1] - 120), 1.2, 6)
note(spots['cocooncaves'], ['something is growing', 'in these'], (1850, 690), 1.4, 7)
sx_, sy_, sw_, sh_ = note(spots['spidertree'], ['spiders the size of dogs'], (1270, 958), 1.7, 8)
# tips pass (2026-12-18): written under it later, smaller, when he had got away
w_, h_ = S.text_size('they lost me when I took to the ladder', 'calli', 23)
S.hand_text(pen, (sx_ - sw_ / 2 + w_ / 2 - 8, sy_ + sh_ / 2 + 14), 'they lost me when I took to the ladder', 'calli', 23, INK, 1.8, 81)
lay.block((sx_ - sw_ / 2 - 14, sy_ + sh_ / 2 - 6, sx_ - sw_ / 2 + w_, sy_ + sh_ / 2 + 36))
note(spots['fruittree'], ['the fruit heals'], (700, 1020), 1.7, 9)
# tips pass (2026-12-18): what he learned on the way down, in the margin by each place; the dashed drops
# kept clear from here on
for a, wa, b, wb in links:
    pa, pb = P[a].T(wa), P[b].T(wb)
    for t in np.linspace(0, 1, 30):
        q = (pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t); lay.block((q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5))
def tip(at, lines, jit, seed, size=24, search=40):
    return lay.place_lines(at, lines, 'calli', size, INK, spacing=1.0, jitter=jit, seed=seed, outside=True, search=search)
tip((560, 405), ['The ice will not let a man stop.', 'I crouched low and leaned back, and', 'came to rest on the rock shelf.'], 1.2, 82)
tip((590, 634), ['Here the water falls upward. There is', 'air to be had in it, low on the right,', 'higher on the left.'], 1.3, 83)
tx_, ty_, tw_, th_ = tip((530, 822), ['A ladder runs up inside the', 'trunk, red as rust. At the top', 'the green slope looks too steep', 'to walk, but I walked it.'], 1.7, 84)
tq = spots['treetree']
pen.n.arrow((tx_ + tw_ / 2 + 8, ty_ + 10), (tq[0] - 16, tq[1] - 18), INK, 2.5, seed=84, bend=0.15)

# the pit: he got this far, then the drawing and the writing give out
unk = S.region(P['pit'], (127.0, 245.0), 110)
LX, LY, LW, LH = lay.place_lines((1075, 1225), ['it goes on past the fire. I will go', 'a little further and see what lies'], 'calli', 25, INK,
                jitter=2.4, seed=11, outside=True, align='l', search=0, spacing=1.05)
# and he wrote on: a third line, under the others, that the fire later took all but the tops of
L3 = 'beyond it. The air is very hot and'
lh2 = LH / 2; Y3 = LY + LH / 2 + lh2 / 2
w3, _ = S.text_size(L3, 'calli', 25)
S.hand_text(pen, (LX - LW / 2 + w3 / 2, Y3), L3, 'calli', 25, INK, 2.4, 13)
# the last thing he drew, low on the leaf, after the words: his hand barely holding the pen
art, c = drawn(36, 'basin_scholar', 'basin', (615, 1168), 1.7, height=158, sides={'b': 0.3}, fade=1.35)
lay.block((c[0] - art.width / 2 - 8, c[1] - art.height / 2 - 8, c[0] + art.width / 2 + 8, c[1] + art.height / 2 + 8))
lay.place((c[0] - art.width / 2 - 14, c[1] + 10), '3', 'calli', 26, INK, jitter=2.2, seed=12, search=20)      # no words: his hand is going
seen_from(36, '3')
paper = S.journal_damp(seed=41)
page = S.finish(pen, paper, [(unk, 'fade', 12)])
# the sheet was burnt: up from its bottom edge (taking the end of his last line), along part of its right
# side, and through in a few places. Burnt-away paper shows the frame's black; a charred black-brown rim;
# then the paper browned and darkened toward the burn, unevenly.
def burn_sheet(page, blobs, seed=0):
    yy, xx = np.mgrid[0:G.H, 0:G.W].astype(np.float32)
    n1 = S.K.noise(G.H, G.W, 70, seed + 1); n2 = S.K.noise(G.H, G.W, 14, seed + 2); n3 = S.K.noise(G.H, G.W, 4, seed + 3)
    jag = (n1 - 0.5) * 90 + (n2 - 0.5) * 34 + (n3 - 0.5) * 12      # in pixels: small holes are as ragged as big burns
    f = np.zeros((G.H, G.W), np.float32)
    for b in blobs:
        cx, cy, rx, ry = b[:4]; js = b[4] if len(b) > 4 else 1.0
        d = np.hypot((xx - cx), (yy - cy) * rx / ry)                 # distance, in units of rx
        f = np.maximum(f, 0.5 + 0.5 * (1 - (d + jag * js) / rx))      # 0.5 exactly at the (ragged) edge of the hole
    hole = np.clip((f - 0.50) / 0.01, 0, 1)
    rim = np.clip(1 - np.abs(f - 0.485) / 0.022, 0, 1) * (1 - hole)
    scorch = np.clip((f - 0.30) / 0.19, 0, 1) ** 1.4 * (1 - hole)
    img = np.asarray(page.convert('RGB')).astype(np.float32)
    brown = np.array([96, 56, 26], np.float32)
    img = img * (1 - 0.7 * scorch[..., None]) + brown * 0.7 * scorch[..., None]
    img = img * (1 - rim[..., None]) + np.array([28, 16, 8], np.float32) * rim[..., None]
    # soot: grey-black, smoke-stained up and around each burn (heat rises: streaked upward), patchy
    near = np.clip((f - 0.12) / 0.36, 0, 1) * (1 - hole)
    k = np.zeros((61, 9), np.float32); k[21:, 4] = 1; k /= k.sum()             # each pixel takes soot from below it: stains rise from the burn
    streak = cv2.GaussianBlur(cv2.filter2D(near, -1, k, anchor=(4, 15)), (0, 0), 7)
    soot = np.clip(np.maximum(near ** 2.2, streak * 0.8) * (0.35 + 0.9 * S.K.noise(G.H, G.W, 22, seed + 4)), 0, 1) * 0.55 * (1 - hole)
    img = img * (1 - soot[..., None]) + np.array([34, 32, 30], np.float32) * soot[..., None]
    # sooty thumbprints where it was picked up after
    rng = np.random.default_rng(seed + 5)
    for (tx, ty, ang) in [(1990, 520, 20), (1160, 1350, -15), (2040, 1080, 70)]:
        ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        u = (xx - tx) * ca + (yy - ty) * sa; v = -(xx - tx) * sa + (yy - ty) * ca
        r = np.hypot(u / 30, v / 42)
        warp = (S.K.noise(G.H, G.W, 9, seed + 7 + tx) - 0.5) * 0.35       # ridges wander, break and blur
        ridges = 0.5 + 0.5 * np.sin((r + warp) * 30 + u / 18 + rng.uniform(0, 6))
        smudge = np.clip(1 - r, 0, 1) ** 0.8
        fp = cv2.GaussianBlur((smudge * (0.35 + 0.65 * ridges) * (0.3 + 0.7 * S.K.noise(G.H, G.W, 5, seed + 9 + tx))).astype(np.float32), (0, 0), 1.1) * 0.32 * (1 - hole)
        img = img * (1 - fp[..., None]) + np.array([40, 38, 36], np.float32) * fp[..., None]
    img = img * (1 - hole[..., None]) + np.array([12, 10, 8], np.float32) * hole[..., None]   # burnt through: the frame shows
    out = S.Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    # ash: pale grey flakes and dark cinders lying about the burns
    from PIL import ImageDraw
    d = ImageDraw.Draw(out)
    ys, xs = np.nonzero((near > 0.05) & (near < 0.7))
    for _ in range(120):
        i = rng.integers(len(xs)); x, y = xs[i] + rng.normal(0, 14), ys[i] + rng.normal(0, 14)
        if not (0 <= int(y) < G.H and 0 <= int(x) < G.W) or hole[int(y), int(x)] > 0.1: continue
        if rng.random() < 0.55:                                               # a flake of ash
            sz = rng.uniform(2.5, 8); n_ = int(rng.integers(5, 9))
            pts = [(x + sz * rng.uniform(0.35, 1.5) * np.cos(t), y + sz * rng.uniform(0.35, 1.5) * np.sin(t)) for t in np.linspace(0, 6.28, n_ + 1)[:-1]]
            g = int(rng.uniform(95, 165)); d.polygon(pts, fill=(g, g - 3, g - 7), outline=(30, 26, 22))   # grey, curled, edges blackened
        else:                                                                 # a cinder
            sz = rng.uniform(0.8, 2.6); d.ellipse([x - sz, y - sz, x + sz, y + sz], fill=(24, 20, 18))
    return out
def stain_sheet(page, seed=0):
    """Years in a damp pack: brown tide-marked blotches where water dried, drips run down from one, foxing
    spots, a grey greasy smear or two. Laid over everything (the ink too), darkening like a real stain."""
    yy, xx = np.mgrid[0:G.H, 0:G.W].astype(np.float32)
    rng = np.random.default_rng(seed)
    img = np.asarray(page.convert('RGB')).astype(np.float32) / 255
    def lay_on(a, col):
        nonlocal img
        img = img * (1 - a[..., None] * (1 - np.array(col, np.float32) / 255))
    for i, (cx, cy, r, k) in enumerate([(380, 300, 260, 0.9), (1180, 420, 190, 0.6), (300, 1180, 300, 1.0), (1500, 1250, 220, 0.8),
                                         (850, 760, 330, 0.55), (2000, 300, 180, 0.7), (1720, 860, 150, 0.6), (120, 620, 160, 0.8)]):
        nz = S.K.noise(G.H, G.W, max(20, int(r / 4)), seed + 10 + i) - 0.5
        fld = 1 - np.hypot(xx - cx, (yy - cy) * 1.25) / r + nz * 0.7
        inside = np.clip(fld / 0.08, 0, 1)
        tide = np.exp(-(fld / 0.035) ** 2) * (fld > -0.06)
        tint = (0.10 + 0.10 * S.K.noise(G.H, G.W, 30, seed + 30 + i)) * inside
        lay_on(np.clip((tint + tide * 0.24) * k, 0, 1), (150, 108, 58))
    # drips run down from the top-left blotch
    for j in range(5):
        x0 = 300 + rng.uniform(-150, 160); y0 = 340 + rng.uniform(0, 80); L = rng.uniform(140, 420); w = rng.uniform(5, 11)
        xs_ = x0 + np.sin((yy - y0) / rng.uniform(40, 90)) * 4
        a = np.exp(-((xx - xs_) / w) ** 2) * ((yy > y0) & (yy < y0 + L)) * np.clip((y0 + L - yy) / 60, 0, 1)
        head = np.exp(-(np.hypot(xx - x0 - np.sin(L / 60) * 4, yy - y0 - L) / (w * 1.3)) ** 2)
        lay_on(np.clip((a * 0.18 + head * 0.3), 0, 1), (140, 100, 54))
    # foxing
    for _ in range(140):
        x, y, r = rng.uniform(0, G.W), rng.uniform(0, G.H), rng.uniform(1.5, 7)
        x0_, x1_, y0_, y1_ = int(max(0, x - 3 * r)), int(min(G.W, x + 3 * r)), int(max(0, y - 3 * r)), int(min(G.H, y + 3 * r))
        if x1_ <= x0_ or y1_ <= y0_: continue
        sub = np.exp(-((xx[y0_:y1_, x0_:x1_] - x) ** 2 + (yy[y0_:y1_, x0_:x1_] - y) ** 2) / (r * r))
        a = np.zeros((G.H, G.W), np.float32); a[y0_:y1_, x0_:x1_] = sub * rng.uniform(0.2, 0.5)
        lay_on(a, (128, 84, 40))
    # greasy grey smears where hands held it
    for (cx, cy, ang, L) in [(140, 300, 75, 220), (640, 90, 10, 260)]:
        ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        u = (xx - cx) * ca + (yy - cy) * sa; v = -(xx - cx) * sa + (yy - cy) * ca
        a = np.exp(-(u / L) ** 2 - (v / 38) ** 2) * (0.5 + 0.6 * S.K.noise(G.H, G.W, 12, seed + 90)) * 0.22
        lay_on(np.clip(a, 0, 1), (90, 86, 80))
    return S.Image.fromarray(np.clip(img * 255, 0, 255).astype(np.uint8))
page = stain_sheet(page, seed=33)
page = burn_sheet(page, [
    (LX + 520, G.H + 150, 360, 270),                  # up from the bottom edge, right...
    (LX - 430, G.H + 120, 330, 230),                  # ...and left...
    (LX, Y3 + 98, 400, 100, 0.2),                     # ...and under his last lines, nearly flat: only the tops of the third line's letters are left
    (LX - 120, Y3 + 16, 34, 18, 0.2), (LX + 70, Y3 + 13, 26, 15, 0.2), (LX + 175, Y3 + 15, 30, 16, 0.2),   # bites along that edge
    (G.W + 60, 760, 150, 430),                        # along the right side
    (1900, 60, 170, 120),                             # the top right corner
    (-70, 380, 120, 300), (-60, 1120, 95, 210),       # in from the left edge
    (760, -70, 280, 100), (1380, -60, 170, 85),       # down from the top edge
    (520, 1040, 30, 24), (1240, 612, 22, 18), (160, 860, 34, 50),   # holes through the middle and the margin
], seed=21)
page.convert('RGB').save(os.path.join(S.ART, 'out', 'm14_frag.png')); print('ok')
