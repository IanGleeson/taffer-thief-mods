"""Fragment: Constantine's mansion inside (miss6 'The Sword'), burnt style, vanilla page 1 paper."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K, cv2

M = G.Mission(6)
f1 = M.select(z=(-90, -60), outdoor=False, bbox=(29, 320, -112, 160), exclude=r'LittleBig')   # (to -50 took in the whole 2nd floor)
f2 = M.select(rooms=r'SecondFloor|TrapRoom')
f3 = M.select(rooms=r'ThirdFloor|SwordRoom|HallsNearAlcove|TunnelNearConv|AlcoveDoor', z=(-60, 40))   # ('ThirdFloor' also reaches down to -170)
print(len(f1), len(f2), len(f3))
P1 = G.Panel(f1, (90, 230, 1080, 1340), pad=40, trim=1)
P2 = G.Panel(f2, (1110, 200, 2110, 760), pad=40, trim=1.5)
P3 = G.Panel(f3, (1110, 800, 2110, 1330), pad=40, trim=1.5)

paper = G.vanilla_paper(6, 1, bh_thresh=18, grow=31, border=34, kernel=71)
b = G.Burnt()
for i, (Pn, ps) in enumerate([(P1, f1), (P2, f2), (P3, f3)]):
    b.plan(Pn.mask(ps), wall_px=int(2.4 * Pn.s), width=6, seed=10 + i * 10)

n = b.notes
INK, RED, BR = G.TEXT, K.RED, K.BROWN
n.text((560, 105), "CONSTANTINE'S MANSION", 'brush', 58, INK, angle=-1)
n.text((560, 170), 'inside - as best I could', 'hand', 42, BR, angle=-1)
n.text((330, 260), '1ST FLOOR', 'brush', 46, INK)
n.text((1290, 200), '2ND FLOOR', 'brush', 46, INK)
n.text((1290, 810), '3RD FLOOR', 'brush', 46, INK)
u, v = P1.T((300, -2)); n.text((u - 260, v + 40), 'FRONT DOOR', 'brush', 38, INK); n.arrow((u - 120, v + 40), (u - 10, v + 8), INK, 4, seed=3, bend=-0.2)
s = P3.T((140, 97)); n.circle(s, 50, RED, 5, seed=5); n.text(s, '?', 'brush', 56, RED)
n.text((2050, 1165), 'THE', 'brush', 36, RED, angle=-3); n.text((2050, 1215), 'SWORD?', 'brush', 36, RED, angle=-3); n.arrow((2000, 1125), (s[0] + 40, s[1] + 40), RED, 4, seed=9, bend=0.2)
n.text((1480, 1350), "I couldn't make the stairs line up with the floors.", 'hand', 38, BR, angle=-1)
n.text((1700, 770), "I got lost in here twice", 'hand', 38, BR, angle=-2)
G.save(b.compose(paper), 'm6_frag')
print('ok', P1.s, P2.s, P3.s, 'sword', s)
