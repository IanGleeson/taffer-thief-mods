"""Fragment: the sparring yard and what lies past it (miss1 'A Keeper's Training'), burnt style, serif labels."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K

M = G.Mission(1)
cb = M.select(rooms=r'^(Combat|PartnerRooms|SparringArea|Porch|TableArea|ShootingArea|PorchDoorTrigger|PortArea)\b')
P = G.Panel(cb, (200, 200, 1650, 1330), pad=50, trim=3)
paper = G.vanilla_paper(2, 2, bh_thresh=18, grow=31, border=34, kernel=71)
b = G.Burnt()
cb = [p for p in cb if max(P.T(v)[1] for v in p['verts']) < 1120]
b.plan(P.mask(cb), wall_px=int(2.4 * P.s), width=6, seed=1)
n = b.notes
INK, RED, BR = G.TEXT, K.RED, K.BROWN
n.text((520, 110), 'SPARRING YARD', 'caps', 64, INK, stroke=1.4)
n.text((520, 175), 'and the rooms past the gate', 'hand', 40, BR, angle=-1)
def callout(world, txt, at, col=INK, size=34, bend=0.15, font='caps'):
    G.callout(n, P.T(world), txt, at, col, size, bend, font)
callout((-118, 189), 'PORCH', (330, 700), bend=0.15)
callout((-120, 205), 'TABLE - KEY?', (330, 1100), bend=-0.2)
callout((-131, 230), 'SPARRING', (1560, 600), bend=-0.15)
callout((-117, 260), 'PORTCULLIS', (1560, 900), bend=0.15)
n.text((1560, 950), 'drops fast!', 'hand', 40, RED, angle=-3)
c = P.T((-172, 270)); n.circle(c, 70, RED, 5, seed=4); n.text(c, '?', 'brush', 76, RED)
n.text((1480, 1230), "the partner goes back here after the bout.", 'hand', 40, BR, angle=-2)
n.text((1480, 1278), "what do the brothers keep past that gate?", 'hand', 40, BR, angle=-2)
G.save(b.compose(paper), 'm1_frag')
print('ok', P.s)
