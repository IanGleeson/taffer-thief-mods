"""Taffer's Tweaks' light gem: 32 frames made from the remaster's own gem.

    python tools/make_gem_frames.py [--game <game folder>]

The remaster (its built-in mods/thiefee.kpf) draws the light gem as 16 models, UICRY01 (brightest) .. UICRY16, one
mesh whose UVs point into one 16-cell sheet, obj/txt16/nd-lightgem.dds (512 x 1024, cells 249 x 98: frames 1-10 down
the left column, 11-16 down the right).

This writes lightgem/obj/tfgem01..32.bin (+ .txt, as the remaster's models have) and lightgem/obj/txt16/tf-gematlas.png:
32 cells in a 4 x 8 sheet, each with the game's own crystal brightness at the visibility it stands for (so the gem
reads as before, in finer steps), each a blend of the two originals around it. The side light (red, yellow, off) is never blended: it is copied whole
from the original of its kind nearest in brightness, and its kind follows the visibility a frame stands for, as in
the game (red from a visibility of about 75, off below about 16; see SIDE_KIND). Every model is UICRY01's mesh with its UVs moved to its own cell and its materials renamed
(ND-lightgem -> TF-gematlas, the same length). tftweaks.dll shows them (tfgem01 brightest).
"""
import argparse, io, os, struct, sys, zipfile
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import darkbin  # noqa: E402

SRC = os.path.dirname(HERE)
OUT = os.path.join(SRC, 'lightgem', 'obj')
FRAMES = 32
CELL_W, CELL_H = 249, 98            # the original sheet's cell pitch (pixels)
SRC_W, SRC_H = 512, 1024            # the original sheet
COLS, ROWS = 4, 8                   # the new sheet: 4 x 8 cells
OUT_W, OUT_H = 1024, 1024
CRYSTAL = (30, 22, 195, 72)         # in a cell: the crystal's face (brightness measured here)
SIDE = (198, 6, 249, 92)            # in a cell: the side light and the frame beside it (copied, not blended)
GLOW = (150, 12, 86)                # x from, y from, y to: the crystal's end the side light tints (faded over)
STEM_OLD, STEM_NEW = b'ND-lightgem', b'TF-gematlas'
# The side light's kinds: the originals that have it, and the new frames that get it. The game shows red on frames 1-2
# (visibility 77.6 and up with the default Low/High light 13/44) and none on 15-16 (below 16.1). tftweaks.dll's
# frames (its GemFrame): tfgem01-04 = visibility 75.1 and up, tfgem30-32 = below 16.
SIDE_KIND = {'red': ([1, 2], range(1, 5)), 'off': ([15, 16], range(30, 33)), 'yellow': (list(range(3, 15)), range(5, 30))}


def src_cell(sheet, f):
    """Original frame f (1..16) as an array (CELL_H, CELL_W, 4)."""
    col, row = (0, f - 1) if f <= 10 else (1, f - 11)
    x, y = col * CELL_W, row * CELL_H
    return sheet[y:y + CELL_H, x:x + CELL_W].astype(np.float64)


def luma(cell):
    x0, y0, x1, y1 = CRYSTAL
    c = cell[y0:y1, x0:x1, :3]
    return float((c[..., 0] * 0.299 + c[..., 1] * 0.587 + c[..., 2] * 0.114).mean())


