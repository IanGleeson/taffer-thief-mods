"""Draw the HUD pictures for the game's own timed potions (Shop Goods), in the style of the
tools' icons (make_creature_icons.py: pale line drawings with a soft dark edge).

usage: python mods-src/tools/make_goods_icons.py   (needs numpy + Pillow: run WITHOUT -I)
writes
  shopgoods/intrface/TPsg_speed.png   128 x 128: a vial of green draught with speed lines
  shopgoods/intrface/TPsg_holy.png    128 x 128: a drop of holy water with a small hammer in it
"""
import os

from PIL import Image, ImageDraw

from make_creature_icons import N, SS, PALE, finish


def tinted(img, shape, colour, alpha=0.85):
    """Lay a colour into img through a mask drawn by shape(draw)."""
    mask = Image.new('L', (N, N), 0)
    shape(ImageDraw.Draw(mask))
    fill = Image.new('RGBA', (N, N), colour + (255,))
    fill.putalpha(mask.point(lambda v: int(v * alpha)))
    return Image.alpha_composite(img, fill)


def speed():
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    w = int(SS * 3.2)

    def draught(d):                                   # the lower part of the vial's body
        d.rounded_rectangle([N * 0.42, N * 0.40, N * 0.74, N * 0.88], radius=SS * 10, fill=255)
        d.rectangle([0, 0, N, N * 0.56], fill=0)
    img = tinted(img, draught, (96, 196, 92))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([N * 0.42, N * 0.36, N * 0.74, N * 0.88], radius=SS * 10, outline=PALE, width=w)   # body
    d.line([(N * 0.53, N * 0.36), (N * 0.53, N * 0.20)], fill=PALE, width=w)                                # neck
    d.line([(N * 0.63, N * 0.36), (N * 0.63, N * 0.20)], fill=PALE, width=w)
    d.rounded_rectangle([N * 0.49, N * 0.09, N * 0.67, N * 0.20], radius=SS * 3, outline=PALE, width=w)    # stopper
    for y, x0 in ((0.48, 0.10), (0.62, 0.04), (0.76, 0.12)):                                               # speed lines
        d.line([(N * x0, N * y), (N * 0.33, N * y)], fill=PALE, width=int(SS * 2.6))
    finish(img, os.path.join('shopgoods', 'intrface', 'TPsg_speed.png'))


def holy():
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    w = int(SS * 3.2)
    top, cx, r, cy = 0.08, 0.50, 0.27, 0.62           # a drop: a point at the top, round below

    def drop(d):
        d.ellipse([N * (cx - r), N * (cy - r), N * (cx + r), N * (cy + r)], fill=255)
        d.polygon([(N * cx, N * top), (N * (cx - r * 0.93), N * (cy - r * 0.35)), (N * (cx + r * 0.93), N * (cy - r * 0.35))], fill=255)
    img = tinted(img, drop, (88, 140, 222), alpha=0.75)
    d = ImageDraw.Draw(img)
    d.arc([N * (cx - r), N * (cy - r), N * (cx + r), N * (cy + r)], -20, 200, fill=PALE, width=w)
    d.line([(N * cx, N * top), (N * (cx - r * 0.94), N * (cy - r * 0.33))], fill=PALE, width=w)
    d.line([(N * cx, N * top), (N * (cx + r * 0.94), N * (cy - r * 0.33))], fill=PALE, width=w)
    # a small Hammer in the water: the haft and the head
    d.line([(N * cx, N * 0.52), (N * cx, N * 0.80)], fill=PALE, width=int(SS * 2.6))
    d.rounded_rectangle([N * (cx - 0.11), N * 0.47, N * (cx + 0.11), N * 0.56], radius=SS * 2, fill=PALE)
    finish(img, os.path.join('shopgoods', 'intrface', 'TPsg_holy.png'))


if __name__ == '__main__':
    speed()
    holy()
