"""Helpers for the two-pages pass (2026-12-18), worker I: Song of the Caverns' two survey sheets (m17_giry.py,
m17b_shrine.py) share the surveyor's sheet furniture here (traverse, stations, soundings, signs, title box,
north, scale, key, station book), all as m17_song.py drew them on the one sheet before."""
import math
import numpy as np, cv2
import kit as S, frag as G, icons as I, helpers_d as D
from skimage.graph import route_through_array

RED = (150, 40, 30)


def quiet_mask(P, polys, close=3):
    """A page mask of polygons that the page does NOT draw (no Panel.mask: herezones sees only what is drawn)."""
    m = np.zeros((G.H, G.W), np.uint8)
    for p in polys: cv2.fillPoly(m, [np.array([P.T(v) for v in p['verts']], np.int32)], 255)
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((close, close), np.uint8)) if close else m


def walk_ft(polys, legs, res=2.4):
    """Feet along the floor (the middle of the passage) between world points, on the whole level's floor
    polygons rasterised in world space (so a sheet can give the length of a leg that runs off it).
    legs: [(a, b)] world (x, y) pairs -> [ft]."""
    xs = [v[0] for p in polys for v in p['verts']]; ys = [v[1] for p in polys for v in p['verts']]
    x0, y0 = min(xs) - 5, min(ys) - 5
    h, w = int((max(xs) - x0 + 5) * res), int((max(ys) - y0 + 5) * res)
    m = np.zeros((h, w), np.uint8)
    for p in polys: cv2.fillPoly(m, [np.array([((v[1] - y0) * res, (v[0] - x0) * res) for v in p['verts']], np.int32)], 255)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    cost = np.where(cv2.erode(m, np.ones((3, 3), np.uint8)) > 0, 1.0, 1e4)
    dt = cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 5)
    cost = cost / (1 + np.minimum(dt, 12) * 0.25)
    out = []
    for a, b in legs:
        pa = (int((a[0] - x0) * res), int((a[1] - y0) * res)); pb = (int((b[0] - x0) * res), int((b[1] - y0) * res))
        path, _ = route_through_array(cost, pa, pb, fully_connected=True, geometric=True)
        q = np.array(path, float)
        out.append(float(np.sum(np.hypot(*np.diff(q, axis=0).T)) / res))
    return out


def passage_cost(mall):
    cost = np.where(cv2.erode(mall, np.ones((3, 3), np.uint8)) > 0, 1.0, 1e4)
    dt = cv2.distanceTransform((mall > 0).astype(np.uint8), cv2.DIST_L2, 5)
    return cost / (1 + np.minimum(dt, 12) * 0.25)               # keep to the middle of the passage


