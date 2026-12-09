"""Fragment: Ramirez's mansion interior (miss5 'Assassins'), burnt style, vanilla page 2 paper."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K

M = G.Mission(5)
l1 = M.select(rooms=r'L1 \(|Front Gate|Garden', z=(25, 63))
yard = M.select(rooms=r'Yard', z=(25, 80))
l2 = M.select(rooms=r'L2 \(', z=(50, 80))
bs = M.select(rooms=r'Basement', z=(-10, 31))

P1 = G.Panel(l1 + yard, (70, 190, 1240, 1370), pad=40)
P2 = G.Panel(l2, (1270, 150, 2140, 760), pad=40)
PB = G.Panel(bs, (1300, 860, 2140, 1270), pad=30, rot=90)

paper = G.vanilla_paper(5, 2, bh_thresh=18, grow=31, border=34, kernel=71)
b = G.Burnt()
m_yard = P1.mask(yard, close=7)
m_l1 = P1.mask(l1)
b.plan(m_yard, wall_px=10, width=5, seed=10, min_area=400)
b.plan(m_l1, wall_px=int(2.2 * P1.s), width=6, seed=20)
b.plan(P2.mask(l2), wall_px=int(2.2 * P2.s), width=6, seed=30)
b.plan(PB.mask(bs), wall_px=int(2.2 * PB.s), width=6, seed=40)

n = b.notes
INK, RED = G.TEXT, K.RED
# titles in the vanilla hand
n.text((330, 120), 'FIRST FLOOR', 'brush', 56, INK, angle=1)
n.text((1500, 105), 'SECOND FLOOR', 'brush', 56, INK, angle=-1)
n.text((1450, 830), 'BASEMENT', 'brush', 52, INK, angle=1)
n.text((1530, 1318), 'RAMIREZ MANSION - INSIDE', 'brush', 60, INK, angle=-1)
n.stroke([(1050, 1372), (2010, 1365)], 5, INK, amp=1, seed=3, closed=False)

def lab(P, x, y, s, size=34, col=INK, angle=0, dx=0, dy=0):
    u, v = P.T((x, y)); n.text((u + dx, v + dy), s, 'brush', size, col, angle=angle)
    return u + dx, v + dy

# first floor
lab(P1, -38, -392, 'KITCHEN', dy=-10)
lab(P1, -15, -412, 'SERVANTS', 28, dy=18)
lab(P1, -8, -352, 'TROPHIES', 30)
u, v = lab(P1, 18, -404, 'GUARDS!', 32, dy=8)
n.stroke([(u - 70, v + 26), (u + 70, v + 24)], 4, RED, amp=0.8, seed=5, closed=False)
lab(P1, 28, -238, "RAMIREZ'S", 30, dy=-16)
lab(P1, 28, -238, 'STUDY', 30, dy=18)
lab(P1, -12, -272, 'DINING', 30)
lab(P1, 4, -312, 'GARDEN', 34)
lab(P1, 92, -300, 'GATEHOUSE', 30, angle=0, dy=58)
lab(P1, 70, -440, 'YARD', 30)
# second floor
lab(P2, 26, -232, 'LIBRARY', 30, dy=-40)
q = P2.T((25, -248)); n.circle(q, 30, RED, 4, seed=7); n.text(q, '?', 'brush', 38, RED)
n.text((q[0] + 40, q[1] + 120), 'one book won\'t budge...', 'hand', 34, G.BROWN if hasattr(G, 'BROWN') else K.BROWN, angle=-3)
n.arrow((q[0] + 20, q[1] + 95), (q[0] + 8, q[1] + 34), K.BROWN, 3, seed=9, bend=0.2)
lab(P2, -20, -372, 'BEDROOMS', 32, dy=-30)
f = P2.T((3, -387)); n.circle(f, 34, RED, 4, seed=11); n.text(f, '?', 'brush', 40, RED)
n.text((1460, 700), 'fireplaces you could crawl into?', 'hand', 36, K.BROWN, angle=1)
n.arrow((1400, 670), (f[0] - 10, f[1] + 36), K.BROWN, 3, seed=13, bend=-0.25)
# basement
lab(PB, -16, -287, 'COUNTING', 28, dy=-44)
lab(PB, -16, -287, 'ROOM', 28, dy=-14)
u, v = lab(PB, 55, -308, 'BURRICK PIT!', 32, dy=60)
n.stroke([(u - 95, v + 26), (u + 95, v + 24)], 4, RED, amp=0.8, seed=15, closed=False)
# provenance, in the margin
n.text((560, 1360), "a servant drew this for me. cost me a week's take.", 'hand', 34, K.BROWN, angle=-1)

img = G.save(b.compose(paper), 'm5_frag')
print('ok', P1.s, P2.s, PB.s)
