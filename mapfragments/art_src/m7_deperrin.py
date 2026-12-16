"""Fragment: De Perrin Street (miss7 'The Haunted Cathedral'): the houses round De Perrin St. and Rubin St.
from the inside, which the mission's own street map leaves out. Painted style of that map: yellow parchment with
fish-scale blotches, cream streets edged with brown dots, house floors in glossy black ink, upper floors dashed.
Run with the ComfyUI python (cv2). Writes out/m7_frag.png (copy it to pages/, then mapfiles.write_page)."""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K
K.TEXT_SCALE = 1.12

W, H = G.W, G.H
DEBUG = '--debug' in sys.argv

M = G.Mission(7)
AREA = r'MagicArea|TorcResidence'
WORLD = (36, 302, -606, -282)                       # x0, x1, y0, y1 (ft): the quarter
# The quarter climbs to the west (its far side is ~20 ft above the canal), so floors are sorted by what is
# under them, not by height: a floor with another floor 6 ft or more below it is an upper floor (or a roof),
# the rest is street level.
allp = M.select(rooms=AREA, z=(-80, 0))
X0, X1, Y0, Y1 = WORLD
GS = 1.0                                            # grid: ft per cell
gw, gh = int((Y1 - Y0) / GS) + 1, int((X1 - X0) / GS) + 1
def gpoly(p): return np.array([[(v[1] - Y0) / GS, (v[0] - X0) / GS] for v in p['verts']], np.int32)
zmin = np.full((gh, gw), 1e9, np.float32)
for p in allp:
    m = np.zeros((gh, gw), np.uint8); cv2.fillPoly(m, [gpoly(p)], 1)
    zmin[m > 0] = np.minimum(zmin[m > 0], p['z'])
def lowest(p):
    m = np.zeros((gh, gw), np.uint8); cv2.fillPoly(m, [gpoly(p)], 1)
    under = zmin[m > 0]
    return under.size == 0 or p['z'] - np.median(under) < 6.0
ground = [p for p in allp if lowest(p)]
upper = [p for p in allp if not lowest(p) and not p['out']]
# the canal across the top (the mission map draws it too); the flooded run below the pub
# (deeper, z -80 and down) is left off: a treasure note gives that one away
water = M.select(rooms=r'SewerCanal', z=(-75.5, -60), medium=2, bbox=(78, 126, -480, -300))

