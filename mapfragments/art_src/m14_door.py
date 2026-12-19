"""the Maw (Into the Maw of Chaos), page A (sold): the scholar's first journal leaf, new in the two-pages pass
(2026-12-18), split from the single leaf of redesign 3 (now m14b_deep.py, his later leaf). He sent this one
back up from the ice with the man who carried his bags, so it is only damp: the door, the stair down from it
and the ice slides with the fire beside them, each a slab seen from above at a slant, the drop between them
dashed in, the rule of how deep he thought he was, and the drop on toward the caves going over the leaf.
His hand is still steady here; it worsens down the second leaf. Moved here from the old leaf: the door and
what he wrote of it, the drawing of the door posts (1), the fires that walk, and his two notes on the ice
and the water that falls upward (both in the ice slides)."""
import sys, os, re, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, icons as I, frag as G, floors as F, tips_h as TH
import cv2, numpy as np

M = G.Mission(14)
INK = (44, 34, 30)
PAPER = (232, 223, 196); EDGE = (196, 184, 156)
L = [('stair', r'^Stairway', 'the stair', None, 1.0), ('ice', r'^(IceSlides|BottomOfSlope)', 'ice, and fire beside it', 300, 1.2)]
PS = {k: M.select(rooms=rx) for k, rx, *_ in L}
allv = np.array([v[:2] for ps in PS.values() for p in ps for v in p['verts']])
C = tuple(allv.mean(0))
ROWS, CX, SC = (372, 838), 1290, 1.85
P = {k: S.Oblique(C, SC, 35, 0.4, (CX, ROWS[i])) for i, (k, *_r) in enumerate(L)}

pen = S.Pen2('scratch', col=INK, width=3.0)
masks, plan = TH.slab_stack(pen, P, PS, [k for k, *_r in L], PAPER, EDGE, seed=30)
lay = S.Layout(pen, plan=plan)
def snap(k, q):                                     # onto the nearest floor drawn of that place
    ys_, xs_ = np.nonzero(masks[k]); i = np.argmin((xs_ - q[0]) ** 2 + (ys_ - q[1]) ** 2); return (float(xs_[i]), float(ys_[i]))

# the drop from the stair to the ice; the drop from the ice to the caves runs off the foot of the leaf
pa, pb = snap('stair', P['stair'].T((17, -61))), snap('ice', P['ice'].T((20, -69)))
TH.drop(pen, pa, pb, INK)
po = snap('ice', P['ice'].T((-12, -12)))
TH.drop(pen, po, (po[0], 1262), INK, bottom_ring=False)
for q0, q1 in ((pa, pb), (po, (po[0], 1262))):
    for t in np.linspace(0, 1, 30):
        q = (q0[0] + (q1[0] - q0[0]) * t, q0[1] + (q1[1] - q0[1]) * t); lay.block((q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5))
S.hand_text(pen, (po[0] + 158, 1240), 'on down to the caves', 'calli', 26, INK, 1.2, 7)
S.hand_text(pen, (po[0] + 132, 1280), '(see over)', 'calli', 24, INK, 1.2, 8)
lay.block((po[0] + 10, 1210, po[0] + 270, 1300))

# the rule down the left: how deep he thought each place was, going on over the leaf
RX0 = 300
pen.n.stroke([(RX0, ROWS[0] - 40), (RX0, 1230)], 3, INK, amp=0.8, seed=3, closed=False)
pen.n.arrow((RX0, 1190), (RX0, 1262), INK, 2.5, seed=4, bend=0)
for (k, rx, label, depth, jit), y in zip(L, ROWS):
    pen.n.stroke([(RX0 - 14, y), (RX0 + 14, y)], 3, INK, amp=0.3, seed=int(y), closed=False)
    S.hand_text(pen, (RX0 - 105, y - 2), 'the door' if depth is None else '%d ft?' % depth, 'calli', 30, INK, jit, int(y))
    lay.block((RX0 - 190, y - 30, RX0 + 20, y + 30))
    ys_, xs_ = np.nonzero(masks[k]); x0 = xs_.min()
    lay.place((max(RX0 + 200, x0 - 150), y), label, 'calli', 34, INK, jitter=jit, seed=len(label), outside=True, search=120)
    pen.n.stroke([(RX0 + 16, y), (RX0 + 40, y)], 2, INK, amp=0.3, seed=int(y) + 1, closed=False)
