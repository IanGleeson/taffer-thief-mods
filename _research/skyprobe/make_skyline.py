# Placeholder rooftop silhouette for the Distant Art probe: 1024x256 RGBA, tiles left-right.
import zlib, struct, random, sys
W, H = 1024, 256
random.seed(7)
px = [[(0, 0, 0, 0)] * W for _ in range(H)]
body = (34, 38, 52, 255)
def fill(x0, x1, top):
    for x in range(x0, x1):
        xx = x % W
        for y in range(max(0, int(top(x))), H):
            px[y][xx] = body
x = 0
while x < W:
    w = random.randint(30, 90)
    h = random.randint(60, 150)
    base = H - h
    kind = random.random()
    if kind < 0.45:   # pitched roof
        peak = random.randint(15, 40)
        fill(x, x + w, lambda X, x=x, w=w, base=base, peak=peak: base - peak * (1 - abs((X - x) - w / 2) / (w / 2)))
    elif kind < 0.55 and h > 110:  # spire
        fill(x, x + w, lambda X: base)
        cx = x + w // 2
        fill(cx - 4, cx + 4, lambda X, cx=cx: base - 70 + abs(X - cx) * 6)
    else:             # flat roof
        fill(x, x + w, lambda X, base=base: base)
    if random.random() < 0.6:  # chimney
        cx = x + random.randint(5, max(6, w - 12))
        fill(cx, cx + 7, lambda X, base=base: base - random.randint(14, 22) if False else base - 18)
    # a few lit windows
    for _ in range(random.randint(0, 4)):
        wx = x + random.randint(4, max(5, w - 8)); wy = random.randint(base + 10, H - 12)
        for yy in range(wy, wy + 6):
            for xx in range(wx, wx + 4):
                if px[yy][xx % W][3]: px[yy][xx % W] = (200, 150, 70, 255)
    x += w + random.randint(-6, 4)
raw = b''.join(b'\0' + b''.join(struct.pack('4B', *p) for p in row) for row in px)
def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
open(sys.argv[1], 'wb').write(png)
