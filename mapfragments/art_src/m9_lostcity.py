"""the Lost City, redesign 2 (2026-12-16): the whole buried city, so the place can be found
around. Brushed in black ink on the back of an old papyrus glyph map (its little figures show through
backwards). Every quarter named, the water hatched, what lives where marked with small signs and a key,
and the tower drawn from the market as the maker saw it."""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, icons as I, vignette as V, frag as G, floors as F, bestiary as BE
import cv2, numpy as np
from PIL import Image

M = G.Mission(9)
INK = (20, 16, 12)
SIGNS = [('flame', 'FireElementalYellow', 'FIRE THAT WALKS'), ('beast', '^Burrick$', 'BURRICKS'),
         ('spider', 'Spider', 'SPIDERS'), ('lava', '^amb .*lava|^lava', 'BURNING ROCK'), ('tent', '^Bedroll$', 'SOMEONE CAMPED HERE')]
# the middle of the city, from the ruins to the palace; the burial ground and the King's Tomb beyond it
# are left for another sheet
OFF = r"^(EndMission|Burial Grounds|King's Tomb|C2B|KeeperCamp)( \||$)"     # (matched against the room's whole chain)
area = M.select(medium=1, exclude=OFF)
wat = M.select(medium=2, exclude=OFF)
P = G.Panel(area + wat, (150, 280, 2070, 1340), pad=20, rot=270)
def clean(m, keep=0.004):                       # drop stray bits that aren't part of the city
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((9, 9), np.uint8)))
    tot = st[1:, cv2.CC_STAT_AREA].sum()
    ok = [j for j in range(1, n) if st[j, cv2.CC_STAT_AREA] >= keep * tot]
    return (np.isin(lab, ok) & (m > 0)).astype(np.uint8) * 255
mw = clean(P.mask(wat, close=3), 0.0005)
mall = clean(cv2.bitwise_or(P.mask(area), mw), 0.02)        # (a closed-off room of creatures waiting to be let in: not part of the city)
mw = cv2.bitwise_and(mw, mall)
pen = S.Pen2('brush', col=INK, width=4.5)
pen.walls(mall, seed=9)
G.water_hatch(pen.c, mw, spacing=14, amp=2, col=INK, width=1.6, seed=10)
lay = S.Layout(pen, plan=mall)                  # names first, before the water and the signs fill the floors
lay.place((560, 170), 'THE OLD CITY', 'brush', 66, INK, search=0)
lay.place((560, 245), 'UNDER THE RUINS', 'brush', 30, INK, search=0)
# the key
kx, ky, kw, kh = lay.place_lines((1770, 1190), ['    ' + s[2] for s in SIGNS] + ['    DEEP WATER'], 'brush', 26, INK, align='l', search=200)
lh = kh / (len(SIGNS) + 1)
for i, (kind, _, _) in enumerate(SIGNS):
    I.icon(pen, kind, (kx - kw / 2 + 16, ky - kh / 2 + lh * (i + 0.5)), 13, INK, 'stamp', seed=i)
yy = ky - kh / 2 + lh * (len(SIGNS) + 0.5)
for k in range(3): pen.n.stroke([(kx - kw / 2 + 2, yy - 8 + k * 8), (kx - kw / 2 + 30, yy - 8 + k * 8)], 2, INK, amp=0.6, seed=k, closed=False)


# the quarters, named where their floors are
Q = [("THE RUINS ABOVE", r'^UpperCity'), ('CAVES', r'^Caverns$'), ('LIBRARY', r'^Library'), ('HOUSES', r'^Resident'),
     ('MARKET', r'^Marketplace'), ('CIVIC HALLS', r'^Civic'), ('LAVA CAVES', r'^M2A$'), ('PALACE', r'^Arena'),
     ('TOWER', r'^Tower'), ('THE IDOL', r'^NearStatue')]
def chain0(p):
    ch = M.chain(p); return ch[0] if ch and ch[0] else ''
PAPER = (214, 196, 150)
def halo_label(t, txt, size):
    """Last resort: written across the place, a band of bare papyrus under the whole line (gaps too)."""
    w, h = S.text_size(txt, 'brush', size)
    S.fill_mask(pen, cv2.rectangle(np.zeros((G.H, G.W), np.uint8), (int(t[0] - w / 2 - 6), int(t[1] - h / 2 - 4)),
                                   (int(t[0] + w / 2 + 6), int(t[1] + h / 2 + 4)), 255, -1), PAPER, 235, layer='n')
    pen.n.text(t, txt, 'brush', size, INK)
    lay.block((t[0] - w / 2 - 8, t[1] - h / 2 - 8, t[0] + w / 2 + 8, t[1] + h / 2 + 8))


def crosses_words(t, c, w, h):
    """Would the leader from words centred at c to t pass over other words (a blocked box)?"""
    ex = min(max(t[0], c[0] - w / 2 - 4), c[0] + w / 2 + 4); ey = min(max(t[1], c[1] - h / 2 - 2), c[1] + h / 2 + 2)
    n = int(np.hypot(ex - t[0], ey - t[1]) / 4)
    for i in range(2, max(2, n - 2)):
        x, y = int(t[0] + (ex - t[0]) * i / n), int(t[1] + (ey - t[1]) * i / n)
        if 0 <= y < lay.occ.shape[0] and 0 <= x < lay.occ.shape[1] and lay.occ[y, x] >= 25: return True
    return False


