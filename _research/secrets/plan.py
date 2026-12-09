"""Top-down room plan per mission: rooms tagged to a map page (colour per page) vs untagged (red).
python plan.py N [zmin zmax]  ->  missN/plan.png (+ prints world bounds and scale)"""
import sys, os, struct, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rooms as R

PAGE_COL = {0: (90, 90, 200), 1: (70, 140, 230), 2: (60, 190, 120), 3: (200, 170, 60), 4: (170, 90, 200),
            5: (60, 190, 190), 6: (230, 120, 60), 7: (140, 140, 140)}
UNC = (230, 40, 40)


def png(path, w, h, px):
    rows = b''.join(b'\0' + bytes(px[y * w * 3:(y + 1) * w * 3]) for y in range(h))
    def ck(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ck(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                           + ck(b'IDAT', zlib.compress(rows, 6)) + ck(b'IEND', b''))


def main(n, zmin=-1e9, zmax=1e9, size=1200, outname='plan.png', big=2000):
    c, names, par, lookup = R.automap_of(n)
    rooms, _, _ = R.parse_rooms(c['ROOM_DB'])
    rs = [r for r in rooms if None not in r['lo'] + r['hi'] and r['hi'][2] > zmin and r['lo'][2] < zmax]
    # skip huge sky/outdoor boxes that hide everything (area > big)
    rs = [r for r in rs if (r['hi'][0] - r['lo'][0]) * (r['hi'][1] - r['lo'][1]) < big * 50] if rs else rs
    x0 = min(r['lo'][0] for r in rs); x1 = max(r['hi'][0] for r in rs)
    y0 = min(r['lo'][1] for r in rs); y1 = max(r['hi'][1] for r in rs)
    s = size / max(x1 - x0, y1 - y0)
    W, H = int((y1 - y0) * s) + 1, int((x1 - x0) * s) + 1     # screen x = world y, screen y = -world x (north up guess)
    px = bytearray([245, 240, 225] * W * H)
    def rect(r, col, fill):
        sx0 = int((r['lo'][1] - y0) * s); sx1 = int((r['hi'][1] - y0) * s)
        sy0 = int((x1 - r['hi'][0]) * s); sy1 = int((x1 - r['lo'][0]) * s)
        for y in range(max(0, sy0), min(H, sy1 + 1)):
            for x in range(max(0, sx0), min(W, sx1 + 1)):
                edge = y in (sy0, sy1) or x in (sx0, sx1)
                if fill or edge:
                    i = (y * W + x) * 3
                    if edge: px[i:i + 3] = bytes(v // 2 for v in col)
                    else: px[i:i + 3] = bytes((a + b) // 2 for a, b in zip(px[i:i + 3], col))
    rs.sort(key=lambda r: -((r['hi'][0] - r['lo'][0]) * (r['hi'][1] - r['lo'][1])))
    for r in rs:
        m = lookup(r['oid'])
        if m: rect(r, PAGE_COL.get(m[0] % 8), True)
    for r in rs:
        if not lookup(r['oid']): rect(r, UNC, True)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'miss%d' % n, outname)
    png(out, W, H, px)
    print(out, W, H, 'x', round(x0), round(x1), 'y', round(y0), round(y1), 'z', round(min(r['lo'][2] for r in rs)), round(max(r['hi'][2] for r in rs)))


if __name__ == '__main__':
    a = sys.argv[1:]
    main(int(a[0]), *(float(v) for v in a[1:3]))
