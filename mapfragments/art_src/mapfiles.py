"""Write a map page in both formats the game reads:
  PAGE00N.dds  2208x1440 DXT5 with a full mip chain (Remastered Graphics)
  PAGE00N.PCX  552x360 8-bit (classic)
plus a minimal region set (PnnnRA.BIN with one 1x1 dummy region, PnnnR000 tiny pictures) so the
page exists without any 'you are here' regions."""
import io, os, struct
from PIL import Image


def dds_plain(img, path, fmt='DXT1'):
    """One level, no mipmaps: for pictures the game never draws smaller than they are (book pages:
    1280x960 shown at 960x720 or more). DXT1 when there is no transparency (half of DXT5)."""
    img.convert('RGB' if fmt == 'DXT1' else 'RGBA').save(path, 'DDS', pixel_format=fmt)


def dds_mipped(img, path, fmt='DXT5'):
    img = img.convert('RGBA')
    levels = []
    w, h = img.size
    cur = img
    while True:
        b = io.BytesIO(); cur.save(b, 'DDS', pixel_format=fmt); d = b.getvalue()
        levels.append(d[128:])
        if cur.size[0] <= 4 or cur.size[1] <= 4: break
        cur = cur.resize((max(4, cur.size[0] // 2), max(4, cur.size[1] // 2)), Image.LANCZOS)
    hdr = bytearray(levels and (b.getvalue()[:128]))
    first = io.BytesIO(); img.save(first, 'DDS', pixel_format=fmt); hdr = bytearray(first.getvalue()[:128])
    flags = struct.unpack_from('<I', hdr, 8)[0] | 0x20000            # DDSD_MIPMAPCOUNT
    struct.pack_into('<I', hdr, 8, flags)
    struct.pack_into('<I', hdr, 28, len(levels))
    caps = struct.unpack_from('<I', hdr, 108)[0] | 0x8 | 0x400000     # COMPLEX | MIPMAP
    struct.pack_into('<I', hdr, 108, caps)
    open(path, 'wb').write(bytes(hdr) + b''.join(levels))
    return len(levels)


def pcx(img, path, size=(552, 360)):
    p = img.convert('RGB').resize(size, Image.LANCZOS).quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
    p.save(path, 'PCX')


# page B of each mission: the page file after the game's own last one (thief.kpf intrface/missN/pageNNN)
VANILLA_LAST = {1: 1, 2: 2, 3: 3, 4: 1, 5: 2, 6: 1, 7: 1, 9: 1, 10: 4, 11: 2, 12: 1, 13: 6, 14: 1, 15: 7, 16: 4, 17: 5}
B_PAGE = {n: v + 1 for n, v in VANILLA_LAST.items()}


def write_page(img, outdir, page):
    os.makedirs(outdir, exist_ok=True)
    n = dds_mipped(img.convert('RGB'), os.path.join(outdir, 'PAGE%03d.dds' % page), 'DXT1')
    pcx(img, os.path.join(outdir, 'PAGE%03d.PCX' % page))
    # the 'you are here' regions (herezones.py) live beside the page: keep them. Only a page with none gets
    # the one empty region the engine needs. (Maps and Notes 1.4.0 shipped with every page's regions
    # overwritten by this placeholder, so nothing lit up.)
    ra = os.path.join(outdir, 'P%03dRA.BIN' % page)
    if os.path.exists(ra) and os.path.getsize(ra) > 8: return n
    open(ra, 'wb').write(struct.pack('<4H', 0, 0, 1, 1))
    tiny = Image.new('RGBA', (8, 8), (0, 0, 0, 0))
    dds_mipped(tiny, os.path.join(outdir, 'P%03dR000.dds' % page))
    pcx(tiny, os.path.join(outdir, 'P%03dR000.PCX' % page), size=(4, 4))
    return n
