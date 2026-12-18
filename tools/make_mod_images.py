"""Mod pictures: <package>/modimage.png, 556x384. The game uses modimage.png as the Steam Workshop
preview when a mod is published with its Workshop Manager. The Mods menu box is 278x192; the game
itself only shows pictures for Workshop items (it loses the name of a mod in the mods folder), but
the co-op proxy (dxgi.dll, v14) fixes that, so with it installed local .kpf mods show theirs too.

usage: python mods-src/tools/make_mod_images.py      (needs Pillow + numpy: run WITHOUT -I)

Composed from the wheel art masters (weaponwheel/art_src/items/*_still.png, 512px, transparent)
on a dark vignette, with the mod's name in the game's menu headline font (Carleton Headline, read from
base.kpf; Podkova until 14 December 2026). Weapon Wheel+ uses a real
in-game screenshot of the wheel (art_src/wheel_shot.png).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(SRC, 'weaponwheel', 'art_src')


def game_font(name):
    """A font from the game's own base.kpf (fonts/<name>), read in place: not copied into the repos."""
    import io
    import zipfile
    with zipfile.ZipFile(os.path.join(os.path.dirname(SRC), 'base.kpf')) as z:
        return io.BytesIO(z.read('fonts/' + name))
W, H = 556, 384


def background(tint=(26, 24, 22)):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2)
    v = np.clip(1.15 - r, 0.15, 1.0)
    rng = np.random.default_rng(3)
    grain = np.asarray(Image.fromarray((rng.random((H // 6, W // 6)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    img = np.array(tint, np.float32)[None, None, :] * (v * (0.85 + 0.3 * grain))[..., None] * 1.6
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')


def item(key, size, angle=0):
    im = Image.open(os.path.join(ART, 'items', key + '_still.png')).convert('RGBA')
    im = im.crop(im.getbbox())
    if angle:
        im = im.rotate(angle, Image.BICUBIC, expand=True)
        im = im.crop(im.getbbox())
    s = size / max(im.size)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def place(bg, im, cx, cy, glow=None):
    pad = 40                                   # room for the blurred shadow/glow to fade out
    big = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.alpha_composite(im, (pad, pad))
    x, y = int(cx - big.width / 2), int(cy - big.height / 2)
    alpha = big.split()[3]
    if glow:
        g = Image.new('RGBA', big.size, glow + (0,))
        g.putalpha(alpha.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.55)))
        bg.alpha_composite(g, (x, y))
    shadow = Image.new('RGBA', big.size, (0, 0, 0, 0))
    shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.6)))
    bg.alpha_composite(shadow, (x + 6, y + 8))
    bg.alpha_composite(big, (x, y))


def rope(bg, pts, width=7):
    """A hanging rope: twisted strands along a polyline."""
    d = ImageDraw.Draw(bg)
    d.line([(x + 5, y + 7) for x, y in pts], fill=(0, 0, 0, 120), width=width + 2, joint='curve')
    d.line(pts, fill=(118, 92, 58, 255), width=width, joint='curve')
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        n = max(1, int(np.hypot(x1 - x0, y1 - y0) / 6))
        for k in range(n):
            t = k / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            d.line([(x - 3, y - 2), (x + 3, y + 2)], fill=(168, 136, 92, 255), width=2)


def shade(bg, h=110, a=215):
    """Darken the bottom of the picture so the caption reads the same on every picture."""
    band = Image.new('RGBA', (W, h), (0, 0, 0, 0))
    for y in range(h):
        ImageDraw.Draw(band).line([(0, y), (W, y)], fill=(0, 0, 0, int(a * y / h)))
    bg.alpha_composite(band, (0, H - h))


def caption(bg, text, sub=None):
    """The mod's name and a line under it, in the game's menu headline font."""
    font = game_font('CARLETON_HEADLINE_FONT.ttf')
    d = ImageDraw.Draw(bg)
    f = ImageFont.truetype(font, 40)
    w = d.textlength(text, font=f)
    y = H - (88 if sub else 64)
    d.text(((W - w) / 2 + 2, y + 2), text, font=f, fill=(0, 0, 0, 200))
    d.text(((W - w) / 2, y), text, font=f, fill=(236, 226, 200, 255))
    if sub:
        font.seek(0)
        fs = ImageFont.truetype(font, 20)
        ws = d.textlength(sub, font=fs)
        d.text(((W - ws) / 2, y + 48), sub, font=fs, fill=(190, 176, 140, 255))