def traverse(pen, P, cost, routes, tail=None):
    """The traverse as straight dashed legs between small open circles. routes: [(a_px, b_px)], drawn in order,
    each without the part already walked. tail: (a_px, b_px, n) a short last leg (only its last n bends).
    Returns [(mid, dir, ft)] of the longer legs, for their lengths."""
    legs, seen = [], set()
    for a, b in routes:
        path, _ = route_through_array(cost, a[::-1], b[::-1], fully_connected=True, geometric=True)
        path = [(c, r) for r, c in path]
        k = 0
        while k < len(path) and (path[k][0] // 6, path[k][1] // 6) in seen: k += 1
        k = max(0, k - 1)
        for q in path: seen.add((q[0] // 6, q[1] // 6))
        sub = np.array(path[k:], np.int32).reshape(-1, 1, 2)
        if len(sub) < 3: continue
        legs.append(cv2.approxPolyDP(sub, 13, False).reshape(-1, 2))
    if tail:
        a, b, n = tail
        path, _ = route_through_array(cost, a[::-1], b[::-1], fully_connected=True, geometric=True)
        legs.append(cv2.approxPolyDP(np.array([(c, r) for r, c in path], np.int32).reshape(-1, 1, 2), 9, False).reshape(-1, 2)[-n:])
    mids = []
    for poly in legs:
        for a, b in zip(poly[:-1], poly[1:]):
            L = np.hypot(*(b - a))
            n = max(1, int(L / 14))
            for t in range(0, n, 2):                               # dashed, ruled
                p0 = a + (b - a) * t / n; p1 = a + (b - a) * min(1, (t + 1) / n)
                pen.c.d.line([tuple(p0 * 2), tuple(p1 * 2)], fill=RED + (230,), width=3)
            if L / P.s > 34: mids.append(((a + b) / 2, b - a, L / P.s))
        for v in poly[1:-1]:                                       # the stations between: small open circles
            pen.c.d.ellipse([(v[0] - 4) * 2, (v[1] - 4) * 2, (v[0] + 4) * 2, (v[1] + 4) * 2], outline=RED + (255,), width=3)
    return mids


def stations(pen, lay, pts, nums, ink, size=34):
    for c in pts:
        S.station(pen, c, '', ink)
        lay.block((c[0] - 12, c[1] - 12, c[0] + 12, c[1] + 8))
    for c, k in zip(pts, nums):
        lay.place((c[0] + 26, c[1] - 18), str(k), 'footlight', size, ink, search=40)


def leg_lengths(pen, lay, mids):
    for m, d, ft in mids:
        nrm = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
        ang = -math.degrees(math.atan2(d[1], d[0]))
        if ang > 90: ang -= 180
        if ang < -90: ang += 180
        for s_ in (1, -1):
            q = m + nrm * 20 * s_
            w, h = S.text_size('%d' % round(ft), 'footlight', 20)
            if lay._cost(q[0], q[1], w + 6, h + 6) == 0:
                pen.n.text(tuple(q), '%d' % round(ft), 'footlight', 20, RED, angle=ang if abs(ang) > 8 else 0)
                lay.block((q[0] - w / 2 - 3, q[1] - h / 2 - 3, q[0] + w / 2 + 3, q[1] + h / 2 + 3)); break


def soundings(lay, P, wat, col, avoid=None, n=7, gap=110):
    """Depths in feet (the level's real ones), in the biggest pools first, spread out."""
    def parea(q): return abs(sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))) / 2
    snd = []
    for p in sorted(wat, key=lambda p: -parea([P.T(v) for v in p['verts']])):
        d = p['ctop'] - p['z']
        if d < 2: continue
        c = np.mean([P.T(v) for v in p['verts']], 0)
        if not (0 <= int(c[1]) < G.H and 0 <= int(c[0]) < G.W): continue
        if avoid is not None and avoid[int(c[1]), int(c[0])]: continue
        if all(np.hypot(*(c - q)) > gap for q, _ in snd): snd.append((c, d))
        if len(snd) >= n: break
    for c, d in snd: lay.place(tuple(c), '%d' % round(d), 'footlight', 26, col, search=30)


def creature_signs(pen, lay, P, M, mall, ink, unk=None, r_cray=17, r_spid=12):
    """Craymen and spiders, small signs where he met them (on this sheet's plan, not in the part left out)."""
    def ok(t):
        x, y = int(t[0]), int(t[1])
        return 0 <= y < G.H and 0 <= x < G.W and mall[y, x] and (unk is None or not unk[y, x])
    def put(kind, t, gap, done, r):
        if any(np.hypot(t[0] - q[0], t[1] - q[1]) < gap for q in done): return
        x, y = lay.spot(t, 2.7 * r, 2.7 * r, search=50)
        if kind == 'crayman': D.crayman(pen, (x, y), r, ink, seed=int(x))
        else: I.icon(pen, 'spider', (x, y), r, ink, 'symbol', seed=int(x))
        lay.block((x - 1.4 * r, y - 1.4 * r, x + 1.4 * r, y + 1.4 * r)); done.append(t)
    found = {'crayman': 0, 'spider': 0}
    dn = []
    for o in [o for o in M.objects('Crayman') if o[4] == 'Crayman']:
        t = P.T(o)
        if ok(t): put('crayman', t, 70, dn, r_cray); found['crayman'] += 1
    dn = []
    for o in [o for o in M.objects('SewerSpider') if o[4] == 'SewerSpider']:
        t = P.T(o)
        if ok(t): put('spider', t, 60, dn, r_spid); found['spider'] += 1
    return found


def title_box(pen, lay, tb, title, lines, ink):
    pen.n.d.rectangle([tb[0] * 2, tb[1] * 2, tb[2] * 2, tb[3] * 2], outline=ink + (255,), width=4)
    pen.n.d.rectangle([(tb[0] + 6) * 2, (tb[1] + 6) * 2, (tb[2] - 6) * 2, (tb[3] - 6) * 2], outline=ink + (255,), width=2)
    pen.n.text(((tb[0] + tb[2]) / 2, tb[1] + 42), title, 'carleton', 23, ink)
    for i, ln in enumerate(lines):
        pen.n.text(((tb[0] + tb[2]) / 2, tb[1] + 84 + 30 * i), ln, 'footlight', 22, ink)
    lay.block((tb[0] - 6, tb[1] - 6, tb[2] + 6, tb[3] + 6))


def north(pen, lay, NX, NY, ink, angle=0):
    """The north arrow; angle: degrees clockwise from straight up (90 = north to the right)."""
    a = math.radians(angle); ca, sa = math.cos(a), math.sin(a)
    def R(dx, dy): return ((NX + dx * ca - dy * sa) * 2, (NY + dx * sa + dy * ca) * 2)
    pen.n.d.polygon([R(0, -44), R(14, 20), R(0, 8), R(-14, 20)], outline=ink + (255,), width=3)
    pen.n.d.polygon([R(0, -44), R(0, 8), R(-14, 20)], fill=ink + (255,))
    tx, ty = R(0, -66)
    pen.n.text((tx / 2, ty / 2), 'N', 'carleton', 30, ink)
    lay.block((min(NX, tx / 2) - 36, min(NY, ty / 2) - 36, max(NX, tx / 2) + 36, max(NY, ty / 2) + 36))
    lay.block((NX - 46, NY - 46, NX + 46, NY + 46))


def scale_bar(pen, lay, P, SX, SY, ink, step=20, n=5):
    for k in range(n):
        x0 = SX + k * step * P.s
        if k % 2 == 0: pen.n.d.rectangle([x0 * 2, (SY - 4) * 2, (x0 + step * P.s) * 2, (SY + 4) * 2], fill=ink + (255,))
        else: pen.n.d.rectangle([x0 * 2, (SY - 4) * 2, (x0 + step * P.s) * 2, (SY + 4) * 2], outline=ink + (255,), width=2)
    tot = step * n
    for k in (0, tot // 2, tot): pen.n.text((SX + k * P.s, SY + 24), str(k), 'footlight', 20, ink)
    pen.n.text((SX + tot / 2 * P.s, SY - 24), 'scale of feet', 'footlight', 22, ink)
    lay.block((SX - 20, SY - 44, SX + tot * P.s + 20, SY + 40))


def key(pen, lay, KX, KY, items, ink, blue):
    """items: of 'st', 'tr', 'sd', 'cr', 'sp'."""
    words = dict(st='station', tr='traverse', sd='sounding, feet', cr='craymen seen', sp='spiders seen')
    for i, k in enumerate(items):
        y = KY + i * 46
        if k == 'st': S.station(pen, (KX, y + 2), '', ink)
        elif k == 'tr':
            for t in range(3): pen.n.d.line([((KX - 24 + t * 18) * 2, y * 2), ((KX - 14 + t * 18) * 2, y * 2)], fill=RED + (230,), width=3)
            pen.n.d.ellipse([(KX - 4) * 2, (y - 4) * 2, (KX + 4) * 2, (y + 4) * 2], outline=RED + (255,), width=3)
        elif k == 'sd': pen.n.text((KX, y), '9', 'footlight', 26, blue)
        elif k == 'cr': D.crayman(pen, (KX, y), 14, ink, seed=3)
        else: I.icon(pen, 'spider', (KX, y), 11, ink, 'symbol', seed=4)
        pen.n.text((KX + 36, y), words[k], 'footlight', 24, ink, anchor='lm')
    lay.block((KX - 30, KY - 26, KX + 300, KY + len(items) * 46))


def station_book(pen, lay, TX, TY, rows, note, ink):
    """rows: [(station no., ft from the one before or None, remarks)]."""
    n = len(rows)
    pen.n.text((TX, TY - 62), 'STATION BOOK', 'carleton', 36, ink, anchor='lm')
    pen.n.text((TX + 4, TY - 22), 'sta.', 'footlight', 20, ink, anchor='lm'); pen.n.text((TX + 70, TY - 22), 'ft', 'footlight', 20, ink, anchor='lm')
    pen.n.text((TX + 150, TY - 22), 'remarks', 'footlight', 20, ink, anchor='lm')
    pen.n.d.line([(TX * 2, (TY - 6) * 2), ((TX + 520) * 2, (TY - 6) * 2)], fill=ink + (255,), width=3)
    for i, (k, ft, txt) in enumerate(rows):
        y = TY + 24 + i * 42
        pen.n.text((TX + 14, y), '%d' % k, 'footlight', 30, ink, anchor='lm')
        if ft: pen.n.text((TX + 92, y), '%d' % (round(ft / 5) * 5), 'footlight', 26, RED)
        pen.n.text((TX + 150, y), txt, 'footlight', 30, ink, anchor='lm')
    for xx in (TX + 52, TX + 132):
        pen.n.d.line([(xx * 2, (TY - 36) * 2), (xx * 2, (TY + n * 42 + 8) * 2)], fill=ink + (200,), width=2)
    lay.block((TX - 20, TY - 95, TX + 540, TY + n * 42 + 20))
    pen.n.text((TX + 260, TY + n * 42 + 40), note, 'footlight', 18, ink)
    lay.block((TX - 20, TY + n * 42 + 20, TX + 540, TY + n * 42 + 60))
    return TY + n * 42 + 60
