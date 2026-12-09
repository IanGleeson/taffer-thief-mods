"""Fragment: Reuben's and Donal's mansions inside (miss15 'The Thieves' Guild'), burnt style."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K

M = G.Mission(15)
r1 = M.select(rooms=r'R1stFlr'); r2 = M.select(rooms=r'R2ndFloor'); rb = M.select(rooms=r'RBasement')
d1 = M.select(rooms=r'DonalFirstFlr'); d2 = M.select(rooms=r'DonalSecondFlr'); db = M.select(rooms=r'DonalBasement|TrigSutter')
PR1 = G.Panel(r1, (80, 230, 1060, 830), pad=30, trim=1)
PR2 = G.Panel(r2, (80, 860, 600, 1330), pad=30, trim=1)
PRB = G.Panel(rb, (620, 860, 1060, 1330), pad=30, trim=1)
PD1 = G.Panel(d1, (1150, 230, 2130, 830), pad=30, trim=1)
x0, x1, y0, y1 = PD1.wb
d2 = [p for p in d2 if all(x0 - 15 <= v[0] <= x1 + 15 and y0 - 15 <= v[1] <= y1 + 15 for v in p['verts'])]
PD2 = G.Panel(d2, (1150, 860, 1670, 1330), pad=30)
PDB = G.Panel(db, (1690, 860, 2130, 1330), pad=30, trim=1)

paper = G.vanilla_paper(15, 7, bh_thresh=18, grow=31, border=34, kernel=71)
b = G.Burnt()
for i, (Pn, ps) in enumerate([(PR1, r1), (PR2, r2), (PRB, rb), (PD1, d1), (PD2, d2), (PDB, db)]):
    b.plan(Pn.mask(ps), wall_px=max(8, int(2.4 * Pn.s)), width=5, seed=20 + i * 9)

n = b.notes
INK, RED, BR = G.TEXT, K.RED, K.BROWN
n.text((520, 110), "REUBEN'S", 'brush', 62, INK, angle=-2)
n.text((1640, 110), "DONAL'S", 'brush', 62, INK, angle=-2)
for (x, y, s) in [(200, 245, '1st'), (200, 870, '2nd'), (760, 870, 'basement'), (1270, 245, '1st'), (1270, 870, '2nd'), (1840, 870, 'basement')]:
    n.text((x, y), s, 'hand', 40, BR)
def q(Pn, x, y, r=34):
    c = Pn.T((x, y)); n.circle(c, r, RED, 4, seed=int(abs(x + y))); n.text(c, '?', 'brush', 42, RED); return c
c = q(PR1, -458, 18)
n.text((560, 840), 'one book that never gets read?', 'hand', 36, BR, angle=-2)
n.arrow((380, 820), (c[0] + 8, c[1] + 30), BR, 3, seed=31, bend=0.2)
c = q(PR1, -486, -8); q(PR1, -428, -11)
n.text((560, 205), 'big fireplaces - cold ones?', 'hand', 36, BR, angle=-1)
c = q(PD2, -140, -400, 44)
n.text((1790, 1255), "Donal likes his banners.", 'hand', 36, BR, angle=-1)
n.text((1790, 1300), "look behind them?", 'hand', 36, BR, angle=-1)
n.text((1000, 1372), "drawn through the windows. half of it is guesswork.", 'hand', 34, BR, angle=-1)
G.save(b.compose(paper), 'm15_frag')
print('ok', [round(p.s, 2) for p in (PR1, PR2, PRB, PD1, PD2, PDB)])
