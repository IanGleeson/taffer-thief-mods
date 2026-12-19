"""'You are here' on the fragment pages (page 0 of each mission), by where Garrett stands.

The map engine lights the region of the room object Garrett stands in (room property Automap = page,
location; read live each time the map opens). Room objects are big (one can be a whole quarter), so
instead of pointing whole rooms at the page, the page's drawing is cut into PIECES (one per room object
the page draws, as the game's own regions are; a room much bigger than PIECE_PX is cut further; at most
MAX_PIECES), and the script (tp_mapfragments.nut) looks up
which piece Garrett's spot is in a few times a second: it points his room object at that piece, and
gives every other room it touched back its vanilla Automap (off our drawing, the vanilla map shows).

Writes, per mission: P000RA.BIN (u16 l,t,r,b per piece, 552x360 page space), P000Rnnn.dds (4x, the
page crop tinted like vanilla's lit regions inside the piece; opaque) and P000Rnnn.PCX, and the HERE
table in tp_mapfragments.nut: the room objects (id, name, vanilla page, location) and the floor BOXES
of each piece (x0 x1 y0 y1 zlo zhi piece room, whole feet; one box = a rectangle of floor of one room
on one level, from the drawn floor polygons on a GRID ft grid).

How it finds the drawing: runs each m<N>_*.py page script with Panel.mask hooked, so it sees which
floor polygons went where.

Run with the ComfyUI python (cv2):  python herezones.py [N ...]   (default: every mission)
Writes out/here_<N>.png previews and out/here_sheet.png."""
import sys, os, re, struct, runpy, glob, json
import numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'styles'))
import frag as G
import floors as F
import mapfiles as MF

W, H = G.W, G.H
PKG = os.path.dirname(HERE)
NUT = os.path.join(PKG, 'sq_scripts', 'tp_mapfragments.nut')
MISSIONS = [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17]
# A page id names one of our pages: '5' = mission 5's page A (map page 0, script m5_*.py, HERE['miss5']),
# '5b' = its page B (the page after the game's own, MF.B_PAGE[5], script m5b_*.py, HERE['miss5b']).
def mnum(pid): return int(str(pid).rstrip('b'))
def page_of(pid): return MF.B_PAGE[mnum(pid)] if str(pid).endswith('b') else 0
MAX_PIECES = 20      # pieces (regions) per page (the most a vanilla page has: Bafford p1)
PIECE_PX = 250 * 250  # page area (px) one piece aims at
MIN_PIECE_PX = 45 * 45  # a smaller piece (a sliver of floor) joins its neighbour
TRIGGER = re.compile(r'trig|conversation|voice ?over|VO$', re.I)   # rooms that are triggers, not places
GROUPS = json.load(open(os.path.join(HERE, 'here_groups.json'), encoding='utf-8')) if os.path.exists(os.path.join(HERE, 'here_groups.json')) else {}   # hand-made areas per page id
GRID = 2.0           # ft: the floor boxes' grid
BAND = 8.0           # ft: a box holds floor within one band of this height
MAX_BOXES = 1200     # more than this on the GRID grid: a coarser grid
TINT = (0.72, 0.86, 1.18)   # vanilla lit regions: page colour times this (fitted on Bafford, Assassins, Undercover)


def area(vs):
    return abs(sum(vs[i][0] * vs[(i + 1) % len(vs)][1] - vs[(i + 1) % len(vs)][0] * vs[i][1] for i in range(len(vs)))) / 2


EXTRA = {}           # page id -> the page script's HERE_EXTRA: pieces for drawings that aren't traced plans
UNKNOWN = {}         # page id -> where the page leaves a place out (kit.finish 'unknown' ops): lit as a rough glow there


