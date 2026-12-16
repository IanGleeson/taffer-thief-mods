"""Fragment: the Water Tower and the hedge gardens (miss16 'The Mage Towers'), burnt style."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K, cv2, numpy as np

M = G.Mission(16)
grounds = M.select(rooms=r'grounds|Wall', z=(-52, -15))
towers = M.select(rooms=r'Fire Tower|Air Tower|Earth Tower|Water Tower', z=(-50, -38), medium=None)
keep = M.select(rooms=r'Great Hall|1st floor|Library|Mage Keep', z=(-58, -40))
P = G.Panel(grounds + towers, (90, 200, 1290, 1340), pad=30, world=(-175, 175, -175, 175))

paper = G.vanilla_paper(16, 1, bh_thresh=18, grow=31, border=34, kernel=71)
b = G.Burnt()
b.plan(P.mask(grounds), wall_px=int(2.0 * P.s), width=4.5, seed=5)
b.plan(P.mask(towers), wall_px=int(2.0 * P.s), width=6, seed=9)
b.plan(P.mask(keep, close=15), wall_px=int(2.0 * P.s), width=6, seed=13)

n = b.notes
INK, RED, BR = G.TEXT, K.RED, K.BROWN
n.text((620, 110), 'THE GARDENS', 'brush', 58, INK, angle=-1)
for (x, y, s) in [(-128, -128, 'FIRE'), (-128, 128, 'AIR'), (128, -128, 'EARTH'), (128, 128, 'WATER')]:
    u, v = P.T((x, y)); n.text((u, v), s, 'brush', 36, INK)
u, v = P.T((0, 0)); n.text((u, v), 'KEEP', 'brush', 40, INK)
for (x, y) in [(-75, -75), (-75, 75), (60, -70)]:
    u, v = P.T((x, y)); n.text((u, v), 'hedges', 'hand', 32, BR, angle=-8)
c = P.T((62, 66)); n.circle(c, 56, RED, 5, seed=3); n.text(c, '?', 'brush', 62, RED)
n.text((720, 1330), 'the gardeners come and go through the maze without ever being seen in it?', 'hand', 34, BR, angle=-1)

# --- the Water Tower, as an elevation like the other three on the tower page
levels = [-48, -25, -15, 17, 33, 44, 60, 72]       # floor heights (z), last = roof line
x0, x1 = 1580, 1830
ytop, ybot = 250, 1250
def Y(z): return ybot - (z - levels[0]) / (levels[-1] - levels[0]) * (ybot - ytop)
pts = [(x0, Y(levels[0])), (x1, Y(levels[0])), (x1, Y(levels[-1])), (x0, Y(levels[-1]))]
b.line(pts, 6, True, seed=40)
for i, z in enumerate(levels[1:-1]):
    b.line([(x0, Y(z)), (x1, Y(z))], 4.5, False, seed=41 + i, amp=0.8)
for i in range(len(levels) - 1):
    yc = (Y(levels[i]) + Y(levels[i + 1])) / 2
    n.text(((x0 + x1) / 2, yc), str(i + 1), 'brush', 40, INK)
# wave flourishes up both sides (the vanilla page has flames, wind and leaves)
for side, xs in ((-1, x0 - 28), (1, x1 + 28)):
    for k in range(9):
        yy = ytop + 60 + k * 110
        pts = [(xs + side * (12 * math.sin(t / 3.0)), yy + t * 4) for t in range(0, 22)]
        b.core.stroke(pts, 3, G.BURNT, amp=0.2, seed=60 + k + side, closed=False)
G.water_hatch(b.core, (lambda m: (cv2.rectangle(m, (x0 + 8, int(Y(-25)) + 8), (x1 - 8, int(Y(-48)) - 8), 255, -1), m)[1])(np.zeros((G.H, G.W), np.uint8)), spacing=20, amp=3, col=G.BURNT, width=2.2, seed=70)
n.text(((x0 + x1) / 2, ybot + 60), 'WATER', 'brush', 48, INK)
# 'you are here' on the elevation (herezones.py): each floor's box stands for that floor of the tower
HERE_EXTRA = [dict(rect=(x0, int(Y(levels[i + 1])), x1, int(Y(levels[i]))), rooms=r'Water Tower', z=(levels[i] - 1, levels[i + 1] - 1))
              for i in range(len(levels) - 1)]
n.text((1990, 1120), 'flooded', 'hand', 38, BR, angle=-4)
n.text((1990, 1160), 'at the bottom', 'hand', 38, BR, angle=-4)
n.text((1705, 175), 'the one they left off', 'hand', 40, BR, angle=-2)
G.save(b.compose(paper), 'm16_frag')
print('ok', P.s)
