"""Fragment: the caves under Constantine's mansion (miss12 'Escape!'), burnt style."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K, cv2

M = G.Mission(12)
lair = M.select(rooms=r'Lair|CueRoom')
wat = M.select(rooms=r'Lair|CueRoom', medium=2)
P = G.Panel(lair + wat, (150, 160, 2060, 1340), pad=40, trim=0.5)
paper = G.vanilla_paper(12, 1, bh_thresh=18, grow=31, border=34, kernel=71, flip=True)
b = G.Burnt()
b.plan(cv2.bitwise_or(P.mask(lair), P.mask(wat, close=3)), wall_px=int(2.6 * P.s), width=5.5, seed=12)

n = b.notes
INK, RED, BR = G.TEXT, K.RED, K.BROWN
n.text((520, 110), 'UNDER THE MANSION', 'brush', 60, INK, angle=-2)
n.text((520, 178), 'where the beasts live', 'hand', 42, BR, angle=-1)
def callout(world, txt, at, col=INK, size=38, bend=0.15, font='brush'):
    G.callout(n, P.T(world), txt, at, col, size, bend, font)
callout((233, 76), 'UP INTO THE MANSION', (400, 1160), bend=0.15)
callout((66, 140), 'UP INTO THE MANSION', (420, 560), bend=0.15)
callout((189, 151), 'SPIDERS!', (380, 860), col=RED, size=48, bend=-0.1)
for (x, y) in [(-49, 370), (278, 333)]:
    c = P.T((x, y)); n.circle(c, 44, RED, 4, seed=int(abs(x))); n.text(c, '?', 'brush', 50, RED)
n.text((1720, 640), 'huts up in the trees -', 'hand', 40, BR, angle=-2)
n.arrow((1760, 600), (P.T((-49, 370))[0] + 40, P.T((-49, 370))[1] + 40), BR, 3, seed=21, bend=0.2)
n.arrow((1760, 730), (P.T((278, 333))[0] + 40, P.T((278, 333))[1] - 40), BR, 3, seed=22, bend=-0.2)
n.text((1720, 688), 'somebody writes things down up there', 'hand', 40, BR, angle=-2)
n.text((520, 1262), 'spiders everywhere. keep to the dark.', 'hand', 38, BR, angle=-1)
G.save(b.compose(paper), 'm12_frag')
print('ok', P.s, [P.T(p) for p in [(-49, 370), (278, 333), (233, 76), (66, 140), (189, 151)]])
