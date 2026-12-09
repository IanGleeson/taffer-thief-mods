"""modimage.png for Climbing Routes: in-game shot of a rope hanging from one of the new beams (Bafford's start street)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'weaponwheel', 'art_src', '_work', 'Podkova-Regular.ttf')
W, H = 556, 384
shot = Image.open(sys.argv[1]).convert('RGB')
x0, y0, x1 = 640, 300, 1920
y1 = y0 + int((x1 - x0) * H / W)
im = shot.crop((x0, y0, x1, y1)).resize((W, H), Image.LANCZOS)
a = np.asarray(im, np.float32) / 255.0
a = a ** 0.62                                                          # lift the night a little
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H * 0.4) / (H * 0.75)) ** 2)
a *= np.clip(1.25 - r, 0.35, 1.0)[..., None]
grad = np.clip((yy - H * 0.62) / (H * 0.38), 0, 1)[..., None]           # darker band for the title
a *= 1 - 0.55 * grad
im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8), 'RGB')
d = ImageDraw.Draw(im)
f1 = ImageFont.truetype(FONT, 40); f2 = ImageFont.truetype(FONT, 17)
def centred(text, font, y, fill):
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2 + 2, y + 2), text, font=font, fill=(0, 0, 0))
    d.text(((W - w) / 2, y), text, font=font, fill=fill)
centred('Climbing Routes', f1, H - 86, (236, 226, 204))
centred('new ways up, with loot at the top', f2, H - 38, (200, 190, 170))
im.save(os.path.join(HERE, 'modimage.png')); print('saved', im.size)
