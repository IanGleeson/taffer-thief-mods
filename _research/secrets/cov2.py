import struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rooms as R, mbscan_lib as L
from collections import Counter, defaultdict
for n in [1,2,3,4,5,6,7,9,10,11,12,13,14,15,16,17]:
    c, names, par, lookup = R.automap_of(n)
    rooms, _, _ = R.parse_rooms(c['ROOM_DB'])
    unc=defaultdict(float); tot=0; pages=Counter()
    for r in rooms:
        lo,hi=r['lo'],r['hi']
        a=(hi[0]-lo[0])*(hi[1]-lo[1])*(hi[2]-lo[2]) if None not in lo+hi else 0
        tot+=a; m=lookup(r['oid'])
        if m: pages[m[0]]+=a
        else: unc[names.get(r['oid']) or '?']+=a
    u=sum(unc.values())
    print('miss%-2d uncovered %4.1f%% of room volume; pages %s; top: %s'%(n,100*u/tot, sorted(pages), [(k,round(100*v/tot,1)) for k,v in sorted(unc.items(),key=lambda x:-x[1])[:6]]))
