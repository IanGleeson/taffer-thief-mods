"""Fragment: the west streets and the temple graveyard (miss13 'Strange Bedfellows'), RS style."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K

M = G.Mission(13)
st = M.select(rooms=r'WestStreets|NearBody')
gy = M.select(rooms=r'^Graveyard')
P = G.Panel(st + gy, (250, 200, 1850, 1330), pad=50)
paper = G.vanilla_paper(13, 3)
d = G.Drafted()
d.rooms(P.mask(st, close=5), width=3.2, seed=3)
d.rooms(P.mask(gy, close=5), width=3.2, seed=7)
n = d.notes
SER, INK, BR, RED = (70, 44, 26), G.TEXT, K.BROWN, K.RED
n.text((380, 110), 'WEST STREETS', 'caps', 74, SER, stroke=0.6)
n.text((380, 175), 'map prepared by RS', 'calli', 40, SER)
def at(x, y, s, size=30, dx=0, dy=0):
    u, v = P.T((x, y)); n.text((u + dx, v + dy), s, 'caps', size, SER); return u + dx, v + dy
at(-146, -58, 'GRAVEYARD', 32)
G.callout(n, P.T((-52, -57)), 'TO THE FRONT GATE', (1950, 760), SER, 28, 0.15, 'caps')
G.callout(n, P.T((-178, -32)), 'TO THE SPARRING ROOM', (1950, 300), SER, 28, -0.15, 'caps')
G.callout(n, P.T((-134, -50)), 'TO THE CHAPEL', (1950, 450), SER, 28, -0.1, 'caps')
c = P.T((29, -39))
n.circle(c, 60, RED, 4, seed=5)
n.text((c[0] + 20, c[1] + 120), 'somebody died here.', 'hand', 42, BR, angle=-3)
n.text((c[0] + 20, c[1] + 165), "don't linger.", 'hand', 42, BR, angle=-3)
n.text((1850, 1250), "the Hammers don't", 'brush', 40, INK, angle=-4)
n.text((1850, 1300), 'walk here at night', 'brush', 40, INK, angle=-4)
G.save(d.compose(paper), 'm13_frag')
print('ok', P.s, 'body', c)
