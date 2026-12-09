"""Fragment: the way down and the library (miss9 'The Lost City'), black-ink style on its glyph parchment."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
G.BURNT = (28, 20, 14); G.HALO = (95, 74, 52)
import inkmap as K, cv2

M = G.Mission(9)
area = M.select(rooms=r'^(Caverns|UpperCity|Library)\b')
wat = M.select(rooms=r'^(Caverns|UpperCity|Library)\b', medium=2)
P = G.Panel(area + wat, (150, 170, 2080, 1330), pad=40)
paper = G.vanilla_paper(9, 1, bh_thresh=16, grow=35, border=40, kernel=81)
b = G.Burnt()
mw = P.mask(wat, close=3)
b.plan(cv2.bitwise_or(P.mask(area), mw), wall_px=int(2.6 * P.s), width=5.5, seed=9)
G.water_hatch(b.core, mw, spacing=18, amp=3, col=G.BURNT, width=2.0, seed=10)

n = b.notes
INK, RED, BR = G.TEXT, K.RED, K.BROWN
n.text((520, 110), 'THE WAY DOWN', 'brush', 62, INK, angle=-2)
n.text((520, 180), 'and the old library at the bottom', 'hand', 40, BR, angle=-1)
def callout(world, txt, at, col=INK, size=38, bend=0.15):
    G.callout(n, P.T(world), txt, at, col, size, bend)
callout((-215, 80), 'THE RUINS ABOVE', (1700, 140), bend=-0.15)
callout((10, 20), 'LIBRARY', (1950, 1060), bend=0.15)
callout((45, -202), 'TO THE TOWER', (760, 1330), bend=-0.2)
callout((-108, -173), 'WAY OUT', (420, 700), bend=0.2)
n.text((1450, 1340), 'the old stairs are under water now', 'hand', 40, BR, angle=-1)
G.save(b.compose(paper), 'm9_frag')
print('ok', P.s)
