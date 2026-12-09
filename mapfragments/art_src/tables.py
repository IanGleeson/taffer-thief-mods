"""Surfaces to put a map scrap on: tables/desks/shelves in rooms matching a regex.
python tables.py N "<room regex>" -> x y ztop yaw room model"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floors as F, mbscan_lib as L
n = int(sys.argv[1]); rp = re.compile(sys.argv[2]); pat = re.compile(sys.argv[3] if len(sys.argv) > 3 else r'table|desk|counter|bench|shelf|cabinet|crate|barrel', re.I)
c, names, models, par, pos, scale = L.mission(n)
cells, rooms, rn, rpar, lookup = F.load(n)
for o, p in sorted(pos.items()):
    if o <= 0: continue
    ch = [names.get(o, '')] + L.chain(par, names, o)
    if not pat.search(' | '.join(ch[:3])): continue
    r = F.room_at(rooms, p[:3])
    rname = ' < '.join(([rn.get(r['oid'], '')] + L.chain(rpar, rn, r['oid']))[:2]) if r else '<none>'
    if not rp.search(rname): continue
    m = L.model_of(models, par, o)
    bb = L.model_bbox(m) if m else None
    sc = scale.get(o, (1, 1, 1))
    top = p[2] + (bb[1][2] * sc[2] if bb else 0)
    print('%5d %-22s x %7.1f y %7.1f top %6.2f yaw %5.0f  %-28s %s' % (o, (ch[0] or ch[1])[:22], p[0], p[1], top, p[3][2] * 360 / 65536, rname[:28], m))
