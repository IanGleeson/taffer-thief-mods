"""Fragment: the caverns to Giry's (miss17 'Song of the Caverns'), burnt style."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K, cv2

M = G.Mission(17)
cav = M.select(rooms=r'Cavern|Sewer|Giry|Hermit')
wat = M.select(rooms=r'Cavern|Sewer|Giry|Hermit', medium=2)
P = G.Panel(cav + wat, (100, 170, 2110, 1330), pad=40)

paper = G.vanilla_paper(17, 4, bh_thresh=18, grow=31, border=34, kernel=71)
b = G.Burnt()
mw = P.mask(wat, close=3)
b.plan(cv2.bitwise_or(P.mask(cav), mw), wall_px=int(3.0 * P.s), width=5.5, seed=7)
G.water_hatch(b.core, mw, spacing=18, amp=3, col=G.BURNT, width=2.0, seed=9)

n = b.notes
INK, RED, BR = G.TEXT, K.RED, K.BROWN
n.text((1620, 150), "THE CAVES TO GIRY'S", 'brush', 60, INK, angle=-2)
n.text((1620, 220), "(the hermit's own drawing is no help)", 'hand', 40, BR, angle=-1)
def callout(world, txt, at, col=INK, size=38, bend=0.15):
    G.callout(n, P.T(world), txt, at, col, size, bend)
callout((-489, -296), "GIRY'S", (300, 300))
callout((-407, -407), 'UP & OUT', (300, 520), bend=-0.1)
callout((-414, -287), 'SWIM', (300, 700), bend=0.1)
callout((-262, -279), 'CRAYMEN!', (420, 930), col=RED, size=46, bend=-0.15)
callout((-225, -57), 'HERMIT', (1880, 640), bend=-0.15)
callout((-192, -173), 'TALISMAN?', (1880, 770), bend=0.15)
callout((-140, -56), 'SEWER', (1880, 900), bend=-0.1)
callout((-80, -21), 'FROM THE OPERA', (1830, 1040), bend=0.15)
n.text((1830, 1090), 'BASEMENT', 'brush', 38, INK)
n.text((520, 1250), 'deep water here. craymen.', 'hand', 40, BR, angle=-1)
G.save(b.compose(paper), 'm17_frag')
print('ok', P.s)
