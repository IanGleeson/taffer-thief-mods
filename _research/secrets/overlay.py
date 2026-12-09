"""Overlay floor polygons on a vanilla map page (classic PCX 552x360 scaled to the DDS 2208x1440).
Axis-aligned fit u = a*y + b, v = c*x + d from tagged regions (orientation as Bafford: right=+y, down=+x).
python overlay.py N PAGE [a b c d]   (manual params override the fit)"""
import sys, os, re, zipfile, struct, io
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floors as F, fit as FT

GAME = r'D:/SteamLibrary/steamapps/common/Thief The Dark Project Remastered/'
EE = zipfile.ZipFile(GAME + 'mods/thiefee.kpf')


def page_image(n, page):
    for nm in EE.namelist():
        if re.match(r'intrface/miss%d/english/page%03d\.dds$' % (n, page), nm, re.I):
            return Image.open(io.BytesIO(EE.read(nm))).convert('RGB')
    for nm in FT.KPF.namelist():
        if re.match(r'intrface/miss%d/(english/)?page%03d\.pcx$' % (n, page), nm, re.I):
            return Image.open(io.BytesIO(FT.KPF.read(nm))).convert('RGB').resize((2208, 1440))


def axis_fit(n, page):
    fp = F.floor_polys(n)
    rs = FT.rects(n, page)
    U, V = [], []
    for loc, (l, t, r, b) in enumerate(rs):
        ps = [p for p in fp if p['automap'] == (page, loc)]
        if not ps or r <= l: continue
        wx = np.mean([v[0] for p in ps for v in p['verts']]); wy = np.mean([v[1] for p in ps for v in p['verts']])
        U.append((wy, (l + r) / 2)); V.append((wx, (t + b) / 2))
    a, b = np.polyfit([u[0] for u in U], [u[1] for u in U], 1)
    c, d = np.polyfit([v[0] for v in V], [v[1] for v in V], 1)
    return a, b, c, d


def main(n, page, params=None, out=None, polys=None):
    a, b, c, d = params or axis_fit(n, page)
    print('u = %.3f*y + %.1f   v = %.3f*x + %.1f  (552x360 page px)' % (a, b, c, d))
    im = page_image(n, page)
    k = im.size[0] / 552.0
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    for p in (polys if polys is not None else F.floor_polys(n)):
        pts = [((a * v[1] + b) * k, (c * v[0] + d) * k) for v in p['verts']]
        col = (40, 90, 255, 110) if p['automap'] else (255, 30, 30, 110)
        if p['medium'] == 2: col = (0, 200, 255, 90)
        dr.polygon(pts, fill=col)
    im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    out = out or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'miss%d' % n, 'overlay_p%d.png' % page)
    im.resize((im.size[0] // 2, im.size[1] // 2)).save(out)
    print(out)


if __name__ == '__main__':
    a = sys.argv[1:]
    main(int(a[0]), int(a[1]), tuple(float(x) for x in a[2:6]) if len(a) >= 6 else None)
