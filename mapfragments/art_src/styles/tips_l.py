"""Helpers for the coverage pass (2026-12-19), worker L: Song of the Caverns sheet 1 (m17b_shrine.py) gets the
street above as the surveyor's surface traverse; Mage Towers page B (m16b_walkways.py) gets the walkways and
the central tower in plan beside the Water Tower's section."""
import math
import numpy as np, cv2
import kit as S, frag as G, inkmap as K
from skimage.graph import route_through_array

RED = (150, 40, 30)


def surface_mask(P, polys, close=3):
    """P.mask for the floor (herezones sees it), closed a little."""
    return P.mask(polys, close=close)


def outline(pen, mask, col, width=1.8, eps=1.4, min_area=60, seed=0, amp=0.3, dashed=False, dash=(10, 7)):
    """Plain outlines of a mask (no hachures), solid or dashed."""
    for i, c in enumerate(K.contours(mask, eps=eps, min_area=min_area)):
        if not dashed:
            pen.c.stroke(c, width, col, amp=amp, seed=seed + i * 7)
            continue
        pts = np.array(c + [c[0]], float)
        seg = np.hypot(*np.diff(pts, axis=0).T)
        L = np.concatenate([[0], np.cumsum(seg)])
        t = 0.0
        while t < L[-1]:
            a, b = t, min(L[-1], t + dash[0])
            q = [np.array([np.interp(s, L, pts[:, 0]), np.interp(s, L, pts[:, 1])]) for s in np.linspace(a, b, 4)]
            pen.c.d.line([tuple(v * 2) for v in q], fill=col + (255,), width=int(width * 2))
            t += dash[0] + dash[1]


