"""Quick look: floors of an area coloured by height. python peek.py N "<room regex>" [zmin zmax]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G, numpy as np
from PIL import Image, ImageDraw
from collections import Counter
n = int(sys.argv[1]); rx = sys.argv[2]
z = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else None
M = G.Mission(n)
ps = M.select(rooms=rx, z=z, medium=None)
P = G.Panel(ps, (0, 0, 1104, 720), pad=20)
im = Image.new('RGB', (1104, 720), (250, 246, 235)); d = ImageDraw.Draw(im)
zs = [p['z'] for p in ps]; za, zb = min(zs), max(zs)
for p in sorted(ps, key=lambda p: p['z']):
    t = (p['z'] - za) / max(1, zb - za)
    col = (int(40 + 200 * t), int(60 + 120 * (1 - abs(t - .5) * 2)), int(220 - 180 * t)) if p['medium'] == 1 else (60, 160, 230)
    d.polygon([P.T(v) for v in p['verts']], fill=col)
hist = Counter(int(p['z'] // 5) * 5 for p in ps)
print('z bands', sorted(hist.items())); print('scale', P.s)
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'peek.png'))
