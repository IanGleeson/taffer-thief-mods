"""Mod pictures: <package>/modimage.png, 556x384. The game uses modimage.png as the Steam Workshop
preview when a mod is published with its Workshop Manager. The Mods menu box is 278x192; the game
itself only shows pictures for Workshop items (it loses the name of a mod in the mods folder), but
the co-op proxy (dxgi.dll, v14) fixes that, so with it installed local .kpf mods show theirs too.

usage: python mods-src/tools/make_mod_images.py      (needs Pillow + numpy: run WITHOUT -I)

Composed from the wheel art masters (weaponwheel/art_src/items/*_still.png, 512px, transparent)
on a dark vignette, with the mod's name in the game's wheel font. Weapon Wheel+ uses a real
in-game screenshot of the wheel (art_src/wheel_shot.png).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(SRC, 'weaponwheel', 'art_src')
FONT = os.path.join(ART, '_work', 'Podkova-Regular.ttf')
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


def caption(bg, text, sub=None):
    d = ImageDraw.Draw(bg)
    f = ImageFont.truetype(FONT, 40)
    w = d.textlength(text, font=f)
    y = H - (88 if sub else 64)
    d.text(((W - w) / 2 + 2, y + 2), text, font=f, fill=(0, 0, 0, 200))
    d.text(((W - w) / 2, y), text, font=f, fill=(236, 226, 200, 255))
    if sub:
        fs = ImageFont.truetype(FONT, 20)
        ws = d.textlength(sub, font=fs)
        d.text(((W - ws) / 2, y + 48), sub, font=fs, fill=(190, 176, 140, 255))


def purse():
    bg = background((30, 26, 18))
    place(bg, item('m_coinssil', 120, 10), 180, 175)
    place(bg, item('m_coinsgol', 130, -8), 380, 180)
    place(bg, item('m_lotpouc2', 210, -90), 278, 150, glow=(255, 200, 90))   # upright: neck up
    place(bg, item('m_coinbig', 70, 20), 410, 250)
    caption(bg, 'Persistent Purse', 'unspent gold carries over')
    return bg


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


def market():
    bg = background((24, 22, 30))
    m = merchant(300)
    bg.alpha_composite(m, (W - m.width + 40, 0))
    # his wares, laid out in front
    place(bg, item('speedpotion', 96), 92, 175, glow=(140, 170, 255))
    place(bg, item('flashbomb', 84), 190, 200)
    place(bg, item('gasarrow', 250, 20), 165, 120)
    place(bg, item('m_coinsgol', 80, 12), 290, 232, glow=(255, 200, 90))
    caption(bg, 'Black Market', 'rare gear, shifting prices')
    return bg


def darts():
    bg = background((20, 20, 34))
    place(bg, item('tp_sleepdart', 470, 22), 278, 150, glow=(150, 110, 255))
    caption(bg, 'Sleep Darts', 'silent knockouts')
    return bg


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


def smoke():
    bg = background((22, 22, 24))
    puff = Image.open(os.path.join(SRC, 'smokebombs', 'bitmap', 'TPsmk.png')).convert('RGBA').resize((420, 420), Image.LANCZOS)
    a = np.asarray(puff, np.float32); a[..., :3] = a[..., :3] * 0.85; a[..., 3] *= 0.8
    puff = Image.fromarray(a.astype(np.uint8), 'RGBA')
    for dx, dy, s in [(-120, -20, 1.0), (120, -10, 0.9), (0, -60, 1.1)]:
        p = puff.resize((int(420 * s), int(420 * s)))
        bg.alpha_composite(p, (int(278 + dx - p.width / 2), int(150 + dy - p.height / 2)))
    place(bg, item('tp_smokebomb', 200), 278, 165)
    caption(bg, 'Smoke Bombs', 'hide in plain sight')
    return bg


def wheel():
    shot = Image.open(os.path.join(ART, 'wheel_shot.png')).convert('RGBA')
    sw, sh = shot.size
    cw = int(sh * 0.92 * W / H); ch = int(sh * 0.92)
    left = (sw - cw) // 2; top = int(sh * 0.02)
    bg = shot.crop((left, top, left + cw, top + ch)).resize((W, H), Image.LANCZOS)
    shade = Image.new('RGBA', (W, 80), (0, 0, 0, 0))
    for y in range(80):
        ImageDraw.Draw(shade).line([(0, y), (W, y)], fill=(0, 0, 0, int(200 * y / 80)))
    bg.alpha_composite(shade, (0, H - 80))
    return bg


def musicbox():
    shot = Image.open(os.path.join(SRC, 'musicbox', 'art_src', 'modimage_shot.png')).convert('RGBA')
    sw, sh = shot.size                                   # in-game: the green sofa parlour in Ramirez's house
    ch = int(sh * 0.78); cw = int(ch * W / H)
    left = min(sw - cw, max(0, int(sw * 0.58) - cw // 2)); top = int(sh * 0.20)
    bg = shot.crop((left, top, left + cw, top + ch)).resize((W, H), Image.LANCZOS)
    shade = Image.new('RGBA', (W, 110), (0, 0, 0, 0))
    for y in range(110):
        ImageDraw.Draw(shade).line([(0, y), (W, y)], fill=(0, 0, 0, int(215 * y / 110)))
    bg.alpha_composite(shade, (0, H - 110))
    caption(bg, 'Music Boxes', 'fourteen old tunes in the grand houses')
    return bg


def flares():
    shot = Image.open(os.path.join(SRC, 'flarearrows', 'art_src', 'modimage_shot.png')).convert('RGBA')
    sw, sh = shot.size                                   # in-game: a zombie with a flare stuck in it
    ch = int(sh * 0.72); cw = int(ch * W / H)
    left = min(sw - cw, max(0, int(sw * 0.54) - cw // 2)); top = int(sh * 0.10)
    bg = shot.crop((left, top, left + cw, top + ch)).resize((W, H), Image.LANCZOS)
    shade = Image.new('RGBA', (W, 110), (0, 0, 0, 0))
    for y in range(110):
        ImageDraw.Draw(shade).line([(0, y), (W, y)], fill=(0, 0, 0, int(215 * y / 110)))
    bg.alpha_composite(shade, (0, H - 110))
    caption(bg, 'Flare Arrows', 'light the dark - burn the dead')
    return bg


def bell():
    bg = background((24, 22, 20))
    cx, cy = 278, 150
    # sound rings spreading from the bell, brighter near it
    rings = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rings)
    for k, r in enumerate([92, 122, 152, 182]):
        a = int(150 * (0.62 ** k))
        for side in (-1, 1):                       # arcs to the left and right, like a ring of sound
            start = 180 - 38 if side < 0 else -38
            d.arc([cx - r, cy - r, cx + r, cy + r], start, start + 76, fill=(232, 196, 120, a), width=4)
    bg.alpha_composite(rings.filter(ImageFilter.GaussianBlur(1.2)))
    # its roll: a faint trail along the floor
    trail = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(trail)
    for i in range(9):
        x = cx - 95 - i * 20
        td.ellipse([x - 5, cy + 62, x + 5, cy + 66], fill=(200, 170, 110, int(70 * (1 - i / 9))))
    bg.alpha_composite(trail.filter(ImageFilter.GaussianBlur(2)))
    place(bg, item('tp_decoybell', 150), cx, cy, glow=(150, 110, 50))
    caption(bg, 'Decoy Bell', 'roll it away - let them go and look')
    return bg


def marker(bg, cx, cy, r, col):
    d = ImageDraw.Draw(bg)
    for k in range(3):
        s = r - k
        d.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], outline=col + (255,))
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=col + (255,))


def markdart():
    bg = background((22, 20, 26))
    for (x, y, c) in [(150, 110, (150, 200, 235)), (420, 95, (235, 210, 90)), (470, 175, (240, 150, 50))]:
        marker(bg, x, y, 16, c)
    place(bg, item('tp_markdart', 470, -12), 270, 205, glow=(120, 60, 170))
    caption(bg, 'Marking Darts', 'know where he is - through walls')
    return bg


def glasseye():
    bg = background((20, 24, 24))
    place(bg, item('tp_glasseye', 200), 278, 150, glow=(60, 130, 100))
    caption(bg, 'Glass Eye', 'see round the corner')
    return bg


def tools():
    bg = background((24, 22, 22))
    # the tools laid out: long ones across the top, the rest in a row below
    place(bg, item('tp_sleepdart', 250, -8), 146, 62)
    place(bg, item('tp_markdart', 250, -8), 410, 62)
    place(bg, item('tp_flarearrow', 250, 8), 146, 118)
    place(bg, item('tp_vinearrow', 250, 8), 410, 118)
    for i, (k, sz) in enumerate([('tp_smokebomb', 86), ('tp_decoybell', 70), ('tp_slowfall', 92), ('tp_scoutorb', 80), ('tp_glasseye', 70)]):
        place(bg, item(k, sz), 78 + i * 100, 205)
    caption(bg, "Taffer's Tools", 'twelve new tools for a thief')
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
    caption(bg, "Taffer's Economy", 'A persistent economy and a Black Market')
    return bg


def mapfrags():
    bg = background((26, 22, 18))
    pages = os.path.join(SRC, 'mapfragments', 'art_src', 'pages')
    for name, w, ang, x, y in [('m5_frag', 300, 9, 150, 160), ('m7_frag_A', 300, -6, 400, 150), ('m15_frag', 320, 2, 278, 190)]:
        im = Image.open(os.path.join(pages, name + '.png')).convert('RGBA')
        im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
        sh = Image.new('RGBA', (im.width + 30, im.height + 30), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([15, 15, im.width + 15, im.height + 15], fill=(0, 0, 0, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        sh.alpha_composite(im, (15, 15))
        sh = sh.rotate(ang, Image.BICUBIC, expand=True)
        bg.alpha_composite(sh, (int(x - sh.width / 2), int(y - sh.height / 2)))
    shade = Image.new('RGBA', (W, 110), (0, 0, 0, 0))
    for yy in range(110):
        ImageDraw.Draw(shade).line([(0, yy), (W, yy)], fill=(0, 0, 0, int(215 * yy / 110)))
    bg.alpha_composite(shade, (0, H - 110))
    caption(bg, 'Map Fragments', 'the parts the maps leave out')
    return bg


def tnotes():
    bg = background((24, 20, 16))
    src = os.path.join(SRC, 'treasurenotes', 'books')
    for name, w, ang, x, y in [('4b', 300, 8, 150, 165), ('6a', 300, -7, 400, 150), ('2a', 250, 3, 280, 190)]:
        im = Image.open(os.path.join(src, 'tpn' + name, 'BOOK.dds')).convert('RGBA')
        lum = im.convert('L').point(lambda v: 255 if v > 28 else 0).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(2))
        im.putalpha(lum)
        im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
        sh = Image.new('RGBA', (im.width + 30, im.height + 30), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([15, 15, im.width + 15, im.height + 15], fill=(0, 0, 0, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        sh.alpha_composite(im, (15, 15))
        sh = sh.rotate(ang, Image.BICUBIC, expand=True)
        bg.alpha_composite(sh, (int(x - sh.width / 2), int(y - sh.height / 2)))
    shade = Image.new('RGBA', (W, 110), (0, 0, 0, 0))
    for yy in range(110):
        ImageDraw.Draw(shade).line([(0, yy), (W, yy)], fill=(0, 0, 0, int(215 * yy / 110)))
    bg.alpha_composite(shade, (0, H - 110))
    caption(bg, 'Treasure Notes', 'notes that point at hidden loot')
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
    shade = Image.new('RGBA', (W, 110), (0, 0, 0, 0))
    for yy in range(110):
        ImageDraw.Draw(shade).line([(0, yy), (W, yy)], fill=(0, 0, 0, int(215 * yy / 110)))
    bg.alpha_composite(shade, (0, H - 110))
    caption(bg, 'Maps and Notes', 'map pages and notes that point at the loot')
    return bg


def nightsky():
    shot = Image.open(os.path.join(SRC, 'nightsky', 'art_src', 'modimage_shot.png')).convert('RGBA')
    sw, sh = shot.size                                   # in-game: Cragscleft's cleft, moon and clouds
    ch = int(sh * 0.86); cw = int(ch * W / H)
    left = min(sw - cw, max(0, int(sw * 0.42) - cw // 2)); top = 0
    bg = shot.crop((left, top, left + cw, top + ch)).resize((W, H), Image.LANCZOS)
    shade = Image.new('RGBA', (W, 110), (0, 0, 0, 0))
    for y in range(110):
        ImageDraw.Draw(shade).line([(0, y), (W, y)], fill=(0, 0, 0, int(215 * y / 110)))
    bg.alpha_composite(shade, (0, H - 110))
    caption(bg, "Taffer's Visuals", 'a moon and stars over the missions')
    return bg


def coop():
    shot = Image.open(os.path.join(SRC, '_coop', 'tfcoop', 'art_src', 'modimage_shot.png')).convert('RGBA')
    sw, sh = shot.size                                   # in-game: the other player's thief, Bafford's street
    ch = int(sh * 0.80); cw = int(ch * W / H)
    left = min(sw - cw, max(0, int(sw * 0.53) - cw // 2)); top = int(sh * 0.135)
    bg = shot.crop((left, top, left + cw, top + ch)).resize((W, H), Image.LANCZOS)
    shade = Image.new('RGBA', (W, 110), (0, 0, 0, 0))
    for y in range(110):
        ImageDraw.Draw(shade).line([(0, y), (W, y)], fill=(0, 0, 0, int(215 * y / 110)))
    bg.alpha_composite(shade, (0, H - 110))
    caption(bg, "Taffer's Co-op", 'two thieves, one mission')
    return bg


IMAGES = {'thiefpurse': purse, 'blackmarket': market, 'sleepdarts': darts,
          'ropeupgrades': ropes, 'smokebombs': smoke, 'weaponwheel': wheel, 'musicbox': musicbox, 'flarearrows': flares, 'decoybell': bell,
          'markingdarts': markdart, 'glasseye': glasseye,
          'tpupgrades': lambda: ropes("Taffer's Upgrades", 'permanent upgrades, bought once'),
          'tptools': tools, 'tpeconomy': economy, 'tpmapsnotes': mapsnotes,
          'tpvisuals': nightsky, '_coop/tfcoop': coop}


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
