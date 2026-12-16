"""Fragment: Cragscleft barracks & officers' quarters (miss3), burnt style (paper: Bafford page 2, flipped)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K, cv2

M = G.Mission(3)
low = M.select(rooms=r'Upper', z=(-22, 6.5))
low_w = M.select(rooms=r'Upper', z=(-22, 6.5), medium=2)
hi = M.select(rooms=r'Quarters|^Upper <', z=(7, 22))
P = G.Panel(low + low_w, (150, 200, 1500, 1330), pad=50)
PQ = G.Panel(hi, (1560, 260, 2090, 900), pad=40)

paper = G.vanilla_paper(2, 2, bh_thresh=18, grow=31, border=34, kernel=71, flip=True)
b = G.Burnt()
mw = P.mask(low_w, close=3)
b.plan(cv2.bitwise_or(P.mask(low), mw), wall_px=int(2.4 * P.s), width=6, seed=3)
G.water_hatch(b.core, mw, spacing=22, amp=3, col=G.BURNT, width=2.4, seed=5)
b.plan(PQ.mask(hi), wall_px=int(2.4 * PQ.s), width=6, seed=7)

n = b.notes
INK, RED, BR = G.TEXT, K.RED, K.BROWN
n.text((560, 105), 'BARRACKS + QUARTERS', 'brush', 62, INK, angle=-1)
n.stroke([(250, 150), (870, 144)], 5, INK, amp=1, seed=3, closed=False)
n.text((1825, 215), "OFFICERS' QUARTERS", 'brush', 44, INK, angle=1)
n.text((1825, 275), '(upstairs)', 'hand', 40, BR, angle=1)

def lab(Pn, x, y, s, size=40, col=INK, angle=0, dx=0, dy=0, font='brush'):
    u, v = Pn.T((x, y)); n.text((u + dx, v + dy), s, font, size, col, angle=angle); return u + dx, v + dy

lab(P, 57, -10, 'BARRACKS', dy=-50)
lab(P, 74, 21, 'MESS', 38)
lab(P, 21, 42, 'CHAPEL', 36, dy=-46)
lab(P, 20, 62, 'SHRINE', 36, dy=48)
lab(P, 50, 105, 'QUARRY', 46)
u, v = lab(P, 125, 45, 'DEAD END', 38, dx=170, dy=20)
lab(P, -7, -12, 'FROM THE PRISON', 34, dy=-60)
# banners in the officers' rooms
bq = PQ.T((81, 95))
n.circle(bq, 44, RED, 5, seed=11); n.text(bq, '?', 'brush', 52, RED)
n.text((1825, 1040), "big Hammer banners", 'hand', 42, BR, angle=-2)
n.text((1825, 1090), "- and a draught", 'hand', 42, BR, angle=-2)
n.text((1825, 1140), "behind one of them?", 'hand', 42, BR, angle=-2)
n.arrow((1700, 1000), (bq[0] - 20, bq[1] + 40), BR, 4, seed=12, bend=0.25)
n.text((760, 1318), 'the guards eat and sleep here. go at night.', 'hand', 38, BR, angle=-1)
G.save(b.compose(paper), 'm3_frag')
print('ok', P.s, PQ.s)
