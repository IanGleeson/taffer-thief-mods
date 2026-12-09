import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floors as F, mbscan_lib as L
from PIL import Image, ImageDraw
cells, rooms, names, par, lookup = F.load(7)
fp = F.floor_polys(7)
def iscath(p):
    if p['room'] is None: return False
    return 'CathedralArea' in [names.get(p['room'], '')] + L.chain(par, names, p['room'])
cp = [p for p in fp if iscath(p)]
xs = [v[0] for p in cp for v in p['verts']]; ys = [v[1] for p in cp for v in p['verts']]
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
s = 3.0
bands = [('crypt', -45, -9), ('main', -8.5, 6.5), ('gallery', 7, 30), ('upper', 30, 60)]
W, H = int((y1 - y0) * s) + 4, int((x1 - x0) * s) + 4
out = Image.new('RGB', (W * 2 + 10, H * 2 + 10), (255, 255, 255))
for i, (nm, za, zb) in enumerate(bands):
    im = Image.new('RGB', (W, H), (250, 246, 235)); dr = ImageDraw.Draw(im)
    for p in sorted(cp, key=lambda p: p['z']):
        if not (za <= p['z'] <= zb): continue
        t = (p['z'] - za) / (zb - za); k = 0.4 + 0.6 * t
        dr.polygon([((v[1] - y0) * s, (v[0] - x0) * s) for v in p['verts']], fill=(int(200 * k), int(80 * k), int(60 * k)) if p['medium'] == 1 else (60, 120, 200))
    dr.text((5, 5), nm, fill=(0, 0, 0))
    out.paste(im, ((i % 2) * (W + 10), (i // 2) * (H + 10)))
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'miss7', 'cath_bands.png'))
print(W, H, x0, x1, y0, y1)