def label(t, txt, size, reach=340, own=None, wide=False, at=None):
    """On clear floor of its own place if the words fit there (full size, then smaller); else on bare paper
    off the plan, as near as can be, with a short line to t. at: a spot fixed by hand (tips pass: where a
    name stood before the new notes took the paper it would otherwise choose)."""
    for sz in (() if at else (size, size * 0.72)):
        w, h = S.text_size(txt, 'brush', sz)
        h = h * 1.7 + 16                     # (capitals drawn centred on the font's full height: they sit higher than their box)
        for dx, dy in ((0, 0), (-30, 0), (30, 0), (0, -25), (0, 25)):
            x, y = t[0] + dx, t[1] + dy
            if own is not None:              # the words must stand on its own floor, not a neighbour's
                box = own[int(y - h / 4):int(y + h / 4), int(x - w / 2):int(x + w / 2)]
                if box.size == 0 or box.mean() < 0.6 * 255: continue
            if lay._cost(x, y, w + 24, h) == 0:
                lay.place((x, y), txt, 'brush', sz, INK, search=0); return
    best, least = None, None
    tries = [] if at else [(size, reach)] + ([(size * 0.84, reach), (size, reach * 1.4)] if wide else [])   # wide: a little smaller, then further, before any compromise
    for sz, rr in tries:
        w, h = S.text_size(txt, 'brush', sz); h = h * 1.7 + 16
        for r in range(30, int(rr), 10):
            for k in range(24):
                a = 2 * np.pi * k / 24
                cx, cy = t[0] + (r + w / 2) * np.cos(a), t[1] + (r + h / 2) * np.sin(a) * 0.8
                c = lay._cost(cx, cy, w + 24, h, outside=True)
                if c is None: continue
                if crosses_words(t, (cx, cy), w, h): continue      # a leader never runs through other words
                if c == 0: best = (cx, cy, sz, w, h); break
                if least is None or c < least[0]: least = (c, cx, cy, sz, w, h)
            if best: break
        if best: break
    if at: w, h = S.text_size(txt, 'brush', size); best = (at[0], at[1], size, w, h * 1.7 + 16)
    if not best: best = least[1:]
    cx, cy, size, w, h = best
    lay.place((cx, cy), txt, 'brush', size, INK, search=0)
    ex = min(max(t[0], cx - w / 2 - 4), cx + w / 2 + 4); ey = min(max(t[1], cy - h / 2 - 2), cy + h / 2 + 2)
    if np.hypot(ex - t[0], ey - t[1]) > 10:
        pen.n.stroke([(ex, ey), t], 2.2, INK, amp=0.4, seed=int(cx), closed=False)
        pen.n.d.ellipse([(t[0] - 4) * 2, (t[1] - 4) * 2, (t[0] + 4) * 2, (t[1] + 4) * 2], fill=INK + (255,))
# things he brushed from life, each cut out by its own shape (fourth pass: no framed views). The user's
# screenshots 3, 2 and 4, taken before positions were logged, so no viewpoint marks.
import shotart as SA
HAND = ("a quick sketch made with a brush and black ink by an explorer underground: bold confident brush strokes, "
        "flat black shadows, dry-brush texture where the brush ran out, no fine hatching, no grey tones, no colour, "
        "black ink only on white")
def brushed(n, key, subject, c, cap, height=None, width=None, sides=None, angle=0, cap_at=None):
    art = SA.cut_image(SA.cut_drawing(n, key, subject, HAND), INK, height=height, width=width, sides=sides, seed=n, shake=1.2)
    if angle: art = art.rotate(angle, resample=Image.BICUBIC, expand=True)
    pen.n.layer.alpha_composite(art.resize((art.width * 2, art.height * 2)), (int((c[0] - art.width / 2) * 2), int((c[1] - art.height / 2) * 2)))
    lay.block((c[0] - art.width / 2, c[1] - art.height / 2, c[0] + art.width / 2, c[1] + art.height / 2))
    return lambda: lay.place_lines(cap_at or (c[0], c[1] + art.height / 2 + 26), cap, 'brush', 24, INK, search=40)
caps = [brushed(3, 'roofs_explorer', 'rooftops', (1318, 246), ['THE CITY FROM HIGH UP.', 'THE LANES BURN'], width=330, sides={'l': 0.25, 'b': 0.3},
                cap_at=(1320, 380)),          # (tips pass: smaller, up in the top middle; its corner holds the fire that walks)
        brushed(2, 'slab_explorer', 'carved slab', (1690, 790), ['SIGNS CUT', 'IN A STONE'], height=170, angle=4),
        brushed(4, 'coffin_explorer', 'painted coffin', (1960, 780), ['A PAINTED', 'COFFIN'], height=250, sides={'b': 0.25})]
