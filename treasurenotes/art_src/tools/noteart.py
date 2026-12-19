"""Treasure-note book art: the game's own crumpled parchment (books/parch2) with a small burnt-ink
plan sketch of the spot on the right; the engine draws the note's text on the left (TEXTR.BIN).

sketch spec (dict):
  n        mission number
  bbox     world (x0, x1, y0, y1) of the plan;  z = (z0, z1) floor band;  rot 0/90
  rooms    optional room regex to restrict the plan; water True/False
  title    brush lettering over the sketch (1-2 lines, list)
  marks    list of tuples:
     ('q', x, y)                       red circle with '?'
     ('x', x, y)                       red X
     ('label', x, y, text, (dx, dy))   brush label at the point + offset (page px), arrow to the point
     ('warn', x, y, text, (dx, dy))    red hand-written warning with arrow
     ('up', x, y, text, (dx, dy))      same as label but brown hand (e.g. 'UP HIGH')
     ('note', (u, v), [lines], col)    free hand-written lines at sketch px
"""
import os, sys, io, struct, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
import os as _os; MODS = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..')).replace('\\', '/') + '/'  # this checkout's mods-src
ART = MODS + r'mapfragments/art_src'
sys.path.insert(0, ART)
sys.path.insert(0, MODS + r'musicbox/art_src/tools')
import numpy as np, cv2
from PIL import Image
import frag as G, inkmap as K, mapfiles as MF

GAME = r'D:/SteamLibrary/steamapps/common/Thief The Dark Project Remastered/'
BW, BH = 1280, 960                    # book art (Remastered); classic PCX is 640x480
SK = (690, 60, 1235, 900)             # sketch area in book px
TEXTR = (62, 50, 336, 440)            # text area in 640x480 px (engine hand font)
F = 1.75                              # sketch canvas px per book px
CW, CH = int((SK[2] - SK[0]) * F), int((SK[3] - SK[1]) * F)
INK, RED, BR = G.TEXT, K.RED, K.BROWN

_mis = {}
def mission(n):
    if n not in _mis: _mis[n] = G.Mission(n)
    return _mis[n]

_kpf = {}
def kpf(name):
    if name not in _kpf: _kpf[name] = zipfile.ZipFile(GAME + name)
    return _kpf[name]

def parch():
    return Image.open(io.BytesIO(kpf('mods/thiefee.kpf').read('books/parch2/BOOK.dds'))).convert('RGBA')


def sketch(spec):
    M = mission(spec['n'])
    x0, x1, y0, y1 = spec['bbox']
    sel = dict(bbox=spec['bbox'], z=spec.get('z'))
    if spec.get('rooms'): sel['rooms'] = spec['rooms']
    if spec.get('outdoor') is not None: sel['outdoor'] = spec['outdoor']
    dry = M.select(medium=1, **sel)
    wet = M.select(medium=2, **sel) if spec.get('water', True) else []
    top = 230 if len(spec.get('title', [])) > 1 else 160
    rect = (30, top, CW - 30, CH - spec.get('bottom', 150))
    P = G.Panel(dry + wet, rect, pad=40, rot=spec.get('rot', 0), world=spec['bbox'])
    b = G.Burnt()
    mw = P.mask(wet, close=3) if wet else np.zeros((G.H, G.W), np.uint8)
    m = cv2.bitwise_or(P.mask(dry, close=spec.get('close', 5)), mw)
    b.plan(m, wall_px=max(8, int(spec.get('wall', 2.2) * P.s)), width=6, seed=spec.get('seed', 3), min_area=60)
    if wet.__len__(): G.water_hatch(b.core, mw, spacing=20, amp=3, col=G.BURNT, width=2.2, seed=4)
    n = b.notes
    for i, s in enumerate(spec.get('title', [])):
        n.text((CW / 2, 70 + i * 74), s, 'brush', 54, INK, angle=-1)
    def pt(x, y): return P.T((x, y))
    for mk in spec.get('marks', []):
        k = mk[0]
        if k == 'q':
            c = pt(mk[1], mk[2]); n.circle(c, 46, RED, 5, seed=int(abs(c[0]))); n.text(c, '?', 'brush', 54, RED)
        elif k == 'x':
            c = pt(mk[1], mk[2]); r = 20
            n.stroke([(c[0] - r, c[1] - r), (c[0] + r, c[1] + r)], 6, RED, amp=1, seed=1, closed=False)
            n.stroke([(c[0] + r, c[1] - r), (c[0] - r, c[1] + r)], 6, RED, amp=1, seed=2, closed=False)
        elif k in ('label', 'warn', 'up'):
            c = pt(mk[1], mk[2]); dx, dy = mk[4]
            col, font, size = {'label': (INK, 'brush', 36), 'warn': (RED, 'hand', 40), 'up': (BR, 'hand', 40)}[k]
            G.callout(n, (c[0], c[1]), mk[3], (c[0] + dx, c[1] + dy), col=col, size=size, font=font, bend=0.12)
        elif k == 'text':   # a label placed at the point, no arrow
            c = pt(mk[1], mk[2]); n.text((c[0] + mk[4][0], c[1] + mk[4][1]), mk[3], 'brush', 32, INK)
        elif k == 'note':
            (u, v), lines, col = mk[1], mk[2], mk[3]      # u, v = centre of the first line (sketch px)
            for i, s in enumerate(lines): n.text((u, v + i * 54), s, 'hand', 42, col, angle=-2)
    white = np.ones((G.H, G.W, 3), np.float32)
    img = b.compose(white).crop((0, 0, CW, CH))
    return img, P


