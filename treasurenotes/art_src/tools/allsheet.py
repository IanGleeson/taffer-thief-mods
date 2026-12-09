import sys, os
sys.path.insert(0, '.')
import design as D
from PIL import Image, ImageDraw
ids = [n['id'] for n in D.NOTES]
for part in range(3):
    chunk = ids[part * 12:(part + 1) * 12]
    s = Image.new('RGB', (4 * 480, 3 * 360))
    for i, k in enumerate(chunk):
        im = Image.open('out/notes/%s.png' % k).convert('RGB').resize((480, 360)); ImageDraw.Draw(im).text((6, 6), k, fill=(255, 0, 0))
        s.paste(im, ((i % 4) * 480, (i // 4) * 360))
    s.save('out/all_%d.png' % part)
