"""Where does an area connect to the rest? python links.py N <room regex>"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floors as F, mbscan_lib as L
from collections import defaultdict
n = int(sys.argv[1]); pat = re.compile(sys.argv[2])
cells, rooms, names, par, lookup = F.load(n)
def rname(pt):
    r = F.room_at(rooms, pt)
    return ' < '.join(([names.get(r['oid'], '')] + L.chain(par, names, r['oid']))[:2]) if r else '<none>'
inside = [i for i, c in enumerate(cells) if pat.search(rname(c['center']))]
S = set(inside)
out = defaultdict(list)
for i in inside:
    for p in cells[i]['polys']:
        if p['portal'] and p['dest'] < len(cells) and p['dest'] not in S:
            vs = p['verts']; c = tuple(round(sum(v[k] for v in vs) / len(vs)) for k in range(3))
            out[rname(cells[p['dest']]['center'])].append(c)
for k, v in out.items():
    print(k, len(v), sorted(set(v))[:6])
