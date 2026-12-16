"""Weapon Wheel+ text and 'works on' icons as pictures (smaller than the overlay's one fixed text size).

usage: python mods-src/tools/make_wheel_text.py      (needs Pillow + numpy: run WITHOUT -I)

The overlay draws text in one fixed size, and a script can't learn the screen's resolution (so a
letter sheet can't be picked to match it). Each name, description and count digit is therefore
drawn here, in the wheel's own font (Podkova, base.kpf) at TEXT_SCALE of the overlay text, as its
own picture with a ui_scale .mtl: the game draws it at that size in canvas units, sharp at 4K.
Writes, in weaponwheel/:
  intrface/TPwt_<key>_<n|h|d>.png   item name (normal, highlighted, not carried)
  intrface/TPwx_<key>.png           description (wrapped as the wheel wraps it)
  intrface/TPwt_dig<0-9>_<n|h|d>.png count digits
  intrface/TPwi_<person|creature|undead>_<2|1>.png  'works on' icons (2 works, 1 works on some)
  sq_scripts/tp_weaponwheel_text.nut  ::TPWheelText: each picture's text and size, so the wheel
                                      uses a picture only when the text it would show matches
Texts come from the wheel's own SLOTS/TOOLS tables and the tools' RegisterTool calls (label =
the tool's NAME, desc = the wheel entry's desc or else its DESC).
"""
import glob
import io
import json
import math
import os
import re
import sys
import zipfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

TOOLS = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(TOOLS)
GAME = os.path.dirname(SRC)
WW = os.path.join(SRC, 'weaponwheel')
OUT = os.path.join(WW, 'intrface')
K = 4.5                      # picture pixels per canvas unit (sharp at 4K)
TEXT_SCALE = 0.65            # of the overlay's own text (user: 75% first, then 'still a little big', 2026-12-12)
CAP_PX = 34                  # cap height of the overlay text at 4K (measured on a capture)
DESC_W = 600                 # canvas units: the wheel's description wrap width
COLOURS = {'n': (214, 208, 196), 'h': (255, 255, 255), 'd': (96, 96, 96)}
DESC_COL = (232, 228, 220)

TTF = zipfile.ZipFile(os.path.join(GAME, 'base.kpf')).read('fonts/Podkova-Regular.ttf')


def font():
    for s in range(10, 140):
        f = ImageFont.truetype(io.BytesIO(TTF), s)
        b = f.getbbox('H')
        if b[3] - b[1] >= CAP_PX * TEXT_SCALE:
            return f
    raise SystemExit('no font size')


FONT = font()
ASC, DESC_ = FONT.getmetrics()
LINE_PX = ASC + DESC_


def unq(s):
    return s.replace('\\"', '"').replace('\\n', '\n')


# ---------------------------------------------------------------------------- texts
def wheel_entries():
    src = open(os.path.join(WW, 'sq_scripts', 'tp_weaponwheel.nut'), encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'\{ key = "(\w+)",[^\n]*?label = "((?:[^"\\]|\\.)*)",\s*desc = "((?:[^"\\]|\\.)*)"', src):
        out[m.group(1)] = (unq(m.group(2)), unq(m.group(3)))
    return out


def tool_entries():
    out = {}
    for nut in glob.glob(os.path.join(SRC, '*', 'sq_scripts', '*.nut')):
        if os.sep + '_' in nut.replace(SRC, ''):
            continue
        s = open(nut, encoding='utf-8').read()
        m = re.search(r'\.RegisterTool\((.*?)\);', s, re.S)
        if not m:
            continue
        call = m.group(1)
        key = re.search(r'key = "(\w+)"', call)
        if not key:
            continue
        name = re.search(r'^\s*NAME\s*=\s*"((?:[^"\\]|\\.)*)"', s, re.M)
        desc = re.search(r'desc = "((?:[^"\\]|\\.)*)"', call) or re.search(r'^\s*DESC\s*=\s*"((?:[^"\\]|\\.)*)"', s, re.M)
        label = re.search(r'label = "((?:[^"\\]|\\.)*)"', call) or name
        if label and desc:
            out[key.group(1)] = (unq(label.group(1)), fill(unq(desc.group(1)), s))
    return out


