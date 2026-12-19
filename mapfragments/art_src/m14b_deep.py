"""the Maw (Into the Maw of Chaos), page B: the scholar's later journal leaf, found partway down. Redesign 3
(2026-12-16) drew the way down as a stack: each place he reached a slab seen from above at a slant, one under
the next as deep as he went, the drops between them dashed in, a rule of how far down he thought he was, and
little drawings of what he met. His hand gets worse the deeper he goes; the pit gives out.
Two-pages pass (2026-12-18): the stack split over two leaves of the same journal. This is the later leaf
(m14_door.py is the first: the door, the stair, the ice): the cocoon caves, the great tree and the pit, larger
now, with the drop from the ice coming in at its top. Everything of the deep places stayed here: the
cocoons, the spiders (and the ladder that lost them), the fruit, the ladder in the trunk, the passage of fire
(2) and the basin (3), his last lines and the burns. The ice's two notes and the door picture went to the
first leaf. Its damage (stains, burns) is in styles/tips_h.py now, shared with the first leaf."""
import sys, os, re, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, icons as I, frag as G, floors as F, tips_h as TH
import cv2, numpy as np

M = G.Mission(14)
INK = (44, 34, 30)
PAPER = (232, 223, 196); EDGE = (196, 184, 156)
L = [('caves', r'^The Maw of', 'the cocoon caves', 400, 1.4), ('tree', r'^(TreeLand|ByTheTree)', 'the great tree', 500, 1.7),
     ('pit', r'^(RitualPit|StartRitual|ByBridge|ByBadPortal)', 'the pit', 550, 2.2)]
PS = {k: M.select(rooms=rx) for k, rx, *_ in L}
allv = np.array([v[:2] for ps in PS.values() for p in ps for v in p['verts']])
C = tuple(allv.mean(0))
ROWS, CX, SC = (318, 668, 1010), 1110, 1.75
P = {k: S.Oblique(C, SC, 35, 0.4, (CX, ROWS[i])) for i, (k, *_r) in enumerate(L)}

pen = S.Pen2('scratch', col=INK, width=3.0)
masks, plan = TH.slab_stack(pen, P, PS, [k for k, *_r in L], PAPER, EDGE, seed=60)
lay = S.Layout(pen, plan=plan)
ci = P['caves'].T((-12, -12))
lay.block((ci[0] + 10, 140, ci[0] + 180, 186))

# the drops between them: where one place opens into the next (nearest floors of the two, from the level);
# the drop from the ice comes in from the top of the leaf (the first leaf ends with it going over)
links = [('caves', (-143, -34), 'tree', (-162, -83)), ('tree', (-224, -70), 'pit', (-224, -58)),
         ('caves', (-146, 280), 'pit', (-135, 270))]
def snap(k, q):                                     # onto the nearest floor drawn of that place
    ys_, xs_ = np.nonzero(masks[k]); i = np.argmin((xs_ - q[0]) ** 2 + (ys_ - q[1]) ** 2); return (float(xs_[i]), float(ys_[i]))
for a, wa, b, wb in links:
    TH.drop(pen, snap(a, P[a].T(wa)), snap(b, P[b].T(wb)), INK)
ci = P['caves'].T((-12, -12))
TH.drop(pen, (ci[0], 150), ci, INK, top_ring=False)
S.hand_text(pen, (ci[0] + 92, 162), 'from the ice', 'calli', 24, INK, 1.4, 6)

# the rule down the left: how deep he thought each place was, continued from the first leaf
RX0 = 300
pen.n.stroke([(RX0, 150), (RX0, ROWS[-1] + 40)], 3, INK, amp=0.8, seed=3, closed=False)
pen.n.arrow((RX0, 190), (RX0, 152), INK, 2.5, seed=4, bend=0)
S.hand_text(pen, (RX0 - 96, 168), 'the ice', 'calli', 26, INK, 1.3, 5)
lay.block((RX0 - 190, 130, RX0 + 20, 205))
for (k, rx, label, depth, jit), y in zip(L, ROWS):
    pen.n.stroke([(RX0 - 14, y), (RX0 + 14, y)], 3, INK, amp=0.3, seed=int(y), closed=False)
    S.hand_text(pen, (RX0 - 105, y - 2), '%d ft?' % depth, 'calli', 30, INK, jit, int(y))
    lay.block((RX0 - 190, y - 30, RX0 + 20, y + 30))
    ys_, xs_ = np.nonzero(masks[k]); x0 = xs_.min()
    lay.place((max(RX0 + 200, x0 - 150), y - (50 if k == 'pit' else 0)), label, 'calli', 34, INK, jitter=jit, seed=len(label), outside=True, search=120)
    pen.n.stroke([(RX0 + 16, y), (RX0 + 40, y)], 2, INK, amp=0.3, seed=int(y) + 1, closed=False)