lay.block((RX0 - 20, 1180, RX0 + 20, 1270))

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
for k, pts, kind in [('stair', [P['stair'].T((-415.5, 154.0))], 'door'), ('ice', where('FireElementalYellow', 'ice'), 'flame')]:
    for i, q in enumerate(pts):
        I.icon(pen, kind, (q[0], q[1] - 16), 17, INK, 'sketch', seed=hash((k, kind, i)) & 0xffff)   # standing on the floor
        lay.block((q[0] - 20, q[1] - 38, q[0] + 20, q[1] + 4))
        spots.setdefault(kind + k, q)

# the door, drawn from life in his journal pen and cut out by its own shape; where he stood marked on the stair
import shotart as SA
from PIL import Image
HAND = ("a scholar's quick pen sketch in dark brown ink in his journal: fine sure pen lines, light cross-hatching "
        "for the shadows, much of it left as bare outline, no wash, no colour, no grey tones")
art = SA.cut_image(SA.cut_drawing(32, 'door_scholar', 'door posts', HAND), INK, height=330, sides={'b': 0.2}, seed=32, shake=0.5)
DC = (1700, 790)
pen.n.layer.alpha_composite(art.resize((art.width * 2, art.height * 2), Image.LANCZOS), (int((DC[0] - art.width / 2) * 2), int((DC[1] - art.height / 2) * 2)))
lay.block((DC[0] - art.width / 2 - 10, DC[1] - art.height / 2 - 10, DC[0] + art.width / 2 + 10, DC[1] + art.height / 2 + 10))
cy_ = DC[1] + art.height / 2 + 30
pen.n.text((DC[0], cy_), '1  the door: two posts that give light', 'calli', 26, INK)
lay.block((DC[0] - 230, cy_ - 22, DC[0] + 230, cy_ + 22))
e = next(x for x in SA.index() if x['n'] == 32)
q = SA.sight_mark(pen, P['stair'], e, INK, length=40, spread=24, seed=32)
pen.n.text((q[0] - 30, q[1] - 24), '1', 'calli', 26, INK); lay.block((q[0] - 48, q[1] - 44, q[0] + 12, q[1] + 12))

# his words
lay.place((600, 150), 'Down from the door', 'calli', 52, INK, jitter=0.8, seed=3, search=40)
def note(target, lines, at, jit, seed, size=28, spacing=1.25, search=120):
    x, y, w, h = lay.place_lines(at, lines, 'calli', size, INK, spacing=spacing, jitter=jit, seed=seed, outside=True, search=search)
    sx = x - w / 2 - 8 if target[0] < x else x + w / 2 + 8
    pen.n.arrow((sx, y), (target[0], target[1] - 20), INK, 2.5, seed=seed, bend=0.15)
    return x, y, w, h
note(spots['doorstair'], ['the door I came in by'], (1890, 350), 1.0, 5)
note(spots['flameice'], ['the fires walk about'], (spots['flameice'][0] - 40, spots['flameice'][1] - 130), 1.2, 6)
# tips pass (2026-12-18): what he learned on the way down, in the margin by the ice
def tip(at, lines, jit, seed, size=26, search=40):
    return lay.place_lines(at, lines, 'calli', size, INK, spacing=1.0, jitter=jit, seed=seed, outside=True, search=search)
tip((600, 560), ['The ice will not let a man stop.', 'I crouched low and leaned back, and', 'came to rest on the rock shelf.'], 1.2, 82)
tip((620, 1040), ['Here the water falls upward. There is', 'air to be had in it, low on the right,', 'higher on the left.'], 1.3, 83)

paper = S.journal_damp(seed=41)
page = S.finish(pen, paper, [])
page = TH.stain_sheet(page, seed=37)
page.convert('RGB').save(os.path.join(S.ART, 'out', 'm14_frag.png')); print('ok')
