"""Fragment: the Winter Tunnels under the cloister (miss11 'Return to the Cathedral'), burnt style."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K

M = G.Mission(11)
tun = M.select(rooms=r'^Tunnels')
P = G.Panel(tun, (160, 230, 1700, 1300), pad=50)
paper = G.vanilla_paper(6, 1, bh_thresh=18, grow=31, border=34, kernel=71, flip=True)
b = G.Burnt()
b.plan(P.mask(tun), wall_px=int(2.4 * P.s), width=6, seed=11)

n = b.notes
INK, RED, BR = G.TEXT, K.RED, K.BROWN
n.text((560, 110), 'THE WINTER TUNNELS', 'brush', 62, INK, angle=-1)
n.text((560, 180), 'under the cloister - the brothers used them when it snowed', 'hand', 38, BR, angle=-1)
def callout(world, txt, at, col=INK, size=38, bend=0.15):
    G.callout(n, P.T(world), txt, at, col, size, bend)
callout((-42, 11), 'UP TO THE BATHHOUSE', (1420, 1300), bend=-0.15)
callout((-77, 34), "LADDER UP", (1650, 900), bend=0.1)
n.text((1650, 950), "ST. JENEL'S", 'brush', 38, INK)
callout((-161, 46), "UP TO ST. VALE'S", (1700, 300), bend=-0.15)
callout((-111, -9), "LIFT UP", (330, 900), bend=0.15)
n.text((330, 950), "ST. TENNOR'S", 'brush', 38, INK)
c = P.T((-141, 22))
n.circle(c, 60, RED, 5, seed=5); n.text(c, '?', 'brush', 66, RED)
n.text((330, 560), 'a room with a painted wall -', 'hand', 40, BR, angle=-2)
n.text((330, 608), 'why paint down here', 'hand', 40, BR, angle=-2)
n.text((330, 656), 'where nobody looks?', 'hand', 40, BR, angle=-2)
n.arrow((500, 640), (c[0] - 60, c[1] + 10), BR, 4, seed=7, bend=0.2)
G.save(b.compose(paper), 'm11_frag')
print('ok', P.s, 'secret', c)
