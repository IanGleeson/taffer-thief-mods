"""Top-down render of real floor polygons (WREXT) - blue = in a room the vanilla map covers,
red = uncovered; brightness = height. python floors.py N [zmin zmax] [px_per_ft] [out]"""
import sys, os, struct, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rooms as R, mbscan_lib as L, wr

_cache = {}


def load(n):
    if n in _cache: return _cache[n]
    c, names, par, lookup = R.automap_of(n)
    full = R.chunks_full(L.MISKPF.read('miss%d.mis' % n))
    cells, _, _ = wr.parse(full['WREXT'])
    # outdoors: a cell sees sky (tex 249) or opens upward through a ceiling portal into an outdoor cell
    for cl in cells: cl['out'] = cl['sky']
    changed = True
    while changed:
        changed = False
        for cl in cells:
            if cl['out']: continue
            for pp in cl['polys']:
                if pp['portal'] and pp['plane'] and pp['plane'][2] < -0.7 and pp['dest'] < len(cells) and cells[pp['dest']]['out']:
                    cl['out'] = True; changed = True; break
    rooms, _, _ = R.parse_rooms(c['ROOM_DB'])
    _cache[n] = (cells, rooms, names, par, lookup)
    return _cache[n]


def room_at(rooms, pt):
    for r in rooms:
        if all(nx * pt[0] + ny * pt[1] + nz * pt[2] + dd <= 0.01 for nx, ny, nz, dd in r['planes']):
            return r
    return None


def floor_polys(n, zmin=-1e9, zmax=1e9):
    cells, rooms, names, par, lookup = load(n)
    out = []
    for c in cells:
        ctop = max(v[2] for pp in c['polys'] for v in pp['verts'])
        for p in c['polys']:
            if p['portal'] or not p['plane'] or p['plane'][2] < 0.7: continue
            vs = p['verts']
            z = sum(v[2] for v in vs) / len(vs)
            if not (zmin <= z <= zmax): continue
            cen = (sum(v[0] for v in vs) / len(vs), sum(v[1] for v in vs) / len(vs), z + 1.0)
            r = room_at(rooms, cen)
            m = lookup(r['oid']) if r else None
            out.append(dict(verts=vs, z=z, medium=c['medium'], room=r['oid'] if r else None, automap=m, sky=c['sky'], out=c['out'], ctop=ctop))
    return out


def fill(px, W, H, pts, col):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            if (y0 <= y + 0.5 < y1) or (y1 <= y + 0.5 < y0):
                xs.append(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(max(0, int(round(a))), min(W, int(round(b)) + 1)):
                i = (y * W + x) * 3; px[i:i + 3] = col


def png(path, W, H, px):
    rows = b''.join(b'\0' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    def ck(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ck(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
                           + ck(b'IDAT', zlib.compress(rows, 6)) + ck(b'IEND', b''))


def render(n, zmin=-1e9, zmax=1e9, s=2.0, out=None, polys=None):
    fp = polys if polys is not None else floor_polys(n, zmin, zmax)
    xs = [v[0] for p in fp for v in p['verts']]; ys = [v[1] for p in fp for v in p['verts']]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    zs = [p['z'] for p in fp]; za, zb = min(zs), max(zs)
    W, H = int((y1 - y0) * s) + 2, int((x1 - x0) * s) + 2
    px = bytearray([250, 246, 235] * W * H)
    for p in sorted(fp, key=lambda p: p['z']):
        t = (p['z'] - za) / max(1e-6, zb - za)
        k = 0.45 + 0.55 * t
        if p['medium'] == 2: col = (60, 120, 200)
        elif p['automap']: col = (int(80 * k), int(150 * k), int(230 * k))
        else: col = (int(235 * k), int(70 * k), int(60 * k))
        # screen: x = world y, y = (x1 - world x)   (same orientation as plan.py)
        fill(px, W, H, [((v[1] - y0) * s, (x1 - v[0]) * s) for v in p['verts']], bytes(col))
    out = out or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'miss%d' % n, 'floors.png')
    png(out, W, H, px)
    print(out, W, H, 'world x', round(x0), round(x1), 'y', round(y0), round(y1), 'z', round(za), round(zb), 'polys', len(fp))
    return (x0, x1, y0, y1, s)


if __name__ == '__main__':
    a = sys.argv[1:]
    n = int(a[0])
    zmin = float(a[1]) if len(a) > 1 else -1e9
    zmax = float(a[2]) if len(a) > 2 else 1e9
    s = float(a[3]) if len(a) > 3 else 2.0
    render(n, zmin, zmax, s, a[4] if len(a) > 4 else None)