def merchant(height):
    """The game's own Merchant (an in-game shot, blackmarket/art_src/merchant_shot.png),
    darkened toward the edges."""
    shot = Image.open(os.path.join(SRC, 'blackmarket', 'art_src', 'merchant_shot.png')).convert('RGBA')
    w = int(shot.width * height / shot.height)
    shot = shot.resize((w, height), Image.LANCZOS)
    yy, xx = np.mgrid[0:height, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w * 0.5)) ** 2 + ((yy - height * 0.42) / (height * 0.62)) ** 2)
    a = np.asarray(shot, np.float32)
    a[..., 3] = 255 * np.clip(1.25 - r, 0, 1) ** 1.2
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def ropes(title='Rope Upgrades', sub='longer ropes for your rope arrows'):
    bg = background((28, 24, 20))
    # a rope arrow shot up into a beam, its rope hanging down
    arrow = item('ropearrow', 280, -135)                 # tip (drawn pointing left) -> up-right
    al = np.asarray(arrow)[..., 3] > 0
    ys, xs = np.nonzero(al)
    k = np.argmax(xs - ys)
    tx, ty = xs[k], ys[k]                                  # arrow tip inside the picture
    tip = (380, 34)
    place(bg, arrow, tip[0] - tx + arrow.width / 2, tip[1] - ty + arrow.height / 2)
    # the beam (drawn over the arrowhead, so it looks buried in the wood)
    bh = 64
    yy, xx = np.mgrid[0:bh, 0:W].astype(np.float32)
    grain = np.sin(yy * 0.9 + np.sin(xx * 0.012) * 6) * 0.5 + 0.5
    wood = np.dstack([46 + 22 * grain, 32 + 14 * grain, 22 + 8 * grain, np.full_like(grain, 255)])
    wood[-6:, :, :3] *= 0.55
    bg.alpha_composite(Image.fromarray(np.clip(wood, 0, 255).astype(np.uint8), 'RGBA'), (0, 0))
    shade = Image.new('RGBA', (W, 24), (0, 0, 0, 0))
    for y in range(24):
        ImageDraw.Draw(shade).line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * (1 - y / 24))))
    bg.alpha_composite(shade, (0, bh))
    # rope from where the arrow meets the beam, swaying a little
    x0, y0 = tip[0] - (bh - tip[1]) - 4, bh + 2
    hang = [(x0 - 26 * t * t + 6 * np.sin(t * 5), y0 + 225 * t) for t in np.linspace(0, 1, 16)]
    rope(bg, [(int(x), int(y)) for x, y in hang])
    caption(bg, title, sub)
    return bg


