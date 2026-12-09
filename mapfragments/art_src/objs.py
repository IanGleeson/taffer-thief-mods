import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floors as F, mbscan_lib as L
from collections import defaultdict
n = int(sys.argv[1]); pat = re.compile(sys.argv[2], re.I); roompat = re.compile(sys.argv[3]) if len(sys.argv) > 3 else None
c, names, models, par, pos, scale = L.mission(n)
cells, rooms, rn, rpar, lookup = F.load(n)
hits = defaultdict(list)
for o, p in pos.items():
    if o <= 0: continue
    ch = [names.get(o, '')] + L.chain(par, names, o)
    s = ' < '.join(x for x in ch[:4] if x)
    if not pat.search(s): continue
    r = F.room_at(rooms, p[:3])
    rname = ([rn.get(r['oid'], '')] + L.chain(rpar, rn, r['oid']))[:2] if r else ['?']
    if roompat and not roompat.search(' '.join(rname)): continue
    hits[(' / '.join(rname), ch[1] if len(ch) > 1 and not ch[0] else ch[0])].append((round(p[0]), round(p[1]), round(p[2])))
for k, v in sorted(hits.items()): print(k, len(v), v[:4])
