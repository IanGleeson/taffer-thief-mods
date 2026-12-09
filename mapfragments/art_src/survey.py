"""Per-mission survey sheet: floor plan (blue = in a mapped room, red = unmapped room, darker = lower)
next to the vanilla map pages.  python survey.py N [N...] -> missN/survey.png"""
import sys, os, re, io, zipfile
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floors as F, overlay as O, fit as FT

HERE = os.path.dirname(os.path.abspath(__file__))


def pages(n):
    out = []
    for p in range(0, 10):
        try:
            im = O.page_image(n, p)
        except Exception:
            im = None
        if im is not None: out.append((p, im))
    return out


def plan(n, size=900):
    fp = [p for p in F.floor_polys(n) if p['medium'] == 1]
    xs = [v[0] for p in fp for v in p['verts']]; ys = [v[1] for p in fp for v in p['verts']]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    s = size / max(x1 - x0, y1 - y0)
    W, H = int((y1 - y0) * s) + 4, int((x1 - x0) * s) + 4
    im = Image.new('RGB', (W, H), (250, 246, 235)); dr = ImageDraw.Draw(im)
    zs = [p['z'] for p in fp]; za, zb = np.percentile(zs, 2), np.percentile(zs, 98)
    for p in sorted(fp, key=lambda p: p['z']):
        t = min(1, max(0, (p['z'] - za) / max(1, zb - za))); k = 0.45 + 0.55 * t
        col = (int(70 * k), int(140 * k), int(230 * k)) if p['automap'] else (int(235 * k), int(60 * k), int(50 * k))
        if p['out']: col = tuple(min(255, int(c * 0.75 + 60)) for c in col)
        dr.polygon([((v[1] - y0) * s, (v[0] - x0) * s) for v in p['verts']], fill=col)
    return im


for n in [int(a) for a in sys.argv[1:]]:
    pl = plan(n)
    pg = pages(n)
    tw = 560
    th = [int(tw * im.size[1] / im.size[0]) for _, im in pg]
    cols = 2 if len(pg) > 3 else 1
    rows = (len(pg) + cols - 1) // cols
    PW = cols * (tw + 8)
    PH = max(pl.size[1], sum(th[i] + 8 for i in range(0, len(pg), cols)) if pg else 0)
    sheet = Image.new('RGB', (pl.size[0] + 12 + PW, PH), (40, 40, 40))
    sheet.paste(pl, (0, 0))
    y = 0
    for i, (p, im) in enumerate(pg):
        c, r = i % cols, i // cols
        if c == 0 and i: y += th[i - cols] + 8
        sheet.paste(im.resize((tw, th[i])), (pl.size[0] + 12 + c * (tw + 8), y))
        ImageDraw.Draw(sheet).text((pl.size[0] + 16 + c * (tw + 8), y + 4), 'page %d' % p, fill=(255, 0, 255))
    sheet.save(os.path.join(HERE, 'miss%d' % n, 'survey.png'))
    print(n, 'pages', [p for p, _ in pg], sheet.size)