def wheel():
    """The real wheel (an in-game shot, art_src/wheel_shot.png), full frame like the other screenshots.
    The item text and HUD under the wheel (y >= 1895) are covered with the floor above, mirrored and blurred."""
    shot = Image.open(os.path.join(ART, 'wheel_shot.png')).convert('RGBA')
    sw, sh = shot.size
    cut = 1895; fh = sh - cut
    shot.paste(shot.crop((0, cut - fh, sw, cut)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(30)), (0, cut))
    ch = sh; cw = int(ch * W / H)
    left = min(sw - cw, max(0, 1918 - cw // 2))           # the wheel's centre
    bg = shot.crop((left, 0, left + cw, ch)).resize((W, H), Image.LANCZOS)
    shade(bg)
    caption(bg, 'Weapon Wheel+', 'the action wheels, with room for new tools')
    return bg


def musicbox():
    shot = Image.open(os.path.join(SRC, 'musicbox', 'art_src', 'modimage_shot.png')).convert('RGBA')
    sw, sh = shot.size                                   # in-game: box B1, playing, in Lord Bafford's study (blue banner)
    ch = int(sh * 0.88); cw = int(ch * W / H)            # the top 88%: the HUD is left out
    left = min(sw - cw, max(0, int(sw * 0.50) - cw // 2)); top = 0
    bg = shot.crop((left, top, left + cw, top + ch)).resize((W, H), Image.LANCZOS)
    shade(bg, 150, 240)
    caption(bg, 'Music Boxes', 'eleven old tunes in the grand houses')
    return bg


def tools():
    bg = background((24, 22, 22))
    # all sixteen: the long ones across the top, the rest in two rows below
    # (the art is drawn at 45 degrees: turned almost flat, the darts tipped down a little, the arrows up)
    place(bg, item('tp_sleepdart', 230, -50), 146, 36)
    place(bg, item('tp_markdart', 230, -50), 410, 36)
    place(bg, item('tp_flarearrow', 230, -40), 146, 84)
    place(bg, item('tp_vinearrow', 230, -40), 410, 84)
    rows = [[('tp_smokebomb', 62), ('tp_decoybell', 52), ('tp_slowfall', 66), ('tp_scoutorb', 58), ('tp_glasseye', 50), ('tp_flare', 70)],
            [('tp_flashmine', 60), ('tp_invispotion', 66), ('tp_gravedust', 62), ('tp_blessedoil', 66), ('tp_votive', 64), ('tp_bait', 64)]]
    for r, row in enumerate(rows):
        for i, (k, sz) in enumerate(row):
            place(bg, item(k, sz), 63 + i * 86, 160 + r * 76)
    shade(bg)
    caption(bg, "Taffer's Tools", 'sixteen new tools for a thief')
    return bg


def economy():
    bg = background((26, 24, 20))
    m = merchant(300)
    bg.alpha_composite(m, (W - m.width + 60, 0))
    # the purse (upright) and coins on the left, the merchant on the right
    place(bg, item('m_coinssil', 90, 10), 70, 190)
    place(bg, item('m_lotpouc2', 170, -90), 170, 140, glow=(255, 200, 90))
    place(bg, item('m_coinsgol', 95, -8), 265, 200)
    place(bg, item('m_coinbig', 56, 20), 290, 255)
    shade(bg)
    caption(bg, "Taffer's Economy", 'a persistent economy and a reworked shop')
    return bg


def mapsnotes():
    """Maps and Notes: two map fragments and two treasure notes on one table."""
    bg = background((25, 21, 17))

    def pin(im, w, ang, x, y):
        im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
        sh = Image.new('RGBA', (im.width + 30, im.height + 30), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([15, 15, im.width + 15, im.height + 15], fill=(0, 0, 0, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        sh.alpha_composite(im, (15, 15))
        sh = sh.rotate(ang, Image.BICUBIC, expand=True)
        bg.alpha_composite(sh, (int(x - sh.width / 2), int(y - sh.height / 2)))

    def note(name):
        im = Image.open(os.path.join(SRC, 'treasurenotes', 'books', 'tpn' + name, 'BOOK.dds')).convert('RGBA')
        lum = im.convert('L').point(lambda v: 255 if v > 28 else 0).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(2))
        im.putalpha(lum)
        return im

    pages = os.path.join(SRC, 'mapfragments', 'art_src', 'pages')
    pin(Image.open(os.path.join(pages, 'm5_frag.png')).convert('RGBA'), 270, 7, 170, 140)
    pin(Image.open(os.path.join(pages, 'm7_frag_A.png')).convert('RGBA'), 290, -5, 405, 140)
    pin(note('6a'), 250, -8, 175, 215)
    pin(note('4b'), 240, 6, 390, 220)
    shade(bg)
    caption(bg, 'Maps and Notes', 'map pages and notes that point at the loot')
    return bg


def nightsky():
    shot = Image.open(os.path.join(SRC, 'nightsky', 'art_src', 'modimage_shot.png')).convert('RGBA')
    sw, sh = shot.size                                   # in-game: Cragscleft's cleft, moon and clouds
    ch = int(sh * 0.86); cw = int(ch * W / H)
    left = min(sw - cw, max(0, int(sw * 0.42) - cw // 2)); top = 0
    bg = shot.crop((left, top, left + cw, top + ch)).resize((W, H), Image.LANCZOS)
    shade(bg)
    caption(bg, "Taffer's Visuals", 'a moon and stars over the missions')
    return bg


def coop():
    shot = Image.open(os.path.join(SRC, '_coop', 'tfcoop', 'art_src', 'modimage_shot.png')).convert('RGBA')
    sw, sh = shot.size                                   # in-game: the other player's thief, Bafford's street
    ch = int(sh * 0.80); cw = int(ch * W / H)
    left = min(sw - cw, max(0, int(sw * 0.53) - cw // 2)); top = int(sh * 0.135)
    bg = shot.crop((left, top, left + cw, top + ch)).resize((W, H), Image.LANCZOS)
    shade(bg)
    caption(bg, "Taffer's Co-op", 'two thieves, one dark project')
    return bg


def engine():
    shot = Image.open(os.path.join(SRC, '_engine', 'tfengine', 'art_src', 'modimage_shot.png')).convert('RGBA')
    # in-game (2560x1440, run s2): the shop with the boxes beside Cash and a Black Market row's ribbon; the mouse
    # cursor painted over with the row background (black)
    ImageDraw.Draw(shot).rectangle((615, 695, 715, 805), fill=(0, 0, 0, 255))
    left, top, cw = 100, 0, 1440
    ch = int(cw * H / W)
    bg = shot.crop((left, top, left + cw, top + ch)).resize((W, H), Image.LANCZOS)
    edge = np.asarray(bg, np.float32)                    # the Inventory panel's cut-off words fade into the dark
    x = np.linspace(0, 1, W)[None, :, None]
    edge[..., :3] *= np.clip((0.97 - x) / 0.22, 0, 1) ** 1.3
    y = np.linspace(0, 1, H)[:, None, None]             # and the rows below Gas Mine into black, under the caption
    edge[..., :3] *= np.clip((0.77 - y) / 0.13, 0, 1) ** 1.2
    bg = Image.fromarray(np.clip(edge, 0, 255).astype(np.uint8), 'RGBA')
    shade(bg)
    caption(bg, "Taffer's Engine", 'fixes for the engine, and a clearer shop')
    return bg


IMAGES = {'weaponwheel': wheel, 'musicbox': musicbox,
          'tpupgrades': lambda: ropes("Taffer's Upgrades", 'permanent upgrades, bought once'),
          'tptools': tools, 'tpeconomy': economy, 'tpmapsnotes': mapsnotes,
          'tpvisuals': nightsky, '_coop/tfcoop': coop, '_engine/tfengine': engine}


def main():
    only = sys.argv[1:]
    for pkg, fn in IMAGES.items():
        if only and pkg not in only:
            continue
        out = os.path.join(SRC, pkg, 'modimage.png')
        fn().convert('RGB').save(out, optimize=True)
        print(pkg, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    main()
