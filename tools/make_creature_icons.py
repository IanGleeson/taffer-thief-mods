"""Draw the HUD pictures for Grave Dust and Blessed Oil (in the style of the Invisibility eye).

usage: python mods-src/tools/make_creature_icons.py   (needs numpy + Pillow: run WITHOUT -I)
writes
  gravedust/intrface/TPgd_skull.png    128 x 128: a pale line-drawn skull with a soft dark edge
  blessedoil/intrface/TPbo_flask.png   128 x 128: a pale line-drawn flask, amber oil in it
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TOOLS = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(TOOLS)
SIZE, SS = 128, 4
N = SIZE * SS
PALE = (226, 232, 244, 255)


def finish(img, path):
    halo = img.split()[3].filter(ImageFilter.MaxFilter(SS * 2 + 1)).filter(ImageFilter.GaussianBlur(SS * 1.5))
    back = Image.new('RGBA', (N, N), (12, 12, 18, 0))
    back.putalpha(halo.point(lambda v: int(v * 0.75)))
    out = Image.alpha_composite(back, img).resize((SIZE, SIZE), Image.LANCZOS)
    path = os.path.join(SRC, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path, optimize=True)
    print('wrote', path)


def skull():
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = int(SS * 3.2)
    # the cranium (an arc open at the bottom), the cheeks narrowing to the jaw
    d.arc([N * 0.20, N * 0.10, N * 0.80, N * 0.66], 150, 30, fill=PALE, width=w)
    d.line([(N * 0.24, N * 0.53), (N * 0.33, N * 0.70), (N * 0.33, N * 0.84), (N * 0.67, N * 0.84),
            (N * 0.67, N * 0.70), (N * 0.76, N * 0.53)], fill=PALE, width=w, joint='curve')
    # eye sockets and nose
    for cx in (0.38, 0.62):
        r = N * 0.085
        d.ellipse([N * cx - r, N * 0.46 - r, N * cx + r, N * 0.46 + r], fill=PALE)
    d.polygon([(N * 0.50, N * 0.56), (N * 0.46, N * 0.64), (N * 0.54, N * 0.64)], fill=PALE)
    # teeth
    for x in (0.42, 0.50, 0.58):
        d.line([(N * x, N * 0.72), (N * x, N * 0.84)], fill=PALE, width=int(SS * 2.2))
    finish(img, os.path.join('gravedust', 'intrface', 'TPgd_skull.png'))


def flask():
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = int(SS * 3.2)
    # the oil: an amber pool in the lower half of the body
    oil = Image.new('L', (N, N), 0)
    od = ImageDraw.Draw(oil)
    od.ellipse([N * 0.24, N * 0.36, N * 0.76, N * 0.88], fill=255)
    od.rectangle([0, 0, N, N * 0.58], fill=0)
    amber = Image.new('RGBA', (N, N), (214, 150, 52, 255))
    amber.putalpha(oil.point(lambda v: int(v * 0.85)))
    img = Image.alpha_composite(img, amber)
    d = ImageDraw.Draw(img)
    d.arc([N * 0.24, N * 0.36, N * 0.76, N * 0.88], -62, 242, fill=PALE, width=w)          # the round body
    d.line([(N * 0.43, N * 0.39), (N * 0.43, N * 0.22)], fill=PALE, width=w)                # the neck
    d.line([(N * 0.57, N * 0.39), (N * 0.57, N * 0.22)], fill=PALE, width=w)
    d.rounded_rectangle([N * 0.39, N * 0.10, N * 0.61, N * 0.22], radius=SS * 3, outline=PALE, width=w)   # stopper
    finish(img, os.path.join('blessedoil', 'intrface', 'TPbo_flask.png'))


if __name__ == '__main__':
    skull()
    flask()