def drawn_polys(pid):
    """[(transform id, poly, transform fn)] for every floor polygon the page script drew. A page script may
    also set HERE_EXTRA = [dict(rect=(l, t, r, b) page px, rooms=regex, z=(lo, hi))]: a drawing that is not
    a traced plan (the Mage Towers' Water Tower elevation): each rect is a piece standing for those rooms'
    floor between those heights (floor drawn on a plan already stays with the plan)."""
    rec = []
    orig = G.Panel.mask
    def hooked(self, polys, close=5, clip=True):
        ps = polys
        if clip:
            u0, v0, u1, v1 = self.rect
            ps = [p for p in polys if all(u0 - 5 <= self.T(v)[0] <= u1 + 5 and v0 - 5 <= self.T(v)[1] <= v1 + 5 for v in p['verts'])]
        for p in ps: rec.append((id(self), p, self.T))
        return orig(self, polys, close, clip)
    G.Panel.mask = hooked
    import kit as S
    of = S.finish
    unk = np.zeros((H, W), np.uint8)
    def fin(pen, paper, ops=()):
        for m, kind, seed in ops:
            if str(kind).startswith('unknown'): unk[m > 0] = 255
        return of(pen, paper, ops)
    S.finish = fin
    try:
        script = glob.glob(os.path.join(HERE, 'm%s_*.py' % pid))[0]
        g = runpy.run_path(script, run_name='m%s' % pid)
        EXTRA[pid] = g.get('HERE_EXTRA', [])
    finally:
        G.Panel.mask = orig
        S.finish = of
    UNKNOWN[pid] = unk
    return rec


