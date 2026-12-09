import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floors as F, mbscan_lib as L, fit as FT
from collections import defaultdict
n = int(sys.argv[1])
cells, rooms, names, par, lookup = F.load(n)
fp = F.floor_polys(n)
g = defaultdict(list)
for p in fp:
    key = ' < '.join(([names.get(p['room'], str(p['room']))] + L.chain(par, names, p['room']))[:3]) if p['room'] is not None else '<none>'
    g[key].append(p)
for k, ps in sorted(g.items(), key=lambda x: -sum(abs(FT.area(p['verts'])) for p in x[1])):
    xs=[v[0] for p in ps for v in p['verts']]; ys=[v[1] for p in ps for v in p['verts']]
    zs=[p['z'] for p in ps]; a=sum(abs(FT.area(p['verts'])) for p in ps)
    print('%6.0f %-58s x[%4d,%4d] y[%4d,%4d] z[%4d,%4d] out %d%%' % (a, k[:58], min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), 100*sum(p['out'] for p in ps)//len(ps)))
