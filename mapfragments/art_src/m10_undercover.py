"""Fragment: the crypts under the Hammerite temple (miss10 'Undercover'), RS style, vanilla page 4 paper."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K

M = G.Mission(10)
cr = M.select(rooms=r'^Crypts')
P = G.Panel(cr, (380, 230, 1830, 1330), pad=60)

paper = G.vanilla_paper(10, 3)
d = G.Drafted()
d.rooms(P.mask(cr, close=3), width=3.2, seed=1)
import math
for (x, y, z, yaw, nm) in M.objects(r'Sarcophagus', bbox=(-220, -70, -60, 55)):
    c = P.T((x, y)); L_, S_ = 7.5 * P.s, 3.2 * P.s
    a = math.radians(yaw)
    pts = [(c[0] + dx * math.cos(a) - dy * math.sin(a), c[1] + dx * math.sin(a) + dy * math.cos(a)) for dx, dy in [(-S_/2, -L_/2), (S_/2, -L_/2), (S_/2, L_/2), (-S_/2, L_/2)]]
    d.core.stroke(pts, 2.2, d.COL, amp=0.15, seed=abs(int(x)), closed=True, taper=False)
    d.core.stroke([pts[0], pts[2]], 1.6, d.COL, amp=0.1, seed=abs(int(y)), closed=False, taper=False)
n = d.notes
SER, INK, BR, RED = (70, 44, 26), G.TEXT, K.BROWN, K.RED
n.text((330, 120), 'CRYPTS', 'caps', 84, SER, stroke=0.6)
n.text((330, 190), 'map prepared by RS', 'calli', 40, SER)

def at(x, y, s, size=30, font='caps', col=SER, angle=0, dx=0, dy=0):
    u, v = P.T((x, y)); n.text((u + dx, v + dy), s, font, size, col, angle=angle); return u + dx, v + dy

# where it joins the rest of the temple
u, v = at(-195, -29, 'TO SPARRING ROOM', 26, dy=-70)
n.arrow((u, v + 22), P.T((-195, -29)), SER, 2.5, seed=3, bend=0.1)
u, v = at(-143, 48, 'TO STORAGE', 26, dx=150)
n.arrow((u - 90, v), P.T((-143, 48)), SER, 2.5, seed=4, bend=-0.1)
u, v = at(-76, -36, 'TO INQUISITOR', 26, dy=80)
n.arrow((u, v - 22), P.T((-76, -36)), SER, 2.5, seed=5, bend=0.1)
# the thief's additions, in marker
n.text((1890, 560), 'LOCATION', 'brush', 54, INK, angle=-6)
n.text((1900, 625), 'UNKNOWN?', 'brush', 54, INK, angle=-6)
n.text((1905, 700), 'not any more.', 'hand', 44, BR, angle=-4)
c = P.T((-185, -20))
n.circle(c, 120, RED, 4, seed=7)
n.text((c[0] - 330, c[1] + 330), 'coffins everywhere -', 'hand', 42, BR, angle=-2)
n.text((c[0] - 330, c[1] + 375), 'Hammers bury their own rich', 'hand', 42, BR, angle=-2)
n.arrow((c[0] - 250, c[1] + 300), (c[0] - 60, c[1] + 100), BR, 3, seed=9, bend=-0.2)

img = G.save(d.compose(paper), 'm10_frag')
print('ok', P.s)
