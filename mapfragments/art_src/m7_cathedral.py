"""Prototype fragment: The Haunted Cathedral interior (miss7) as a new map page in the remastered style.
Output: art/out/m7_frag_A.png (2208x1440). Variant A = procedural (traced from level geometry)."""
import sys, os, math
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SEC = os.path.join(os.path.dirname(HERE), 'sec')
sys.path.insert(0, SEC); sys.path.insert(0, HERE)
import floors as F, mbscan_lib as L
import inkmap as K
K.TEXT_SCALE = 1.12

W, H = 2208, 1440
cells, rooms, names, par, lookup = F.load(7)


def iscath(p):
    return p['room'] is not None and 'CathedralArea' in [names.get(p['room'], '')] + L.chain(par, names, p['room'])


X0, X1, Y0, Y1 = -23, 142, -140, 51          # world box of the cathedral grounds
inbox = lambda p: all(X0 - 5 <= v[0] <= X1 + 5 and Y0 - 5 <= v[1] <= Y1 + 5 for v in p['verts'])
main = [p for p in F.floor_polys(7, -8.5, 6.5) if inbox(p)]
gall = [p for p in F.floor_polys(7, 7, 30) if inbox(p) and not p['out']]
crypt = [p for p in F.floor_polys(7, -45, -9) if iscath(p)]
stairs = [p for p in F.floor_polys(7, -18, -3) if inbox(p) and not p['out'] and iscath(p)]

# world -> page: right = +y, down = +x (vanilla orientation)
A = min(1080 / (X1 - X0), 1250 / (Y1 - Y0))
U0, V0 = 1330 - A * (Y1 - Y0) / 2, 200
def T(v): return (U0 + A * (v[1] - Y0), V0 + A * (v[0] - X0))


def raster(ps, f=T, keep=None):
    m = np.zeros((H, W), np.uint8)
    for p in ps:
        if keep and not keep(p): continue
        cv2.fillPoly(m, [np.array([f(v) for v in p['verts']], np.int32)], 255)
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))


m_out = raster(main, keep=lambda p: p['out'])
m_in = raster(main, keep=lambda p: not p['out'])
m_in = cv2.morphologyEx(m_in, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
m_gal = raster(gall)

# ---- sheet
scrap = K.torn_polygon(W, H, 34, seed=11, rough=10)
img = K.parchment(W, H, seed=21, scrap=scrap)


def paint(mask, col, alpha, blur=3):
    m = cv2.GaussianBlur(mask, (0, 0), blur).astype(np.float32)[..., None] / 255 * alpha
    return img * (1 - m) + (np.array(col, np.float32) / 255) * m


img = paint(m_out, K.CREAM, 0.80)
img = paint(m_in, (247, 241, 222), 0.92, blur=1.5)
cv = K.Canvas(W, H)

# grounds: dotted edging like the streets
for i, c in enumerate(K.contours(m_out, eps=2, min_area=300)):
    cv.dots(c, spacing=14, r=3.4, col=K.BROWN, seed=i)

# cathedral walls: thick glossy ink, broken where the interior meets the grounds (doorways)
near_out = cv2.dilate(m_out, np.ones((9, 9), np.uint8))
for i, c in enumerate(K.contours(m_in, eps=1.5, min_area=200)):
    run = []
    for x, y in K.wobble(c, 0, 0, step=3):
        if near_out[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]:
            if len(run) > 3: cv.stroke(run, 9, K.INK, amp=1.2, seed=i * 7 + len(run), closed=False, gloss=True)
            run = []
        else:
            run.append((x, y))
    if len(run) > 3: cv.stroke(run, 9, K.INK, amp=1.2, seed=i * 13, closed=False, gloss=True)

# galleries: small black dots
for i, c in enumerate(K.contours(m_gal, eps=2, min_area=150)):
    P = K.wobble(c, 0.6, 100 + i, step=3)
    for j in range(0, len(P) - 4, 7):
        cv.stroke([tuple(q) for q in P[j:j + 4]], 3.2, K.INK, amp=0.2, seed=j, closed=False, taper=False)

# ---- crypt inset (bottom-left)
bx0, by0, bx1, by1 = 110, 930, 620, 1340
cx = [v[0] for p in crypt for v in p['verts']]; cy = [v[1] for p in crypt for v in p['verts']]
cA = min((bx1 - bx0 - 80) / (max(cy) - min(cy)), (by1 - by0 - 120) / (max(cx) - min(cx)))
def TC(v): return (bx0 + 40 + cA * (v[1] - min(cy)), by0 + 90 + cA * (v[0] - min(cx)))
m_cr = raster(crypt, f=TC)
img = paint(m_cr, (247, 241, 222), 0.92, blur=1.5)
for i, c in enumerate(K.contours(m_cr, eps=1.5, min_area=100)):
    cv.stroke(c, 6, K.INK, amp=1.0, seed=300 + i, gloss=True)
cv.stroke([(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], 4, K.BROWN, amp=2.5, seed=5)
BELOW_TITLE = (((bx0 + bx1) / 2, by0 + 45), 'BELOW')

# ---- features for labels
n_cc, lab, stats, cents = cv2.connectedComponentsWithStats(m_in)
big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))     # the cruciform church itself
ys, xs = np.nonzero(lab == big)
bot = ys.max(); ent = (int(np.median(xs[ys > bot - 12])), int(bot))   # bottom of the church = its doors
top = (int(np.median(xs[ys < ys.min() + 12])), int(ys.min()))
mid = (int(np.median(xs)), int(np.median(ys)))
cross = (top[0], int(ys.min() + 0.24 * (bot - ys.min())))
st = None
bld = cv2.dilate(m_in, np.ones((25, 25), np.uint8))
sp = [p for p in stairs if bld[min(H - 1, int(T(p['verts'][0])[1])), min(W - 1, int(T(p['verts'][0])[0]))]]
if sp:
    sx = np.mean([T(v)[0] for p in sp for v in p['verts']]); sy = np.mean([T(v)[1] for p in sp for v in p['verts']])
    st = (sx, sy)