for c in caps: c()
# tips pass (2026-12-18): the fire that walks, in the top corner where the rooftops were (picture to come)
BE.entry(pen, lay, (1790, 400), 'fire elemental', 'FIRE THAT WALKS',
         ['ONE WATER ARROW PUTS IT OUT.', 'FIRE AND BLASTING POWDER', 'DO NOTHING TO IT.', 'IT FACES THE WAY IT DRIFTS.',
          'GO BY WHEN ITS SMOKE', 'TRAILS BACK TOWARD YOU.'], 'brush', 23, INK, title_size=30, pic_h=180, pic_w=230,
         side='top', search=40, seed=91)
QPT = {}
for name, rx in Q:                              # in the widest open floor of the quarter
    qm = cv2.bitwise_and(P.mask([p for p in area if re.search(rx, chain0(p))]), mall)
    if not qm.any(): continue
    dt = cv2.distanceTransform((qm > 0).astype(np.uint8), cv2.DIST_L2, 5)
    cy, cx = np.unravel_index(dt.argmax(), dt.shape)
    QPT[name] = (cx, cy)
    if name == 'LAVA CAVES':                    # named first, just east of them, with a short leader (PALACE then finds its own room)
        w0, _ = S.text_size(name, 'brush', 30)
        x, y, w, h = lay.place((cx + w0 / 2 + 24, cy - 4), name, 'brush', 30, INK, search=30)
        ex = x - w / 2 - 6
        pen.n.stroke([(ex, y), (cx, cy)], 2.2, INK, amp=0.4, seed=7, closed=False)
        pen.n.d.ellipse([(cx - 4) * 2, (cy - 4) * 2, (cx + 4) * 2, (cy + 4) * 2], fill=INK + (255,))
        continue
    label((cx, cy), name, 32 if len(name) < 12 else 28, own=qm, wide=(name == 'PALACE'), at=(1032, 313) if name == 'HOUSES' else None)   # PALACE's only near spot was on a wall
S.levels(pen, P, 9, area, M, 2, INK, 'brush', 22, lay=lay, max_labels=6, up_word='UP')
# below the palace, a room he found (#24): only a small ladder going down, scratched in, no words
lx, ly = P.T((374.8, -239.9)); lx, ly = lx - 3, ly + 12
_L = lambda pts, w: pen.c.d.line([(x * 2, y * 2) for x, y in pts], fill=INK + (255,), width=w, joint='curve')
for xr in (-4, 4): _L([(lx + xr, ly - 9), (lx + xr + 0.5, ly + 9)], 6)
for yr in (-5, 0, 5): _L([(lx - 4, ly + yr), (lx + 4, ly + yr + 0.4)], 5)
_L([(lx - 5, ly + 13), (lx, ly + 19), (lx + 5, ly + 13)], 5)
lay.block((lx - 8, ly - 12, lx + 8, ly + 19))

# what lives where: a sign at each, explained in the key (stamped pictograms, the way glyphs are cut)
def objs(pat, gap=70):
    keep = []
    for o in M.objects(pat.strip('^$')):
        if not re.search(pat, o[4]): continue
        t = P.T(o)
        m = cv2.dilate(mall, np.ones((41, 41), np.uint8))
        if not (0 <= int(t[1]) < m.shape[0] and 0 <= int(t[0]) < m.shape[1] and m[int(t[1]), int(t[0])]): continue
        if all(np.hypot(t[0] - k[0], t[1] - k[1]) > gap for k in keep): keep.append(t)
    return keep
for kind, pat, _ in SIGNS:
    for i, t in enumerate(objs(pat, 260 if kind == 'lava' else 70)):
        x, y = lay.spot(t, 34, 34, search=40)
        I.icon(pen, kind, (x, y), 15, INK, 'stamp', seed=i)
        lay.block((x - 18, y - 18, x + 18, y + 18))

# he signs it under the title (tips pass: Sangar, whose party notes 9a and 9c know of); nothing else on its line
pen.n.text((582, 308), 'FOR LORD GERVAISIUS. S.', 'brush', 22, INK)
lay.block((392, 292, 772, 326))

# the way in and the way out
for w, txt in [((-156.5, 129.0), 'WAY IN'), ((-108, -173), 'WAY OUT')]:
    t = P.T(w); S.small_cross(pen, t, INK, 10)
    label(t, txt, 26, at=(282, 341) if txt == 'WAY IN' else None)      # (WAY IN a little lower than before, clear of the signature's line)


# what wakes the lamps, in the clear corner below the caves
lay.place_lines((372, 1188), ['THE OLD LAMPS WAKE', 'FOR ANY FOOT, MINE', "OR A BURRICK'S.", 'A ROOM LIT AHEAD OF', 'YOU IS NOT EMPTY.'],
                'brush', 24, INK, search=80)

# the library: the water got at this part of the sheet
tomb = S.room_mask(P, M, r"^Library", grow=21)
paper = S.papyrus(seed=25)
S.finish(pen, paper, [(tomb, 'wash', 9)]).save(os.path.join(S.ART, 'out', 'm9_frag.png')); print('ok')
