"""Fragment: the burrick tunnels under the Bonehoard (miss4), burnt style, vanilla page 1 paper."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K, cv2, numpy as np

M = G.Mission(4)
hi = M.select(rooms=r'BurrickTunnels', z=(-48, 30))
lo = M.select(rooms=r'BurrickTunnels', z=(-130, -48))
wat = M.select(rooms=r'BurrickTunnels', medium=2)
P = G.Panel(hi + lo + wat, (120, 210, 2090, 1320), pad=40)

paper = G.vanilla_paper(4, 1, bh_thresh=18, grow=31, border=34, kernel=71)
b = G.Burnt()
mh = P.mask(hi); ml = P.mask(lo); mw = P.mask(wat, close=3)
b.plan(cv2.bitwise_or(mh, mw), wall_px=int(3.0 * P.s), width=6, seed=4)
G.water_hatch(b.core, mw, spacing=20, amp=3, col=G.BURNT, width=2.2, seed=6)
# deep passages: dashed outlines (they run under the others)
only_low = cv2.subtract(ml, cv2.dilate(mh, np.ones((5, 5), np.uint8)))
for i, c in enumerate(K.contours(only_low, eps=2, min_area=200)):
    Pp = K.wobble(c, 0.8, 50 + i, step=4)
    for j in range(0, len(Pp) - 5, 9):
        b.core.stroke([tuple(q) for q in Pp[j:j + 5]], 4, G.BURNT, amp=0.2, seed=j, closed=False, taper=False)

n = b.notes
INK, RED, BR = G.TEXT, K.RED, K.BROWN
n.text((520, 100), 'BURRICK TUNNELS', 'brush', 66, INK, angle=-2)
n.text((520, 170), 'under the Halls of Echoing Repose', 'hand', 42, BR, angle=-1)

def lab(x, y, s, size=40, col=INK, angle=0, dx=0, dy=0, font='brush'):
    u, v = P.T((x, y)); n.text((u + dx, v + dy), s, font, size, col, angle=angle); return u + dx, v + dy
def callout(pt, txt, at, size=38, bend=0.15):
    G.callout(n, pt, txt, at, INK, size, bend)

callout(P.T((-15, 38)), 'UP TO THE OCTAGONS', (1330, 225), bend=0.2)
callout(P.T((-38, -120)), 'TO THE LOWER OCTAGONS', (470, 830), size=34, bend=0.25)
callout(P.T((51, 86)), 'UP TO THE VAULTS', (1790, 930), bend=-0.2)
n.text((1810, 1250), '- - -  deeper, under the rest', 'hand', 40, BR, angle=-1)
n.text((380, 1170), 'BURRICKS!', 'brush', 64, RED, angle=-4)
n.stroke([(220, 1215), (540, 1205)], 6, RED, amp=1, seed=8, closed=False)
n.text((390, 1260), "burricks nest in these tunnels.", 'hand', 40, BR, angle=-2)
n.text((390, 1305), "they hear well.", 'hand', 40, BR, angle=-2)
G.save(b.compose(paper), 'm4_frag')
print('ok', P.s)