P = G.Panel(ground, (650, 80, 2160, 1370), pad=20, world=WORLD)
m_out = P.mask([p for p in ground if p['out']])
m_in = P.mask([p for p in ground if not p['out']])
m_in = cv2.morphologyEx(m_in, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
m_up = P.mask(upper)
m_wat = P.mask(water, close=9)

# ---- sheet
scrap = K.torn_polygon(W, H, 34, seed=17, rough=10)
img = K.parchment(W, H, seed=27, scrap=scrap)


def paint(mask, col, alpha, blur=3):
    m = cv2.GaussianBlur(mask, (0, 0), blur).astype(np.float32)[..., None] / 255 * alpha
    return img * (1 - m) + (np.array(col, np.float32) / 255) * m


img = paint(m_out, K.CREAM, 0.80)
img = paint(m_in, (247, 241, 222), 0.92, blur=1.5)
img = paint(m_wat, (44, 30, 52), 0.85, blur=2)
cv = K.Canvas(W, H)

# streets and yards: dotted edging, as the mission map draws its streets
for i, c in enumerate(K.contours(m_out, eps=2, min_area=300)):
    cv.dots(c, spacing=14, r=3.2, col=K.BROWN, seed=i)
# canal banks: a thin dark line
for i, c in enumerate(K.contours(m_wat, eps=2, min_area=200)):
    cv.stroke(c, 3.5, (40, 26, 44), amp=1.0, seed=500 + i)
# house walls: glossy ink, broken where a floor meets the street (doorways)
near_out = cv2.dilate(m_out, np.ones((5, 5), np.uint8))
for i, c in enumerate(K.contours(m_in, eps=1.5, min_area=120)):
    run = []
    for x, y in K.wobble(c, 0, 0, step=3):
        if near_out[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]:
            if len(run) > 3: cv.stroke(run, 7, K.INK, amp=1.0, seed=i * 7 + len(run), closed=False, gloss=True)
            run = []
        else:
            run.append((x, y))
    if len(run) > 3: cv.stroke(run, 7, K.INK, amp=1.0, seed=i * 13, closed=False, gloss=True)
# upper floors: small black dashes
for i, c in enumerate(K.contours(m_up, eps=2, min_area=150)):
    Q = K.wobble(c, 0.6, 100 + i, step=3)
    for j in range(0, len(Q) - 4, 7):
        cv.stroke([tuple(q) for q in Q[j:j + 4]], 3.0, K.INK, amp=0.2, seed=j, closed=False, taper=False)

plan = cv.composite(img)

if DEBUG:
    # world grid every 20 ft + the objects that matter, to place the notes
    dbg = plan.convert('RGB'); d = ImageDraw.Draw(dbg)
    for x in range(40, 301, 20):
        a, b = P.T((x, WORLD[2])), P.T((x, WORLD[3])); d.line([a, b], fill=(0, 120, 255), width=1); d.text((a[0] + 2, a[1] + 2), 'x%d' % x, fill=(0, 80, 255))
    for y in range(-600, -281, 20):
        a, b = P.T((WORLD[0], y)), P.T((WORLD[1], y)); d.line([a, b], fill=(255, 0, 120), width=1); d.text((a[0] + 2, a[1] + 14), 'y%d' % y, fill=(255, 0, 120))
    for x, y, z, yaw, nm in M.objects(r'Treasure|Creature|Door|Key|Lever|Button|Container|Ladder|sign|Mine|Potion', (36, 302, -606, -282)):
        if 'Insig' in nm or 'TrolPt' in nm: continue
        u, v = P.T((x, y)); d.ellipse([u - 4, v - 4, u + 4, v + 4], fill=(255, 0, 0)); d.text((u + 6, v - 6), '%s %d' % (nm[:12], z), fill=(200, 0, 0))
    G.save(dbg, 'm7_frag_debug')
    print('scale', round(P.s, 2), 'px/ft')
    sys.exit(0)

# ---- notes (a thief's hand over the Census Bureau's plan)
nt = K.Canvas(W, H)
INK, BR, RED = K.INK, K.BROWN, K.RED


def star_moon(c, r, col=INK):
    """The mission map's own sign for the fortune-teller: a crescent moon with a star beside it."""
    d, ss = nt.d, nt.ss
    x, y = c[0] * ss, c[1] * ss
    R = r * ss
    d.ellipse([x - R, y - R, x + R, y + R], fill=col + (255,))
    d.ellipse([x - R * 0.55, y - R * 1.05, x + R * 1.35, y + R * 0.85], fill=(0, 0, 0, 0))
    sx, sy, sr = x + R * 1.25, y - R * 0.15, R * 0.62
    pts = []
    for k in range(10):
        a = -np.pi / 2 + k * np.pi / 5
        rr = sr if k % 2 == 0 else sr * 0.42
        pts.append((sx + rr * np.cos(a), sy + rr * np.sin(a)))
    d.polygon(pts, fill=col + (255,))


# title and where the plan came from (top left, the plan fills the right)
nt.text((400, 150), 'DE PERRIN STREET', 'caps', 62, INK, stroke=1.8, angle=1)
nt.text((400, 212), 'the houses inside, off the Census Bureau plan', 'hand', 36, BR, angle=1)
# streets (from their signs in the level)
u, v = P.T((207, -554)); nt.text((u, v), 'DE PERRIN ST.', 'caps', 38, INK, stroke=1.0)
u, v = P.T((262, -388)); nt.text((u, v), 'RUBIN ST.', 'caps', 40, INK, angle=-90, stroke=1.0)
u, v = P.T((91, -350)); nt.text((u, v - 2), 'CANAL', 'caps', 30, (236, 226, 200), stroke=0.6)
# the fortune-teller's (star and moon, as on the mission map)
star_moon(P.T((152, -536)), 19)
# something in the leaves past the arch (far west end)
tx, ty = P.T((165, -596))
nt.circle((tx + 10, ty), 34, RED, 4, seed=31)
nt.text((tx + 10, ty), '?', 'brush', 44, RED)
nt.text((330, 690), 'a glint in the leaves', 'hand', 40, BR, angle=1)
nt.text((330, 734), 'out past the arch', 'hand', 40, BR, angle=1)
nt.arrow((480, 712), (tx - 30, ty + 8), BR, 4, seed=33, bend=0.2)
# the thief's house: a mine behind the door
dx, dy = P.T((226, -558))
nt.circle((dx + 6, dy + 34), 40, RED, 5, seed=13)
mx, my = 330, 1000
nt.text((mx, my), 'TRAPPED!', 'brush', 72, RED, angle=-3)
nt.text((mx, my + 84), 'a mine just inside the door.', 'hand', 40, BR, angle=-2)
nt.text((mx, my + 128), 'the thief who lived here', 'hand', 40, BR, angle=-2)
nt.text((mx, my + 172), 'left his kit behind', 'hand', 40, BR, angle=-2)
nt.arrow((mx + 170, my - 10), (dx - 30, dy + 30), INK, 5, seed=21, bend=-0.2)
# zombies: under the plan, arrow onto Rubin St.
zx, zy = 1380, 1170
nt.text((zx, zy), 'ZOMBIES!', 'brush', 72, INK, angle=-2)
nt.stroke([(zx - 140, zy + 40), (zx + 150, zy + 34)], 6, RED, amp=1, seed=9, closed=False)
nt.text((zx, zy + 86), 'cut one down and it gets up again.', 'hand', 38, BR, angle=-2)
nt.text((zx, zy + 128), 'holy water puts them down for good', 'hand', 38, BR, angle=-2)
rx, ry = P.T((236, -394))
nt.arrow((zx + 170, zy - 30), (rx - 10, ry + 20), INK, 5, seed=41, bend=0.2)
# key to the dashes
nt.text((330, 1310), '- - - upstairs', 'hand', 40, BR, angle=2)

out = Image.alpha_composite(plan, nt.layer.resize((W, H), Image.LANCZOS))
G.save(out, 'm7_frag')
print('ok scale', round(P.s, 2))
