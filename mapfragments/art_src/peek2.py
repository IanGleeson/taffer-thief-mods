import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
from PIL import Image, ImageDraw
M = G.Mission(17)
ps = [p for p in M.fp if p['medium'] == 1 and not any(k in ' '.join(M.chain(p)) for k in ('OperaHouse', 'Caverns', 'OH'))]
P = G.Panel(ps, (0, 0, 1104, 720), pad=20)
im = Image.new('RGB', (1104, 720), (250, 246, 235)); d = ImageDraw.Draw(im)
for p in ps:
    col = (80, 170, 90) if p['out'] else (200, 80, 60)
    d.polygon([P.T(v) for v in p['verts']], fill=col)
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'peek.png')); print(len(ps), P.wb)
