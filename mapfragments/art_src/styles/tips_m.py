"""Hidden-areas pass (2026-12-19), worker M: the census clerk's houses he never got into (sheets 14 and 15 of the
Fourth Ward, m7_deperrin.py and m7b_canal.py).
  census_houses   the houses (ground-floor house blocks of m_in) at some world spots, as one mask, filled
  census_outline  a house the Bureau did not enter: only its outer walls printed, nothing inside
  not_surveyed    the Bureau's small printed words inside each such house, set clear of any writing"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np, cv2
import kit as S, inkmap as K

W, H = 2208, 1440


def census_houses(P, m_in, spots):
    """The house blocks of m_in (its connected parts) under the world spots (x, y), each filled (no courts or
    holes), as one mask."""
    n_, lab, st, _ = cv2.connectedComponentsWithStats((m_in > 0).astype(np.uint8))
    out = np.zeros((H, W), np.uint8)
    for w in spots:
        u, v = (int(round(a)) for a in P.T(w))
        j = lab[v, u] if 0 <= v < H and 0 <= u < W else 0
        if not j:                                                  # a spot on a wall: the nearest house floor
            ys, xs = np.nonzero(lab[max(0, v - 15):v + 16, max(0, u - 15):u + 16])
            if len(xs) == 0: raise ValueError('no house at %s' % (w,))
            k = np.argmin((ys - 15) ** 2 + (xs - 15) ** 2)
            j = lab[max(0, v - 15) + ys[k], max(0, u - 15) + xs[k]]
        part = (lab == j).astype(np.uint8) * 255
        for c in cv2.findContours(part, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
            cv2.drawContours(out, [c], -1, 255, -1)
    return out


def census_outline(pen, hid, col, width=3.4):
    """Only the outer walls of the unentered houses, in the same crisp print as the other house walls."""
    for i, c in enumerate(K.contours(hid, eps=1.2, min_area=120)):
        pen.c.stroke(c, width, col, amp=0.05, seed=1300 + i, taper=False)


def not_surveyed(pen, lay, hid, col, words=(('NOT', 'SURVEYED'), ('NOT SURVEYED',)), font='fell', sizes=(17, 15, 13, 12, 11)):
    """The Bureau's words in each unentered house: inside its walls where no line or writing lies (the house's
    number is already there), in two lines or one (a long narrow house), at the largest size that fits; failing
    that, the least crowded spot."""
    n_, lab, st, _ = cv2.connectedComponentsWithStats((hid > 0).astype(np.uint8))
    for j in range(1, n_):
        part = (lab == j).astype(np.uint8)
        dt = cv2.distanceTransform(part, cv2.DIST_L2, 5)
        ys, xs = np.nonzero(dt > 4)
        order = np.argsort(-dt[ys, xs])
        best = None
        for size, lines in [(z, l) for z in sizes for l in words]:
            lh = S.text_size('Ag', font, size)[1] * 1.05
            tw = max(S.text_size(s, font, size)[0] for s in lines); th = lh * len(lines)
            for k in order:
                x, y = int(xs[k]), int(ys[k])
                c = lay._cost(x, y, tw + 6, th + 4)
                if c is None: continue
                inside = part[max(0, int(y - th / 2 - 4)):int(y + th / 2 + 4), max(0, int(x - tw / 2 - 4)):int(x + tw / 2 + 4)].mean()
                score = c + (1 - inside) * 4000
                if c == 0 and inside > 0.99: best = (0, x, y, size, lh, tw, th, lines); break
                if best is None or score < best[0]: best = (score, x, y, size, lh, tw, th, lines)
            if best[0] == 0: break
        _, x, y, size, lh, tw, th, lines = best
        for i, s in enumerate(lines):
            pen.n.text((x, y - th / 2 + lh * (i + 0.5)), s, font, size, col)
        lay.block((x - tw / 2 - 3, y - th / 2 - 3, x + tw / 2 + 3, y + th / 2 + 3))