def treads(pen, mask, col, along, step=9, width=1.4):
    """Stair treads across a flight: lines across the mask, spaced along the 'along' axis ('x' or 'y' page)."""
    ys, xs = np.nonzero(mask)
    if len(xs) == 0: return
    if along == 'x':
        for x in range(int(xs.min()) + step // 2, int(xs.max()), step):
            col_ = np.nonzero(mask[:, x])[0]
            if len(col_): pen.c.d.line([(x * 2, col_.min() * 2), (x * 2, col_.max() * 2)], fill=col + (200,), width=int(width * 2))
    else:
        for y in range(int(ys.min()) + step // 2, int(ys.max()), step):
            row = np.nonzero(mask[y, :])[0]
            if len(row): pen.c.d.line([(row.min() * 2, y * 2), (row.max() * 2, y * 2)], fill=col + (200,), width=int(width * 2))


def surface_traverse(pen, cost, pts, col=RED, eps=11):
    """The surface traverse between page points along the street: dash-dot legs (the cave traverse is dashed),
    small open circles at the bends. Returns [(mid, dir, length_px)] of the legs."""
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        path, _ = route_through_array(cost, a[::-1], b[::-1], fully_connected=True, geometric=True)
        poly = cv2.approxPolyDP(np.array([(c, r) for r, c in path], np.int32).reshape(-1, 1, 2), eps, False).reshape(-1, 2).astype(float)
        for p, q in zip(poly[:-1], poly[1:]):
            L = np.hypot(*(q - p)); d = (q - p) / max(L, 1e-6); t = 0.0
            while t < L:
                e = min(L, t + 14)
                pen.c.d.line([tuple((p + d * t) * 2), tuple((p + d * e) * 2)], fill=col + (230,), width=3)
                m = min(L, e + 6)
                if m < L: pen.c.d.ellipse([(p + d * m)[0] * 2 - 2, (p + d * m)[1] * 2 - 2, (p + d * m)[0] * 2 + 2, (p + d * m)[1] * 2 + 2], fill=col + (230,))
                t = e + 12
            out.append(((p + q) / 2, q - p, L))
        for v in poly[1:-1]:
            pen.c.d.ellipse([(v[0] - 4) * 2, (v[1] - 4) * 2, (v[0] + 4) * 2, (v[1] + 4) * 2], outline=col + (255,), width=3)
    return out


def surface_station(pen, c, col, r=8):
    """A surface station: a small open square (the cave stations are triangles)."""
    x, y = c
    pen.n.d.rectangle([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2], outline=col + (255,), width=4)
    pen.n.d.ellipse([(x - 2) * 2, (y - 2) * 2, (x + 2) * 2, (y + 2) * 2], fill=col + (255,))


def lid(pen, c, r, col):
    """A drain lid in plan: a ring with a bar across."""
    x, y = c
    pen.n.d.ellipse([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2], outline=col + (255,), width=4)
    pen.n.d.line([((x - r * 0.7) * 2, y * 2), ((x + r * 0.7) * 2, y * 2)], fill=col + (255,), width=3)


def lamp(pen, c, col, r=4):
    """A street lamp in plan: a dot in a small ring."""
    x, y = c
    pen.n.d.ellipse([(x - r - 3) * 2, (y - r - 3) * 2, (x + r + 3) * 2, (y + r + 3) * 2], outline=col + (220,), width=2)
    pen.n.d.ellipse([(x - r + 1) * 2, (y - r + 1) * 2, (x + r - 1) * 2, (y + r - 1) * 2], fill=col + (255,))


def tree(pen, c, r, col, seed=0):
    """A street tree in plan: a scalloped ring with its trunk dot."""
    x, y = c
    n = 9
    pts = []
    for k in range(n * 6 + 1):
        a = 2 * math.pi * k / (n * 6)
        rr = r * (0.86 + 0.14 * abs(math.sin(a * n / 2 + seed)))
        pts.append(((x + rr * math.cos(a)) * 2, (y + rr * math.sin(a)) * 2))
    pen.n.d.line(pts, fill=col + (230,), width=3)
    pen.n.d.ellipse([(x - 2) * 2, (y - 2) * 2, (x + 2) * 2, (y + 2) * 2], fill=col + (255,))


def station_book(pen, lay, TX, TY, rows, note, ink, sub_col=None, rule=None):
    """TI.station_book with station marks as text (numbers or letters) and sub-headings: rows of
    (key, ft or None, remarks) or ('-', None, heading). rule: a thin line across before that row."""
    n = len(rows)
    if rule:
        yr = TY + 24 + rule * 42 - 21
        pen.n.d.line([(TX * 2, yr * 2), ((TX + 520) * 2, yr * 2)], fill=ink + (150,), width=2)
    pen.n.text((TX, TY - 62), 'STATION BOOK', 'carleton', 36, ink, anchor='lm')
    pen.n.text((TX + 4, TY - 22), 'sta.', 'footlight', 20, ink, anchor='lm'); pen.n.text((TX + 70, TY - 22), 'ft', 'footlight', 20, ink, anchor='lm')
    pen.n.text((TX + 150, TY - 22), 'remarks', 'footlight', 20, ink, anchor='lm')
    pen.n.d.line([(TX * 2, (TY - 6) * 2), ((TX + 520) * 2, (TY - 6) * 2)], fill=ink + (255,), width=3)
    for i, (k, ft, txt) in enumerate(rows):
        y = TY + 24 + i * 42
        if k == '-':
            pen.n.text((TX + 150, y + 4), txt, 'footlight', 22, sub_col or ink, anchor='lm')
            continue
        pen.n.text((TX + 14, y), str(k), 'footlight', 30, ink, anchor='lm')
        if ft: pen.n.text((TX + 92, y), '%d' % (round(ft / 5) * 5), 'footlight', 26, RED)
        pen.n.text((TX + 150, y), txt, 'footlight', 30, ink, anchor='lm')
    for xx in (TX + 52, TX + 132):
        pen.n.d.line([(xx * 2, (TY - 36) * 2), (xx * 2, (TY + n * 42 + 8) * 2)], fill=ink + (200,), width=2)
    lay.block((TX - 20, TY - 95, TX + 540, TY + n * 42 + 20))
    pen.n.text((TX + 260, TY + n * 42 + 40), note, 'footlight', 18, ink)
    lay.block((TX - 20, TY + n * 42 + 20, TX + 540, TY + n * 42 + 60))
    return TY + n * 42 + 60


def key_rows(pen, lay, KX, KY, rows, ink, gap=46, blue=(36, 64, 110)):
    """A key as TI.key draws it, with words of one's own and more kinds: rows of (kind, words); kinds 'st',
    'tr', 'sd', 'sp' as TI.key, 'sst' surface station, 'str' surface traverse, 'street' the street's edge in
    pencil, 'lid' drain lid."""
    import icons as I
    for i, (k, words) in enumerate(rows):
        y = KY + i * gap
        if k == 'st': S.station(pen, (KX, y + 2), '', ink)
        elif k == 'tr':
            for t in range(3): pen.n.d.line([((KX - 24 + t * 18) * 2, y * 2), ((KX - 14 + t * 18) * 2, y * 2)], fill=RED + (230,), width=3)
            pen.n.d.ellipse([(KX - 4) * 2, (y - 4) * 2, (KX + 4) * 2, (y + 4) * 2], outline=RED + (255,), width=3)
        elif k == 'sd': pen.n.text((KX, y), '9', 'footlight', 26, blue)
        elif k == 'sp': I.icon(pen, 'spider', (KX, y), 11, ink, 'symbol', seed=4)
        elif k == 'sst': surface_station(pen, (KX, y), ink, r=7)
        elif k == 'str':
            pen.n.d.line([((KX - 26) * 2, y * 2), ((KX - 12) * 2, y * 2)], fill=RED + (230,), width=3)
            pen.n.d.ellipse([(KX - 8) * 2, y * 2 - 2, (KX - 4) * 2, y * 2 + 2], fill=RED + (230,))
            pen.n.d.line([(KX * 2, y * 2), ((KX + 14) * 2, y * 2)], fill=RED + (230,), width=3)
        elif k == 'street':
            pen.n.d.line([((KX - 24) * 2, (y - 6) * 2), ((KX + 16) * 2, (y - 6) * 2)], fill=ink + (230,), width=3)
            pen.n.d.line([((KX - 24) * 2, (y + 6) * 2), ((KX + 16) * 2, (y + 6) * 2)], fill=ink + (230,), width=3)
        elif k == 'lid': lid(pen, (KX, y), 9, ink)
        pen.n.text((KX + 36, y), words, 'footlight', 24, ink, anchor='lm')
    lay.block((KX - 30, KY - 26, KX + 330, KY + len(rows) * gap))