def dst_origin(k):
    """Pixel origin of new frame k (1..32) in the new sheet."""
    i = k - 1
    return (i // ROWS) * CELL_W, (i % ROWS) * CELL_H


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', default=os.path.dirname(SRC), help='the game folder (holds mods/thiefee.kpf)')
    a = ap.parse_args()
    kpf = os.path.join(a.game, 'mods', 'thiefee.kpf')
    z = zipfile.ZipFile(kpf)
    names = {n.lower(): n for n in z.namelist()}
    sheet = np.array(Image.open(io.BytesIO(z.read(names['obj/txt16/nd-lightgem.dds']))).convert('RGBA'))
    if sheet.shape[:2] != (SRC_H, SRC_W):
        sys.exit('nd-lightgem.dds is %dx%d, not %dx%d: the remaster changed its gem' % (sheet.shape[1], sheet.shape[0], SRC_W, SRC_H))

    cells = {f: src_cell(sheet, f) for f in range(1, 17)}
    lum = {f: luma(c) for f, c in cells.items()}
    order = sorted(cells, key=lambda f: -lum[f])           # brightest first
    hi, lo = lum[order[0]], lum[order[-1]]
    print('original crystal brightness, frame 1..16:', ' '.join('%.0f' % lum[f] for f in range(1, 17)))

    # Each new frame gets the game's own brightness at the visibility it stands for, so the gem reads as it always
    # has, in finer steps. The game (default Low/High light 13/44): frame j (0 darkest .. 15) from these Levels,
    # shown as UICRY(16 - j). tftweaks.dll's frame f (0 darkest .. 31): below 13; 22 steps to 44; 9 steps to 100.
    edges = [13 + 3.1 * i for i in range(11)] + [55.2, 66.4, 77.6, 88.8]          # the game's frame j starts at edges[j - 1]
    pts = [(13.0, lum[16])]
    for j in range(1, 16):
        a = edges[j - 1]; b = edges[j] if j < 15 else 100.0
        pts.append(((a + b) / 2, lum[16 - j]))
    pts.append((100.0, lum[1]))

    def game_lum(m):
        if m <= pts[0][0]: return pts[0][1]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if m <= x1: return y0 + (y1 - y0) * (m - x0) / (x1 - x0)
        return pts[-1][1]

    def target(k):                                     # new frame k: 1 brightest .. 32 darkest
        f = FRAMES - k
        if f == 0: return lum[16]
        if f <= 22: a = 13 + (f - 1) * 31 / 22; b = 13 + f * 31 / 22
        else: a = 44 + (f - 23) * 56 / 9; b = 44 + (f - 22) * 56 / 9
        return game_lum((a + b) / 2)

    out = np.zeros((OUT_H, OUT_W, 4), np.float64)
    out[...] = sheet[0, 0].astype(np.float64)            # the sheet's own background
    made = []
    for k in range(1, FRAMES + 1):                       # k = 1 brightest .. 32 darkest
        want = target(k)
        for i in range(len(order) - 1):
            a_, b_ = order[i], order[i + 1]
            if lum[a_] >= want >= lum[b_]:
                break
        span = lum[a_] - lum[b_]
        t = 0.0 if span <= 0 else (lum[a_] - want) / span
        cell = cells[a_] * (1 - t) + cells[b_] * t
        srcs = next(v[0] for v in SIDE_KIND.values() if k in v[1])
        near_f = min(srcs, key=lambda f: abs(lum[f] - want))
        near = cells[near_f]
        # the crystal's right end carries the side light's glow: faded over to the same-kind original there, scaled
        # to this frame's brightness, so no red is left on a yellow frame and there's no seam at the side light
        x0, y0, x1, y1 = SIDE
        scale = min(1.4, max(0.7, want / lum[near_f])) if lum[near_f] > 0 else 1.0
        fx0, fy0, fy1 = GLOW
        w = np.clip((np.arange(fx0, x0) - fx0) / float(x0 - fx0), 0, 1)[None, :, None]
        lit = near[fy0:fy1, fx0:x0].copy()
        lit[..., :3] = np.clip(lit[..., :3] * scale, 0, 255)
        cell[fy0:fy1, fx0:x0] = cell[fy0:fy1, fx0:x0] * (1 - w) + lit * w
        cell[y0:y1, x0:x1] = near[y0:y1, x0:x1]
        ox, oy = dst_origin(k)
        out[oy:oy + CELL_H, ox:ox + CELL_W] = cell
        made.append((k, a_, b_, t, luma(cell)))
    print('new crystal brightness, tfgem01..32:', ' '.join('%.0f' % m[4] for m in made))

    os.makedirs(os.path.join(OUT, 'txt16'), exist_ok=True)
    Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'txt16', 'tf-gematlas.png'), optimize=True)

    # the mesh: UICRY01's, its UVs (in frame 1's cell, the sheet's top left) moved to each new cell
    tmp = os.path.join(OUT, '_uicry01.bin')
    raw = z.read(names['obj/uicry01.bin'])
    open(tmp, 'wb').write(raw)
    m = darkbin.read(tmp)
    os.remove(tmp)
    if raw.count(STEM_OLD) != 2:
        sys.exit('UICRY01.bin names its material %d times, not twice: the remaster changed its gem' % raw.count(STEM_OLD))
    txt = z.read(names['obj/uicry01.txt']).decode('latin1') if 'obj/uicry01.txt' in names else None
    for k in range(1, FRAMES + 1):
        b = bytearray(raw.replace(STEM_OLD, STEM_NEW))
        ox, oy = dst_origin(k)
        for i, (u, v) in enumerate(m.uvs):
            nu = (u * SRC_W + ox) / OUT_W
            nv = (v * SRC_H + oy) / OUT_H
            struct.pack_into('<2f', b, m.uv_off + 8 * i, nu, nv)
        name = 'tfgem%02d' % k
        open(os.path.join(OUT, name + '.bin'), 'wb').write(bytes(b))
        if txt is not None:
            open(os.path.join(OUT, name + '.txt'), 'w', newline='\n').write(txt.replace('"UICRY01"', '"%s"' % name.upper()))
    print('wrote %d models + txt16/tf-gematlas.png in %s' % (FRAMES, OUT))


if __name__ == '__main__':
    main()
