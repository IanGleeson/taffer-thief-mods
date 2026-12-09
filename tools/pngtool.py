"""Tiny RGBA PNG toolkit (stdlib only): load, save, resize (area filter), alpha scale."""
import struct
import zlib


def load(path):
    d = open(path, 'rb').read()
    w, h, bd, ct = struct.unpack('>IIBB', d[16:26])
    if bd != 8 or ct not in (2, 6):
        raise ValueError('%s: only 8-bit RGB/RGBA supported' % path)
    bpp = 4 if ct == 6 else 3
    idat = b''
    i = 8
    while i < len(d):
        n, t = struct.unpack('>I4s', d[i:i + 8])
        if t == b'IDAT':
            idat += d[i + 8:i + 8 + n]
        i += 12 + n
    raw = zlib.decompress(idat)
    stride = w * bpp
    prev = bytearray(stride)
    px = []
    o = 0
    for _ in range(h):
        f = raw[o]
        line = bytearray(raw[o + 1:o + 1 + stride])
        o += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev = line
        if bpp == 3:
            row = bytearray()
            for x in range(w):
                row += line[x * 3:x * 3 + 3] + b'\xff'
            px.append(row)
        else:
            px.append(line)
    return w, h, px


def save(path, w, h, px):
    raw = b''.join(b'\x00' + bytes(r) for r in px)

    def chunk(t, data):
        return struct.pack('>I', len(data)) + t + data + struct.pack('>I', zlib.crc32(t + data) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
                           + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def resize(w, h, px, nw, nh):
    """Area-average downscale with premultiplied alpha (no dark fringes)."""
    out = []
    sx, sy = w / nw, h / nh
    for ny in range(nh):
        y0, y1 = ny * sy, (ny + 1) * sy
        row = bytearray()
        for nx in range(nw):
            x0, x1 = nx * sx, (nx + 1) * sx
            r = g = b = a = wt = 0.0
            yy = int(y0)
            while yy < y1 and yy < h:
                fy = min(yy + 1, y1) - max(yy, y0)
                xx = int(x0)
                line = px[yy]
                while xx < x1 and xx < w:
                    fx = min(xx + 1, x1) - max(xx, x0)
                    k = fx * fy
                    pa = line[xx * 4 + 3] / 255.0
                    r += line[xx * 4] * pa * k
                    g += line[xx * 4 + 1] * pa * k
                    b += line[xx * 4 + 2] * pa * k
                    a += pa * k
                    wt += k
                    xx += 1
                yy += 1
            if a > 1e-6:
                row += bytes((min(255, int(r / a + 0.5)), min(255, int(g / a + 0.5)),
                              min(255, int(b / a + 0.5)), min(255, int(a / wt * 255 + 0.5))))
            else:
                row += b'\x00\x00\x00\x00'
        out.append(row)
    return out


def scale_alpha(px, f):
    for row in px:
        for i in range(3, len(row), 4):
            row[i] = int(row[i] * f)
    return px
