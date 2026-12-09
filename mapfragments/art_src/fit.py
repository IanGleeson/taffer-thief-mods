"""Fit world (x,y) -> map page pixel (u,v) per page from the region rectangles (pNNNra.BIN, 552x360)
and the floor polygons tagged to each region. Prints the affine + residuals."""
import sys, os, struct, zipfile, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floors as F

GAME = r'D:/SteamLibrary/steamapps/common/Thief The Dark Project Remastered/'
KPF = zipfile.ZipFile(GAME + 'thief.kpf')


def rects(n, page):
    for nm in KPF.namelist():
        if re.match(r'intrface/miss%d/(english/)?p%03dra\.bin$' % (n, page), nm, re.I):
            d = KPF.read(nm)
            return [struct.unpack_from('<4H', d, 8 * i) for i in range(len(d) // 8)]
    return []


def fit(n, page, verbose=True):
    fp = F.floor_polys(n)
    rs = rects(n, page)
    pts = []
    for loc, (l, t, r, b) in enumerate(rs):
        ps = [p for p in fp if p['automap'] == (page, loc)]
        if not ps or r <= l: continue
        # area-weighted centroid of floor polys
        A = sum(abs(area(p['verts'])) for p in ps) or 1
        wx = sum(abs(area(p['verts'])) * sum(v[0] for v in p['verts']) / len(p['verts']) for p in ps) / A
        wy = sum(abs(area(p['verts'])) * sum(v[1] for v in p['verts']) / len(p['verts']) for p in ps) / A
        pts.append((loc, wx, wy, (l + r) / 2, (t + b) / 2, len(ps)))
    if len(pts) < 3:
        print('page', page, 'too few regions', len(pts)); return None
    X = np.array([[p[1], p[2], 1] for p in pts]); U = np.array([[p[3], p[4]] for p in pts])
    M, *_ = np.linalg.lstsq(X, U, rcond=None)
    res = np.linalg.norm(X @ M - U, axis=1)
    if verbose:
        print('miss%d page %d: %d regions, median residual %.1f px, max %.1f' % (n, page, len(pts), np.median(res), res.max()))
        print('  u = %.3f x + %.3f y + %.1f ; v = %.3f x + %.3f y + %.1f' % (M[0, 0], M[1, 0], M[2, 0], M[0, 1], M[1, 1], M[2, 1]))
        for p, e in zip(pts, res):
            if e > 3 * np.median(res) + 5: print('   outlier loc', p[0], 'err %.0f' % e)
    return M


def area(vs):
    return sum(vs[i][0] * vs[(i + 1) % len(vs)][1] - vs[(i + 1) % len(vs)][0] * vs[i][1] for i in range(len(vs))) / 2


if __name__ == '__main__':
    n = int(sys.argv[1])
    for pg in [int(a) for a in sys.argv[2:]] or [1]:
        fit(n, pg)
