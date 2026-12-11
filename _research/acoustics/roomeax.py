import sys, zipfile, struct, re, collections
sys.path.insert(0, sys.argv[1])
from gamesys import chunks
PRE = "GENERIC PADDEDCELL ROOM BATHROOM LIVINGROOM STONEROOM AUDITORIUM CONCERTHALL CAVE ARENA HANGAR CARPETHALL HALLWAY STONECORR ALLEY FOREST CITY MOUNTAINS QUARRY PLAIN PARKINGLOT SEWERPIPE UNDERWATER DRUGGED DIZZY PSYCHOTIC".split()
for kpf in sys.argv[2:]:
    z = zipfile.ZipFile(kpf)
    for n in sorted(x for x in z.namelist() if re.search(r'miss\d+\.mis$', x, re.I)):
        C = chunks(z.read(n))
        e = C.get('ROOM_EAX'); r = C.get('ROOM_DB')
        nrooms = None
        if r: nrooms = struct.unpack_from('<I', r, 4)[0] if len(r) > 8 else None
        if not e: print(kpf, n, 'no ROOM_EAX', [k for k in C if 'ROOM' in k or 'EAX' in k or 'ACOU' in k.upper()]); continue
        cnt = struct.unpack_from('<i', e, 0)[0]
        vals = struct.unpack_from('<%di' % cnt, e, 4) if len(e) >= 4 + 4 * cnt else ()
        c = collections.Counter(vals)
        print(f"{kpf.split('/')[-1]:12} {n:22} rooms={cnt:4} len={len(e)} " + ", ".join(f"{(PRE[k] if 0<=k<len(PRE) else k)}:{v}" for k, v in c.most_common(8)))
