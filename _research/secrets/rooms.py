"""Parse ROOM_DB + Automap: which rooms (boxes) the vanilla map covers."""
import sys, struct
import os as _os; MODS = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../..')).replace('\\', '/') + '/'  # this checkout's mods-src
sys.path.insert(0, MODS + r'musicbox/art_src/tools')
import mbscan_lib as L


def parse_rooms(d):
    p = 24
    _, n = struct.unpack_from('<2I', d, p); p += 8
    rooms = []
    for _ in range(n):
        oid, rid = struct.unpack_from('<ih', d, p); p += 6
        cen = struct.unpack_from('<3f', d, p); p += 12
        planes = [struct.unpack_from('<4f', d, p + 16 * i) for i in range(6)]; p += 96
        np_ = struct.unpack_from('<i', d, p)[0]; p += 4
        portals = []
        for _ in range(np_):
            pid, idx = struct.unpack_from('<2i', d, p); p += 8
            p += 16
            ne = struct.unpack_from('<i', d, p)[0]; p += 4 + 16 * ne
            far, near = struct.unpack_from('<2i', d, p); p += 8
            pc = struct.unpack_from('<3f', d, p); p += 12
            p += 4
            portals.append((far, pc))
        p += 4 * np_ * np_
        nl = struct.unpack_from('<i', d, p)[0]; p += 4
        for _ in range(nl):
            k = struct.unpack_from('<i', d, p)[0]; p += 4 + 4 * k
        # box from axis-aligned planes (rooms may be rotated; fall back to center)
        lo = [None] * 3; hi = [None] * 3
        for nx, ny, nz, dd in planes:
            nv = (nx, ny, nz)
            ax = max(range(3), key=lambda i: abs(nv[i]))
            if abs(nv[ax]) > 0.999:
                if nv[ax] > 0: hi[ax] = -dd / nv[ax]
                else: lo[ax] = -dd / nv[ax]
        rooms.append(dict(oid=oid, rid=rid, cen=cen, lo=lo, hi=hi, planes=planes, portals=portals))
    return rooms, p, len(d)


def chunks_full(data):
    inv = struct.unpack_from('<I', data, 0)[0]; n = struct.unpack_from('<I', data, inv)[0]; out = {}
    for i in range(n):
        name, off, size = struct.unpack_from('<12sII', data, inv + 4 + i * 20)
        out[name.split(b'\0')[0].decode('latin1')] = data[off:off + size + 24]
    return out


def automap_of(n):
    c, names, models, par, pos, scale = L.mission(n)
    c = dict(c); c['ROOM_DB'] = chunks_full(L.MISKPF.read('miss%d.mis' % n))['ROOM_DB']
    am = {k: struct.unpack_from('<2i', v) for k, v in L.recs(c['P$Automap']).items() if len(v) >= 8} if 'P$Automap' in c else {}
    def lookup(o):
        seen = set()
        while o not in am and o in par and o not in seen:
            seen.add(o); o = par[o]
        return am.get(o)
    return c, names, par, lookup


if __name__ == '__main__':
    for n in [int(a) for a in sys.argv[1:]] or [2]:
        c, names, par, lookup = automap_of(n)
        rooms, end, size = parse_rooms(c['ROOM_DB'])
        cov = [r for r in rooms if lookup(r['oid'])]
        unc = [r for r in rooms if not lookup(r['oid'])]
        vol = lambda r: (all(v is not None for v in r['lo'] + r['hi']) and
                         (r['hi'][0] - r['lo'][0]) * (r['hi'][1] - r['lo'][1]) * (r['hi'][2] - r['lo'][2])) or 0
        print('miss%d rooms %d parsed-to %d/%d  covered %d (vol %.0f)  uncovered %d (vol %.0f)' % (
            n, len(rooms), end, size, len(cov), sum(map(vol, cov)), len(unc), sum(map(vol, unc))))
        from collections import Counter
        cnt = Counter((names.get(r['oid']) or '?', tuple((L.chain(par, names, r['oid']) or ['?'])[:2])) for r in unc)
        for k, v in cnt.most_common(25): print('   ', v, k)
