"""The GitHub page's banner: docs/banner.png (1280 x 420), the same size and lettering as the co-op repository's
(mods-src/_coop/make_banner.py).

A thief's table by candlelight: the Map Fragment page of Ramirez's mansion (mapfragments/art_src/out/m5_frag.png)
lies on dark wood, with some of the new tools on it (the renders behind Weapon Wheel+'s pictures,
weaponwheel/art_src/items/*_still.png). A Votive Candle lights the table from the
right; the name goes on the dark side to the left in the game's menu headline font, Carleton Headline (read from the
game's base.kpf, not copied here), as the Mods-menu pictures (make_mod_images.py).

Run: python mods-src/tools/make_banner.py  (needs Pillow and numpy, so not under -I)
"""
import io
import os
import zipfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.dirname(SRC)
ITEMS = os.path.join(SRC, 'weaponwheel', 'art_src', 'items')
PAGE = os.path.join(SRC, 'mapfragments', 'art_src', 'out', 'm5_frag.png')
OUT = os.path.join(SRC, 'docs', 'banner.png')
W, H = 1280, 420
TITLE, LINE = "Taffer's Mods", 'for Thief: The Dark Project Remastered'
CANDLE = (1150, 150)      # where the light comes from (the candle's flame)


def wood():
    """Dark planks running across the picture, with grain."""
    rng = np.random.default_rng(7)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    grain = np.asarray(Image.fromarray((rng.random((H // 3, W // 40)) * 255).astype(np.uint8))
                       .resize((W, H), Image.BICUBIC), np.float32) / 255
    streak = 0.5 + 0.5 * np.sin(yy * 0.9 + 6 * grain + np.sin(xx * 0.004) * 3)
    v = 0.75 + 0.15 * grain + 0.10 * streak
    plank = 105
    seam = np.abs(((yy + 40) % plank) - plank / 2) > plank / 2 - 2      # the gaps between planks
    v = np.where(seam, v * 0.35, v)
    img = np.dstack([62 * v, 42 * v, 28 * v])
    return img


def item(key, size, angle=0):
    im = Image.open(os.path.join(ITEMS, key + '_still.png')).convert('RGBA')
    im = im.crop(im.getbbox())
    if angle:
        im = im.rotate(angle, Image.BICUBIC, expand=True)
        im = im.crop(im.getbbox())
    s = size / max(im.size)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def lay(bg, im, cx, cy, lift=8, blur=6, dark=0.75):
    """Put a picture on the table with its shadow cast away from the candle."""
    pad = 40
    big = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.alpha_composite(im, (pad, pad))
    x, y = int(cx - big.width / 2), int(cy - big.height / 2)
    dx, dy = cx - CANDLE[0], cy - CANDLE[1]
    n = max(1.0, np.hypot(dx, dy))
    sx, sy = int(lift * 1.6 * dx / n), int(lift * 1.6 * dy / n) + lift // 2
    shadow = Image.new('RGBA', big.size, (0, 0, 0, 0))
    shadow.putalpha(big.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * dark)))
    bg.alpha_composite(shadow, (x + sx, y + sy))
    bg.alpha_composite(big, (x, y))


def page():
    """The map page, a little curled at the edges (darker there) and turned on the table."""
    im = Image.open(PAGE).convert('RGBA')
    s = 640 / im.width
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    a = np.asarray(im, np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    a[..., :3] *= (0.78 + 0.22 * np.clip(edge / 40, 0, 1))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').rotate(-7, Image.BICUBIC, expand=True)


def candlelight(bg):
    """Light falls off from the candle; the left of the table is in the dark, for the title."""
    a = np.asarray(bg, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - CANDLE[0]) / 1.15, yy - CANDLE[1])
    light = 0.16 + 1.05 * np.exp(-(r / 520) ** 2)
    warm = np.dstack([light * 1.06, light * 0.97, light * 0.82])
    a[..., :3] = a[..., :3] * warm
    # darker still behind the title, and along the bottom edge
    fade = 1 - 0.55 * np.clip(1 - xx / (W * 0.42), 0, 1) ** 1.4 - 0.35 * np.clip((yy - H * 0.82) / (H * 0.18), 0, 1)
    a[..., :3] *= fade[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def glow(bg, at, radius, colour, strength):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-((xx - at[0]) ** 2 + (yy - at[1]) ** 2) / (2 * radius ** 2)) * strength
    a = np.asarray(bg, np.float32)
    a[..., :3] = a[..., :3] + g[..., None] * np.array(colour, np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def flame(bg, base):
    """The candle's render is unlit: a small flame on the wick (base = the wick's top)."""
    fw, fh = 21, 40
    yy, xx = np.mgrid[0:fh, 0:fw].astype(np.float32)
    t = yy / (fh - 1)                                    # 0 at the tip, 1 at the wick
    half = (fw / 2) * np.sin(np.pi * np.clip(t, 0, 1) ** 0.7) * (0.35 + 0.65 * t)
    d = np.abs(xx - (fw - 1) / 2) / np.maximum(half, 0.01)
    a = np.clip(1.6 - 1.2 * d, 0, 1) * np.clip(t * 4, 0, 1)
    core = np.clip(1 - d * 1.3, 0, 1) * np.clip((t - 0.35) * 2.2, 0, 1)
    rgb = np.dstack([255 + 0 * t, 170 + 70 * core + 20 * (1 - t), 70 + 170 * core])
    rgb[..., :][t > 0.86] = rgb[t > 0.86] * 0.6 + np.array([70, 90, 170]) * 0.4   # blue at the wick
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8), 'RGBA')
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    bg.alpha_composite(im, (int(base[0] - fw / 2), int(base[1] - fh + 3)))


def main():
    bg = Image.fromarray(np.clip(wood(), 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    lay(bg, page(), 860, 215, lift=4, blur=10, dark=0.8)
    # the tools on the map, back to front, leaving most of the plan in view
    lay(bg, item('tp_flarearrow', 330, -12), 735, 135)
    lay(bg, item('tp_vinearrow', 300, 160), 900, 328)
    lay(bg, item('tp_smokebomb', 78), 640, 300)
    lay(bg, item('tp_glasseye', 58), 1015, 125)
    lay(bg, item('tp_decoybell', 66, 10), 1035, 352)
    lay(bg, item('tp_slowfall', 92, -8), 1108, 330)
    lay(bg, item('tp_votive', 135), CANDLE[0], CANDLE[1] + 56, lift=3)
    bg = candlelight(bg)
    wick = (CANDLE[0], CANDLE[1] - 6)
    flame_at = (wick[0], wick[1] - 14)
    bg = glow(bg, flame_at, 80, (255, 180, 100), 0.30)       # the flame's halo
    bg = glow(bg, flame_at, 22, (255, 215, 150), 0.35)
    flame(bg, wick)
    d = ImageDraw.Draw(bg)
    with zipfile.ZipFile(os.path.join(GAME, 'base.kpf')) as z:
        data = z.read('fonts/CARLETON_HEADLINE_FONT.ttf')
    f, fs = ImageFont.truetype(io.BytesIO(data), 66), ImageFont.truetype(io.BytesIO(data), 21)
    x, y = 48, H // 2 - 64
    tw = d.textlength(TITLE, font=f)          # the line under it is centred under the title
    for text, font, col, dy in ((TITLE, f, (236, 226, 200, 255), 0), (LINE, fs, (190, 176, 140, 255), 88)):
        tx = x + (tw - d.textlength(text, font=font)) / 2
        d.text((tx + 3, y + dy + 3), text, font=font, fill=(0, 0, 0, 210))
        d.text((tx, y + dy), text, font=font, fill=col)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bg.convert('RGB').save(OUT, optimize=True)
    print('banner:', OUT, os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    main()
