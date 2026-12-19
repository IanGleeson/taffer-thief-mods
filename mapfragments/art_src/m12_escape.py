"""the caves under Constantine's mansion (Escape!), scrawled in a hurry over a page torn out of a
printed book. Warnings only, no question marks, no stairs (no time).
Pass 3 (2026-12-16): the plan larger; every note beside its own place (no long leaders); what he ran
from drawn small where it was (the ape-things in their tunnel, spiders, the fire-thing in its ring,
the bird idol between its fires, the two huts up in the trees). Two quick sketches from the shots:
the fire shrine by the way down (a sooty thumbprint on it) and the trees with a hut, which ran into
the corner that was torn off the page later.
Two-pages pass (2026-12-18): this is page A (found near the cell; no shop before Escape!). The house above is
page B now (m12b_house.py, the cook's plan of it as it is now), so the frog things' last lines, the two side by
side at the front gate, went there; their entry here keeps the rest."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, shotart as SA, helpers_c as C, bestiary as BE, tips_b as T
import cv2, numpy as np
from PIL import Image

M = G.Mission(12)
lair = M.select(rooms=r'Lair|CueRoom')
wat = M.select(rooms=r'Lair|CueRoom', medium=2)
P = G.Panel(lair + wat, (600, 200, 1600, 1290), pad=30, trim=0.5)
INK, RED = (24, 16, 12), (130, 22, 14)
pen = S.Pen2('scrawl', col=INK, width=4.6)
mall = cv2.bitwise_or(P.mask(lair), P.mask(wat, close=3))
pen.walls(mall, seed=12)
lay = S.Layout(pen, plan=mall); J = 1.0
# the corner that was torn off later: top right, through the trees sketch
unk = S.edge_tear('tr', (560, 400), seed=11)
lay.occ[unk > 0] = 25; lay.ii = None
E = dict(font='reenie', jitter=J)

# the two sketches first (they claim their paper before the notes do). Fourth pass (2026-12-16): cut down
# to the thing itself, scrawled: the bird between its fires; the tree with the hut, half lost in the tear
HAND = ("a frantic, hurried scribble in black ink: a few hard, fast, crude strokes, scratchy zigzag scribbles "
        "for shading, shapes barely closed, nothing careful, no grey")
idx = {e['n']: e for e in SA.index()}
def crude(art, k=2):
    """Pressed hard with a blunt nib: thin lines thickened and fine hatching run together."""
    a = np.asarray(art).copy(); al = a[..., 3].astype(np.float32)
    al = cv2.dilate(al, np.ones((k, k), np.uint8)); al = cv2.GaussianBlur(al, (0, 0), 0.8)
    al = np.clip((al - 60) * 1.6, 0, 255); a[..., 3] = al.astype(np.uint8)
    return Image.fromarray(a)
def sketch(n, key, subject, c, w, sides, seed, angle=0):
    e = idx[n]
    art = crude(SA.cut_image(SA.cut_drawing(n, key, subject, HAND), INK, width=w, sides=sides, seed=seed, shake=2.6))
    if angle: art = art.rotate(angle, resample=Image.BICUBIC, expand=True)
    pen.n.layer.alpha_composite(art.resize((art.width * 2, art.height * 2), Image.LANCZOS), (int((c[0] - art.width / 2) * 2), int((c[1] - art.height / 2) * 2)))
    lay.block((c[0] - art.width / 2, c[1] - art.height / 2, c[0] + art.width / 2, c[1] + art.height / 2))
    return e, art.size
SH1 = (330, 650)      # the fire shrine: left margin, beside the way down
SH2 = (1770, 370)     # the tree and a hut: top right, into the torn corner
e23, SZ1 = sketch(23, 'idol_runner', 'bird idol between two fires', SH1, 440, {'b': 0.25}, 3, angle=-4)
e24, SZ2 = sketch(24, 'treehut_runner', 'tree with a hut', SH2, 400, {'l': 0.12, 'b': 0.3}, 5, angle=6)
for e, num in ((e23, '1'), (e24, '2')):
    x, y = SA.sight_mark(pen, P, e, INK, length=44, spread=24, seed=e['n'])
    lay.block((x - 14, y - 14, x + 14, y + 14))
lay.place((SH1[0], SH1[1] + SZ1[1] / 2 + 34), '1  THE FIRES AT THE BIRD', 'reenie', 44, INK, jitter=J, seed=31, search=40, outside=True)
lay.place((SH2[0] - 60, SH2[1] + SZ2[1] / 2 + 34), '2  TREES. HUTS UP IN THEM', 'reenie', 44, INK, jitter=J, seed=32, search=40, outside=True)
for e, num in ((e23, '1'), (e24, '2')):
    x, y = P.T(e['pos'])
    lay.place((x - 26, y + 24), num, 'reenie', 40, INK, search=40)

lay.place((360, 190), 'UNDER THE HOUSE', 'reenie', 84, INK, jitter=J, seed=1, search=40)
lay.place((360, 262), 'where the beasts are', 'reenie', 52, INK, jitter=J, seed=2, search=40)

# what lives where, drawn where it was
def objs(pat, gap):
    keep = []
    for o in M.objects(pat):
        t = P.T(o)
        if not (0 <= int(t[1]) < G.H and 0 <= int(t[0]) < G.W) or not cv2.dilate(mall, np.ones((25, 25), np.uint8))[int(t[1]), int(t[0])]: continue
        if all(np.hypot(t[0] - k[0], t[1] - k[1]) > gap for k in keep): keep.append(t)
    return keep
apes = objs(r'ApeBeast', 40)
for i, t in enumerate(apes):
    x, y = lay.spot(t, 34, 34, search=30)
    C.draw_ape(pen, (x, y), 15, INK, seed=40 + i, w=3, flip=i % 2 == 1)
    lay.block((x - 20, y - 20, x + 20, y + 20))
spiders = objs(r'HugeSpider', 60)
for i, t in enumerate(spiders):
    x, y = lay.spot(t, 44, 44, search=30)
    C.draw_spider(pen, (x, y), 19, RED, seed=70 + i, w=3)
    lay.block((x - 18, y - 18, x + 18, y + 18))
ring = P.T((182.9, 330.0)); C.draw_fire_ring(pen, ring, 34, INK, seed=90, w=3.4); lay.block((ring[0] - 42, ring[1] - 44, ring[0] + 42, ring[1] + 42))
idol = P.T((72.0, 163.1)); C.draw_bird_idol(pen, (idol[0], idol[1] - 4), 26, INK, seed=91, w=3.2); lay.block((idol[0] - 22, idol[1] - 26, idol[0] + 22, idol[1] + 20))
for k, (fx, fy) in enumerate(((68.0, 142.7), (76.0, 142.7))):
    q = P.T((fx, fy)); C.draw_flame(pen, (q[0] + (k * 2 - 1) * 10, q[1] - 6), 13, INK, seed=95 + k, w=3)
huts = [P.T((-48.9, 369.6)), P.T((278.2, 332.9))]
for k, t in enumerate(huts):
    C.draw_hut(pen, (t[0], t[1] - 14), 34, INK, seed=100 + k, w=3.4); lay.block((t[0] - 44, t[1] - 50, t[0] + 44, t[1] + 34))

# tips pass (2026-12-18): what he passed and would know again, drawn small where it is; then the frog things
# (picture to come) in the clear corner bottom right, before the labels find their places
for k, bx in enumerate((667, 689)):                       # two skull barrels by the way up to the house (under the label's line)
    lay.block(T.skull_barrel(pen, (bx, 1027 + k * 2), 13, INK, seed=120 + k, w=3.8))
x, y = lay.spot((1360, 650), 30, 50, search=20)            # the skeleton in the tunnel, lying along it
lay.block(T.skeleton(pen, (x, y), 23, INK, seed=123, w=4.2, angle=-84))
x, y = lay.spot((1206, 504), 40, 30, search=20)            # the heap of bones and skulls
lay.block(T.bone_pile(pen, (x, y), 20, INK, seed=124, w=3.4))
x, y = lay.spot((1206, 752), 48, 50, search=16)            # the third tree, a table at its foot
lay.block(T.tree_table(pen, (x, y), 25, INK, seed=125, w=4.0))
BE.entry(pen, lay, (1752, 1064), 'frogbeast', 'FROG THINGS',
         ['THEY RUN AT YOU AND', 'BURST. SHOOT ONE', 'BEFORE IT SEES YOU.', 'A CLUB WORKS IF YOU', 'NEVER MISS.'],
         'reenie', 36, INK, title_size=48,
         pic_h=230, pic_w=170, search=40, jitter=J, seed=130)

# his warnings, each beside its place
def at(world, lines, col=INK, size=46, prefer=None, seed=0, stop=0):
    return C.label_near(lay, pen, P.T(world), lines, 'reenie', size, col, reach=260, jitter=J, seed=seed, prefer=prefer, width=3, stop=stop)
at((233, 76), 'UP TO THE HOUSE', prefer=(150, -40), seed=11)
at((66, 140), 'UP TO THE HOUSE', prefer=(-170, -50), seed=12)
at((272.3, 141.8), ['THE APE THINGS', 'WALK THIS TUNNEL'], prefer=(190, 0), seed=13)
at((182.9, 330.0), ['A FIRE THAT MOVES.', 'GO ROUND IT'], prefer=(324, -143), seed=14, stop=50)   # (tips pass: up a little, the frogs below)
C.label_near(lay, pen, P.T((-48.9, 369.6)), ['SOMEBODY WRITES', 'THINGS UP THERE.', 'PUT THE TORCHES OUT', 'AND THEY NEVER SEE', 'YOU GO UP'],
             'reenie', 38, INK, reach=30, strict=False, jitter=J, seed=16, prefer=(-414, 20), width=3, stop=44)   # (tips pass: the torches)
C.label_near(lay, pen, P.T((278.2, 332.9)), ['ANOTHER', 'HUT'], 'reenie', 46, INK, reach=40, strict=False, jitter=J, seed=17,
             prefer=(-30, 100), width=3, stop=44)      # (tips pass: under its hut, the frogs have the paper to the right)
# the Upper Tunnel (#31): the hole in the cave roof where it begins, scratched as a ragged ring; he only names it
hx, hy = P.T((34.0, 208.0))         # where the raised tunnel meets the cave below it (checked against the level's floors)
ring = [(hx + 13 * np.cos(t) * (1 + 0.18 * np.sin(5 * t)), hy + 11 * np.sin(t) * (1 + 0.18 * np.sin(5 * t))) for t in np.linspace(0, 2 * np.pi, 18)]
pen.n.stroke(ring, 3.4, INK, amp=1.2, seed=31)
lay.block((hx - 18, hy - 16, hx + 18, hy + 16))
C.label_near(lay, pen, (hx, hy), 'A HOLE IN THE ROOF', 'reenie', 40, INK, reach=30, strict=False, jitter=J, seed=18, prefer=(-406, -92),
             width=3, stop=20)      # (tips pass: a little further left, the hut's note now takes more room)
lay.place_lines((300, 1172), ['SPIDERS', 'EVERYWHERE.', 'KEEP TO', 'THE DARK'], 'reenie', 42, RED, jitter=J, seed=5, outside=True, search=40)   # (tips pass: bottom left, the frogs have its corner)

paper = S.bookpage(seed=27)
img = S.finish(pen, paper, [(unk, 'torn', 11)])
img = C.thumbprint(img, (SH1[0] + 150, SH1[1] - 90), 38, (40, 30, 22), angle=-25, seed=4, alpha=0.95)
img.save(os.path.join(S.ART, 'out', 'm12_frag.png')); print('ok', P.s)