# what he met, drawn small where he met it
RXd = {k: rx for k, rx, *_ in L}
def where(pat, k, gap=60):
    out = []
    for o in M.objects(pat):
        if not re.search(pat, o[4]): continue
        r = F.room_at(M.rooms, (o[0], o[1], o[2] + 1))
        if not (r and re.search(RXd[k], M.names.get(r['oid'], ''))): continue
        q = P[k].T(o)
        if masks[k][min(G.H - 1, int(q[1])), min(G.W - 1, int(q[0]))] == 0: continue
        if all(np.hypot(q[0] - c[0], q[1] - c[1]) > gap for c in out): out.append(q)
    return out
spots = {}
marks = [('caves', where('Cocoon', 'caves'), 'cocoon'), ('tree', [P['tree'].T((-24, -182))], 'tree'),
         ('tree', where('HugeSpider', 'tree')[:1], 'spider'), ('tree', where('HealingFruit', 'tree')[:1], 'fruit'),
         ('pit', where('Cocoon', 'pit'), 'cocoon')]
for k, pts, kind in marks:
    for i, q in enumerate(pts):
        I.icon(pen, kind, (q[0], q[1] - 16), 17, INK, 'sketch', seed=hash((k, kind, i)) & 0xffff)   # standing on the floor
        lay.block((q[0] - 20, q[1] - 38, q[0] + 20, q[1] + 4))
        spots.setdefault(kind + k, q)
for a, wa, b, wb in links + [('caves', (-12, -12), 'caves', (-12, -12))]:          # the dashed drops kept clear
    pa, pb = (snap(a, P[a].T(wa)), snap(b, P[b].T(wb))) if a != b else ((ci[0], 150), ci)
    for t in np.linspace(0, 1, 30):
        q = (pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t); lay.block((q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5))

# two places he drew from life, where he stood marked on the stack: each drawn alone in his journal pen,
# cut out by its own shape, his hand shakier the deeper he was
import shotart as SA
from PIL import Image
HAND = ("a scholar's quick pen sketch in dark brown ink in his journal: fine sure pen lines, light cross-hatching "
        "for the shadows, much of it left as bare outline, no wash, no colour, no grey tones")
def layer_of(e):                                    # the place whose rooms the camera was in
    r = F.room_at(M.rooms, tuple(e['pos']))
    nm = M.names.get(r['oid'], '') if r else ''
    return P[next((k for k, rx, *_ in L if re.search(rx, nm)), 'pit')]
def drawn(n, key, subject, c, shake, height=None, width=None, sides=None, shape=None, fade=1.0):
    art = SA.cut_image(SA.cut_drawing(n, key, subject, HAND), INK, height=height, width=width, sides=sides, seed=n, shake=shake)
    if shape: art = shape(art, n)
    if fade != 1:
        a = np.asarray(art).copy(); a[..., 3] = np.clip(a[..., 3] * fade, 0, 255).astype(np.uint8); art = Image.fromarray(a)
    pen.n.layer.alpha_composite(art.resize((art.width * 2, art.height * 2), Image.LANCZOS), (int((c[0] - art.width / 2) * 2), int((c[1] - art.height / 2) * 2)))
    lay.block((c[0] - art.width / 2 - 8, c[1] - art.height / 2 - 8, c[0] + art.width / 2 + 8, c[1] + art.height / 2 + 8))
    return art, c
def seen_from(n, num):
    e = next(x for x in SA.index() if x['n'] == n)
    q = SA.sight_mark(pen, layer_of(e), e, INK, length=40, spread=24, seed=n)
    pen.n.text((q[0] + 22, q[1] - 22), num, 'calli', 26, INK)
    lay.block((q[0] - 12, q[1] - 40, q[0] + 40, q[1] + 12))
