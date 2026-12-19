"""Constantine's house as it is now (Escape!), page B (found late in the caves, at the foot of the way up),
new in the two-pages pass (2026-12-18). The cook kept on in the house after the trees came up through its
floors, and she drew it as it is now to find her way about it, on a leaf torn from her kitchen day-book (blue
rules, a red margin, the money columns; a pot ring, grease, flour) in brown ink with a scratchy kitchen pen,
in her plain running hand (Caveat). Only the parts of the house that Escape! has: the ground floor and the
yard to the front gate, and what she knows of the floor above, drawn at one scale side by side. Unlike the
Sword's page of the house (m6_sword.py, a thief's three floors in brown on blue): the trees where they stand
now, the beasts' camp upstairs, her kitchen, the long room of pictures, the cellar door down to the caves.
Moved here from the caves page: the two frog things side by side at the front gate (its frog entry kept the
rest). Left off for treasure note 12c: the two little trees in pots where the maid hid her stones (the trees
near them are not drawn)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, helpers_b as B, helpers_a as A, tips_h as TH
import cv2, numpy as np

M = G.Mission(12)
INK = (72, 44, 26)
F = 'hand'
BOX = (140, 350, -120, 140)                                 # the house, not the cell block across the caves
low = M.select(rooms=r'FirstFloor|OutsideMansion', z=(-90, -61), bbox=BOX)
up = [p for p in M.select(rooms=r'^(SecondFloor|ThirdFloor)', z=(-61, -30), bbox=BOX) if not p['out']]   # (no roof slopes)
SC = 3.9
PL = B.panel_at(low, (120, 330), SC)
PU = B.panel_at(up, (1130, 300), SC * 0.78)
pen = S.Pen2('scratch', col=INK, width=2.8)
def big_parts(m, frac=0.02):                       # (stray slivers of roof and ledge left off)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((7, 7), np.uint8)))
    ok = [j for j in range(1, n) if st[j, cv2.CC_STAT_AREA] >= frac * st[1:, cv2.CC_STAT_AREA].sum()]
    return (np.isin(lab, ok) & (m > 0)).astype(np.uint8) * 255
ml, mu = big_parts(PL.mask(low, close=3)), big_parts(PU.mask(up, close=3), 0.04)
pen.walls(ml, seed=3, eps=1.6); pen.walls(mu, seed=5, eps=1.6)
lay = S.Layout(pen, plan=cv2.bitwise_or(ml, mu)); J = 0.7
for Pn, ps in ((PL, low), (PU, up)):
    S.levels(pen, Pn, 12, ps, M, 1, INK, F, 26, lay=lay, max_labels=4, up_word='up')

# ---- the trees where they stand now (not the two by the maid's pots, note 12c's)
POTS = [(253.6, -66.2), (197.0, -83.4)]
def tree(c, r, seed):
    rr = np.random.default_rng(seed)
    pts = [(c[0] + r * (0.8 + 0.25 * rr.random()) * math.cos(t), c[1] - r * 0.4 + r * (0.8 + 0.25 * rr.random()) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)]
    pen.n.stroke(pts, 2.2, INK, amp=0.8, seed=seed)
    pen.n.stroke([(c[0], c[1] + r * 0.4), (c[0], c[1] + r * 1.1)], 2.6, INK, amp=0.3, seed=seed + 1, closed=False)
    lay.block((c[0] - r - 2, c[1] - r * 1.4, c[0] + r + 2, c[1] + r * 1.2))
for i, o in enumerate(M.objects(r'Tree0')):
    if not (BOX[0] <= o[0] <= BOX[1] and BOX[2] <= o[1] <= BOX[3]) or min(math.hypot(o[0] - p[0], o[1] - p[1]) for p in POTS) < 6: continue
    Pn, m = (PL, ml) if o[2] < -60 else (PU, mu)
    c = Pn.T(o)
    if 0 <= int(c[1]) < G.H and 0 <= int(c[0]) < G.W and m[int(c[1]), int(c[0])]: tree(c, 15 if Pn is PL else 12, 100 + i)

# ---- her words: the floors, the rooms she knows, what has changed
lay.place((600, 170), 'The house since the trees came', F, 62, INK, jitter=J, seed=1, search=20)
lay.place((600, 236), 'drawn so as I can find my way about it', F, 32, INK, jitter=J, seed=2, search=20)
lay.place((PL.T((150, 0))[0], 300), 'ground floor and the yard', F, 30, INK, jitter=J, seed=3, search=40)
xu = (PU.T((200, -108))[0] + PU.T((200, 133))[0]) / 2
lay.place((xu, PU.T((150, 0))[1] - 26), 'upstairs, what I know of it', F, 30, INK, jitter=J, seed=4, search=40)
def at(Pn, world, txt, size=28, seed=0, reach=300):
    return A.label(lay, pen, Pn.T(world), txt, F, size, INK, reach=reach, jitter=J, seed=seed, lead_w=2.0, shrink=(1.0, 0.85))
at(PL, (194.2, -49.3), 'my kitchen', 30, 11)
at(PL, (278.0, 36.0), 'the long room, the pictures still up', 26, 12)
at(PL, (271.7, -34.8), 'the big hearth', 26, 13)
at(PL, (228.0, 70.0), 'cellar door, down to the caves', 26, 14)
at(PL, (320.0, -40.0), 'the yard, all grown over', 26, 15)
at(PU, (288.0, -76.0), "the beasts' camp, a fire on the boards", 26, 16)

# her notes, on the paper round the plans
def note(xy, lines, seed, size=27):
    return lay.place_lines(xy, lines, F, size, INK, spacing=1.08, jitter=J, seed=seed, search=120)
tx_, ty_, tw_, th_ = note((1590, 1000), ['The trees came up through the floors', 'in one night and the rooms went with', 'them. Nothing is where it was.'], 21)
tree((tx_ - tw_ / 2 - 40, ty_ - 6), 22, 99)
note((1560, 1170), ['Two of the ape men stand about in my', 'kitchen now. I go in when they turn away.'], 22)
gate = PL.T((300.0, 1.0))
gx, gy, gw, gh = note((gate[0] + 380, gate[1] + 250), ['Two of the frog things sit side by side', 'just in from the front gate. Our boy says', 'one arrow would do for both of them.'], 23)
pen.n.arrow((gx - gw / 2 - 6, gy - gh / 2 + 10), (gate[0] + 4, gate[1] + 14), INK, 2.2, seed=24, bend=0.2)
note((1560, 860), ['The master has not rung for his', 'supper since that night.'], 25)
lay.place((1880, 1290), 'M. Hobb, cook', F, 28, INK, jitter=J, seed=26, search=40)

paper = TH.daybook(seed=121)
S.finish(pen, paper, []).save(os.path.join(S.ART, 'out', 'm12b_frag.png')); print('ok')