print('stair polys', len(sp), sorted(set(round(p['z']) for p in sp)))

nt = K.Canvas(W, H)
nt.text(BELOW_TITLE[0], BELOW_TITLE[1], 'caps', 44, K.INK, stroke=1.2)
# title (top-left, the plan fills the right)
nt.text((470, 120), 'THE CATHEDRAL', 'caps', 76, K.INK, stroke=2.2, angle=1)
nt.text((470, 186), "inside, as the builders drew it", 'hand', 46, K.BROWN, angle=1)
# interior labels
nt.text((mid[0] + 6, mid[1] + 30), 'NAVE', 'caps', 52, K.INK, angle=90, stroke=1.3)
nt.text((1120, 470), 'GROUNDS', 'caps', 42, K.INK, angle=-36, stroke=1.0)
# haunts warning (left), arrow into the nave
hx, hy = 400, 420
nt.text((hx, hy), 'HAUNTS', 'brush', 84, K.INK, angle=3)
nt.text((hx + 10, hy + 74), 'walk the aisles!!', 'brush', 54, K.INK, angle=2)
nt.stroke([(hx - 150, hy + 116), (hx + 170, hy + 122)], 6, K.RED, amp=1, seed=9, closed=False)
nt.arrow((hx + 230, hy + 40), (mid[0] - 40, mid[1] + 60), K.INK, 5, seed=12, bend=-0.1)
# a voice near the crossing (top of the interior)
vx, vy = cross
nt.circle((vx, vy), 62, K.RED, 5, seed=3)
nt.text((vx, vy), '?', 'brush', 76, K.RED)
nt.text((400, 640), 'a voice in there...', 'hand', 48, K.BROWN, angle=-3)
nt.text((400, 692), 'it knew my name.', 'hand', 48, K.BROWN, angle=-3)
nt.arrow((620, 700), (vx - 75, vy + 30), K.BROWN, 4, seed=21, bend=0.22)
# main doors (note sits in the clear space left of the plan, arrow to the church doors)
mdx, mdy = 1060, 1110
nt.text((mdx, mdy), 'MAIN DOORS', 'caps', 44, K.INK, stroke=1.2)
nt.text((mdx, mdy + 66), 'SEALED!', 'brush', 70, K.RED, angle=-3)
nt.stroke([(mdx - 100, mdy + 106), (mdx + 100, mdy + 102)], 6, K.RED, amp=1, seed=4, closed=False)
nt.arrow((mdx + 150, mdy - 30), (ent[0] - 20, ent[1] + 18), K.INK, 5, seed=8, bend=0.2)
nt.text((mdx, mdy + 160), 'no keyhole, no hinge to work.', 'hand', 40, K.BROWN, angle=-2)
nt.text((mdx, mdy + 204), 'some other way in?', 'hand', 40, K.BROWN, angle=-2)
# legend for galleries (bottom right)
nt.text((1990, 1290), '- - - gallery', 'hand', 40, K.BROWN, angle=2)
nt.text((1990, 1334), 'up the stairs', 'hand', 40, K.BROWN, angle=2)
# inset note
nt.text(((bx0 + bx1) / 2, by1 - 34), 'under the front square', 'hand', 40, K.BROWN, angle=-1)
nt.circle((bx1 - 60, by0 + 48), 34, K.RED, 4, seed=31)
nt.text((bx1 - 60, by0 + 48), '?', 'brush', 46, K.RED)

os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
plan = cv.composite(img).convert('RGB')
plan.save(os.path.join(HERE, 'out', 'm7_frag_A_plan.png'))
nl = nt.layer.resize((W, H), Image.LANCZOS)
nl.save(os.path.join(HERE, 'out', 'm7_frag_A_notes.png'))
out = Image.alpha_composite(plan.convert('RGBA'), nl).convert('RGB')
out.save(os.path.join(HERE, 'out', 'm7_frag_A.png'))
out.resize((1104, 720), Image.LANCZOS).save(os.path.join(HERE, 'out', 'm7_frag_A_half.png'))
print('ok', 'entrance', ent, 'scale', round(A, 2))