# ---- a description's {placeholders}, filled as tp_common.nut's Fill() does with the tool's TextValues()
# and its default settings (the constants in its script). A placeholder this can't work out stays, and
# the wheel then shows its own text instead of the picture (the texts don't match).
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
         "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def num_words(n):
    if isinstance(n, float) and n != int(n):
        return '%.1f' % n
    n = int(n)
    if n < 0 or n > 99:
        return str(n)
    return WORDS[n] if n < 20 else TENS[n // 10] + ('-' + WORDS[n % 10] if n % 10 else '')


def many(n, noun):
    return num_words(n) + ' ' + noun + ('' if n == 1 else 's')


def time_words(sec):
    whole = not (isinstance(sec, float) and sec != int(sec))
    if whole and int(sec) >= 60 and int(sec) % 60 == 0:
        m = int(sec) // 60
        return 'a minute' if m == 1 else many(m, 'minute')
    return many(int(sec) if whole else sec, 'second')


def fill(text, src):
    if '{' not in text:
        return text
    tv = re.search(r'function TextValues\(\)\s*\{\s*return\s*\{(.*?)\};', src, re.S)
    if not tv:
        return text
    def const(name):
        m = re.search(r'^\s*' + name + r'\s*=\s*(-?[0-9.]+)', src, re.M)
        if not m:
            return None
        v = m.group(1)
        return float(v) if '.' in v else int(v)
    for k, expr in re.findall(r'(\w+)\s*=\s*((?:\w+\([^)]*\))|(?:\w+\[\w+\]))', tv.group(1)):
        val = None
        m = re.fullmatch(r'TimeWords\((\w+)\)', expr)
        if m and const(m.group(1)) is not None:
            val = time_words(const(m.group(1)))
        m = re.fullmatch(r'Many\((\w+),\s*"([^"]*)"\)', expr)
        if m and const(m.group(1)) is not None:
            val = many(const(m.group(1)), m.group(2))
        m = re.fullmatch(r'(\w+)\[(\w+)\]', expr)
        if m and const(m.group(2)) is not None:
            lst = re.search(r'^\s*' + m.group(1) + r'\s*=\s*\[(.*?)\]', src, re.M | re.S)
            if lst:
                items = [unq(x) for x in re.findall(r'"((?:[^"\\]|\\.)*)"', lst.group(1))]
                if 0 <= const(m.group(2)) < len(items):
                    val = items[const(m.group(2))]
        if val is not None:
            text = text.replace('{' + k + '}', val)
    return text


# ---------------------------------------------------------------------------- drawing
def text_image(lines, col, align_w=None):
    """lines -> RGBA picture (dark soft shadow under the text), padded to whole canvas units."""
    widths = [FONT.getlength(l) for l in lines]
    w = int(math.ceil(max(widths))) + 12
    h = LINE_PX * len(lines) + 10
    txt = Image.new('RGBA', (w, h), col + (0,))
    sh = Image.new('L', (w, h), 0)
    d, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
    for i, (l, lw) in enumerate(zip(lines, widths)):
        x = (w - lw) / 2
        y = 4 + i * LINE_PX
        d.text((x, y), l, font=FONT, fill=col + (255,))
        ds.text((x + 3, y + 3), l, font=FONT, fill=210)
    shadow = Image.new('RGBA', (w, h), (0, 0, 0, 255))
    shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(2)))
    img = Image.alpha_composite(shadow, txt)
    # pad to a whole number of canvas units (9 px = 2 units, so the size in units is a whole number)
    W, H = int(math.ceil(w / 9.0)) * 9, int(math.ceil(h / 9.0)) * 9
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.paste(img, ((W - w) // 2, (H - h) // 2))
    return out


def wrap(text, maxw_px):
    lines, line = [], ''
    for word in text.split(' '):
        t = word if not line else line + ' ' + word
        if line and FONT.getlength(t) > maxw_px:
            lines.append(line); line = word
        else:
            line = t
    if line:
        lines.append(line)
    return lines


def save(img, name):
    img.save(os.path.join(OUT, name + '.png'), optimize=True)
    w, h = int(round(img.width / K)), int(round(img.height / K))
    with open(os.path.join(OUT, name + '.mtl'), 'w', newline='\n') as f:
        f.write('ui_scale %d %d' % (w, h))
    return w, h


# ---------------------------------------------------------------------------- 'works on' icons
SS = 160
ICON_UNITS = 9               # icon size in canvas units (the mock-up's)


def glyph(kind):
    m = Image.new('L', (SS, SS), 0)
    d = ImageDraw.Draw(m)
    if kind == 'person':
        d.ellipse((50, 10, 110, 70), fill=255)
        d.ellipse((16, 82, 144, 214), fill=255)
        d.rectangle((0, 150, SS, SS), fill=0)
    elif kind == 'creature':
        d.ellipse((42, 78, 118, 140), fill=255)
        for cx, cy in [(28, 70), (60, 38), (100, 38), (132, 70)]:
            d.ellipse((cx - 17, cy - 19, cx + 17, cy + 19), fill=255)
    else:
        d.ellipse((24, 8, 136, 112), fill=255)
        d.rounded_rectangle((46, 86, 114, 146), 12, fill=255)
        d.ellipse((44, 52, 76, 86), fill=0)
        d.ellipse((84, 52, 116, 86), fill=0)
        d.polygon([(80, 90), (71, 108), (89, 108)], fill=0)
        for x in (63, 80, 97):
            d.rectangle((x - 2, 122, x + 2, 146), fill=0)
    return m


def icon(kind, state):
    """2 = works (full), 1 = works on some (dimmed). ICON_UNITS square + a 2-unit margin all round."""
    pad = int(SS * 2 / ICON_UNITS)
    big = Image.new('L', (SS + 2 * pad, SS + 2 * pad), 0)
    big.paste(glyph(kind), (pad, pad))
    edge = big.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(3))
    img = Image.new('RGBA', big.size, (18, 14, 10, 0))
    img.putalpha(edge.point(lambda v: int(v * 0.85)))
    top = Image.new('RGBA', big.size, (232, 224, 204, 255))
    top.putalpha(big)
    img = Image.alpha_composite(img, top)
    if state == 1:
        img.putalpha(img.getchannel('A').point(lambda v: int(v * 0.42)))
    px = int(round((ICON_UNITS + 4) * K))            # 13 canvas units at 4.5 px... rounded to 9 px steps
    px = int(math.ceil(px / 9.0)) * 9
    return img.resize((px, px), Image.LANCZOS)


# ---------------------------------------------------------------------------- main
def sq(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, 'TPwt_*')) + glob.glob(os.path.join(OUT, 'TPwx_*')) + glob.glob(os.path.join(OUT, 'TPwi_*')):
        os.remove(f)
    entries = wheel_entries()
    entries.update(tool_entries())
    table = {'labels': {}, 'descs': {}, 'digits': [], 'digitAdv': []}
    for key, (label, desc) in sorted(entries.items()):
        for c, col in COLOURS.items():
            w, h = save(text_image([label], col), 'TPwt_%s_%s' % (key, c))
        table['labels'][key] = (label, w, h)
        lines = wrap(desc, DESC_W * K)
        w, h = save(text_image(lines, DESC_COL), 'TPwx_' + key)
        table['descs'][key] = (desc, w, h, len(lines))
    for dgt in range(10):
        for c, col in COLOURS.items():
            w, h = save(text_image([str(dgt)], col), 'TPwt_dig%d_%s' % (dgt, c))
        table['digits'].append(w)
        table['digitAdv'].append(int(round(FONT.getlength(str(dgt)) / K)))
    table['digitH'] = h
    for kind in ('person', 'creature', 'undead'):
        for st in (2, 1):
            iw, ih = save(icon(kind, st), 'TPwi_%s_%d' % (kind, st))
    table['iconUnits'] = iw
    # the table the wheel reads
    lines = ['// Made by tools/make_wheel_text.py - do not edit. Each picture\'s text and size in canvas units.',
             '::TPWheelText <- {', '    labels = {']
    for k, (t, w, h) in sorted(table['labels'].items()):
        lines.append('        %s = [%s, %d, %d]' % (k, sq(t), w, h))
    lines += ['    }', '    descs = {']
    for k, (t, w, h, n) in sorted(table['descs'].items()):
        lines.append('        %s = [%s, %d, %d, %d]' % (k, sq(t), w, h, n))
    lines += ['    }', '    digits = [%s]' % ', '.join(str(w) for w in table['digits']),
              '    digitAdv = [%s]' % ', '.join(str(a) for a in table['digitAdv']),
              '    digitH = %d' % table['digitH'], '    lineUnits = %.2f' % (LINE_PX / K), '    iconUnits = %d' % table['iconUnits'], '}']
    open(os.path.join(WW, 'sq_scripts', 'tp_weaponwheel_text.nut'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    print('%d items: labels x3, descriptions, digits, icons; font %dpx (cap %.1f px)' % (len(entries), FONT.size, CAP_PX * TEXT_SCALE))
    for k, (t, w, h) in sorted(table['labels'].items()):
        print('  %-16s %-26s %3dx%-3d  desc %s' % (k, t, w, h, table['descs'][k][0][:50]))


if __name__ == '__main__':
    main()
