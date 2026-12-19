"""q.py MISSION PATTERN [ROOMPAT] - list objects whose name/ancestor chain matches PATTERN: id, chain, pos, heading, room."""
import sys, os, re
import os as _os; MODS = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..')).replace('\\', '/') + '/'  # this checkout's mods-src
A = MODS + r'mapfragments/art_src'
sys.path.insert(0, A)
import floors as F, mbscan_lib as L
n = int(sys.argv[1]); pat = re.compile(sys.argv[2], re.I); rp = re.compile(sys.argv[3], re.I) if len(sys.argv) > 3 else None
c, names, models, par, pos, scale = L.mission(n)
cells, rooms, rn, rpar, lookup = F.load(n)
for o, p in sorted(pos.items()):
    if o <= 0: continue
    ch = [names.get(o, '')] + L.chain(par, names, o)
    s = ' < '.join(x for x in ch[:5] if x)
    if not pat.search(s): continue
    r = F.room_at(rooms, p[:3])
    rname = ' / '.join(([rn.get(r['oid'], '')] + L.chain(rpar, rn, r['oid']))[:2]) if r else '?'
    if rp and not rp.search(rname): continue
    print(o, s[:70], tuple(round(v, 1) for v in p[:3]), rname)