def pieces(pid):
    """[{name, mask, polys [(poly, T)]}] for one page: the drawing cut into room-sized pieces."""
    n = mnum(pid)
    cells, rooms, names, par, lookup = F.load(n)
    seen = {}            # id(poly) -> [poly, {tid: T}]
    for tid, p, T in drawn_polys(pid):
        if p['room'] is None or p['medium'] not in (1, 2): continue      # 2: water (swimming)
        seen.setdefault(id(p), [p, {}])[1][tid] = T
    # a floor drawn in more than one panel (overlapping selections, e.g. the Sword's first floor by height
    # and its second floor by room) goes to the panel whose floors are nearest its own height
    zs = {}
    for p, ts in seen.values():
        for tid in ts: zs.setdefault(tid, []).append(p['z'])
    zmed = {tid: float(np.median(v)) for tid, v in zs.items()}
    panels = {}          # tid -> [(poly, T, cx, cy, area px)]
    for p, ts in seen.values():
        tid = min(ts, key=lambda t: abs(zmed[t] - p['z']))
        T = ts[tid]
        q = [T(v) for v in p['verts']]
        panels.setdefault(tid, []).append((p, T, sum(u for u, v in q) / len(q), sum(v for u, v in q) / len(q), max(area(q), 1.0)))
    # Pieces follow the level's rooms, as the game's own map regions do: one room's floor on one panel is
    # one piece (each part of it that the drawing shows apart is its own piece), so a lit piece never
    # reaches through a wall into the next room. Only a room much bigger than PIECE_PX (a whole street
    # quarter) is cut further (area-weighted k-means over its floors). Past MAX_PIECES the smallest piece
    # joins the piece it shares the longest edge with.
    def mask_of(mem):
        m = np.zeros((H, W), np.uint8)
        for e in mem: cv2.fillPoly(m, [np.array([e[1](v) for v in e[0]['verts']], np.int32)], 255)
        return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    out = []
    # Hand-made areas (here_groups.json, by page id): each group is one logical area of the page (a wing,
    # a yard, a cave chamber), made of the rooms named (and only their floor inside 'box', page px
    # [u0, v0, u1, v1], or inside any of 'boxes', a list of such, when given): one piece per group and
    # panel, whatever its size. A group with "dark": true lights nothing (standing there, the game's own
    # map page shows instead). Floors in no group are cut by room as below.
    hand = GROUPS.get(str(pid), [])
    def inside(g, u, v):
        bs = g.get('boxes') or ([g['box']] if g.get('box') else [])
        return not bs or any(b[0] <= u <= b[2] and b[1] <= v <= b[3] for b in bs)
    for t, ps in panels.items():
        rest = []
        bygroup = {}
        for e in ps:
            nm = names.get(e[0]['room'], '?')
            for gi, g in enumerate(hand):
                if nm in g['rooms'] and inside(g, e[2], e[3]):
                    bygroup.setdefault(gi, []).append(e); break
            else:
                rest.append(e)
        for gi, mem in bygroup.items():
            if hand[gi].get('dark'): continue          # 'dark': these floors light nothing here (the game's own map shows instead)
            out.append(dict(name=hand[gi].get('name', mem[0] and names.get(mem[0][0]['room'], '?')), mask=mask_of(mem),
                            polys=[(e[0], e[1]) for e in mem], room=mem[0][0]['room'], hand=True))
        byroom = {}
        for e in rest: byroom.setdefault(e[0]['room'], []).append(e)
        for room, es in byroom.items():
            m = mask_of(es)
            nc, lab = cv2.connectedComponents(m)
            parts = {}
            for e in es:
                u, v = int(min(max(e[2], 0), W - 1)), int(min(max(e[3], 0), H - 1))
                c = lab[v, u]
                if c == 0:                                   # (a sliver: the nearest part)
                    ys, xs = np.nonzero(lab)
                    c = lab[ys[np.argmin((xs - u) ** 2 + (ys - v) ** 2)], xs[np.argmin((xs - u) ** 2 + (ys - v) ** 2)]] if len(ys) else 1
                parts.setdefault(c, []).append(e)
            for mem in parts.values():
                a = sum(e[4] for e in mem)
                k = int(a // (PIECE_PX * 2)) + 1 if a > PIECE_PX * 2.5 else 1
                if k > 1:
                    P = np.array([[e[2], e[3]] for e in mem], np.float64); wts = np.array([e[4] for e in mem])
                    lb = kmeans(P, wts, k)
                    groups = [[mem[i] for i in range(len(mem)) if lb[i] == j] for j in range(k)]
                else:
                    groups = [mem]
                for g in groups:
                    if g: out.append(dict(name=names.get(room, '?'), mask=mask_of(g), polys=[(e[0], e[1]) for e in g], room=room))
    # Trigger rooms (small room objects a mission uses to start a conversation or a voice-over, e.g.
    # ConversationTrigger, TrigSutter, HermitVoiceOver) and slivers aren't places on a map: each joins the
    # piece it shares the longest edge with (a real room's, where there is one).
    def merge_into_neighbour(i):
        grow = cv2.dilate(out[i]['mask'], np.ones((9, 9), np.uint8))
        cand = [j for j in range(len(out)) if j != i]
        best = max(cand, key=lambda j: (not TRIGGER.search(out[j]['name']), int(((grow > 0) & (out[j]['mask'] > 0)).sum()),
                                        out[j].get('room') == out[i].get('room')))
        out[best]['mask'] = cv2.bitwise_or(out[best]['mask'], out[i]['mask'])
        out[best]['polys'] += out[i]['polys']
        out.pop(i)
    while len(out) > 1:
        small = [i for i in range(len(out)) if not out[i].get('hand') and (TRIGGER.search(out[i]['name']) or int((out[i]['mask'] > 0).sum()) < MIN_PIECE_PX)]
        if not small: break
        merge_into_neighbour(min(small, key=lambda i: int((out[i]['mask'] > 0).sum())))
    while len(out) > MAX_PIECES:
        i = min(range(len(out)), key=lambda i: int((out[i]['mask'] > 0).sum()))
        grow = cv2.dilate(out[i]['mask'], np.ones((9, 9), np.uint8))
        best = max((j for j in range(len(out)) if j != i), key=lambda j: (int(((grow > 0) & (out[j]['mask'] > 0)).sum()),
                   out[j].get('room') == out[i].get('room')))
        out[best]['mask'] = cv2.bitwise_or(out[best]['mask'], out[i]['mask'])
        out[best]['polys'] += out[i]['polys']
        out.pop(i)
    out.sort(key=lambda r: (np.nonzero(r['mask'])[0].mean() // 300, np.nonzero(r['mask'])[1].mean()))
    # (by their vertices: each Mission() builds its own copies of the level's floors)
    key = lambda p: tuple(round(c, 2) for v in p['verts'] for c in v)
    drawn = set(key(p) for p, ts in seen.values())
    M = G.Mission(n)
    for e in EXTRA.get(pid, []):
        ps = [p for p in M.select(rooms=e['rooms'], z=e['z'], medium=None) if key(p) not in drawn and p['room'] is not None]
        if not ps: continue
        l, t, r_, b_ = e['rect']
        m = np.zeros((H, W), np.uint8); m[t:b_, l:r_] = 255
        out.append(dict(name=names.get(ps[0]['room'], '?'), mask=m, polys=[(p, None) for p in ps]))
    return out


def kmeans(P, w, k, iters=40, seed=7):
    """Area-weighted k-means on page points -> label per point (k-means++ start, fixed seed)."""
    if k <= 1 or len(P) <= k: return np.zeros(len(P), int) if k <= 1 else np.arange(len(P))
    rng = np.random.default_rng(seed)
    C = [P[rng.choice(len(P), p=w / w.sum())]]
    for _ in range(1, k):
        d = np.min(((P[:, None, :] - np.array(C)[None]) ** 2).sum(-1), 1) * w
        C.append(P[rng.choice(len(P), p=d / d.sum())])
    C = np.array(C)
    for _ in range(iters):
        lab = np.argmin(((P[:, None, :] - C[None]) ** 2).sum(-1), 1)
        nc = np.array([(P[lab == j] * w[lab == j, None]).sum(0) / w[lab == j].sum() if (lab == j).any() else C[j] for j in range(k)])
        if np.allclose(nc, C): break
        C = nc
    return np.argmin(((P[:, None, :] - C[None]) ** 2).sum(-1), 1)


def rooms_at(rooms, pts):
    """Room object id at each point (N,3) -> array (0 = none); the first room whose planes hold it,
    as floors.room_at does."""
    out = np.zeros(len(pts), np.int64)
    for r in rooms:
        free = out == 0
        if not free.any(): break
        q = pts[free]
        ok = np.ones(len(q), bool)
        for nx, ny, nz, dd in r['planes']:
            ok &= (q[:, 0] * nx + q[:, 1] * ny + q[:, 2] * nz + dd) <= 0.01
            if not ok.any(): break
        idx = np.nonzero(free)[0][ok]
        out[idx] = r['oid']
    return out


def boxes(pid, regs, grid=None):
    """Floor boxes for the script: [(x0, x1, y0, y1, zlo, zhi, piece, room index)] in whole feet,
    and the rooms [(oid, name, vanilla page, vanilla location)]. Every GRID cell of drawn floor gets
    its own height (from its polygon's plane) and the room object that holds the spot 1.5 ft above
    it (the room Garrett is in, standing there: one floor polygon can reach across two rooms, and
    rooms are often one storey each). Boxes join cells of one piece, one room and one BAND of height.
    A mission that needs more than MAX_BOXES on the GRID ft grid is done again on a coarser one (the
    Maw's open caves)."""
    if grid is None:
        for gs in (GRID, GRID * 1.5, GRID * 2):
            res = boxes(pid, regs, gs)
            if len(res[0]) <= MAX_BOXES: break
        return res
    GS = grid
    n = mnum(pid)
    cells, rooms, names, par, lookup = F.load(n)
    room_ix, room_list, out = {}, [], []
    allv = [v for r in regs for p, T in r['polys'] for v in p['verts']]
    X0, Y0 = min(v[0] for v in allv) - 2, min(v[1] for v in allv) - 2
    gw = int((max(v[1] for v in allv) - Y0) / GS) + 3; gh = int((max(v[0] for v in allv) - X0) / GS) + 3
    ent = []             # (iy, ix, z, piece)
    for k, r in enumerate(regs):
        for p, T in r['polys']:
            vs = np.array(p['verts'], np.float64)
            m = np.zeros((gh, gw), np.uint8)
            q = np.array([[(v[1] - Y0) / GS, (v[0] - X0) / GS] for v in vs])
            cv2.fillPoly(m, [np.round(q).astype(np.int32)], 1)
            if not m.any():
                c = q.mean(0); m[int(c[1]), int(c[0])] = 1
            iy, ix = np.nonzero(m)
            # the polygon's plane: z at each cell centre (kept within the polygon's own heights)
            nrm = np.cross(vs[1] - vs[0], vs[2] - vs[0])
            cx, cy = X0 + (iy + 0.5) * GS, Y0 + (ix + 0.5) * GS
            if abs(nrm[2]) > 1e-6:
                z = vs[0][2] - (nrm[0] * (cx - vs[0][0]) + nrm[1] * (cy - vs[0][1])) / nrm[2]
                z = np.clip(z, vs[:, 2].min(), vs[:, 2].max())
            else:
                z = np.full(len(iy), vs[:, 2].mean())
            top = z if p['medium'] == 1 else np.maximum(z, p['ctop'])      # water: up to its surface
            for a_, b_, c_, d_ in zip(iy, ix, z, top): ent.append((a_, b_, c_, d_, k))
    ent = np.array(ent)
    iy, ix, z, zt, pk = ent[:, 0].astype(int), ent[:, 1].astype(int), ent[:, 2], ent[:, 3], ent[:, 4].astype(int)
    pts = np.stack([X0 + (iy + 0.5) * GS, Y0 + (ix + 0.5) * GS, z + 1.5], 1)
    rid = rooms_at(rooms, pts)
    band = np.floor(z / BAND).astype(int)
    groups = {}
    for i in range(len(ent)):
        if rid[i] == 0: continue
        groups.setdefault((pk[i], rid[i], band[i]), []).append(i)
    for (k, oid, bd), idx in sorted(groups.items()):
        idx = np.array(idx)
        g = np.zeros((gh, gw), np.uint8); zl = np.full((gh, gw), 1e9); zh = np.full((gh, gw), -1e9)
        g[iy[idx], ix[idx]] = 1
        np.minimum.at(zl, (iy[idx], ix[idx]), z[idx]); np.maximum.at(zh, (iy[idx], ix[idx]), zt[idx])
        if oid not in room_ix:
            room_ix[oid] = len(room_list)
            v = lookup(oid)
            room_list.append((int(oid), names.get(oid, '?'), v[0] if v else -1, v[1] if v else -1))
        used = np.zeros_like(g)
        for y0, x0 in zip(*np.nonzero(g)):
            if used[y0, x0]: continue
            x1 = x0
            while x1 + 1 < gw and g[y0, x1 + 1] and not used[y0, x1 + 1]: x1 += 1
            y1 = y0
            while y1 + 1 < gh and g[y1 + 1, x0:x1 + 1].all() and not used[y1 + 1, x0:x1 + 1].any(): y1 += 1
            used[y0:y1 + 1, x0:x1 + 1] = 1
            out.append((int(np.floor(X0 + y0 * GS)), int(np.ceil(X0 + (y1 + 1) * GS)),
                        int(np.floor(Y0 + x0 * GS)), int(np.ceil(Y0 + (x1 + 1) * GS)),
                        int(np.floor(zl[y0:y1 + 1, x0:x1 + 1].min())), int(np.ceil(zh[y0:y1 + 1, x0:x1 + 1].max())),
                        int(k), room_ix[oid]))
    return out, room_list


def write(pid, regs):
    """Region files into intrface/miss<N>/english (replacing the 1x1 dummy) + a preview."""
    pg = page_of(pid)
    d = os.path.join(PKG, 'intrface', 'miss%d' % mnum(pid), 'english')
    for f in glob.glob(os.path.join(d, 'P%03dR*.*' % pg)): os.remove(f)
    page = Image.open(os.path.join(HERE, 'pages', 'm%s_frag.png' % pid)).convert('RGB')
    pa = np.asarray(page, np.float32)
    lit = np.clip(pa * np.array(TINT, np.float32), 0, 255).astype(np.uint8)
    rects = []
    prev = page.copy(); dr = ImageDraw.Draw(prev)
    unk = UNKNOWN.get(pid)
    near = None if unk is None or not unk.any() else cv2.dilate(unk, np.ones((41, 41), np.uint8))
    for i, r in enumerate(regs):
        m = cv2.dilate(r['mask'], np.ones((15, 15), np.uint8))
        blob = None
        if near is not None and (m & near).any():
            own = r['mask'] > 0
            if (own & (near > 0)).sum() > 0.3 * own.sum():
                # a piece of a place the page leaves out: one round soft glow over the hidden area
                # beside it (not the floor's real shape, which would draw the hidden rooms back in)
                part = cv2.bitwise_and(unk, cv2.dilate(m, np.ones((61, 61), np.uint8))) | (m & near)
                hull = cv2.convexHull(np.argwhere(part > 0)[:, ::-1].astype(np.int32))
                blob = np.zeros_like(m)
                if len(hull) >= 5:                     # a rough oval over it, not the area's own outline
                    (cx, cy), (ax, ay), ang = cv2.fitEllipse(hull)
                    cv2.ellipse(blob, ((cx, cy), (ax * 0.95 + 30, ay * 0.95 + 30), ang), 255, -1)
                else:
                    cv2.fillConvexPoly(blob, hull, 255)
                    blob = cv2.dilate(blob, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
                m = cv2.bitwise_or(cv2.bitwise_and(m, cv2.bitwise_not(near)), blob)
            else:
                # a piece leading in: lit up to where the page lets the passage give out
                m = cv2.bitwise_and(m, cv2.bitwise_not(near))
                if not m.any(): m = cv2.dilate(r['mask'], np.ones((15, 15), np.uint8))
        # opaque like vanilla's (the engine draws transparent pixels white): lit inside the drawn area,
        # the plain page around it. The light is worked out on the whole page first and the region's
        # rectangle taken from where it reaches, so its soft edge is never cut off straight.
        if blob is not None:                                  # the glow fades out softly
            kf = np.maximum(cv2.GaussianBlur(blob, (0, 0), 18), cv2.GaussianBlur(cv2.bitwise_and(m, cv2.bitwise_not(blob)), (0, 0), 4))
        else:
            kf = cv2.GaussianBlur(m, (0, 0), 4)
        ys, xs = np.nonzero(kf > 5)
        l, t = max(0, xs.min() // 4), max(0, ys.min() // 4)
        rr, b = min(552, xs.max() // 4 + 1), min(360, ys.max() // 4 + 1)
        rects.append((l, t, rr, b))
        k = kf[t * 4:b * 4, l * 4:rr * 4].astype(np.float32)[..., None] / 255
        img = Image.fromarray((lit[t * 4:b * 4, l * 4:rr * 4] * k + pa[t * 4:b * 4, l * 4:rr * 4] * (1 - k)).astype(np.uint8))
        MF.dds_mipped(img, os.path.join(d, 'P%03dR%03d.dds' % (pg, i)), 'DXT1')
        MF.pcx(img, os.path.join(d, 'P%03dR%03d.PCX' % (pg, i)), size=(rr - l, b - t))
        # preview: only the lit part (the game draws one region at a time; pasting whole rectangles
        # would cover the pieces drawn before)
        prev.paste(img, (l * 4, t * 4), Image.fromarray((k[..., 0] * 255).astype(np.uint8)))
        dr.rectangle((l * 4, t * 4, rr * 4, b * 4), outline=(200, 0, 0), width=4)
        dr.text((l * 4 + 10, t * 4 + 6), '%d %s' % (i, r['name']), fill=(200, 0, 0), font_size=40)
    open(os.path.join(d, 'P%03dRA.BIN' % pg), 'wb').write(b''.join(struct.pack('<4H', *q) for q in rects))
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    prev.resize((1104, 720)).save(os.path.join(HERE, 'out', 'here_%s.png' % pid))
    return rects


def write_table(table):
    """table: page id -> (rooms, boxes). The boxes go in as one text per mission (parsed for the current
    mission only)."""
    raw = open(NUT, encoding='utf-8', newline='').read()
    eol = '\r\n' if '\r\n' in raw else '\n'          # keep the file's own line endings
    src = raw.replace('\r\n', '\n')
    lines = []
    for n in sorted(table, key=lambda k: (mnum(k), str(k))):
        rooms, bx = table[n]
        if not rooms: continue
        rs = ', '.join('[%d, "%s", %d, %d]' % e for e in rooms)
        bs = ';'.join(' '.join(str(v) for v in b) for b in bx)
        lines.append('        miss%s = { rooms = [%s],' % (n, rs))
        lines.append('                  boxes = "%s" }' % bs)
    a, b = src.index('//@@HERE\n') + len('//@@HERE\n'), src.index('        //@@END HERE')
    src = src[:a] + '\n'.join(lines) + ('\n' if lines else '') + src[b:]
    open(NUT, 'w', encoding='utf-8', newline='').write(src.replace('\n', eol))


def read_table():
    src = open(NUT, encoding='utf-8').read()
    src = src[src.index('//@@HERE'):src.index('//@@END HERE')]
    table = {}
    for m in re.finditer(r'miss(\d+b?) = \{ rooms = \[(.*?)\],\s*boxes = "([^"]*)" \}', src, re.S):
        rooms = [(int(a), b, int(c), int(d)) for a, b, c, d in re.findall(r'\[(\d+), "([^"]*)", (-?\d+), (-?\d+)\]', m.group(2))]
        bx = [tuple(int(v) for v in t.split()) for t in m.group(3).split(';') if t]
        table[m.group(1)] = (rooms, bx)
    return table


if __name__ == '__main__':
    todo = sys.argv[1:] or [pid for n in MISSIONS for pid in (str(n), str(n) + 'b') if glob.glob(os.path.join(HERE, 'm%s_*.py' % pid))]
    table = read_table()
    report = {}
    for n in todo:
        regs = pieces(n)
        bx, rooms = boxes(n, regs) if regs else ([], [])
        if regs: write(n, regs)
        table[n] = (rooms, bx)
        report[n] = dict(pieces=[r['name'] for r in regs], rooms=len(rooms), boxes=len(bx))
        print('miss%s: %d pieces, %d rooms, %d boxes' % (n, len(regs), len(rooms), len(bx)), flush=True)
    write_table(table)
    json.dump(report, open(os.path.join(HERE, 'out', 'here_report.json'), 'w'), indent=1, default=str)
    shots = sorted(glob.glob(os.path.join(HERE, 'out', 'here_*.png')), key=lambda f: (int(re.findall(r'here_(\d+)', f)[0]), f) if re.findall(r'here_(\d+)', f) else (99, f))
    shots = [s for s in shots if re.search(r'here_\d+b?\.png$', s)]
    if shots:
        cols = 4; tw, th = 552, 360
        sheet = Image.new('RGB', (cols * tw, ((len(shots) + cols - 1) // cols) * th), 'white')
        for i, s in enumerate(shots):
            sheet.paste(Image.open(s).resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
        sheet.save(os.path.join(HERE, 'out', 'here_sheet.png'))