def preview(img, text, path):
    """Book art + the text wrapped roughly like the engine does (about 31 characters a line)."""
    import textwrap
    from PIL import ImageDraw, ImageFont
    im = img.convert('RGB'); d = ImageDraw.Draw(im)
    ft = ImageFont.truetype(K.FONT['hand'], 34)
    x0, y0, x1, y1 = [v * 2 for v in TEXTR]
    lines = []
    for para in text.split(chr(10)): lines += textwrap.wrap(para, 31) or ['']
    for i, l in enumerate(lines): d.text((x0 + 6, y0 + 8 + i * 49), l, font=ft, fill=(30, 20, 10))
    if 8 + len(lines) * 49 > y1 - y0: d.rectangle((x0, y0, x1, y1), outline=(220, 0, 0), width=4)
    im.save(path)
    return len(lines)


def book(spec, outdir):
    """Write books/<name>/ for one note into outdir; returns the 1280x960 preview."""
    os.makedirs(outdir, exist_ok=True)
    sk, P = sketch(spec)
    sk = sk.convert('RGB').resize((SK[2] - SK[0], SK[3] - SK[1]), Image.LANCZOS)
    base = parch()
    a = np.asarray(base).astype(np.float32)
    s = np.asarray(sk).astype(np.float32) / 255
    a[SK[1]:SK[3], SK[0]:SK[2], :3] *= s ** 1.1          # multiply: white paper = no change
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    MF.dds_plain(out, os.path.join(outdir, 'BOOK.dds'))      # opaque paper: DXT1, one level
    open(os.path.join(outdir, 'BOOK.mtl'), 'w').write('ui_scale 640 480\n')
    out.convert('RGB').resize((640, 480), Image.LANCZOS).quantize(256, method=Image.Quantize.MEDIANCUT).save(os.path.join(outdir, 'BOOK.PCX'))
    open(os.path.join(outdir, 'TEXTR.BIN'), 'wb').write(struct.pack('<4H', *TEXTR))
    t, ee = kpf('thief.kpf'), kpf('mods/thiefee.kpf')
    lower = {nm.lower(): nm for nm in t.namelist()}
    for f in ['BOOKR.BIN', 'BOOKR000.PCX', 'BOOKR001.PCX', 'BOOKR002.PCX', 'BOOKR003.PCX', 'TEXTFONT.FON', 'TEXTFONT.PCX']:
        k = lower.get(('books/parch2/' + f).lower())
        if k: open(os.path.join(outdir, f), 'wb').write(t.read(k))
    for f in ['BOOKR000', 'BOOKR001', 'BOOKR002', 'BOOKR003']:
        for ext in ('.dds', '.mtl'):
            open(os.path.join(outdir, f + ext), 'wb').write(ee.read('books/parch2/' + f + ext))
    return out, P