art2, c2 = drawn(35, 'passage_scholar', 'tunnel', (1790, 560), 1.2, width=390, shape=TH.arch, sides={'b': 0.3}, fade=2.1)
pen.n.text((c2[0] + 8, c2[1] + art2.height / 2 + 22), '2  the passage of fire', 'calli', 26, INK)
lay.block((c2[0] - 150, c2[1] + art2.height / 2 + 4, c2[0] + 170, c2[1] + art2.height / 2 + 44)); seen_from(35, '2')

# his words
lay.place((640, 130), 'Further down', 'calli', 50, INK, jitter=1.4, seed=3, search=40)
def note(target, lines, at, jit, seed, size=28, spacing=1.25, search=120):
    x, y, w, h = lay.place_lines(at, lines, 'calli', size, INK, spacing=spacing, jitter=jit, seed=seed, outside=True, search=search)
    sx = x - w / 2 - 8 if target[0] < x else x + w / 2 + 8
    pen.n.arrow((sx, y), (target[0], target[1] - 20), INK, 2.5, seed=seed, bend=0.15)
    return x, y, w, h
note(spots['cocooncaves'], ['something is growing', 'in these'], (1820, 250), 1.4, 7)
sx_, sy_, sw_, sh_ = note(spots['spidertree'], ['spiders the size of dogs'], (1400, 700), 1.7, 8)
# tips pass (2026-12-18): written under it later, smaller, when he had got away
w_, h_ = S.text_size('they lost me when I took to the ladder', 'calli', 23)
S.hand_text(pen, (sx_ - sw_ / 2 + w_ / 2 - 8, sy_ + sh_ / 2 + 14), 'they lost me when I took to the ladder', 'calli', 23, INK, 1.8, 81)
lay.block((sx_ - sw_ / 2 - 14, sy_ + sh_ / 2 - 6, sx_ - sw_ / 2 + w_, sy_ + sh_ / 2 + 36))
note(spots['fruittree'], ['the fruit heals'], (620, 870), 1.7, 9)
def tip(at, lines, jit, seed, size=24, search=40):
    return lay.place_lines(at, lines, 'calli', size, INK, spacing=1.0, jitter=jit, seed=seed, outside=True, search=search)
tx_, ty_, tw_, th_ = tip((560, 470), ['A ladder runs up inside the', 'trunk, red as rust. At the top', 'the green slope looks too steep', 'to walk, but I walked it.'], 1.7, 84)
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
art, c = drawn(36, 'basin_scholar', 'basin', (560, 1130), 1.7, height=158, sides={'b': 0.3}, fade=1.35)
lay.place((c[0] - art.width / 2 - 14, c[1] + 10), '3', 'calli', 26, INK, jitter=2.2, seed=12, search=20)      # no words: his hand is going
seen_from(36, '3')
paper = S.journal_damp(seed=43)
page = S.finish(pen, paper, [(unk, 'fade', 12)])
page = TH.stain_sheet(page, seed=33)
# the sheet was burnt: up from its bottom edge (taking the end of his last line), along part of its right
# side, and through in a few places
page = TH.burn_sheet(page, [
    (LX + 520, G.H + 150, 360, 270),                  # up from the bottom edge, right...
    (LX - 430, G.H + 120, 330, 230),                  # ...and left...
    (LX, Y3 + 98, 400, 100, 0.2),                     # ...and under his last lines, nearly flat: only the tops of the third line's letters are left
    (LX - 120, Y3 + 16, 34, 18, 0.2), (LX + 70, Y3 + 13, 26, 15, 0.2), (LX + 175, Y3 + 15, 30, 16, 0.2),   # bites along that edge
    (G.W + 60, 860, 150, 380),                        # along the right side
    (1900, 60, 170, 120),                             # the top right corner
    (-70, 380, 120, 300), (-60, 1120, 95, 210),       # in from the left edge
    (980, -70, 280, 100), (1500, -60, 170, 85),       # down from the top edge
    (470, 960, 30, 24), (1700, 930, 22, 18), (160, 860, 34, 50),   # holes through the middle and the margin
], seed=21)
page.convert('RGB').save(os.path.join(S.ART, 'out', 'm14b_frag.png')); print('ok')
